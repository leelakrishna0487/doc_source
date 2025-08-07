import { AxiosError, type AxiosResponse } from 'axios'
import { apiClient } from '@/lib/axios'
import type { 
  ApiResponse, 
  ApiError, 
  PaginatedResponse, 
  JobFilters, 
  PaginationParams,
  DateRange,
  HealthCheckResponse
} from '@/types/api'
import type { 
  Job, 
  JobExecution, 
  JobStats, 
  SystemAnalytics,
  ConfigGenerationRequest,
  GeneratedConfig,
  ExecutionProgress,
  ExecutionResults
} from '@/types/job'
import type { JobConfigFormData } from '@/types/forms'

/**
 * Custom API error class with enhanced error information
 */
export class ApiServiceError extends Error {
  public readonly status: number
  public readonly code?: string
  public readonly details?: Record<string, unknown>
  public readonly validationErrors?: Array<{ field: string; message: string; code: string }>
  public readonly requestId?: string
  public readonly timestamp: string

  constructor(error: ApiError, originalError?: AxiosError) {
    super(error.message)
    this.name = 'ApiServiceError'
    this.status = error.status || originalError?.response?.status || 500
    this.code = error.code
    this.details = error.details
    this.validationErrors = error.validation_errors
    this.requestId = error.request_id
    this.timestamp = error.timestamp || new Date().toISOString()
  }

  /**
   * Check if error is a validation error
   */
  isValidationError(): boolean {
    return this.status === 422 || Boolean(this.validationErrors && this.validationErrors.length > 0)
  }

  /**
   * Check if error is a network error
   */
  isNetworkError(): boolean {
    return this.status === 0 || this.message.toLowerCase().includes('network')
  }

  /**
   * Check if error is a server error (5xx)
   */
  isServerError(): boolean {
    return this.status >= 500
  }

  /**
   * Check if error is a client error (4xx)
   */
  isClientError(): boolean {
    return this.status >= 400 && this.status < 500
  }

  /**
   * Get user-friendly error message
   */
  getUserMessage(): string {
    if (this.isNetworkError()) {
      return 'Unable to connect to the server. Please check your internet connection.'
    }
    
    if (this.status === 401) {
      return 'Your session has expired. Please log in again.'
    }
    
    if (this.status === 403) {
      return 'You do not have permission to perform this action.'
    }
    
    if (this.status === 404) {
      return 'The requested resource was not found.'
    }
    
    if (this.status === 429) {
      return 'Too many requests. Please wait a moment and try again.'
    }
    
    if (this.isServerError()) {
      return 'A server error occurred. Please try again later.'
    }
    
    return this.message
  }
}

// Response interceptor helper
const handleApiResponse = <T>(response: AxiosResponse<ApiResponse<T>>): T => {
  if (!response.data.success) {
    throw new ApiServiceError({
      message: response.data.message || 'API request failed',
      status: response.status
    })
  }
  return response.data.data
}

// Error handler helper
const handleApiError = (error: AxiosError): never => {
  if (error.response?.data) {
    const apiError = error.response.data as ApiError
    throw new ApiServiceError(apiError, error)
  }
  
  if (error.request) {
    throw new ApiServiceError({
      message: 'Network error - please check your connection',
      status: 0
    }, error)
  }
  
  throw new ApiServiceError({
    message: error.message || 'An unexpected error occurred',
    status: 0
  }, error)
}

export class ApiService {
  private static instance: ApiService

  /**
   * Get singleton instance of ApiService
   */
  static getInstance(): ApiService {
    if (!ApiService.instance) {
      ApiService.instance = new ApiService()
    }
    return ApiService.instance
  }

  private constructor() {
    // Set up response interceptors for additional error handling
    this.setupResponseInterceptors()
  }

  /**
   * Set up response interceptors for enhanced error handling
   */
  private setupResponseInterceptors(): void {
    apiClient.interceptors.response.use(
      (response) => {
        // Log successful responses in development
        if (import.meta.env.DEV) {
          console.log(`✅ API Success: ${response.config.method?.toUpperCase()} ${response.config.url}`, {
            status: response.status,
            requestId: response.headers['x-request-id'],
            responseTime: response.headers['x-response-time']
          })
        }
        return response
      },
      (error: AxiosError) => {
        // Enhanced error logging
        if (import.meta.env.DEV) {
          console.error(`❌ API Error: ${error.config?.method?.toUpperCase()} ${error.config?.url}`, {
            status: error.response?.status,
            message: error.message,
            requestId: error.response?.headers['x-request-id'],
            data: error.response?.data
          })
        }

        // Handle specific error scenarios
        if (error.response?.status === 401) {
          // Emit auth error event for global handling
          window.dispatchEvent(new CustomEvent('auth-error', { detail: error }))
        }

        if (error.response?.status === 503) {
          // Service unavailable - emit maintenance mode event
          window.dispatchEvent(new CustomEvent('service-unavailable', { detail: error }))
        }

        return Promise.reject(error)
      }
    )
  }

  // ============================================================================
  // JOB MANAGEMENT ENDPOINTS
  // ============================================================================

  /**
   * Determine the correct API endpoint based on job type
   */
  private getJobEndpoint(jobType?: string): string {
    if (!jobType) {
      // Default to crawlmaster for backward compatibility
      return '/api/crawlmaster/jobs'
    }

    // Crawlmaster domain jobs
    if (['crawl_job', 'deep_crawl', 'single_page', 'scheduled_crawl'].includes(jobType)) {
      return '/api/crawlmaster/jobs'
    }

    // DocIQ domain jobs
    if (['dociq_extraction', 'dociq_workflow', 'financial_extraction', 'pdf_extraction', 
         'embedding_generation', 'change_detection', 'qa_processing'].includes(jobType)) {
      return '/api/dociq/jobs'
    }

    // Integration domain jobs
    if (['integration_job', 'crawl_to_dociq', 'batch_integration'].includes(jobType)) {
      return '/api/integration/jobs'
    }

    // Default to crawlmaster for unknown types
    return '/api/crawlmaster/jobs'
  }

  /**
   * Get all jobs with optional filtering and pagination
   */
  async getJobs(
    filters?: JobFilters, 
    pagination?: PaginationParams
  ): Promise<PaginatedResponse<Job>> {
    const params = { 
      ...filters, 
      ...pagination,
      // Add cache-busting parameter to avoid old cached requests
      _t: Date.now()
    }
    
    // Log the request for debugging
    if (import.meta.env.DEV) {
      console.log('🔍 API Service: Making request to /api/crawlmaster/jobs with params:', params)
      console.log('🔍 API Service: Base URL:', apiClient.defaults.baseURL)
    }
    
    // Try multiple endpoints in order of preference
    const endpoints = [
      '/api/crawlmaster/jobs',  // Primary endpoint
      '/api/integration/jobs',  // Fallback 1
      '/api/dociq/jobs'         // Fallback 2
    ]
    
    let lastError: any = null
    
    for (const endpoint of endpoints) {
      try {
        if (import.meta.env.DEV) {
          console.log(`🔍 API Service: Trying endpoint: ${endpoint}`)
        }
        
        const response = await apiClient.get<PaginatedResponse<Job>>(endpoint, { 
          params,
          // Force no caching
          headers: {
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache'
          }
        })
        
        // Log successful response
        if (import.meta.env.DEV) {
          console.log(`✅ API Service: Success with ${endpoint}:`, response.data)
          console.log('✅ API Service: Response status:', response.status)
        }
        
        return response.data
        
      } catch (error) {
        lastError = error
        if (import.meta.env.DEV) {
          console.warn(`⚠️ API Service: ${endpoint} failed:`, error)
        }
        
        // If it's a 404, try the next endpoint
        if (error instanceof AxiosError && error.response?.status === 404) {
          continue
        }
        
        // For other errors, don't try other endpoints
        break
      }
    }
    
    // If all endpoints failed, log the error and throw
    if (import.meta.env.DEV) {
      console.error('❌ API Service: All endpoints failed. Last error:', lastError)
      if (lastError instanceof AxiosError) {
        console.error('❌ API Service: Error details:', {
          status: lastError.response?.status,
          statusText: lastError.response?.statusText,
          url: lastError.config?.url,
          method: lastError.config?.method,
          data: lastError.response?.data
        })
      }
    }
    
    return handleApiError(lastError as AxiosError)
  }

  async getJob(id: string): Promise<Job> {
    try {
      // Try crawlmaster first, then fallback to other endpoints if needed
      const response = await apiClient.get<ApiResponse<Job>>(`/api/crawlmaster/jobs/${id}`)
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async createJob(config: JobConfigFormData): Promise<Job> {
    try {
      // Route to appropriate endpoint based on job type
      const endpoint = this.getJobEndpoint(config.job_type)
      const response = await apiClient.post<Job>(endpoint, config)
      return response.data
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async updateJob(id: string, config: Partial<JobConfigFormData>): Promise<Job> {
    try {
      // Route to appropriate endpoint based on job type
      const endpoint = this.getJobEndpoint(config.job_type)
      const response = await apiClient.put<Job>(`${endpoint}/${id}`, config)
      return response.data
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async deleteJob(id: string): Promise<void> {
    try {
      // Default to crawlmaster for deletion (most common case)
      await apiClient.delete(`/api/crawlmaster/jobs/${id}`)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async duplicateJob(id: string, newName?: string): Promise<Job> {
    try {
      const response = await apiClient.post<ApiResponse<Job>>(`/api/crawlmaster/jobs/${id}/duplicate`, { 
        job_name: newName 
      })
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // Job execution endpoints
  async runJob(id: string): Promise<JobExecution> {
    try {
      const response = await apiClient.post<ApiResponse<JobExecution>>(`/api/crawlmaster/jobs/${id}/run`)
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async stopJob(id: string): Promise<void> {
    try {
      await apiClient.post(`/api/crawlmaster/jobs/${id}/stop`)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async pauseJob(id: string): Promise<void> {
    try {
      await apiClient.post(`/api/crawlmaster/jobs/${id}/pause`)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async resumeJob(id: string): Promise<void> {
    try {
      await apiClient.post(`/api/crawlmaster/jobs/${id}/resume`)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async getJobExecutions(
    jobId: string,
    pagination?: PaginationParams
  ): Promise<PaginatedResponse<JobExecution>> {
    try {
      const response = await apiClient.get<ApiResponse<PaginatedResponse<JobExecution>>>(
        `/api/crawlmaster/jobs/${jobId}/executions`, 
        { params: pagination }
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async getJobExecution(jobId: string, executionId: string): Promise<JobExecution> {
    try {
      const response = await apiClient.get<ApiResponse<JobExecution>>(
        `/api/crawlmaster/jobs/${jobId}/executions/${executionId}`
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Get execution progress (real-time)
   */
  async getExecutionProgress(jobId: string, executionId: string): Promise<ExecutionProgress> {
    try {
      const response = await apiClient.get<ApiResponse<ExecutionProgress>>(
        `/api/crawlmaster/jobs/${jobId}/executions/${executionId}/progress`
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Get execution results
   */
  async getExecutionResults(jobId: string, executionId: string): Promise<ExecutionResults> {
    try {
      const response = await apiClient.get<ApiResponse<ExecutionResults>>(
        `/api/crawlmaster/jobs/${jobId}/executions/${executionId}/results`
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Download execution results as file
   */
  async downloadExecutionResults(
    jobId: string,
    executionId: string,
    format: 'json' | 'csv' | 'xlsx' = 'json'
  ): Promise<Blob> {
    try {
      const response = await apiClient.get(
        `/api/crawlmaster/jobs/${jobId}/executions/${executionId}/download`,
        {
          params: { format },
          responseType: 'blob',
        }
      )
      return response.data
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async cancelExecution(jobId: string, executionId: string): Promise<void> {
    try {
      await apiClient.post(`/api/crawlmaster/jobs/${jobId}/executions/${executionId}/cancel`)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // Configuration generation endpoints
  async generateConfig(request: ConfigGenerationRequest): Promise<GeneratedConfig> {
    try {
      const response = await apiClient.post<ApiResponse<GeneratedConfig>>(
        '/api/config/generate', 
        request
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async validateConfig(config: JobConfigFormData): Promise<{ valid: boolean; errors?: string[] }> {
    try {
      const response = await apiClient.post<ApiResponse<{ valid: boolean; errors?: string[] }>>(
        '/api/config/validate', 
        config
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // Statistics and analytics endpoints
  async getJobStats(): Promise<JobStats> {
    try {
      const response = await apiClient.get<ApiResponse<JobStats>>('/api/stats/jobs')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async getSystemAnalytics(dateRange?: DateRange): Promise<SystemAnalytics> {
    try {
      const response = await apiClient.get<ApiResponse<SystemAnalytics>>(
        '/api/analytics/system',
        { params: dateRange }
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async getJobAnalytics(jobId: string, dateRange?: DateRange): Promise<any> {
    try {
      const response = await apiClient.get<ApiResponse<any>>(
        `/api/analytics/jobs/${jobId}`,
        { params: dateRange }
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // Document endpoints
  async getDocuments(params?: {
    job_id?: string
    execution_id?: string
    search?: string
    content_type?: string
    page?: number
    page_size?: number
  }): Promise<PaginatedResponse<any>> {
    try {
      const response = await apiClient.get<ApiResponse<PaginatedResponse<any>>>(
        '/api/documents', 
        { params }
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async getDocument(id: string): Promise<any> {
    try {
      const response = await apiClient.get<ApiResponse<any>>(`/api/documents/${id}`)
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async downloadDocument(id: string): Promise<Blob> {
    try {
      const response = await apiClient.get(`/api/documents/${id}/download`, {
        responseType: 'blob'
      })
      return response.data
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async deleteDocument(id: string): Promise<void> {
    try {
      await apiClient.delete(`/api/documents/${id}`)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // System endpoints
  async getSystemHealth(): Promise<HealthCheckResponse> {
    try {
      const response = await apiClient.get<ApiResponse<HealthCheckResponse>>('/api/health')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async getSystemInfo(): Promise<{
    version: string
    environment: string
    uptime: number
    features: string[]
  }> {
    try {
      const response = await apiClient.get<ApiResponse<any>>('/api/system/info')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // Settings endpoints
  async getSettings(): Promise<any> {
    try {
      const response = await apiClient.get<ApiResponse<any>>('/api/settings')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async updateSettings(settings: any): Promise<any> {
    try {
      const response = await apiClient.put<ApiResponse<any>>('/api/settings', settings)
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // ============================================================================
  // DOCIQ™ SETTINGS ENDPOINTS
  // ============================================================================

  /**
   * Get DocIQ™ settings
   */
  async getDocIQSettings(): Promise<any> {
    try {
      const response = await apiClient.get<ApiResponse<any>>('/api/dociq/settings')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Update DocIQ™ settings
   */
  async updateDocIQSettings(settings: any): Promise<any> {
    try {
      const response = await apiClient.put<ApiResponse<any>>('/api/dociq/settings', {
        settings,
        updated_by: 'user' // TODO: Get from auth context
      })
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Reset DocIQ™ settings to defaults
   */
  async resetDocIQSettings(): Promise<any> {
    try {
      const response = await apiClient.post<ApiResponse<any>>('/api/dociq/settings/reset')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Test DocIQ™ system connectivity
   */
  async testDocIQConnection(): Promise<{
    overall_status: string
    services: Array<{
      service: string
      status: string
      message?: string
      response_time_ms?: number
    }>
    chromadb_connected: boolean
    settings_loaded: boolean
  }> {
    try {
      const response = await apiClient.get<ApiResponse<any>>('/api/dociq/health')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // Utility methods
  async testConnection(): Promise<boolean> {
    try {
      await this.getSystemHealth()
      return true
    } catch {
      return false
    }
  }

  // Batch operations
  async batchDeleteJobs(jobIds: string[]): Promise<{ success: string[]; failed: string[] }> {
    try {
      const response = await apiClient.post<ApiResponse<{ success: string[]; failed: string[] }>>(
        '/api/crawlmaster/jobs/batch/delete',
        { job_ids: jobIds }
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async batchRunJobs(jobIds: string[]): Promise<{ success: string[]; failed: string[] }> {
    try {
      const response = await apiClient.post<ApiResponse<{ success: string[]; failed: string[] }>>(
        '/api/crawlmaster/jobs/batch/run',
        { job_ids: jobIds }
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  async batchStopJobs(jobIds: string[]): Promise<{ success: string[]; failed: string[] }> {
    try {
      const response = await apiClient.post<ApiResponse<{ success: string[]; failed: string[] }>>(
        '/api/crawlmaster/jobs/batch/stop',
        { job_ids: jobIds }
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // ============================================================================
  // AUTHENTICATION ENDPOINTS
  // ============================================================================

  /**
   * Login user
   */
  async login(credentials: { email: string; password: string }): Promise<{ token: string; user: any }> {
    try {
      const response = await apiClient.post<ApiResponse<{ token: string; user: any }>>(
        '/api/auth/login', 
        credentials
      )
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Logout user
   */
  async logout(): Promise<void> {
    try {
      await apiClient.post('/api/auth/logout')
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Refresh authentication token
   */
  async refreshToken(): Promise<{ token: string }> {
    try {
      const response = await apiClient.post<ApiResponse<{ token: string }>>('/api/auth/refresh')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Get current user profile
   */
  async getCurrentUser(): Promise<any> {
    try {
      const response = await apiClient.get<ApiResponse<any>>('/api/auth/me')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  // ============================================================================
  // UTILITY METHODS
  // ============================================================================

  /**
   * Check API connectivity
   */
  async checkConnectivity(): Promise<boolean> {
    try {
      await this.getSystemHealth()
      return true
    } catch {
      return false
    }
  }

  /**
   * Get API version info
   */
  async getApiVersion(): Promise<{ version: string; build: string; environment: string }> {
    try {
      const response = await apiClient.get<ApiResponse<any>>('/api/version')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Validate job configuration without creating
   */
  async validateJobConfiguration(config: JobConfigFormData): Promise<{
    valid: boolean
    errors?: Array<{ field: string; message: string }>
    warnings?: Array<{ field: string; message: string }>
  }> {
    try {
      const response = await apiClient.post<ApiResponse<any>>('/api/crawlmaster/config/validate', config)
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Get job templates
   */
  async getJobTemplates(): Promise<Array<{ id: string; name: string; description: string; config: Partial<JobConfigFormData> }>> {
    try {
      const response = await apiClient.get<ApiResponse<any>>('/api/crawlmaster/config/templates')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Save job as template
   */
  async saveJobAsTemplate(jobId: string, templateName: string, description?: string): Promise<void> {
    try {
      await apiClient.post(`/api/crawlmaster/jobs/${jobId}/save-template`, {
        name: templateName,
        description
      })
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Export jobs configuration
   */
  async exportJobs(jobIds: string[], format: 'json' | 'yaml' = 'json'): Promise<Blob> {
    try {
      const response = await apiClient.post('/api/crawlmaster/jobs/export', 
        { job_ids: jobIds, format },
        { responseType: 'blob' }
      )
      return response.data
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Import jobs configuration
   */
  async importJobs(file: File): Promise<{ imported: number; failed: number; errors?: string[] }> {
    try {
      const formData = new FormData()
      formData.append('file', file)
      
      const response = await apiClient.post<ApiResponse<unknown>>('/api/crawlmaster/jobs/import', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }

  /**
   * Get system metrics for monitoring
   */
  async getSystemMetrics(): Promise<{
    cpu_usage: number
    memory_usage: number
    disk_usage: number
    active_jobs: number
    queue_size: number
    error_rate: number
  }> {
    try {
      const response = await apiClient.get<ApiResponse<unknown>>('/api/system/metrics')
      return handleApiResponse(response)
    } catch (error) {
      return handleApiError(error as AxiosError)
    }
  }
}

// Export singleton instance
export const apiService = ApiService.getInstance()
