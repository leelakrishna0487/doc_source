import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { jobConfigSchema, type JobConfigFormData } from '@/types/forms'
import { ScheduleFrequency,  } from '@/types/job'
import { apiService } from '@/services/api'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Loader2 } from 'lucide-react'
import { JobConfigForm } from '../components/JobConfigForm'
import { Stepper, StepperNavigation } from '@/components/ui/stepper'
import { SimpleToast } from '@/components/ui/SimpleToast'

import { FORM_STEPS } from '../steps'

import { AppSidebar } from '@/components/app-sidebar'
import {
  SidebarProvider,
  SidebarInset,
  SidebarTrigger,
} from '@/components/ui/sidebar'
import { Separator } from '@/components/ui/separator'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'

export function EditJobWizard() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const [currentStep, setCurrentStep] = useState(0)
  const [loading, setLoading] = useState(true)
  const [isNavigating, setIsNavigating] = useState(false) // Prevent automatic navigation
  const [allowFormSubmission, setAllowFormSubmission] = useState(false) // Only allow form submission for job update
  const [toast, setToast] = useState<{
    message: string
    type: 'success' | 'error'
  } | null>(null)

  const form = useForm<JobConfigFormData>({
    resolver: zodResolver(jobConfigSchema) as unknown,
    mode: 'onChange',
  })

  const updateJobMutation = useMutation({
    mutationFn: (data: JobConfigFormData) => apiService.updateJob(jobId!, data),
    onSuccess: () => {
      setToast({ message: 'Job updated successfully!', type: 'success' })
      setTimeout(() => {
        navigate(`/create-job/details/${jobId}`)
      }, 1500)
    },
    onError: (error: unknown) => {
      setToast({
        message:
          (error as unknown)?.response?.data?.message ||
          (error as Error)?.message ||
          'Failed to update job',
        type: 'error',
      })
    },
  })

  useEffect(() => {
    async function fetchJob() {
      setLoading(true)
      try {
        const job = await apiService.getJob(jobId!)
        if (job) {
          // Transform backend job data to match frontend form schema
          const transformedJob: JobConfigFormData = {
            job_name: job.job_name || '',
            description: job.description || '',
            job_type: job.job_type,
            crawl_type: job.crawl_type || job.crawl_config?.strategy || undefined,
            priority: job.priority,
            urls: job.urls || [],
            crawl_config: {
              max_depth: job.crawl_config?.max_depth || 3,
              max_urls: job.crawl_config?.max_urls || 1000,
              strategy: job.crawl_config?.strategy || 'breadth_first',
              extraction_strategy:
                job.crawl_config?.extraction_strategy || 'llm_extraction',
              request_timeout: job.crawl_config?.request_timeout || 30,
              delay_between_requests:
                job.crawl_config?.delay_between_requests || 1,
              max_concurrent_requests:
                job.crawl_config?.max_concurrent_requests || 5,
              user_agent: job.crawl_config?.user_agent || undefined,
              headers: job.crawl_config?.headers || {},
              cookies: job.crawl_config?.cookies || {},
              proxy: job.crawl_config?.proxy || undefined,
              follow_redirects: job.crawl_config?.follow_redirects ?? true,
              respect_robots_txt: job.crawl_config?.respect_robots_txt ?? true,
              extract_media: job.crawl_config?.extract_media ?? false,
              extract_links: job.crawl_config?.extract_links ?? true,
              extract_text: job.crawl_config?.extract_text ?? true,
              extract_metadata: job.crawl_config?.extract_metadata ?? true,
              output_format: job.crawl_config?.output_format || 'json',
              output_schema: job.crawl_config?.output_schema || undefined,
            },
            schedule: job.schedule
              ? {
                  enabled: job.schedule.enabled ?? false,
                  frequency: job.schedule.frequency || ScheduleFrequency.DAILY,
                  start_time: job.schedule.start_time || undefined,
                  start_date: job.schedule.start_date || undefined,
                  end_date: job.schedule.end_date || undefined,
                  timezone: job.schedule.timezone || 'UTC',
                  interval_minutes: job.schedule.interval_minutes || undefined,
                  days_of_week: job.schedule.days_of_week || undefined,
                  day_of_month: job.schedule.day_of_month || undefined,
                  months: job.schedule.months || undefined,
                  max_retries: job.schedule.max_retries ?? 3,
                  retry_delay_minutes: job.schedule.retry_delay_minutes ?? 30,
                }
              : {
                  enabled: false,
                  frequency: ScheduleFrequency.DAILY,
                  timezone: 'UTC',
                  max_retries: 3,
                  retry_delay_minutes: 30,
                },
            filter_chain: job.filter_chain
              ? {
                  url_pattern: job.filter_chain?.url_pattern || {
                    enabled: true,
                    include_patterns: [],
                    exclude_patterns: [],
                    
                    case_sensitive: false,
                  },
                  domain: job.filter_chain?.domain || {
                    enabled: true,
                    include_domains: [],
                    exclude_domains: [],
                    block_social_media: true,
                    social_media_domains: [],
                    block_advertising: true,
                    advertising_domains: [],
                  },
                  content_type: {
                    enabled: job.filter_chain?.content_type?.enabled ?? true,
                    max_size_mb:
                      typeof job.filter_chain?.content_type?.max_size_mb === 'number' &&
                      !isNaN(job.filter_chain?.content_type?.max_size_mb)
                        ? job.filter_chain.content_type.max_size_mb
                        : 50,
                    allowed_types: job.filter_chain?.content_type?.allowed_types ?? [],
                    blocked_types: job.filter_chain?.content_type?.blocked_types ?? [],
                  },
                  content_relevance: job.filter_chain?.content_relevance || {
                    enabled: false,
                    query_text: '',
                    keywords: [],
                    priority_keywords: [],
                    min_similarity_score: 0.7,
                    keyword_weight: 0.3,
                    use_semantic_search: true,
                  },
                  seo: job.filter_chain?.seo || {
                    enabled: false,
                    require_title: true,
                    require_meta_description: false,
                    min_word_count: 100,
                    require_headings: false,
                    penalize_duplicate_content: true,
                    boost_structured_data: true,
                  },
                }
              : undefined,
            notifications: job.notifications
              ? {
                  enabled: job.notifications.enabled ?? false,
                  email_enabled: job.notifications.email_enabled ?? false,
                  email_recipients: job.notifications.email_recipients || [],
                  notify_on_success:
                    job.notifications.notify_on_success ?? false,
                  notify_on_failure:
                    job.notifications.notify_on_failure ?? true,
                  notify_on_start: job.notifications.notify_on_start ?? false,
                  webhook_enabled: job.notifications.webhook_enabled ?? false,
                  webhook_url: job.notifications.webhook_url || undefined,
                  webhook_headers: job.notifications.webhook_headers || {},
                  slack_enabled: job.notifications.slack_enabled ?? false,
                  slack_webhook_url:
                    job.notifications.slack_webhook_url || undefined,
                  slack_channel: job.notifications.slack_channel || undefined,
                }
              : {
                  enabled: false,
                  email_enabled: false,
                  email_recipients: [],
                  notify_on_success: false,
                  notify_on_failure: true,
                  notify_on_start: false,
                  webhook_enabled: false,
                  webhook_headers: {},
                  slack_enabled: false,
                },
            tags: job.tags || [],
            category: job.category || undefined,
          }

          form.reset(transformedJob)
        }
      } catch (error) {
        setToast({ message: 'Failed to load job data', type: 'error' })
      }
      setLoading(false)
    }
    fetchJob()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [jobId])

  // Step-specific validation function (same as CreateJob)
  const validateCurrentStep = async (): Promise<boolean> => {
    const formData = form.getValues()

    console.log(`🔍 [EditJob] Validating step ${currentStep}:`, FORM_STEPS[currentStep]?.title)

    switch (currentStep) {
      case 0: // BasicInfoStep - job_name is required
        const basicValid = await form.trigger([
          'job_name',
          'job_type',
          'priority',
        ])
        const isBasicValid = basicValid && !!formData.job_name?.trim()
        console.log(`✅ [EditJob] BasicInfoStep validation result:`, isBasicValid)
        return isBasicValid

      case 1: // UrlsConfigStep - at least one URL required
        const urlsValid = await form.trigger(['urls'])
        const crawlConfigValid = await form.trigger([
          'crawl_config.max_depth',
          'crawl_config.max_urls',
          'crawl_config.strategy',
          'crawl_config.extraction_strategy',
          'crawl_config.request_timeout',
          'crawl_config.delay_between_requests',
          'crawl_config.max_concurrent_requests',
          'crawl_config.output_format',
        ])
        const isUrlsValid = urlsValid &&
          crawlConfigValid &&
          Array.isArray(formData.urls) &&
          formData.urls.length > 0
        console.log(`✅ [EditJob] UrlsConfigStep validation result:`, isUrlsValid)
        return isUrlsValid

      case 2: // FiltersStep - conditional validation based on enabled filters
        console.log(`✅ [EditJob] FiltersStep validation - always valid (filters are optional)`)
        if (formData.filter_chain?.url_pattern?.enabled) {
          const urlPatternValid = await form.trigger([
            'filter_chain.url_pattern.include_patterns',
            'filter_chain.url_pattern.exclude_patterns',
            'filter_chain.url_pattern.pattern_type',
          ])
          if (!urlPatternValid) return false
        }

        if (formData.filter_chain?.domain?.enabled) {
          const domainValid = await form.trigger([
            'filter_chain.domain.include_domains',
            'filter_chain.domain.exclude_domains',
          ])
          if (!domainValid) return false
        }

        if (formData.filter_chain?.content_type?.enabled) {
          const contentTypeValid = await form.trigger([
            'filter_chain.content_type.max_size_mb',
          ])
          if (!contentTypeValid) return false
        }

        if (formData.filter_chain?.content_relevance?.enabled) {
          const relevanceValid = await form.trigger([
            'filter_chain.content_relevance.keywords',
            'filter_chain.content_relevance.priority_keywords',
            'filter_chain.content_relevance.min_similarity_score',
            'filter_chain.content_relevance.keyword_weight',
          ])
          if (!relevanceValid) return false
        }

        return true

      case 3: // ScheduleNotificationsStep - conditional validation based on enabled features
        console.log(`✅ [EditJob] ScheduleNotificationsStep validation - checking enabled features`)
        if (formData.schedule?.enabled) {
          const scheduleValid = await form.trigger([
            'schedule.frequency',
            'schedule.start_time',
            'schedule.timezone',
            'schedule.max_retries',
            'schedule.retry_delay_minutes',
          ])
          if (!scheduleValid) return false
        }

        if (formData.notifications?.enabled) {
          let notificationValid = true

          if (formData.notifications.email_enabled) {
            notificationValid =
              notificationValid &&
              (await form.trigger('notifications.email_recipients'))
          }
          if (formData.notifications.webhook_enabled) {
            notificationValid =
              notificationValid &&
              (await form.trigger('notifications.webhook_url'))
          }
          if (formData.notifications.slack_enabled) {
            notificationValid =
              notificationValid &&
              (await form.trigger('notifications.slack_webhook_url'))
            notificationValid =
              notificationValid &&
              (await form.trigger('notifications.slack_channel'))
          }

          if (!notificationValid) return false
        }

        return true

      case 4: // ReviewStep - validate entire form before job update
        const isReviewValid = await form.trigger()
        console.log(`✅ [EditJob] ReviewStep validation result:`, isReviewValid)
        return isReviewValid

      default:
        console.log(`⚠️ [EditJob] Unknown step ${currentStep}`)
        return true
    }
  }

  // Check if current step is valid (for button state management)
  const isCurrentStepValid = (): boolean => {
    const formState = form.formState
    const formData = form.getValues()

    switch (currentStep) {
      case 0: // BasicInfoStep
        const basicValid = !formState.errors.job_name &&
          !formState.errors.job_type &&
          !formState.errors.priority &&
          !!formData.job_name?.trim()
        console.log(`🔍 [EditJob] BasicInfoStep isValid:`, basicValid)
        return basicValid

      case 1: // UrlsConfigStep
        const urlsValid = !formState.errors.urls &&
          !formState.errors.crawl_config &&
          Array.isArray(formData.urls) &&
          formData.urls.length > 0
        console.log(`🔍 [EditJob] UrlsConfigStep isValid:`, urlsValid)
        return urlsValid

      case 2: // FiltersStep
        const hasFilterErrors =
          formState.errors.filter_chain &&
          ((formData.filter_chain?.url_pattern?.enabled &&
            formState.errors.filter_chain?.url_pattern) ||
            (formData.filter_chain?.domain?.enabled &&
              formState.errors.filter_chain?.domain) ||
            (formData.filter_chain?.content_type?.enabled &&
              formState.errors.filter_chain?.content_type) ||
            (formData.filter_chain?.content_relevance?.enabled &&
              formState.errors.filter_chain?.content_relevance))
        const filtersValid = !hasFilterErrors
        console.log(`🔍 [EditJob] FiltersStep isValid:`, filtersValid)
        return filtersValid

      case 3: // ScheduleNotificationsStep
        { const hasScheduleErrors =
          formData.schedule?.enabled && formState.errors.schedule
        const hasNotificationErrors =
          formData.notifications?.enabled && formState.errors.notifications
        const scheduleValid = !hasScheduleErrors && !hasNotificationErrors
        console.log(`🔍 [EditJob] ScheduleNotificationsStep isValid:`, scheduleValid)
        return scheduleValid }

      case 4: // ReviewStep
        { const reviewValid = Object.keys(formState.errors).length === 0
        console.log(`🔍 [EditJob] ReviewStep isValid:`, reviewValid)
        return reviewValid }

      default:
        return true
    }
  }

  // Navigation without form submission - ONLY triggered by explicit user action
  const handleNext = async () => {
    if (isNavigating) {
      console.log(`🚫 [EditJob] Navigation already in progress, ignoring`)
      return
    }

    try {
      setIsNavigating(true)
      console.log(`🚀 [EditJob USER ACTION] Attempting to navigate from step ${currentStep} (${FORM_STEPS[currentStep]?.title}) to step ${currentStep + 1} (${FORM_STEPS[currentStep + 1]?.title})`)
      
      // Always validate the current step before proceeding
      const isValid = await validateCurrentStep()

      if (isValid && currentStep < FORM_STEPS.length - 1) {
        const nextStep = currentStep + 1
        console.log(`✅ [EditJob USER ACTION] Navigation successful: ${currentStep} → ${nextStep}`)
        console.log(`📍 [EditJob] Now showing: ${FORM_STEPS[nextStep]?.title}`)
        setCurrentStep(nextStep)
      } else if (!isValid) {
        console.log(`❌ [EditJob USER ACTION] Validation failed for step ${currentStep}`)
        setToast({
          message: 'Please fix the validation errors before proceeding',
          type: 'error',
        })
      } else {
        console.log(`⚠️ [EditJob USER ACTION] Already at last step ${currentStep}`)
      }
    } catch (error) {
      console.error('Navigation error:', error)
      setToast({
        message: 'Navigation failed. Please try again.',
        type: 'error',
      })
    } finally {
      setIsNavigating(false)
    }
  }

  const handlePrevious = () => {
    if (currentStep > 0) {
      const prevStep = currentStep - 1
      console.log(`⬅️ [EditJob USER ACTION] Navigating back: ${currentStep} → ${prevStep}`)
      console.log(`📍 [EditJob] Now showing: ${FORM_STEPS[prevStep]?.title}`)
      setCurrentStep(prevStep)
    } else {
      console.log(`⚠️ [EditJob USER ACTION] Already at first step ${currentStep}`)
    }
  }

  // Wrapper function to handle explicit form submission from Update Job button
  const handleExplicitSubmit = () => {
    console.log('🎯 [EditJob] Explicit form submission triggered by user clicking Update Job button')
    console.log('🔧 [EditJob] Calling handleFormSubmit with explicit permission')
    handleFormSubmitWithPermission(true)
  }

  // Form submission with explicit permission parameter
  const handleFormSubmitWithPermission = (explicitPermission: boolean = false) => {
    const submitFunction = form.handleSubmit(
      async data => {
        console.log('✅ [EditJob] Form validation passed, checking if submission is allowed')
        console.log('📊 [EditJob] Current step:', currentStep)
        console.log('🔄 [EditJob] Mutation status:', updateJobMutation.status)
        console.log('🔐 [EditJob] Explicit permission:', explicitPermission)
        console.log('🔐 [EditJob] Allow form submission state:', allowFormSubmission)
        
        // Only update job when explicitly allowed (from ReviewStep button click)
        if (explicitPermission && currentStep === FORM_STEPS.length - 1) {
          console.log('✅ [EditJob] Form submission allowed - updating job')
          updateJobMutation.mutate(data as unknown)
        } else {
          console.log('🚫 [EditJob] Form submission blocked - not from explicit user action or not on final step')
          console.log(`📊 [EditJob] Explicit permission: ${explicitPermission}, Current step: ${currentStep}, ReviewStep: ${FORM_STEPS.length - 1}`)
        }
      },
      errors => {
        console.error('❌ [EditJob] Form validation failed with errors:', errors)
        console.error(
          '🔍 [EditJob] Detailed validation errors:',
          JSON.stringify(errors, null, 2)
        )
        setToast({
          message: 'Please fix the form validation errors before submitting',
          type: 'error',
        })
      }
    )
    
    submitFunction()
  }

  // Form submission only on final step (ReviewStep) and only when explicitly allowed
  const handleFormSubmit = form.handleSubmit(
    async data => {
      console.log('✅ [EditJob] Form validation passed, checking if submission is allowed')
      console.log('📊 [EditJob] Current step:', currentStep)
      console.log('🔄 [EditJob] Mutation status:', updateJobMutation.status)
      console.log('🔐 [EditJob] Allow form submission:', allowFormSubmission)
      
      // Only update job when explicitly allowed (from ReviewStep button click)
      if (allowFormSubmission && currentStep === FORM_STEPS.length - 1) {
        console.log('✅ [EditJob] Form submission allowed - updating job')
        updateJobMutation.mutate(data as unknown)
      } else {
        console.log('🚫 [EditJob] Form submission blocked - not from explicit user action or not on final step')
      }
      
      // Reset the flag
      setAllowFormSubmission(false)
    },
    errors => {
      console.error('❌ [EditJob] Form validation failed with errors:', errors)
      console.error(
        '🔍 [EditJob] Detailed validation errors:',
        JSON.stringify(errors, null, 2)
      )
      setToast({
        message: 'Please fix the form validation errors before submitting',
        type: 'error',
      })
      setAllowFormSubmission(false)
    }
  )

  // Handle form submission - Allow on ReviewStep if from explicit action, block automatic navigation on other steps
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    console.log(`📝 [EditJob] Form submit triggered on step ${currentStep}`)
    
    // Allow form submission on ReviewStep if it's from explicit user action
    if (currentStep === FORM_STEPS.length - 1 && allowFormSubmission) {
      console.log(`✅ [EditJob] Form submission allowed on ReviewStep - proceeding with job update`)
      handleFormSubmit()
    } else {
      console.log(`🛑 [EditJob] Form submission blocked - not ReviewStep or not from explicit button click`)
      console.log(`📊 [EditJob] Current step: ${currentStep}, ReviewStep: ${FORM_STEPS.length - 1}, Allow submission: ${allowFormSubmission}`)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-48">
        <Loader2 className="animate-spin w-8 h-8 text-gray-500" />
      </div>
    )
  }

  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <header className="flex h-16 shrink-0 items-center gap-2 transition-[width,height] ease-linear group-has-[[data-collapsible=icon]]/sidebar-wrapper:h-12">
          <div className="flex items-center gap-2 px-4">
            <SidebarTrigger className="-ml-1" />
            <Separator orientation="vertical" className="mr-2 h-4" />
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem className="hidden md:block">
                  <BreadcrumbLink href="#">Document Sourcing</BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbLink href="/create-job/list">Jobs</BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>Edit Job</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        <div className="flex flex-1 flex-col gap-4 p-2 sm:p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="w-full max-w-5xl mx-auto space-y-4 sm:space-y-6 p-2 sm:p-4 md:p-6 lg:p-8 pt-4 sm:pt-6">
              <div className="flex items-center justify-between">
                <div className="px-1">
                  <h1 className="text-2xl sm:text-3xl font-bold">Edit Job</h1>
                  <p className="text-sm sm:text-base text-muted-foreground">
                    Update your document sourcing job configuration
                  </p>
                </div>
              </div>

              <Stepper
                steps={FORM_STEPS.map((step, index) => ({
                  ...step,
                  isCompleted: index < currentStep,
                  isActive: index === currentStep,
                }))}
                currentStep={currentStep}
                onStepClick={stepIndex => {
                  if (stepIndex <= currentStep) {
                    setCurrentStep(stepIndex)
                  }
                }}
              />

              <Card>
                <CardContent className="pt-6">
                  <form onSubmit={handleSubmit} className="space-y-6">
                    <JobConfigForm
                      form={form}
                      currentStep={currentStep}
                      onNext={handleNext}
                      onPrevious={handlePrevious}
                    />

                    <StepperNavigation
                      currentStep={currentStep}
                      totalSteps={FORM_STEPS.length}
                      onNext={handleNext}
                      onPrevious={handlePrevious}
                      onSubmit={handleExplicitSubmit}
                      isNextDisabled={!isCurrentStepValid() || isNavigating}
                      isPreviousDisabled={currentStep === 0 || isNavigating}
                      isSubmitting={updateJobMutation.isPending}
                      submitLabel="Update Job"
                      isCurrentStepValid={isCurrentStepValid()}
                      canProceed={isCurrentStepValid()}
                      formErrors={form.formState.errors}
                    />
                  </form>

                  {/* Cancel Button */}
                  <div className="flex justify-center pt-4">
                    <Button
                      type="button"
                      variant="ghost"
                      onClick={() => navigate('/create-job/list')}
                      className="text-muted-foreground hover:text-foreground"
                    >
                      Cancel and Return to Jobs List
                    </Button>
                  </div>
                </CardContent>
              </Card>

              {toast && (
                <SimpleToast
                  message={toast.message}
                  type={toast.type}
                  onClose={() => setToast(null)}
                />
              )}
            </div>
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}
