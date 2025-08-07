import { describe, it, expect, vi, beforeEach } from 'vitest'
import { AxiosError } from 'axios'
import { ApiService, ApiServiceError } from '../api'
import { apiClient } from '@/lib/axios'
import type { JobConfigFormData } from '@/types/forms'

// Mock the axios client
vi.mock('@/lib/axios', () => ({
  apiClient: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      response: {
        use: vi.fn()
      }
    }
  }
}))

describe('ApiService', () => {
  let apiService: ApiService
  const mockApiClient = apiClient as unknown as {
    get: ReturnType<typeof vi.fn>
    post: ReturnType<typeof vi.fn>
    put: ReturnType<typeof vi.fn>
    delete: ReturnType<typeof vi.fn>
    interceptors: typeof apiClient.interceptors
  }

  beforeEach(() => {
    vi.clearAllMocks()
    apiService = ApiService.getInstance()
  })

  describe('Error Handling', () => {
    it('should handle network errors correctly', async () => {
      const networkError = new AxiosError('Network Error')
      networkError.request = {}
      mockApiClient.get.mockRejectedValue(networkError)

      await expect(apiService.getJobs()).rejects.toThrow(ApiServiceError)
    })

    it('should handle API errors with validation details', async () => {
      const apiError = new AxiosError('Validation Error')
      apiError.response = {
        status: 422,
        statusText: 'Unprocessable Entity',
        headers: {},
        config: {
          url: '/test',
          method: 'POST'
        } as any, // eslint-disable-line @typescript-eslint/no-explicit-any
        data: {
          message: 'Validation failed',
          validation_errors: [
            { field: 'job_name', message: 'Required', code: 'required' }
          ]
        }
      }
      mockApiClient.post.mockRejectedValue(apiError)

      try {
        await apiService.createJob({} as any) // eslint-disable-line @typescript-eslint/no-explicit-any
      } catch (error) {
        expect(error).toBeInstanceOf(ApiServiceError)
        expect((error as ApiServiceError).isValidationError()).toBe(true)
        expect((error as ApiServiceError).validationErrors).toHaveLength(1)
      }
    })

    it('should provide user-friendly error messages', () => {
      const networkError = new ApiServiceError({
        message: 'Network error',
        status: 0
      })
      expect(networkError.getUserMessage()).toBe(
        'Unable to connect to the server. Please check your internet connection.'
      )

      const authError = new ApiServiceError({
        message: 'Unauthorized',
        status: 401
      })
      expect(authError.getUserMessage()).toBe(
        'Your session has expired. Please log in again.'
      )
    })
  })

  describe('Job Management', () => {
    it('should get jobs with filters and pagination', async () => {
      const mockResponse = {
        data: {
          success: true,
          data: {
            items: [],
            totalCount: 0,
            page: 1,
            limit: 20,
            hasNext: false,
            hasPrevious: false
          }
        }
      }
      mockApiClient.get.mockResolvedValue(mockResponse)

      const result = await apiService.getJobs(
        { status: ['running'] },
        { page: 1, page_size: 20 }
      )

      expect(mockApiClient.get).toHaveBeenCalledWith('/api/crawlmaster/jobs', {
        params: { status: ['running'], page: 1, page_size: 20 }
      })
      expect(result).toEqual(mockResponse.data.data)
    })

    it('should create a job with proper validation', async () => {
      const jobConfig = {
        job_name: 'Test Job',
        description: 'Test Description',
        job_type: 'deep_crawl' as const,
        priority: 'normal' as const,
        urls: ['https://example.com'],
        crawl_config: {
          max_depth: 3,
          max_urls: 1000,
          strategy: 'breadth_first' as const,
          request_timeout: 30,
          delay_between_requests: 1,
          max_concurrent_requests: 5,
          follow_redirects: true,
          respect_robots_txt: true,
          extract_media: false,
          extract_links: true,
          extract_text: true,
          extract_metadata: true,
          output_format: 'json' as const
        }
      }

      const mockResponse = {
        data: {
          success: true,
          data: { job_id: '123', ...jobConfig }
        }
      }
      mockApiClient.post.mockResolvedValue(mockResponse)

      const result = await apiService.createJob(jobConfig as JobConfigFormData)

      expect(mockApiClient.post).toHaveBeenCalledWith('/api/crawlmaster/jobs', jobConfig)
      expect(result.job_id).toBe('123')
    })
  })

  describe('Job Execution', () => {
    it('should run a job and return execution details', async () => {
      const mockExecution = {
        execution_id: 'exec-123',
        job_id: 'job-123',
        status: 'running',
        started_at: new Date().toISOString(),
        progress: {
          urls_discovered: 10,
          urls_processed: 5,
          urls_remaining: 5,
          files_downloaded: 3,
          errors: 0,
          percentage: 50
        }
      }

      const mockResponse = {
        data: {
          success: true,
          data: mockExecution
        }
      }
      mockApiClient.post.mockResolvedValue(mockResponse)

      const result = await apiService.runJob('job-123')

      expect(mockApiClient.post).toHaveBeenCalledWith('/api/crawlmaster/jobs/job-123/execute')
      expect(result).toEqual(mockExecution)
    })

    it('should get execution progress', async () => {
      const mockProgress = {
        urls_discovered: 100,
        urls_processed: 75,
        urls_remaining: 25,
        files_downloaded: 50,
        errors: 2,
        current_url: 'https://example.com/page1',
        percentage: 75
      }

      const mockResponse = {
        data: {
          success: true,
          data: mockProgress
        }
      }
      mockApiClient.get.mockResolvedValue(mockResponse)

      const result = await apiService.getExecutionProgress('job-123', 'exec-123')

      expect(mockApiClient.get).toHaveBeenCalledWith(
        '/api/crawlmaster/jobs/job-123/executions/exec-123/progress'
      )
      expect(result).toEqual(mockProgress)
    })
  })

  describe('Configuration Generation', () => {
    it('should generate job configuration from description', async () => {
      const request = {
        description: 'Crawl financial reports from SEC website',
        urls: ['https://sec.gov'],
        requirements: ['Extract financial data', 'Focus on 10-K forms'],
        constraints: ['Respect rate limits', 'Only PDF files']
      }

      const mockResponse = {
        data: {
          success: true,
          data: {
            job_config: {
              job_name: 'SEC Financial Reports Crawler',
              job_type: 'deep_crawl',
              crawl_config: {
                max_depth: 3,
                max_urls: 1000
              }
            },
            explanation: 'Generated configuration for SEC financial reports',
            confidence_score: 0.85,
            suggestions: ['Consider adding PDF extraction filters']
          }
        }
      }
      mockApiClient.post.mockResolvedValue(mockResponse)

      const result = await apiService.generateConfig(request)

      expect(mockApiClient.post).toHaveBeenCalledWith('/api/config/generate', request)
      expect(result.confidence_score).toBe(0.85)
      expect(result.job_config.job_name).toBe('SEC Financial Reports Crawler')
    })
  })

  describe('Utility Methods', () => {
    it('should check API connectivity', async () => {
      const mockHealthResponse = {
        data: {
          success: true,
          data: {
            status: 'healthy',
            uptime: 3600,
            version: '1.0.0'
          }
        }
      }
      mockApiClient.get.mockResolvedValue(mockHealthResponse)

      const isConnected = await apiService.checkConnectivity()

      expect(isConnected).toBe(true)
      expect(mockApiClient.get).toHaveBeenCalledWith('/api/health')
    })

    it('should handle connectivity check failure', async () => {
      mockApiClient.get.mockRejectedValue(new Error('Network error'))

      const isConnected = await apiService.checkConnectivity()

      expect(isConnected).toBe(false)
    })
  })

  describe('Singleton Pattern', () => {
    it('should return the same instance', () => {
      const instance1 = ApiService.getInstance()
      const instance2 = ApiService.getInstance()

      expect(instance1).toBe(instance2)
    })
  })
})