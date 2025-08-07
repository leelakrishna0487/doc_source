"""
Enhanced Error Handling Utilities

Provides structured error responses, correlation IDs, and consistent error handling
patterns across all API endpoints.
"""

import uuid
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class APIErrorResponse(BaseModel):
    """Structured API error response model"""
    error: str
    detail: str
    correlation_id: str
    timestamp: str
    status_code: int
    retry_after: Optional[int] = None


def generate_correlation_id() -> str:
    """Generate a unique correlation ID for request tracking"""
    return f"req_{uuid.uuid4().hex[:12]}"


def categorize_error(error: Exception) -> tuple[int, str, Optional[int]]:
    """
    Categorize error and return appropriate HTTP status code, error type, and retry_after.
    
    Returns:
        tuple: (status_code, error_type, retry_after_seconds)
    """
    error_str = str(error).lower()
    
    # Database connection errors (503 - Service Unavailable)
    if any(keyword in error_str for keyword in [
        "connection", "timeout", "network", "unreachable", 
        "refused", "unavailable", "ping"
    ]):
        return 503, "DatabaseConnectionError", 30
    
    # Authentication/Authorization errors (401/403)
    if any(keyword in error_str for keyword in [
        "authentication", "unauthorized", "forbidden", "access denied"
    ]):
        return 401, "AuthenticationError", None
    
    # Validation errors (422)
    if any(keyword in error_str for keyword in [
        "validation", "invalid", "required", "missing"
    ]):
        return 422, "ValidationError", None
    
    # Resource not found (404)
    if any(keyword in error_str for keyword in [
        "not found", "does not exist", "missing"
    ]):
        return 404, "ResourceNotFoundError", None
    
    # Rate limiting (429)
    if any(keyword in error_str for keyword in [
        "rate limit", "too many requests", "throttle"
    ]):
        return 429, "RateLimitError", 60
    
    # Configuration errors (500)
    if any(keyword in error_str for keyword in [
        "configuration", "environment", "setting", "config"
    ]):
        return 500, "ConfigurationError", None
    
    # Default to internal server error
    return 500, "InternalServerError", None


def create_error_response(
    error: Exception,
    correlation_id: Optional[str] = None,
    custom_detail: Optional[str] = None
) -> APIErrorResponse:
    """
    Create a structured error response from an exception.
    
    Args:
        error: The exception that occurred
        correlation_id: Optional correlation ID for tracking
        custom_detail: Optional custom error detail message
        
    Returns:
        APIErrorResponse: Structured error response
    """
    if correlation_id is None:
        correlation_id = generate_correlation_id()
    
    status_code, error_type, retry_after = categorize_error(error)
    
    detail = custom_detail or str(error)
    
    # Sanitize error details in production
    # In production, you might want to hide internal error details
    # and only show generic messages to users
    
    return APIErrorResponse(
        error=error_type,
        detail=detail,
        correlation_id=correlation_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        status_code=status_code,
        retry_after=retry_after
    )


def log_error(
    error: Exception,
    correlation_id: str,
    endpoint: str,
    additional_context: Optional[Dict[str, Any]] = None
) -> None:
    """
    Log error with structured information for debugging.
    
    Args:
        error: The exception that occurred
        correlation_id: Correlation ID for tracking
        endpoint: The API endpoint where error occurred
        additional_context: Additional context information
    """
    context = {
        "correlation_id": correlation_id,
        "endpoint": endpoint,
        "error_type": type(error).__name__,
        "error_message": str(error),
        **(additional_context or {})
    }
    
    # Log at appropriate level based on error type
    status_code, _, _ = categorize_error(error)
    
    if status_code >= 500:
        logger.error(f"Server error in {endpoint}", extra=context)
    elif status_code >= 400:
        logger.warning(f"Client error in {endpoint}", extra=context)
    else:
        logger.info(f"Request processed in {endpoint}", extra=context)


async def handle_api_error(
    request: Request,
    error: Exception,
    endpoint: Optional[str] = None
) -> JSONResponse:
    """
    Handle API errors with consistent response format and logging.
    
    Args:
        request: FastAPI request object
        error: The exception that occurred
        endpoint: Optional endpoint name for logging
        
    Returns:
        JSONResponse: Structured error response
    """
    correlation_id = generate_correlation_id()
    endpoint_name = endpoint or f"{request.method} {request.url.path}"
    
    # Log the error
    log_error(error, correlation_id, endpoint_name, {
        "method": request.method,
        "url": str(request.url),
        "client_ip": request.client.host if request.client else "unknown"
    })
    
    # Create structured response
    error_response = create_error_response(error, correlation_id)
    
    # Create JSON response with appropriate headers
    headers = {}
    if error_response.retry_after:
        headers["Retry-After"] = str(error_response.retry_after)
    
    return JSONResponse(
        status_code=error_response.status_code,
        content=error_response.model_dump(),
        headers=headers
    )


def create_http_exception(
    error: Exception,
    correlation_id: Optional[str] = None,
    custom_detail: Optional[str] = None
) -> HTTPException:
    """
    Create an HTTPException with structured error information.
    
    Args:
        error: The original exception
        correlation_id: Optional correlation ID
        custom_detail: Optional custom detail message
        
    Returns:
        HTTPException: FastAPI HTTPException with structured details
    """
    error_response = create_error_response(error, correlation_id, custom_detail)
    
    return HTTPException(
        status_code=error_response.status_code,
        detail=error_response.model_dump(),
        headers={"Retry-After": str(error_response.retry_after)} if error_response.retry_after else None
    )


class ErrorHandler:
    """Context manager for consistent error handling in API endpoints"""
    
    def __init__(self, endpoint: str, correlation_id: Optional[str] = None):
        self.endpoint = endpoint
        self.correlation_id = correlation_id or generate_correlation_id()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None and not isinstance(exc_val, HTTPException):
            # Log the error
            log_error(exc_val, self.correlation_id, self.endpoint)
            
            # Convert to structured HTTPException
            raise create_http_exception(exc_val, self.correlation_id)
        
        return False  # Don't suppress the exception


# Decorator for automatic error handling
def handle_errors(endpoint_name: str):
    """Decorator to add automatic error handling to API endpoints"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            correlation_id = generate_correlation_id()
            try:
                return await func(*args, **kwargs)
            except HTTPException:
                # Re-raise HTTPExceptions as-is
                raise
            except Exception as e:
                # Log and convert other exceptions
                log_error(e, correlation_id, endpoint_name)
                raise create_http_exception(e, correlation_id)
        
        return wrapper
    return decorator