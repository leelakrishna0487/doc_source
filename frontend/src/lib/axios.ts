import axios, { AxiosError, type AxiosRequestConfig, type AxiosResponse } from 'axios'
import { API_BASE_URL } from '@/utils/constants'

// Request retry configuration
interface RetryConfig {
  retries: number
  retryDelay: number
  retryCondition: (error: AxiosError) => boolean
}

const defaultRetryConfig: RetryConfig = {
  retries: 3,
  retryDelay: 1000,
  retryCondition: (error: AxiosError) => {
    return !error.response || error.response.status >= 500
  }
}

// Create axios instance with default configuration
export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
})

// Add request ID for tracking
let requestIdCounter = 0
const generateRequestId = (): string => {
  return `req_${Date.now()}_${++requestIdCounter}`
}

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add request ID for tracking
    config.headers = config.headers || {}
    config.headers['X-Request-ID'] = generateRequestId()
    
    // Add timestamp
    config.headers['X-Request-Time'] = new Date().toISOString()
    
    // Add auth token if available
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    // Add user agent info
    config.headers['X-Client-Version'] = '1.0.0'
    config.headers['X-Client-Platform'] = navigator.platform
    
    // Log request in development with full URL
    if (import.meta.env.DEV) {
      const fullUrl = config.baseURL ? `${config.baseURL}${config.url}` : config.url
      console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${fullUrl}`, {
        baseURL: config.baseURL,
        url: config.url,
        fullUrl: fullUrl,
        headers: config.headers,
        data: config.data,
        params: config.params
      })
      
      // Special logging for jobs endpoints
      if (config.url?.includes('jobs')) {
        console.log(`🔍 JOBS REQUEST DETECTED:`, {
          method: config.method?.toUpperCase(),
          baseURL: config.baseURL,
          url: config.url,
          fullUrl: fullUrl,
          isOldEndpoint: config.url === '/api/jobs' || config.url === '/api/jobs/',
          isNewEndpoint: config.url?.includes('/api/crawlmaster/jobs') || config.url?.includes('/api/dociq/jobs') || config.url?.includes('/api/integration/jobs')
        })
      }
    }
    
    return config
  },
  (error: AxiosError) => {
    console.error('❌ Request interceptor error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor with retry logic
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // Log response in development
    if (import.meta.env.DEV) {
      console.log(`✅ API Response: ${response.config.method?.toUpperCase()} ${response.config.url}`, {
        status: response.status,
        data: response.data,
        headers: response.headers
      })
    }
    
    return response
  },
  async (error: AxiosError) => {
    const config = error.config as AxiosRequestConfig & { _retry?: boolean; _retryCount?: number }
    
    // Log error in development
    if (import.meta.env.DEV) {
      console.error(`❌ API Error: ${config?.method?.toUpperCase()} ${config?.url}`, {
        status: error.response?.status,
        message: error.message,
        data: error.response?.data
      })
    }
    
    // Handle specific error cases
    if (error.response?.status === 401) {
      // Clear auth token and redirect to login
      localStorage.removeItem('auth_token')
      localStorage.removeItem('user_data')
      
      // Only redirect if not already on login page
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login'
      }
      
      return Promise.reject(error)
    }
    
    if (error.response?.status === 403) {
      // Handle forbidden access
      console.warn('Access forbidden - insufficient permissions')
      return Promise.reject(error)
    }
    
    if (error.response?.status === 429) {
      // Handle rate limiting
      const retryAfter = error.response.headers['retry-after']
      const delay = retryAfter ? parseInt(retryAfter) * 1000 : 5000
      
      console.warn(`Rate limited - retrying after ${delay}ms`)
      
      await new Promise(resolve => setTimeout(resolve, delay))
      return apiClient.request(config)
    }
    
    // Retry logic for network errors and 5xx errors
    if (config && !config._retry && defaultRetryConfig.retryCondition(error)) {
      config._retryCount = config._retryCount || 0
      
      if (config._retryCount < defaultRetryConfig.retries) {
        config._retryCount++
        config._retry = true
        
        const delay = defaultRetryConfig.retryDelay * Math.pow(2, config._retryCount - 1) // Exponential backoff
        
        console.warn(`Retrying request (${config._retryCount}/${defaultRetryConfig.retries}) after ${delay}ms`)
        
        await new Promise(resolve => setTimeout(resolve, delay))
        return apiClient.request(config)
      }
    }
    
    // Handle network errors
    if (!error.response) {
      console.error('Network error - please check your connection')
    }
    
    return Promise.reject(error)
  }
)

// Utility function to check if API is available
export const checkApiHealth = async (): Promise<boolean> => {
  try {
    await apiClient.get('/health', { timeout: 5000 })
    return true
  } catch {
    return false
  }
}

// Utility function to set auth token
export const setAuthToken = (token: string): void => {
  localStorage.setItem('auth_token', token)
  apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`
}

// Utility function to clear auth token
export const clearAuthToken = (): void => {
  localStorage.removeItem('auth_token')
  localStorage.removeItem('user_data')
  delete apiClient.defaults.headers.common['Authorization']
}

// Export configured axios instance
export default apiClient
