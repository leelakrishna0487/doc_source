// Base API response types
export interface ApiResponse<T = unknown> {
  data: T
  message?: string
  success: boolean
  timestamp?: string
  request_id?: string
}

export interface ApiError {
  message: string
  code?: string
  status?: number
  details?: Record<string, unknown>
  timestamp?: string
  request_id?: string
  validation_errors?: ValidationError[]
}

export interface ValidationError {
  field: string
  message: string
  code: string
  value?: unknown
}

export interface PaginatedResponse<T> {
  items: T[]
  totalCount: number
  page: number
  limit: number
  hasNext: boolean
  hasPrevious: boolean
}

// HTTP method types
export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH'

// Request configuration
export interface RequestConfig {
  method?: HttpMethod
  headers?: Record<string, string>
  params?: Record<string, unknown>
  timeout?: number
  retries?: number
  retryDelay?: number
}

// Filter and search parameters
export interface JobFilters {
  status?: string[]
  job_type?: string[]
  priority?: string[]
  created_after?: string
  created_before?: string
  search?: string
  tags?: string[]
  category?: string
}

export interface PaginationParams {
  page?: number
  page_size?: number
  sort_by?: string
  sort_order?: 'asc' | 'desc'
}

// Date range for analytics
export interface DateRange {
  start_date: string
  end_date: string
  timezone?: string
}

// WebSocket message types
export interface WebSocketMessage<T = unknown> {
  type: string
  data: T
  timestamp: string
  channel?: string
}

export interface JobUpdate {
  job_id: string
  status: string
  progress?: number
  message?: string
}

export interface ExecutionUpdate {
  execution_id: string
  job_id: string
  progress: {
    urls_processed: number
    urls_remaining: number
    percentage: number
    current_url?: string
  }
  status: string
}

// Health check response
export interface HealthCheckResponse {
  status: 'healthy' | 'degraded' | 'unhealthy'
  uptime: number
  version: string
  services: {
    database: 'up' | 'down'
    redis: 'up' | 'down'
    storage: 'up' | 'down'
  }
  metrics: {
    memory_usage_mb: number
    cpu_usage_percent: number
    active_jobs: number
    queue_size: number
  }
}

// DocIQ™ specific types
export interface DocIQSettingsResponse {
  settings: DocIQSettings
  last_updated?: string
  updated_by?: string
  status: string
}

export interface DocIQSettings {
  llm: {
    provider: 'openai' | 'anthropic' | 'gemini'
    model: string
    temperature: number
    max_tokens: number
    timeout: number
  }
  processing: {
    max_file_size_mb: number
    max_concurrent_jobs: number
    extraction_timeout: number
    retry_attempts: number
    chunk_size: number
    chunk_overlap: number
  }
  validation: {
    strict_validation: boolean
    confidence_threshold: number
    enable_cross_validation: boolean
    validation_timeout: number
  }
  embedding: {
    provider: 'openai' | 'huggingface' | 'sentence_transformers'
    model: string
    dimension: number
    batch_size: number
  }
  qa: {
    similarity_threshold: number
    max_results: number
    max_context_length: number
    enable_follow_ups: boolean
  }
  change_detection: {
    change_threshold: number
    enable_trend_analysis: boolean
  }
  chromadb: {
    host: string
    port: number
    persist_directory: string
    collection_prefix: string
    max_batch_size: number
  }
  enabled: boolean
}

export interface DocIQHealthStatus {
  overall_status: 'healthy' | 'degraded' | 'unhealthy'
  services: Array<{
    service: string
    status: 'healthy' | 'degraded' | 'unhealthy'
    message?: string
    response_time_ms?: number
  }>
  chromadb_connected: boolean
  settings_loaded: boolean
  last_updated: string
}
