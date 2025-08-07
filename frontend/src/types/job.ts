// Enums matching backend Pydantic models
export enum CrawlStrategy {
  BREADTH_FIRST = 'breadth_first',
  DEPTH_FIRST = 'depth_first',
  BEST_FIRST = 'best_first',
  ADAPTIVE = 'adaptive',
  BASIC = 'basic'
}

export enum OutputFormat {
  JSON = 'json',
  CSV = 'csv',
  TABLE = 'table'
}

export enum FilterType {
  URL_PATTERN = 'url_pattern',
  DOMAIN = 'domain',
  CONTENT_TYPE = 'content_type',
  CONTENT_RELEVANCE = 'content_relevance',
  SEO = 'seo'
}



export enum ScheduleFrequency {
  ONCE = 'once',
  HOURLY = 'hourly',
  DAILY = 'daily',
  WEEKLY = 'weekly',
  MONTHLY = 'monthly',
  QUARTERLY = 'quarterly',
  YEARLY = 'yearly'
}

export enum JobStatus {
  PENDING = 'pending',
  RUNNING = 'running',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
  SCHEDULED = 'scheduled'
}

export enum JobPriority {
  LOW = 'low',
  NORMAL = 'normal',
  HIGH = 'high',
  URGENT = 'urgent'
}

export enum JobType {
  CRAWL_JOB = 'crawl_job',
  EXTRACT_JOB = 'extract_job',
  INTEGRATION_JOB = 'integration_job'
}

export enum CrawlType {
  SINGLE_PAGE = 'single_page',
  DEEP_CRAWL = 'deep_crawl',
  ADAPTIVE = 'adaptive'
}

export enum ExtractionStrategy {
  LLM_EXTRACTION = 'llm_extraction',
  REGEX_EXTRACTION = 'regex_extraction'
}

export enum Priority {
  LOW = 'low',
  MEDIUM = 'medium',
  HIGH = 'high'
}

export enum ScheduleType {
  ONCE = 'once',
  RECURRING = 'recurring',
  CRON = 'cron'
}

// Common MIME types for content filtering
export const COMMON_MIME_TYPES = {
  'text/html': 'HTML Documents',
  'text/plain': 'Plain Text',
  'application/pdf': 'PDF Documents',
  'application/json': 'JSON Files',
  'application/xml': 'XML Files',
  'text/xml': 'XML Text',
  'application/msword': 'Word Documents (.doc)',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'Word Documents (.docx)',
  'application/vnd.ms-excel': 'Excel Files (.xls)',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'Excel Files (.xlsx)',
  'application/vnd.ms-powerpoint': 'PowerPoint (.ppt)',
  'application/vnd.openxmlformats-officedocument.presentationml.presentation': 'PowerPoint (.pptx)',
  'text/csv': 'CSV Files',
  'application/rtf': 'Rich Text Format',
  'text/markdown': 'Markdown Files'
} as const

// Output schema for structured data extraction
export interface OutputSchemaField {
  name: string
  type: 'string' | 'number' | 'boolean' | 'date' | 'array' | 'object'
  description: string
  required: boolean
  example?: string
}

export interface OutputSchema {
  enabled: boolean
  fields: OutputSchemaField[]
  format: 'json' | 'csv' | 'xml'
}

// Predefined schema templates for common use cases
export const SCHEMA_TEMPLATES = {
  'financial_report': {
    name: 'Financial Report',
    fields: [
      { name: 'total_revenue', type: 'number' as const, description: 'Total revenue/sales', required: true, example: '1000000' },
      { name: 'operating_profit', type: 'number' as const, description: 'Operating profit/EBIT', required: true, example: '150000' },
      { name: 'net_income', type: 'number' as const, description: 'Net income/profit', required: true, example: '120000' },
      { name: 'total_assets', type: 'number' as const, description: 'Total assets from balance sheet', required: true, example: '5000000' },
      { name: 'total_liabilities', type: 'number' as const, description: 'Total liabilities', required: true, example: '3000000' },
      { name: 'shareholders_equity', type: 'number' as const, description: 'Shareholders equity', required: true, example: '2000000' },
      { name: 'reporting_period', type: 'string' as const, description: 'Reporting period (e.g., Q1 2024)', required: true, example: 'Q4 2023' }
    ]
  },
  'company_profile': {
    name: 'Company Profile',
    fields: [
      { name: 'company_name', type: 'string' as const, description: 'Official company name', required: true, example: 'Acme Corporation' },
      { name: 'industry', type: 'string' as const, description: 'Primary industry/sector', required: true, example: 'Technology' },
      { name: 'founded_year', type: 'number' as const, description: 'Year company was founded', required: false, example: '2010' },
      { name: 'headquarters', type: 'string' as const, description: 'Headquarters location', required: false, example: 'San Francisco, CA' },
      { name: 'employee_count', type: 'number' as const, description: 'Number of employees', required: false, example: '500' },
      { name: 'website', type: 'string' as const, description: 'Company website URL', required: false, example: 'https://acme.com' }
    ]
  },
  'product_info': {
    name: 'Product Information',
    fields: [
      { name: 'product_name', type: 'string' as const, description: 'Product name', required: true, example: 'Widget Pro' },
      { name: 'price', type: 'number' as const, description: 'Product price', required: false, example: '99.99' },
      { name: 'description', type: 'string' as const, description: 'Product description', required: true, example: 'Advanced widget with premium features' },
      { name: 'category', type: 'string' as const, description: 'Product category', required: false, example: 'Electronics' },
      { name: 'availability', type: 'boolean' as const, description: 'Product availability', required: false, example: 'true' }
    ]
  }
} as const

// Filter configurations matching backend models
export interface URLPatternFilter {
  enabled: boolean
  include_patterns: string[]
  exclude_patterns: string[]
  case_sensitive: boolean
}

export interface DomainFilter {
  enabled: boolean
  include_domains: string[]
  exclude_domains: string[]
  block_social_media: boolean
  social_media_domains: string[]
  block_advertising: boolean
  advertising_domains: string[]
}

export interface ContentTypeFilter {
  enabled: boolean
  allowed_types: string[]
  blocked_types: string[]
  max_size_mb: number
}

export interface ContentRelevanceFilter {
  enabled: boolean
  query_text?: string
  keywords: string[]
  priority_keywords: string[]
  min_similarity_score: number
  keyword_weight: number
  use_semantic_search: boolean
}

export interface SEOFilter {
  enabled: boolean
  require_title: boolean
  require_meta_description: boolean
  min_word_count: number
  max_word_count?: number
  require_headings: boolean
  penalize_duplicate_content: boolean
  boost_structured_data: boolean
  language_filter?: string
}

export interface FilterChainConfig {
  url_pattern?: URLPatternFilter
  domain?: DomainFilter
  content_type?: ContentTypeFilter
  content_relevance?: ContentRelevanceFilter
  seo?: SEOFilter
}

export interface ExclusionConfig {
  enabled: boolean
  min_word_count: number
  max_word_count?: number
  excluded_tags: string[]
  excluded_classes: string[]
  excluded_ids: string[]
  exclude_external_links: boolean
  exclude_social_links: boolean
  social_link_patterns: string[]
  exclude_external_images: boolean
  exclude_large_images: boolean
  max_image_size_mb: number
  excluded_domains: string[]
  excluded_subdomains: string[]
}

export interface CrawlConfig {
  max_depth: number
  max_urls: number
  strategy: CrawlStrategy
  extraction_strategy: ExtractionStrategy
  request_timeout: number
  delay_between_requests: number
  max_concurrent_requests: number
  user_agent?: string
  headers?: Record<string, string>
  cookies?: Record<string, string>
  proxy?: string
  follow_redirects: boolean
  respect_robots_txt: boolean
  extract_media: boolean
  extract_links: boolean
  extract_text: boolean
  extract_metadata: boolean
  output_format: OutputFormat
  output_schema?: OutputSchema
  exclusion_config?: ExclusionConfig
}

export interface ScheduleConfig {
  enabled: boolean
  frequency: ScheduleFrequency
  start_time?: string
  start_date?: string
  end_date?: string
  timezone: string
  interval_minutes?: number
  days_of_week?: number[]
  day_of_month?: number
  months?: number[]
  max_retries: number
  retry_delay_minutes: number
}

export interface NotificationConfig {
  enabled: boolean
  email_enabled: boolean
  email_recipients: string[]
  notify_on_success: boolean
  notify_on_failure: boolean
  notify_on_start: boolean
  webhook_enabled: boolean
  webhook_url?: string
  webhook_headers: Record<string, string>
  slack_enabled: boolean
  slack_webhook_url?: string
  slack_channel?: string
}

export interface JobMetadata {
  created_at: string
  created_by?: string
  last_modified: string
  modified_by?: string
  last_run?: string
  next_run?: string
  total_runs: number
  successful_runs: number
  failed_runs: number
  average_duration_seconds?: number
  last_duration_seconds?: number
  total_urls_crawled: number
  total_documents_extracted: number
  average_memory_mb?: number
  peak_memory_mb?: number
  tags: string[]
  category?: string
}

// Main Job interface
export interface Job {
  job_id: string
  job_name: string
  description: string
  job_type: JobType
  crawl_type?: CrawlType // Only required for crawl jobs
  status: JobStatus
  priority: JobPriority
  created_at: string
  updated_at: string
  urls: string[]
  schedule?: ScheduleConfig
  crawl_config: CrawlConfig
  filter_chain?: FilterChainConfig
  notifications?: NotificationConfig
  tags?: string[]
  category?: string
  metadata: JobMetadata
}

// Job execution progress tracking
export interface ExecutionProgress {
  urls_discovered: number
  urls_processed: number
  urls_remaining: number
  files_downloaded: number
  errors: number
  current_url?: string
  percentage: number
}

export interface ExecutionResults {
  documents_extracted: number
  files_downloaded: number
  total_size_mb: number
  processing_time_seconds: number
  success_rate: number
  error_summary: Record<string, number>
}

export interface JobExecution {
  execution_id: string
  job_id: string
  started_at: string
  completed_at?: string
  status: JobStatus
  progress: ExecutionProgress
  results?: ExecutionResults
  error_message?: string
}

// Job statistics and analytics
export interface JobStats {
  total_jobs: number
  active_jobs: number
  completed_runs: number
  failed_runs: number
  documents_processed: number
  average_run_time: number
  success_rate: number
  total_storage_mb: number
}

export interface SystemAnalytics {
  job_stats: JobStats
  performance_metrics: {
    avg_crawl_speed: number
    avg_extraction_time: number
    memory_usage_mb: number
    disk_usage_mb: number
  }
  error_rates: Record<string, number>
  trending_domains: Array<{ domain: string; count: number }>
}

// Configuration generation types
export interface ConfigGenerationRequest {
  description: string
  urls: string[]
  requirements?: string[]
  constraints?: string[]
}

export interface GeneratedConfig {
  job_config: Partial<Job>
  explanation: string
  confidence_score: number
  suggestions: string[]
}
// Additional types for hooks and components
export interface JobFilters {
  status?: JobStatus;
  job_type?: JobType;
  priority?: JobPriority;
  search?: string;
  created_after?: string;
  created_before?: string;
  tags?: string[];
}

export interface JobConfig {
  job_name: string;
  description: string;
  job_type: JobType;
  priority: JobPriority;
  urls: string[];
  schedule?: ScheduleConfig;
  crawl_config: CrawlConfig;
  filter_chain?: FilterChainConfig;
  notifications?: NotificationConfig;
}

export interface DateRange {
  startDate: string;
  endDate: string;
}

export interface JobAnalytics {
  job_id: string;
  execution_count: number;
  success_rate: number;
  average_duration: number;
  total_documents: number;
  error_breakdown: Record<string, number>;
  performance_trends: Array<{
    date: string;
    duration: number;
    documents: number;
    success: boolean;
  }>;
}