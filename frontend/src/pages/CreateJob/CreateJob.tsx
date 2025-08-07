import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { AppSidebar } from '@/components/app-sidebar'
import { SidebarProvider, SidebarInset, SidebarTrigger } from '@/components/ui/sidebar'
import { Separator } from '@/components/ui/separator'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { SimpleToast } from '@/components/ui/SimpleToast'
import { JobConfigForm } from './components/JobConfigForm'
import { AIConfigGenerator } from './components/AIConfigGenerator'
import { Stepper, StepperNavigation } from '@/components/ui/stepper'
import { jobConfigSchema, type JobConfigFormData } from '@/types/forms'
import { JobType, JobPriority, CrawlStrategy, OutputFormat, ScheduleFrequency, CrawlType } from '@/types/job'
import { apiService } from '@/services/api'

import { FORM_STEPS } from './steps'

export default function CreateJob() {
  const navigate = useNavigate()
  const [currentStep, setCurrentStep] = useState(0)
  const [showAIGenerator, setShowAIGenerator] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [isNavigating, setIsNavigating] = useState(false) // Prevent automatic navigation
  const [allowFormSubmission, setAllowFormSubmission] = useState(false) // Only allow form submission for job creation

  const form = useForm({
    resolver: zodResolver(jobConfigSchema),
    defaultValues: {
      job_name: '',
      description: '',
      job_type: JobType.CRAWL_JOB,
      crawl_type: CrawlType.DEEP_CRAWL,
      priority: JobPriority.NORMAL,
      urls: [],
      crawl_config: {
        max_depth: 3,
        max_urls: 1000,
        strategy: CrawlStrategy.BREADTH_FIRST,
        request_timeout: 30,
        delay_between_requests: 1,
        max_concurrent_requests: 5,
        headers: {},
        cookies: {},
        follow_redirects: true,
        respect_robots_txt: true,
        extract_media: false,
        extract_text: true,
        extract_links: true,
        extract_metadata: true,
        output_format: OutputFormat.JSON
      },
      filter_chain: {
        url_pattern: {
          enabled: true,
          include_patterns: [],
          exclude_patterns: [],
          
          case_sensitive: false
        },
        domain: {
          enabled: true,
          include_domains: [],
          exclude_domains: [],
          block_social_media: true,
          block_advertising: true
        },
        content_type: {
          enabled: true,
          max_size_mb: 50
        },
        content_relevance: {
          enabled: false,
          query_text: '',
          keywords: [],
          priority_keywords: [],
          min_similarity_score: 0.7,
          keyword_weight: 0.3,
          use_semantic_search: true
        }
      },
      schedule: {
        enabled: false,
        frequency: ScheduleFrequency.DAILY,
        start_time: '09:00',
        timezone: 'UTC',
        max_retries: 3,
        retry_delay_minutes: 30
      },
      notifications: {
        enabled: false,
        email_enabled: false,
        email_recipients: [],
        notify_on_success: false,
        notify_on_failure: true,
        notify_on_start: false,
        webhook_enabled: false,
        webhook_url: '',
        slack_enabled: false,
        slack_webhook_url: '',
        slack_channel: ''
      },
      tags: [],
      category: ''
    }
  })

  const createJobMutation = useMutation({
    mutationFn: (data: JobConfigFormData) => apiService.createJob(data),
    onSuccess: (response) => {
      setToast({ message: 'Job created successfully!', type: 'success' })
      setTimeout(() => {
        navigate(`/create-job/details/${response.job_id}`)
      }, 1500)
    },
    onError: (error: unknown) => {
      setToast({ 
        message: (error as unknown)?.response?.data?.message || (error as Error)?.message || 'Failed to create job', 
        type: 'error' 
      })
    }
  })

  // Step-specific validation function
  const validateCurrentStep = async (): Promise<boolean> => {
    const formData = form.getValues()
    
    console.log(`🔍 Validating step ${currentStep}:`, FORM_STEPS[currentStep]?.title)
    
    switch (currentStep) {
      case 0: // BasicInfoStep - job_name is required
        const basicValid = await form.trigger(['job_name', 'crawl_type', 'priority'])
        // Additional check for job_name and crawl_type not being empty
        const isBasicValid = basicValid && !!formData.job_name?.trim() && !!formData.crawl_type
        console.log(`✅ BasicInfoStep validation result:`, isBasicValid)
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
          'crawl_config.output_format'
        ])
        // Additional check for at least one URL
        const isUrlsValid = urlsValid && crawlConfigValid && Array.isArray(formData.urls) && formData.urls.length > 0
        console.log(`✅ UrlsConfigStep validation result:`, isUrlsValid)
        return isUrlsValid
      
      case 2: // FiltersStep - conditional validation based on enabled filters
        console.log(`✅ FiltersStep validation - always valid (filters are optional)`)
        // Only validate enabled filters
        if (formData.filter_chain?.url_pattern?.enabled) {
          const urlPatternValid = await form.trigger([
            'filter_chain.url_pattern.include_patterns',
            'filter_chain.url_pattern.exclude_patterns',
            'filter_chain.url_pattern.pattern_type'
          ])
          if (!urlPatternValid) return false
        }
        
        if (formData.filter_chain?.domain?.enabled) {
          const domainValid = await form.trigger([
            'filter_chain.domain.include_domains',
            'filter_chain.domain.exclude_domains'
          ])
          if (!domainValid) return false
        }
        
        if (formData.filter_chain?.content_type?.enabled) {
          const contentTypeValid = await form.trigger(['filter_chain.content_type.max_size_mb'])
          if (!contentTypeValid) return false
        }
        
        if (formData.filter_chain?.content_relevance?.enabled) {
          const relevanceValid = await form.trigger([
            'filter_chain.content_relevance.keywords',
            'filter_chain.content_relevance.priority_keywords',
            'filter_chain.content_relevance.min_similarity_score',
            'filter_chain.content_relevance.keyword_weight'
          ])
          if (!relevanceValid) return false
        }
        
        // FiltersStep is always valid since filters are optional
        return true
      
      case 3: // ScheduleNotificationsStep - conditional validation based on enabled features
        console.log(`✅ ScheduleNotificationsStep validation - checking enabled features`)
        if (formData.schedule?.enabled) {
          const scheduleValid = await form.trigger([
            'schedule.frequency',
            'schedule.start_time',
            'schedule.timezone',
            'schedule.max_retries',
            'schedule.retry_delay_minutes'
          ])
          if (!scheduleValid) return false
        }
        
        if (formData.notifications?.enabled) {
          // Validate based on which notification types are enabled
          let notificationValid = true
          
          if (formData.notifications.email_enabled) {
            notificationValid = notificationValid && await form.trigger('notifications.email_recipients')
          }
          if (formData.notifications.webhook_enabled) {
            notificationValid = notificationValid && await form.trigger('notifications.webhook_url')
          }
          if (formData.notifications.slack_enabled) {
            notificationValid = notificationValid && await form.trigger('notifications.slack_webhook_url')
            notificationValid = notificationValid && await form.trigger('notifications.slack_channel')
          }
          
          if (!notificationValid) return false
        }
        
        // ScheduleNotificationsStep is always valid since both are optional
        return true
      
      case 4: // ReviewStep - validate entire form before job creation
        const isReviewValid = await form.trigger()
        console.log(`✅ ReviewStep validation result:`, isReviewValid)
        return isReviewValid
      
      default:
        console.log(`⚠️ Unknown step ${currentStep}`)
        return true
    }
  }

  // Check if current step is valid (for button state management)
  const isCurrentStepValid = (): boolean => {
    const formState = form.formState
    const formData = form.getValues()
    
    switch (currentStep) {
      case 0: // BasicInfoStep - job_name is required
        { const basicValid = !formState.errors.job_name && 
               !formState.errors.crawl_type && 
               !formState.errors.priority &&
               !!formData.job_name?.trim() && !!formData.crawl_type
        console.log(`🔍 BasicInfoStep isValid:`, basicValid)
        return basicValid }
      
      case 1: // UrlsConfigStep - at least one URL required
        { const urlsValid = !formState.errors.urls && 
               !formState.errors.crawl_config &&
               Array.isArray(formData.urls) && 
               formData.urls.length > 0
        console.log(`🔍 UrlsConfigStep isValid:`, urlsValid)
        return urlsValid }
      
      case 2: // FiltersStep - always valid since filters are optional, but user must explicitly proceed
        // Check for errors in enabled filters only
        { const hasFilterErrors = formState.errors.filter_chain && 
          (
            (formData.filter_chain?.url_pattern?.enabled && formState.errors.filter_chain?.url_pattern) ||
            (formData.filter_chain?.domain?.enabled && formState.errors.filter_chain?.domain) ||
            (formData.filter_chain?.content_type?.enabled && formState.errors.filter_chain?.content_type) ||
            (formData.filter_chain?.content_relevance?.enabled && formState.errors.filter_chain?.content_relevance)
          )
        const filtersValid = !hasFilterErrors
        console.log(`🔍 FiltersStep isValid:`, filtersValid)
        return filtersValid }
      
      case 3: // ScheduleNotificationsStep - validate enabled features only
        { const hasScheduleErrors = formData.schedule?.enabled && formState.errors.schedule
        const hasNotificationErrors = formData.notifications?.enabled && formState.errors.notifications
        const scheduleValid = !hasScheduleErrors && !hasNotificationErrors
        console.log(`🔍 ScheduleNotificationsStep isValid:`, scheduleValid)
        return scheduleValid }
      
      case 4: // ReviewStep - check entire form
        { const hasErrors = Object.keys(formState.errors).length > 0
        const reviewValid = !hasErrors
        console.log(`🔍 ReviewStep isValid:`, reviewValid)
        return reviewValid }
      
      default:
        return true
    }
  }

  // Navigation without form submission - ONLY triggered by explicit user action
  const handleNext = async () => {
    if (isNavigating) {
      console.log(`🚫 Navigation already in progress, ignoring`)
      return
    }

    try {
      setIsNavigating(true)
      console.log(`🚀 [USER ACTION] Attempting to navigate from step ${currentStep} (${FORM_STEPS[currentStep]?.title}) to step ${currentStep + 1} (${FORM_STEPS[currentStep + 1]?.title})`)
      
      // Always validate the current step before proceeding
      const isValid = await validateCurrentStep()
      
      if (isValid && currentStep < FORM_STEPS.length - 1) {
        const nextStep = currentStep + 1
        console.log(`✅ [USER ACTION] Navigation successful: ${currentStep} → ${nextStep}`)
        console.log(`📍 Now showing: ${FORM_STEPS[nextStep]?.title}`)
        setCurrentStep(nextStep)
      } else if (!isValid) {
        console.log(`❌ [USER ACTION] Validation failed for step ${currentStep}`)
        // Show validation error feedback
        setToast({ 
          message: 'Please fix the validation errors before proceeding', 
          type: 'error' 
        })
      } else {
        console.log(`⚠️ [USER ACTION] Already at last step ${currentStep}`)
      }
    } catch (error) {
      console.error('Navigation error:', error)
      setToast({ 
        message: 'Navigation failed. Please try again.', 
        type: 'error' 
      })
    } finally {
      setIsNavigating(false)
    }
  }

  const handlePrevious = () => {
    if (currentStep > 0) {
      const prevStep = currentStep - 1
      console.log(`⬅️ [USER ACTION] Navigating back: ${currentStep} → ${prevStep}`)
      console.log(`📍 Now showing: ${FORM_STEPS[prevStep]?.title}`)
      setCurrentStep(prevStep)
    } else {
      console.log(`⚠️ [USER ACTION] Already at first step ${currentStep}`)
    }
  }

  // Wrapper function to handle explicit form submission from Create Job button
  const handleExplicitSubmit = () => {
    console.log('🎯 Explicit form submission triggered by user clicking Create Job button')
    console.log('🔧 Calling handleFormSubmit with explicit permission')
    handleFormSubmitWithPermission(true)
  }

  // Form submission with explicit permission parameter
  const handleFormSubmitWithPermission = (explicitPermission: boolean = false) => {
    const submitFunction = form.handleSubmit(
      async (data) => {
        console.log('✅ Form validation passed, checking if submission is allowed')
        console.log('📊 Current step:', currentStep)
        console.log('🔄 Mutation status:', createJobMutation.status)
        console.log('🔐 Explicit permission:', explicitPermission)
        console.log('🔐 Allow form submission state:', allowFormSubmission)
        
        // Only create job when explicitly allowed (from ReviewStep button click)
        if (explicitPermission && currentStep === FORM_STEPS.length - 1) {
          console.log('✅ Form submission allowed - creating job')
          createJobMutation.mutate(data)
        } else {
          console.log('🚫 Form submission blocked - not from explicit user action or not on final step')
          console.log(`📊 Explicit permission: ${explicitPermission}, Current step: ${currentStep}, ReviewStep: ${FORM_STEPS.length - 1}`)
        }
      },
      (errors) => {
        console.error('❌ Form validation failed with errors:', errors)
        console.error('🔍 Detailed validation errors:', JSON.stringify(errors, null, 2))
        setToast({ 
          message: 'Please fix the form validation errors before submitting', 
          type: 'error' 
        })
      }
    )
    
    submitFunction()
  }

  // Form submission only on final step (ReviewStep) and only when explicitly allowed
  const handleFormSubmit = form.handleSubmit(
    async (data) => {
      console.log('✅ Form validation passed, checking if submission is allowed')
      console.log('📊 Current step:', currentStep)
      console.log('🔄 Mutation status:', createJobMutation.status)
      console.log('🔐 Allow form submission:', allowFormSubmission)
      
      // Only create job when explicitly allowed (from ReviewStep button click)
      if (allowFormSubmission && currentStep === FORM_STEPS.length - 1) {
        console.log('✅ Form submission allowed - creating job')
        createJobMutation.mutate(data)
      } else {
        console.log('🚫 Form submission blocked - not from explicit user action or not on final step')
      }
      
      // Reset the flag
      setAllowFormSubmission(false)
    },
    (errors) => {
      console.error('❌ Form validation failed with errors:', errors)
      console.error('🔍 Detailed validation errors:', JSON.stringify(errors, null, 2))
      setToast({ 
        message: 'Please fix the form validation errors before submitting', 
        type: 'error' 
      })
      setAllowFormSubmission(false)
    }
  )

  // Handle form submission - Allow on ReviewStep if from explicit action, block automatic navigation on other steps
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    console.log(`📝 Form submit triggered on step ${currentStep}`)
    
    // Allow form submission on ReviewStep if it's from explicit user action
    if (currentStep === FORM_STEPS.length - 1 && allowFormSubmission) {
      console.log(`✅ Form submission allowed on ReviewStep - proceeding with job creation`)
      handleFormSubmit()
    } else {
      console.log(`🛑 Form submission blocked - not ReviewStep or not from explicit button click`)
      console.log(`📊 Current step: ${currentStep}, ReviewStep: ${FORM_STEPS.length - 1}, Allow submission: ${allowFormSubmission}`)
    }
  }

  const handleAIConfigApply = (config: Partial<JobConfigFormData>) => {
    Object.entries(config).forEach(([key, value]) => {
      form.setValue(key as keyof JobConfigFormData, value)
    })
    setShowAIGenerator(false)
    setToast({ message: 'AI configuration applied successfully!', type: 'success' })
  }

  // Step navigation is now handled by StepperNavigation component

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
                  <BreadcrumbLink href="#">
                    Document Sourcing
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>Create Job</BreadcrumbPage>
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
          <h1 className="text-2xl sm:text-3xl font-bold">Create Job</h1>
          <p className="text-sm sm:text-base text-muted-foreground">
            Configure and create a new document sourcing job
          </p>
        </div>
          <Button
            variant="outline"
            onClick={() => setShowAIGenerator(true)}
            className="flex items-center gap-2"
          >
            <span className="text-sm">✨</span>
            AI Assistant
          </Button>
        </div>

        <Stepper 
          steps={FORM_STEPS.map((step, index) => ({
            ...step,
            isCompleted: index < currentStep,
            isActive: index === currentStep
          }))}
          currentStep={currentStep}
          onStepClick={(stepIndex) => {
            // Allow navigation to previous steps or current step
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
                isSubmitting={createJobMutation.isPending}
                submitLabel="Create Job"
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
                Cancel and Return to CrawlMaster Jobs
              </Button>
            </div>
          </CardContent>
        </Card>

        {showAIGenerator && (
          <AIConfigGenerator
            onApply={handleAIConfigApply}
            onClose={() => setShowAIGenerator(false)}
          />
        )}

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
