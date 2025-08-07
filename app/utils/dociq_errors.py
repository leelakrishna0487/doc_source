"""
DocIQ™ Error Handling

Custom exception classes and error handling utilities specific to DocIQ™.
Provides structured error handling for financial document processing.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
import traceback


class DocIQBaseException(Exception):
    """Base exception class for all DocIQ™ errors"""
    
    def __init__(
        self,
        message: str,
        error_code: str = "DOCIQ_ERROR",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.original_exception = original_exception
        self.timestamp = datetime.utcnow()
        
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for API responses"""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details,
            "timestamp": self.timestamp.isoformat(),
            "original_error": str(self.original_exception) if self.original_exception else None
        }


class DocIQConfigurationError(DocIQBaseException):
    """Raised when there are configuration issues"""
    
    def __init__(self, message: str, config_section: Optional[str] = None, **kwargs):
        details = kwargs.pop("details", {})
        if config_section:
            details["config_section"] = config_section
        
        super().__init__(
            message=message,
            error_code="DOCIQ_CONFIG_ERROR",
            details=details,
            **kwargs
        )


class DocIQValidationError(DocIQBaseException):
    """Raised when document or data validation fails"""
    
    def __init__(
        self,
        message: str,
        validation_errors: Optional[List[str]] = None,
        document_id: Optional[str] = None,
        **kwargs
    ):
        details = kwargs.get("details", {})
        if validation_errors:
            details["validation_errors"] = validation_errors
        if document_id:
            details["document_id"] = document_id
        
        super().__init__(
            message=message,
            error_code="DOCIQ_VALIDATION_ERROR",
            details=details,
            **kwargs
        )


class DocIQExtractionError(DocIQBaseException):
    """Raised when financial data extraction fails"""
    
    def __init__(
        self,
        message: str,
        document_id: Optional[str] = None,
        extraction_stage: Optional[str] = None,
        **kwargs
    ):
        details = kwargs.get("details", {})
        if document_id:
            details["document_id"] = document_id
        if extraction_stage:
            details["extraction_stage"] = extraction_stage
        
        super().__init__(
            message=message,
            error_code="DOCIQ_EXTRACTION_ERROR",
            details=details,
            **kwargs
        )


class DocIQEmbeddingError(DocIQBaseException):
    """Raised when embedding generation or storage fails"""
    
    def __init__(
        self,
        message: str,
        collection_name: Optional[str] = None,
        embedding_provider: Optional[str] = None,
        **kwargs
    ):
        details = kwargs.get("details", {})
        if collection_name:
            details["collection_name"] = collection_name
        if embedding_provider:
            details["embedding_provider"] = embedding_provider
        
        super().__init__(
            message=message,
            error_code="DOCIQ_EMBEDDING_ERROR",
            details=details,
            **kwargs
        )


class DocIQChromaDBError(DocIQBaseException):
    """Raised when ChromaDB operations fail"""
    
    def __init__(
        self,
        message: str,
        operation: Optional[str] = None,
        collection_name: Optional[str] = None,
        **kwargs
    ):
        details = kwargs.get("details", {})
        if operation:
            details["operation"] = operation
        if collection_name:
            details["collection_name"] = collection_name
        
        super().__init__(
            message=message,
            error_code="DOCIQ_CHROMADB_ERROR",
            details=details,
            **kwargs
        )


class DocIQProcessingError(DocIQBaseException):
    """Raised when document processing fails"""
    
    def __init__(
        self,
        message: str,
        document_id: Optional[str] = None,
        processing_stage: Optional[str] = None,
        **kwargs
    ):
        details = kwargs.get("details", {})
        if document_id:
            details["document_id"] = document_id
        if processing_stage:
            details["processing_stage"] = processing_stage
        
        super().__init__(
            message=message,
            error_code="DOCIQ_PROCESSING_ERROR",
            details=details,
            **kwargs
        )


class DocIQTimeoutError(DocIQBaseException):
    """Raised when operations timeout"""
    
    def __init__(
        self,
        message: str,
        timeout_seconds: Optional[float] = None,
        operation: Optional[str] = None,
        **kwargs
    ):
        details = kwargs.get("details", {})
        if timeout_seconds:
            details["timeout_seconds"] = timeout_seconds
        if operation:
            details["operation"] = operation
        
        super().__init__(
            message=message,
            error_code="DOCIQ_TIMEOUT_ERROR",
            details=details,
            **kwargs
        )


class DocIQAgentError(DocIQBaseException):
    """Raised when agent operations fail"""
    
    def __init__(
        self,
        message: str,
        agent_name: Optional[str] = None,
        agent_operation: Optional[str] = None,
        **kwargs
    ):
        details = kwargs.get("details", {})
        if agent_name:
            details["agent_name"] = agent_name
        if agent_operation:
            details["agent_operation"] = agent_operation
        
        super().__init__(
            message=message,
            error_code="DOCIQ_AGENT_ERROR",
            details=details,
            **kwargs
        )


class DocIQErrorHandler:
    """Centralized error handler for DocIQ™ operations"""
    
    @staticmethod
    def handle_exception(
        exception: Exception,
        context: Optional[Dict[str, Any]] = None,
        reraise: bool = True
    ) -> Dict[str, Any]:
        """
        Handle and log exceptions with context
        
        Args:
            exception: The exception to handle
            context: Additional context information
            reraise: Whether to reraise the exception after handling
            
        Returns:
            Dictionary representation of the error
        """
        from app.utils.logger import get_logger
        logger = get_logger(__name__)
        
        # Create error context
        error_context = {
            "exception_type": type(exception).__name__,
            "error_message": str(exception),
            "timestamp": datetime.utcnow().isoformat(),
            "traceback": traceback.format_exc()
        }
        
        if context:
            error_context.update(context)
        
        # Handle DocIQ™ specific exceptions
        if isinstance(exception, DocIQBaseException):
            error_dict = exception.to_dict()
            error_dict["context"] = error_context
            
            logger.error(f"DocIQ™ Error [{exception.error_code}]: {exception.message}")
        else:
            # Handle generic exceptions
            error_dict = {
                "error_code": "DOCIQ_GENERIC_ERROR",
                "message": str(exception),
                "details": error_context,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            logger.error(f"Unexpected error in DocIQ™: {str(exception)}")
        
        if reraise:
            raise exception
        
        return error_dict
    
    @staticmethod
    def wrap_agent_error(
        original_exception: Exception,
        agent_name: str,
        operation: str,
        context: Optional[Dict[str, Any]] = None
    ) -> DocIQAgentError:
        """Wrap an exception as a DocIQ™ agent error"""
        return DocIQAgentError(
            message=f"Agent {agent_name} failed during {operation}: {str(original_exception)}",
            agent_name=agent_name,
            agent_operation=operation,
            details=context or {},
            original_exception=original_exception
        )
    
    @staticmethod
    def wrap_validation_error(
        original_exception: Exception,
        document_id: Optional[str] = None,
        validation_errors: Optional[List[str]] = None
    ) -> DocIQValidationError:
        """Wrap an exception as a DocIQ™ validation error"""
        return DocIQValidationError(
            message=f"Validation failed: {str(original_exception)}",
            document_id=document_id,
            validation_errors=validation_errors,
            original_exception=original_exception
        )
    
    @staticmethod
    def wrap_chromadb_error(
        original_exception: Exception,
        operation: str,
        collection_name: Optional[str] = None
    ) -> DocIQChromaDBError:
        """Wrap an exception as a DocIQ™ ChromaDB error"""
        return DocIQChromaDBError(
            message=f"ChromaDB {operation} failed: {str(original_exception)}",
            operation=operation,
            collection_name=collection_name,
            original_exception=original_exception
        )