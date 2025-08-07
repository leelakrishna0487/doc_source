// API Configuration
export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
export const WS_BASE_URL =
  import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000'

// Application Constants
export const APP_NAME = 'Document Sourcing Platform'
export const APP_VERSION = '1.0.0'

// Job Status Constants
export const JOB_STATUS = {
  PENDING: 'pending',
  RUNNING: 'running',
  COMPLETED: 'completed',
  FAILED: 'failed',
  CANCELLED: 'cancelled',
  SCHEDULED: 'scheduled',
} as const

export type JobStatus = (typeof JOB_STATUS)[keyof typeof JOB_STATUS]

// Job Priority Constants
export const JOB_PRIORITY = {
  LOW: 'low',
  NORMAL: 'normal',
  HIGH: 'high',
  URGENT: 'urgent',
} as const

export type JobPriority = (typeof JOB_PRIORITY)[keyof typeof JOB_PRIORITY]

// Job Type Constants
export const JOB_TYPE = {
  DEEP_CRAWL: 'deep_crawl',
  SINGLE_PAGE: 'single_page',
  PDF_EXTRACTION: 'pdf_extraction',
} as const

export type JobType = (typeof JOB_TYPE)[keyof typeof JOB_TYPE]

// Crawl Strategy Constants
export const CRAWL_STRATEGY = {
  BREADTH_FIRST: 'breadth_first',
  DEPTH_FIRST: 'depth_first',
  BEST_FIRST: 'best_first',
  ADAPTIVE: 'adaptive',
} as const

export type CrawlStrategy = (typeof CRAWL_STRATEGY)[keyof typeof CRAWL_STRATEGY]

// Schedule Frequency Constants
export const SCHEDULE_FREQUENCY = {
  ONCE: 'once',
  HOURLY: 'hourly',
  DAILY: 'daily',
  WEEKLY: 'weekly',
  MONTHLY: 'monthly',
  QUARTERLY: 'quarterly',
  YEARLY: 'yearly',
} as const

export type ScheduleFrequency = (typeof SCHEDULE_FREQUENCY)[keyof typeof SCHEDULE_FREQUENCY]

// Pagination Constants
export const DEFAULT_PAGE_SIZE = 20
export const MAX_PAGE_SIZE = 100
export const MIN_PAGE_SIZE = 10

// Request Timeout Constants
export const REQUEST_TIMEOUT = {
  DEFAULT: 30000, // 30 seconds
  UPLOAD: 120000, // 2 minutes
  DOWNLOAD: 300000, // 5 minutes
  HEALTH_CHECK: 5000, // 5 seconds
} as const

// Local Storage Keys
export const STORAGE_KEYS = {
  THEME: 'theme',
  USER_PREFERENCES: 'user_preferences',
  RECENT_JOBS: 'recent_jobs',
  AUTH_TOKEN: 'auth_token',
  USER_DATA: 'user_data',
  SIDEBAR_COLLAPSED: 'sidebar_collapsed',
  DASHBOARD_FILTERS: 'dashboard_filters',
} as const

// WebSocket Event Types
export const WS_EVENTS = {
  JOB_STATUS_UPDATE: 'job_status_update',
  EXECUTION_PROGRESS: 'execution_progress',
  SYSTEM_NOTIFICATION: 'system_notification',
  ERROR: 'error',
  CONNECT: 'connect',
  DISCONNECT: 'disconnect',
} as const

// Error Codes
export const ERROR_CODES = {
  NETWORK_ERROR: 'NETWORK_ERROR',
  VALIDATION_ERROR: 'VALIDATION_ERROR',
  AUTHENTICATION_ERROR: 'AUTHENTICATION_ERROR',
  AUTHORIZATION_ERROR: 'AUTHORIZATION_ERROR',
  NOT_FOUND: 'NOT_FOUND',
  SERVER_ERROR: 'SERVER_ERROR',
  TIMEOUT_ERROR: 'TIMEOUT_ERROR',
  RATE_LIMIT_ERROR: 'RATE_LIMIT_ERROR',
} as const

// Status Colors for UI
export const STATUS_COLORS = {
  [JOB_STATUS.PENDING]: 'yellow',
  [JOB_STATUS.RUNNING]: 'blue',
  [JOB_STATUS.COMPLETED]: 'green',
  [JOB_STATUS.FAILED]: 'red',
  [JOB_STATUS.CANCELLED]: 'gray',
  [JOB_STATUS.SCHEDULED]: 'purple',
} as const

// Priority Colors for UI
export const PRIORITY_COLORS = {
  [JOB_PRIORITY.LOW]: 'gray',
  [JOB_PRIORITY.NORMAL]: 'blue',
  [JOB_PRIORITY.HIGH]: 'orange',
  [JOB_PRIORITY.URGENT]: 'red',
} as const

// Default Configuration Values
export const DEFAULT_CONFIG = {
  CRAWL: {
    MAX_DEPTH: 3,
    MAX_URLS: 1000,
    REQUEST_TIMEOUT: 30,
    DELAY_BETWEEN_REQUESTS: 1,
    MAX_CONCURRENT_REQUESTS: 5,
  },
  SCHEDULE: {
    TIMEZONE: 'UTC',
    MAX_RETRIES: 3,
    RETRY_DELAY_MINUTES: 30,
  },
  FILTERS: {
    MAX_SIZE_MB: 50,
    MIN_WORD_COUNT: 100,
  },
} as const

// File Size Limits
export const FILE_SIZE_LIMITS = {
  MAX_UPLOAD_SIZE_MB: 100,
  MAX_DOCUMENT_SIZE_MB: 50,
  MAX_IMAGE_SIZE_MB: 5,
} as const

// Supported File Types
export const SUPPORTED_FILE_TYPES = {
  DOCUMENTS: ['pdf', 'doc', 'docx', 'txt', 'html', 'htm'],
  IMAGES: ['jpg', 'jpeg', 'png', 'gif', 'webp'],
  ARCHIVES: ['zip', 'tar', 'gz'],
} as const

// Date and Time Formats
export const DATE_FORMATS = {
  DISPLAY: 'MMM DD, YYYY',
  INPUT: 'YYYY-MM-DD',
  DATETIME: 'MMM DD, YYYY HH:mm',
  TIME: 'HH:mm',
} as const

// Refresh Intervals (in seconds)
export const REFRESH_INTERVALS = {
  DASHBOARD: 30,
  JOB_DETAILS: 5,
  EXECUTION_PROGRESS: 2,
  SYSTEM_HEALTH: 60,
} as const
