import { z } from 'zod'
import { 
  CrawlStrategy, 
  OutputFormat,
  ScheduleFrequency, 
  JobPriority, 
  JobType,
  CrawlType,
  ExtractionStrategy
} from './job'

// URL validation schema
const urlSchema = z.string().url('Invalid URL format')

// Email validation schema
const emailSchema = z.string().email('Invalid email format')

// Time validation schema (HH:MM format)
const timeSchema = z.string().regex(/^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$/, 'Invalid time format (HH:MM)')

// Date validation schema
const dateSchema = z.string().regex(/^\d{4}-\d{2}-\d{2}$/, 'Invalid date format (YYYY-MM-DD)')

// Filter configuration schemas
export const urlPatternFilterSchema = z.object({
  enabled: z.boolean().default(true),
  include_patterns: z.array(z.string().min(1, 'Pattern cannot be empty')).default([]),
  exclude_patterns: z.array(z.string().min(1, 'Pattern cannot be empty')).default([]),
  case_sensitive: z.boolean().default(false)
})

export const domainFilterSchema = z.object({
  enabled: z.boolean().default(true),
  include_domains: z.array(z.string().min(1, 'Domain cannot be empty')).default([]),
  exclude_domains: z.array(z.string().min(1, 'Domain cannot be empty')).default([]),
  block_social_media: z.boolean().default(true),
  social_media_domains: z.array(z.string()).default([
    'facebook.com', 'twitter.com', 'instagram.com', 'linkedin.com',
    'youtube.com', 'tiktok.com', 'snapchat.com', 'pinterest.com'
  ]),
  block_advertising: z.boolean().default(true),
  advertising_domains: z.array(z.string()).default([
    'googleadservices.com', 'googlesyndication.com', 'doubleclick.net'
  ])
})

// Output schema validation
export const outputSchemaFieldSchema = z.object({
  name: z.string().min(1, 'Field name is required'),
  type: z.enum(['string', 'number', 'boolean', 'date', 'array', 'object']),
  description: z.string().min(1, 'Field description is required'),
  required: z.boolean().default(false),
  example: z.string().optional()
})

export const outputSchemaSchema = z.object({
  enabled: z.boolean().default(false),
  fields: z.array(outputSchemaFieldSchema).default([]),
  format: z.enum(['json', 'csv', 'xml']).default('json')
})

export const contentTypeFilterSchema = z.object({
  enabled: z.boolean().default(true),
  allowed_types: z.array(z.string()).default([
    'text/html', 'text/plain', 'application/pdf'
  ]),
  blocked_types: z.array(z.string()).default([
    'image/*', 'video/*', 'audio/*'
  ]),
  max_size_mb: z.number().min(0.1).max(500).default(50)
})

export const contentRelevanceFilterSchema = z.object({
  enabled: z.boolean().default(false),
  query_text: z.string().optional(),
  keywords: z.array(z.string().min(1, 'Keyword cannot be empty')).default([]),
  priority_keywords: z.array(z.string().min(1, 'Keyword cannot be empty')).default([]),
  min_similarity_score: z.number().min(0).max(1).default(0.3),
  keyword_weight: z.number().min(0).max(1).default(0.7),
  use_semantic_search: z.boolean().default(true)
})

export const seoFilterSchema = z.object({
  enabled: z.boolean().default(false),
  require_title: z.boolean().default(true),
  require_meta_description: z.boolean().default(false),
  min_word_count: z.number().min(0).default(100),
  max_word_count: z.number().min(1).optional(),
  require_headings: z.boolean().default(false),
  penalize_duplicate_content: z.boolean().default(true),
  boost_structured_data: z.boolean().default(true),
  language_filter: z.string().optional()
})

export const filterChainSchema = z.object({
  url_pattern: urlPatternFilterSchema.optional(),
  domain: domainFilterSchema.optional(),
  content_type: contentTypeFilterSchema.optional(),
  content_relevance: contentRelevanceFilterSchema.optional(),
  seo: seoFilterSchema.optional()
})

// Crawl configuration schema
export const crawlConfigSchema = z.object({
  max_depth: z.number().min(1).max(10).default(3),
  max_urls: z.number().min(1).max(100000).default(1000),
  strategy: z.nativeEnum(CrawlStrategy).default(CrawlStrategy.BREADTH_FIRST),
  extraction_strategy: z.nativeEnum(ExtractionStrategy).default(ExtractionStrategy.LLM_EXTRACTION),
  request_timeout: z.number().min(5).max(300).default(30),
  delay_between_requests: z.number().min(0).max(60).default(1),
  max_concurrent_requests: z.number().min(1).max(50).default(5),
  user_agent: z.string().optional(),
  headers: z.record(z.string(), z.string()).default({}),
  cookies: z.record(z.string(), z.string()).default({}),
  proxy: z.string().optional(),
  follow_redirects: z.boolean().default(true),
  respect_robots_txt: z.boolean().default(true),
  extract_media: z.boolean().default(false),
  extract_links: z.boolean().default(true),
  extract_text: z.boolean().default(true),
  extract_metadata: z.boolean().default(true),
  output_format: z.nativeEnum(OutputFormat).default(OutputFormat.JSON),
  output_schema: outputSchemaSchema.optional()
})

// Schedule configuration schema
export const scheduleConfigSchema = z.object({
  enabled: z.boolean().default(false),
  frequency: z.nativeEnum(ScheduleFrequency).default(ScheduleFrequency.DAILY),
  start_time: timeSchema.optional(),
  start_date: dateSchema.optional(),
  end_date: dateSchema.optional(),
  timezone: z.string().default('UTC'),
  interval_minutes: z.number().min(1).max(1440).optional(),
  days_of_week: z.array(z.number().min(0).max(6)).optional(),
  day_of_month: z.number().min(1).max(31).optional(),
  months: z.array(z.number().min(1).max(12)).optional(),
  max_retries: z.number().min(0).max(10).default(3),
  retry_delay_minutes: z.number().min(1).max(1440).default(30)
}).refine(data => {
  // Only validate date logic if schedule is enabled and both dates are provided
  if (data.enabled && data.start_date && data.end_date) {
    return new Date(data.start_date) < new Date(data.end_date)
  }
  return true
}, {
  message: 'Start date must be before end date',
  path: ['end_date']
})

// Notification configuration schema
export const notificationConfigSchema = z.object({
  enabled: z.boolean().default(false),
  email_enabled: z.boolean().default(false),
  email_recipients: z.array(emailSchema).default([]),
  notify_on_success: z.boolean().default(false),
  notify_on_failure: z.boolean().default(true),
  notify_on_start: z.boolean().default(false),
  webhook_enabled: z.boolean().default(false),
  webhook_url: z.string().optional().refine(val => !val || z.string().url().safeParse(val).success, {
    message: 'Invalid webhook URL format'
  }),
  webhook_headers: z.record(z.string(), z.string()).default({}),
  slack_enabled: z.boolean().default(false),
  slack_webhook_url: z.string().optional().refine(val => !val || z.string().url().safeParse(val).success, {
    message: 'Invalid Slack webhook URL format'
  }),
  slack_channel: z.string().optional()
})

// Main job configuration schema
export const jobConfigSchema = z.object({
  job_name: z
    .string()
    .min(3, 'Job name must be at least 3 characters')
    .max(100, 'Job name must be less than 100 characters')
    .regex(/^[a-zA-Z0-9\s\-_]+$/, 'Job name contains invalid characters'),

  description: z
    .string()
    .max(500, 'Description must be less than 500 characters')
    .default(''),

  job_type: z.nativeEnum(JobType).default(JobType.CRAWL_JOB),

  priority: z.nativeEnum(JobPriority).default(JobPriority.NORMAL),

  urls: z
    .array(urlSchema)
    .min(1, 'At least one URL is required')
    .max(50, 'Maximum 50 URLs allowed'),

  crawl_type: z.nativeEnum(CrawlType).optional().describe('Crawl strategy type (required for crawl_job)'),
  crawl_config: crawlConfigSchema,

  schedule: scheduleConfigSchema.optional(),

  filter_chain: filterChainSchema.optional(),

  notifications: notificationConfigSchema.optional(),

  tags: z.array(z.string().min(1).max(50)).default([]),

  category: z.string().max(100).optional()
})

export type JobConfigFormData = z.infer<typeof jobConfigSchema>

// Configuration generation request schema
export const configGenerationRequestSchema = z.object({
  description: z.string().min(10, 'Description must be at least 10 characters').max(1000),
  urls: z.array(urlSchema).min(1, 'At least one URL is required').max(10),
  requirements: z.array(z.string()).default([]),
  constraints: z.array(z.string()).default([])
})

export type ConfigGenerationRequestData = z.infer<typeof configGenerationRequestSchema>

// Login form schema
export const loginSchema = z.object({
  email: emailSchema,
  password: z.string().min(6, 'Password must be at least 6 characters'),
})

export type LoginFormData = z.infer<typeof loginSchema>

// Settings form schema
export const settingsSchema = z.object({
  theme: z.enum(['light', 'dark', 'system']).default('system'),
  notifications: z.object({
    email: z.boolean().default(true),
    browser: z.boolean().default(true),
    webhook: z.boolean().default(false),
  }),
  default_page_size: z.number().min(10).max(100).default(20),
  auto_refresh: z.boolean().default(true),
  refresh_interval: z.number().min(5).max(300).default(30), // seconds
  timezone: z.string().default('UTC'),
  date_format: z.enum(['MM/DD/YYYY', 'DD/MM/YYYY', 'YYYY-MM-DD']).default('YYYY-MM-DD'),
  time_format: z.enum(['12h', '24h']).default('24h')
})

export type SettingsFormData = z.infer<typeof settingsSchema>

// Search and filter form schemas
export const jobSearchSchema = z.object({
  search: z.string().optional(),
  status: z.array(z.string()).optional(),
  job_type: z.array(z.string()).optional(),
  priority: z.array(z.string()).optional(),
  tags: z.array(z.string()).optional(),
  category: z.string().optional(),
  created_after: dateSchema.optional(),
  created_before: dateSchema.optional(),
  sort_by: z.enum(['created_at', 'updated_at', 'job_name', 'status', 'priority']).default('created_at'),
  sort_order: z.enum(['asc', 'desc']).default('desc')
})

export type JobSearchFormData = z.infer<typeof jobSearchSchema>
