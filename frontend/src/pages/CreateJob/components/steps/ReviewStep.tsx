import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface ReviewStepProps {
  form: any
}

// Create a simple Badge component since it's not available
const SimpleBadge = ({ children, variant = 'default' }: { children: React.ReactNode; variant?: 'default' | 'secondary' }) => (
  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
    variant === 'secondary' 
      ? 'bg-gray-100 text-gray-800' 
      : 'bg-blue-100 text-blue-800'
  }`}>
    {children}
  </span>
)

export function ReviewStep({ form }: ReviewStepProps) {
  const formData = form.watch()



  return (
    <div className="space-y-6">
      <div className="text-center">
        <h3 className="text-lg font-semibold">Review Your Configuration</h3>
        <p className="text-sm text-muted-foreground">
          Please review all settings before creating the job
        </p>
      </div>

      {/* Basic Information */}
      <Card>
        <CardHeader>
          <CardTitle>Basic Information</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm font-medium text-muted-foreground">Job Name</label>
              <p className="text-sm">{formData.job_name || 'Not set'}</p>
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Job Type</label>
              <p className="text-sm">
                <SimpleBadge>{formData.job_type}</SimpleBadge>
              </p>
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Priority</label>
              <p className="text-sm">
                <SimpleBadge variant="secondary">{formData.priority}</SimpleBadge>
              </p>
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Category</label>
              <p className="text-sm">{formData.category || 'Not set'}</p>
            </div>
          </div>
          {formData.description && (
            <div>
              <label className="text-sm font-medium text-muted-foreground">Description</label>
              <p className="text-sm">{formData.description}</p>
            </div>
          )}
          {formData.tags && formData.tags.length > 0 && (
            <div>
              <label className="text-sm font-medium text-muted-foreground">Tags</label>
              <div className="flex flex-wrap gap-1 mt-1">
                {formData.tags.map((tag: any, index: number) => (
                  <SimpleBadge key={index} variant="secondary">{tag}</SimpleBadge>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* URLs and Crawl Configuration */}
      <Card>
        <CardHeader>
          <CardTitle>URLs and Crawl Configuration</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div>
            <label className="text-sm font-medium text-muted-foreground">Target URLs ({formData.urls?.length || 0})</label>
            <div className="mt-1 space-y-1">
              {formData.urls?.slice(0, 5).map((url: any, index: number) => (
                <p key={index} className="text-sm font-mono bg-gray-50 p-1 rounded">{url}</p>
              ))}
              {(formData.urls?.length || 0) > 5 && (
                <p className="text-sm text-muted-foreground">... and {(formData.urls?.length || 0) - 5} more</p>
              )}
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <label className="text-sm font-medium text-muted-foreground">Max Depth</label>
              <p className="text-sm">{formData.crawl_config?.max_depth}</p>
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Max URLs</label>
              <p className="text-sm">{formData.crawl_config?.max_urls?.toLocaleString()}</p>
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Strategy</label>
              <p className="text-sm">{formData.crawl_config?.strategy}</p>
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Timeout</label>
              <p className="text-sm">{formData.crawl_config?.request_timeout}s</p>
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-muted-foreground">Extraction Options</label>
            <div className="flex flex-wrap gap-2 mt-1">
              {formData.crawl_config?.extract_text && <SimpleBadge variant="secondary">Text</SimpleBadge>}
              {formData.crawl_config?.extract_links && <SimpleBadge variant="secondary">Links</SimpleBadge>}
              {formData.crawl_config?.extract_metadata && <SimpleBadge variant="secondary">Metadata</SimpleBadge>}
              {formData.crawl_config?.extract_media && <SimpleBadge variant="secondary">Media</SimpleBadge>}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Filters */}
      {(formData.filter_chain?.url_pattern?.enabled || 
        formData.filter_chain?.domain?.enabled || 
        formData.filter_chain?.content_type?.enabled || 
        formData.filter_chain?.content_relevance?.enabled) && (
        <Card>
          <CardHeader>
            <CardTitle>Active Filters</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {formData.filter_chain?.url_pattern?.enabled && (
              <div>
                <label className="text-sm font-medium text-muted-foreground">URL Pattern Filter</label>
                <p className="text-sm">
                  Include: {formData.filter_chain.url_pattern.include_patterns?.length || 0} patterns, 
                  Exclude: {formData.filter_chain.url_pattern.exclude_patterns?.length || 0} patterns
                </p>
              </div>
            )}

            {formData.filter_chain?.domain?.enabled && (
              <div>
                <label className="text-sm font-medium text-muted-foreground">Domain Filter</label>
                <p className="text-sm">
                  Include: {formData.filter_chain.domain.include_domains?.length || 0} domains, 
                  Exclude: {formData.filter_chain.domain.exclude_domains?.length || 0} domains
                </p>
              </div>
            )}

            {formData.filter_chain?.content_type?.enabled && (
              <div>
                <label className="text-sm font-medium text-muted-foreground">Content Type Filter</label>
                <p className="text-sm">Max size: {formData.filter_chain.content_type.max_size_mb}MB</p>
              </div>
            )}

            {formData.filter_chain?.content_relevance?.enabled && (
              <div>
                <label className="text-sm font-medium text-muted-foreground">Content Relevance Filter</label>
                <p className="text-sm">
                  Keywords: {formData.filter_chain.content_relevance.keywords?.length || 0}, 
                  Priority Keywords: {formData.filter_chain.content_relevance.priority_keywords?.length || 0}
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Schedule */}
      {formData.schedule?.enabled && (
        <Card>
          <CardHeader>
            <CardTitle>Schedule Configuration</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <label className="text-sm font-medium text-muted-foreground">Frequency</label>
                <p className="text-sm">{formData.schedule.frequency}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-muted-foreground">Timezone</label>
                <p className="text-sm">{formData.schedule.timezone}</p>
              </div>
              {formData.schedule.start_time && (
                <div>
                  <label className="text-sm font-medium text-muted-foreground">Start Time</label>
                  <p className="text-sm">{formData.schedule.start_time}</p>
                </div>
              )}
              {formData.schedule.start_date && (
                <div>
                  <label className="text-sm font-medium text-muted-foreground">Start Date</label>
                  <p className="text-sm">{formData.schedule.start_date}</p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Notifications */}
      {formData.notifications?.enabled && (
        <Card>
          <CardHeader>
            <CardTitle>Notification Configuration</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex flex-wrap gap-2">
              {formData.notifications.email_enabled && (
                <SimpleBadge>
                  Email ({formData.notifications.email_recipients?.length || 0} recipients)
                </SimpleBadge>
              )}
              {formData.notifications.webhook_enabled && <SimpleBadge>Webhook</SimpleBadge>}
              {formData.notifications.slack_enabled && <SimpleBadge>Slack</SimpleBadge>}
            </div>

            <div className="text-sm text-muted-foreground">
              <p>
                Notify on: {[
                  formData.notifications.notify_on_start && 'Start',
                  formData.notifications.notify_on_success && 'Success',
                  formData.notifications.notify_on_failure && 'Failure'
                ].filter(Boolean).join(', ') || 'None'}
              </p>
            </div>
          </CardContent>
        </Card>
      )}

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-start">
          <svg className="w-5 h-5 text-blue-600 mt-0.5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <div>
            <h4 className="text-sm font-medium text-blue-800">Ready to Create Job</h4>
            <p className="text-sm text-blue-700 mt-1">
              Your job configuration is complete. Click "Create/Update Job" to save your job. You can start crawling from the job details page after creation.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}