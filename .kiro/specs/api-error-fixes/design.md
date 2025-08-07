# API Error Fixes - Design Document

## Overview

This design addresses the critical API errors in the crawlmaster jobs endpoints by implementing proper database connection management, consistent service initialization, and robust error handling patterns.

## Architecture

### Database Connection Management

The current architecture has inconsistent database service initialization. We'll implement a centralized database manager that ensures proper connection lifecycle management.

```mermaid
graph TD
    A[Application Startup] --> B[Database Manager Init]
    B --> C[MongoDB Connection]
    B --> D[ChromaDB Connection]
    C --> E[Collection Setup]
    D --> F[Index Creation]
    E --> G[Health Check]
    F --> G
    G --> H[API Endpoints Ready]
    
    I[API Request] --> J[Get Database Service]
    J --> K[Validate Connection]
    K --> L[Execute Operation]
    L --> M[Return Response]
    
    N[Connection Failure] --> O[Retry Logic]
    O --> P[Fallback Response]
```

### Service Layer Architecture

```mermaid
graph LR
    A[FastAPI Router] --> B[Database Dependency]
    B --> C[Database Manager]
    C --> D[MongoDB Client]
    C --> E[ChromaDB Client]
    
    F[Error Handler] --> G[Structured Response]
    G --> H[HTTP Status Code]
    G --> I[Error Message]
    G --> J[Correlation ID]
```

## Components and Interfaces

### 1. Enhanced Database Manager

**Purpose**: Centralized database connection and lifecycle management

**Key Features**:
- Automatic connection initialization
- Health monitoring and reconnection
- Consistent error handling
- Proper resource cleanup

```python
class EnhancedDatabaseManager:
    async def initialize(self) -> bool
    async def get_database_service(self) -> DatabaseService
    async def health_check(self) -> Dict[str, Any]
    async def close_connections(self) -> None
```

### 2. Database Service Wrapper

**Purpose**: Consistent interface for database operations with proper error handling

**Key Features**:
- Connection validation before operations
- Automatic retry logic for transient failures
- Structured error responses
- Operation logging

```python
class DatabaseServiceWrapper:
    async def ensure_connected(self) -> None
    async def execute_with_retry(self, operation: Callable) -> Any
    def handle_database_error(self, error: Exception) -> HTTPException
```

### 3. Application Startup Manager

**Purpose**: Coordinated application initialization with proper dependency ordering

**Key Features**:
- Database initialization before API startup
- Configuration validation
- Health check endpoints
- Graceful shutdown handling

```python
class StartupManager:
    async def initialize_application(self) -> bool
    async def setup_database_connections(self) -> bool
    async def validate_configuration(self) -> bool
    async def shutdown_application(self) -> None
```

## Data Models

### Database Connection Status

```python
class DatabaseConnectionStatus(BaseModel):
    name: str
    is_connected: bool
    last_check: datetime
    error_count: int
    last_error: Optional[str]
    response_time_ms: float
```

### API Error Response

```python
class APIErrorResponse(BaseModel):
    error: str
    detail: str
    correlation_id: str
    timestamp: datetime
    status_code: int
    retry_after: Optional[int]
```

## Error Handling

### Error Classification

1. **Connection Errors (503 Service Unavailable)**
   - Database connection failures
   - Network timeouts
   - Service unavailable

2. **Configuration Errors (500 Internal Server Error)**
   - Missing environment variables
   - Invalid configuration values
   - Initialization failures

3. **Operation Errors (400/422)**
   - Invalid request data
   - Validation failures
   - Business logic errors

### Error Response Format

```json
{
  "error": "DatabaseConnectionError",
  "detail": "Unable to connect to MongoDB: Connection timeout",
  "correlation_id": "req_123456789",
  "timestamp": "2025-08-03T11:43:33.749Z",
  "status_code": 503,
  "retry_after": 30
}
```

### Retry Logic

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    retry=retry_if_exception_type(ConnectionError)
)
async def database_operation():
    # Database operation with automatic retry
    pass
```

## Testing Strategy

### Unit Tests

1. **Database Manager Tests**
   - Connection initialization
   - Error handling
   - Health checks
   - Resource cleanup

2. **API Endpoint Tests**
   - Successful operations
   - Error scenarios
   - Database unavailable scenarios
   - Retry logic validation

### Integration Tests

1. **Database Integration**
   - MongoDB connection and operations
   - ChromaDB connection and operations
   - Cross-database transactions

2. **API Integration**
   - End-to-end request/response cycles
   - Error propagation
   - Health check endpoints

### Error Scenario Tests

1. **Connection Failures**
   - Database unavailable at startup
   - Connection lost during operation
   - Network timeouts

2. **Configuration Issues**
   - Missing environment variables
   - Invalid connection strings
   - Permission errors

## Implementation Plan

### Phase 1: Database Manager Enhancement

1. Create enhanced database manager with proper initialization
2. Implement connection health monitoring
3. Add automatic retry logic for transient failures
4. Create consistent error handling patterns

### Phase 2: API Endpoint Fixes

1. Update crawlmaster jobs endpoints to use enhanced database manager
2. Implement proper error handling and status codes
3. Add request correlation IDs for debugging
4. Update response formats for consistency

### Phase 3: Application Startup

1. Implement coordinated application startup
2. Add configuration validation
3. Create health check endpoints
4. Implement graceful shutdown handling

### Phase 4: Testing and Validation

1. Create comprehensive test suite
2. Add error scenario testing
3. Implement monitoring and alerting
4. Performance testing and optimization

## Configuration

### Environment Variables

```bash
# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=document_sourcing
MONGODB_MAX_CONNECTIONS=100
MONGODB_MIN_CONNECTIONS=10
MONGODB_CONNECTION_TIMEOUT=30
MONGODB_SERVER_SELECTION_TIMEOUT=30

# ChromaDB Configuration
CHROMADB_HOST=localhost
CHROMADB_PORT=8000
CHROMADB_PERSIST_DIRECTORY=./data/chromadb
CHROMADB_COLLECTION_PREFIX=dociq

# Application Configuration
LOG_LEVEL=INFO
ENABLE_DEBUG_LOGGING=false
HEALTH_CHECK_INTERVAL=30
MAX_RETRY_ATTEMPTS=3
RETRY_BACKOFF_MULTIPLIER=2
```

### Database Indexes

```python
# Jobs Collection Indexes
await jobs_collection.create_index("job_id", unique=True)
await jobs_collection.create_index("status")
await jobs_collection.create_index("job_type")
await jobs_collection.create_index("created_at")
await jobs_collection.create_index([("job_name", "text")])

# Executions Collection Indexes
await executions_collection.create_index("execution_id", unique=True)
await executions_collection.create_index("job_id")
await executions_collection.create_index("status")
await executions_collection.create_index("started_at")
```

## Monitoring and Observability

### Health Check Endpoints

```python
@router.get("/health")
async def health_check():
    return await database_manager.health_check()

@router.get("/health/database")
async def database_health():
    return await database_manager.database_health_check()
```

### Logging Strategy

```python
# Structured logging with correlation IDs
logger.info(
    "Database operation completed",
    extra={
        "correlation_id": correlation_id,
        "operation": "create_job",
        "duration_ms": duration,
        "status": "success"
    }
)
```

### Metrics Collection

1. **Database Metrics**
   - Connection pool usage
   - Query response times
   - Error rates
   - Health check status

2. **API Metrics**
   - Request rates
   - Response times
   - Error rates by endpoint
   - Success rates

## Security Considerations

### Database Security

1. **Connection Security**
   - Use connection strings with authentication
   - Enable SSL/TLS for production
   - Implement connection pooling limits

2. **Access Control**
   - Database user permissions
   - Collection-level access control
   - Audit logging for database operations

### API Security

1. **Error Information Disclosure**
   - Sanitize error messages in production
   - Log detailed errors server-side only
   - Use correlation IDs for debugging

2. **Rate Limiting**
   - Implement rate limiting for API endpoints
   - Protect against database overload
   - Circuit breaker patterns for resilience