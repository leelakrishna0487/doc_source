import React from 'react'
import { Check, ChevronRight } from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'

export interface Step {
  id: string
  title: string
  description: string
  isCompleted?: boolean
  isActive?: boolean
}

interface StepperProps {
  steps: Step[]
  currentStep: number
  onStepClick?: (stepIndex: number) => void
  className?: string
}

export function Stepper({ steps, currentStep, onStepClick, className }: StepperProps) {
  const progressPercentage = ((currentStep + 1) / steps.length) * 100

  return (
    <div className={cn('w-full space-y-6', className)}>
      {/* Progress Bar */}
      <div className="space-y-2">
        <div className="flex justify-between text-sm text-muted-foreground">
          <span>Step {currentStep + 1} of {steps.length}</span>
          <span>{Math.round(progressPercentage)}% Complete</span>
        </div>
        <Progress value={progressPercentage} className="h-2" />
      </div>

      {/* Steps Navigation - Mobile: Vertical, Desktop: Horizontal with scroll */}
      <div className="w-full">
        {/* Mobile: Vertical Stack */}
        <div className="flex flex-col space-y-3 md:hidden">
          {steps.map((step, index) => {
            const isCompleted = index < currentStep
            const isActive = index === currentStep
            const isClickable = onStepClick && (isCompleted || isActive)

            return (
              <div key={step.id} className="flex items-center space-x-3">
                <Button
                  variant={isActive ? 'default' : isCompleted ? 'secondary' : 'outline'}
                  size="sm"
                  className={cn(
                    'h-8 w-8 rounded-full p-0 transition-all flex-shrink-0',
                    isClickable && 'cursor-pointer hover:scale-105',
                    !isClickable && 'cursor-not-allowed opacity-60'
                  )}
                  onClick={() => isClickable && onStepClick?.(index)}
                  disabled={!isClickable}
                >
                  {isCompleted ? (
                    <Check className="h-3 w-3" />
                  ) : (
                    <span className="text-xs font-medium">{index + 1}</span>
                  )}
                </Button>
                <div className="flex-1 min-w-0">
                  <h3
                    className={cn(
                      'text-sm font-medium transition-colors',
                      isActive && 'text-foreground',
                      isCompleted && 'text-foreground',
                      !isActive && !isCompleted && 'text-muted-foreground'
                    )}
                  >
                    {step.title}
                  </h3>
                  <p className="text-xs text-muted-foreground">
                    {step.description}
                  </p>
                </div>
              </div>
            )
          })}
        </div>

        {/* Desktop: Horizontal with scroll if needed */}
        <div className="hidden md:block">
          <div className="flex items-center space-x-2 overflow-x-auto pb-2">
            {steps.map((step, index) => {
              const isCompleted = index < currentStep
              const isActive = index === currentStep
              const isClickable = onStepClick && (isCompleted || isActive)

              return (
                <React.Fragment key={step.id}>
                  <div className="flex items-center space-x-3 flex-shrink-0 min-w-[200px]">
                    <Button
                      variant={isActive ? 'default' : isCompleted ? 'secondary' : 'outline'}
                      size="sm"
                      className={cn(
                        'h-8 w-8 rounded-full p-0 transition-all flex-shrink-0',
                        isClickable && 'cursor-pointer hover:scale-105',
                        !isClickable && 'cursor-not-allowed opacity-60'
                      )}
                      onClick={() => isClickable && onStepClick?.(index)}
                      disabled={!isClickable}
                    >
                      {isCompleted ? (
                        <Check className="h-3 w-3" />
                      ) : (
                        <span className="text-xs font-medium">{index + 1}</span>
                      )}
                    </Button>
                    <div className="flex-1 min-w-0">
                      <h3
                        className={cn(
                          'text-sm font-medium transition-colors whitespace-nowrap',
                          isActive && 'text-foreground',
                          isCompleted && 'text-foreground',
                          !isActive && !isCompleted && 'text-muted-foreground'
                        )}
                      >
                        {step.title}
                      </h3>
                      <p className="text-xs text-muted-foreground truncate">
                        {step.description}
                      </p>
                    </div>
                  </div>
                  {index < steps.length - 1 && (
                    <ChevronRight className="h-4 w-4 text-muted-foreground flex-shrink-0" />
                  )}
                </React.Fragment>
              )
            })}
          </div>
        </div>
      </div>

      {/* Current Step Details */}
      <div className="rounded-lg border bg-card p-4">
        <div className="flex items-center space-x-2 mb-2">
          <div className="h-2 w-2 rounded-full bg-primary animate-pulse" />
          <h2 className="text-lg font-semibold">{steps[currentStep]?.title}</h2>
        </div>
        <p className="text-sm text-muted-foreground">
          {steps[currentStep]?.description}
        </p>
      </div>
    </div>
  )
}

interface StepperNavigationProps {
  currentStep: number
  totalSteps: number
  onNext?: () => void
  onPrevious?: () => void
  onSubmit?: () => void
  isNextDisabled?: boolean
  isPreviousDisabled?: boolean
  isSubmitting?: boolean
  nextLabel?: string
  previousLabel?: string
  submitLabel?: string
  isCurrentStepValid?: boolean
  canProceed?: boolean
  formErrors?: Record<string, any>
}

export function StepperNavigation({
  currentStep,
  totalSteps,
  onNext,
  onPrevious,
  onSubmit,
  isNextDisabled = false,
  isPreviousDisabled = false,
  isSubmitting = false,
  nextLabel = 'Next',
  previousLabel = 'Previous',
  submitLabel = 'Create Job',
  isCurrentStepValid = true,
  canProceed = true,
  formErrors = {}
}: StepperNavigationProps) {
  const isLastStep = currentStep === totalSteps - 1
  const isFirstStep = currentStep === 0

  // For the final step, disable submit if form has errors or is submitting
  const isSubmitDisabled = isLastStep && (Object.keys(formErrors).length > 0 || isSubmitting || !canProceed)
  

  
  // For navigation steps, disable next if current step is invalid
  const isNextButtonDisabled = !isLastStep && (!isCurrentStepValid || isNextDisabled)

  return (
    <div className="flex justify-between pt-6 border-t">
      <Button
        type="button"
        variant="outline"
        onClick={onPrevious}
        disabled={isFirstStep || isPreviousDisabled}
        className="min-w-[100px]"
      >
        {previousLabel}
      </Button>
      
      <div className="flex space-x-2">
        {isLastStep ? (
          <Button
            type="button"
            onClick={() => {
              console.log('🔘 StepperNavigation submit button clicked')
              console.log('🔘 onSubmit function:', typeof onSubmit)
              console.log('🔘 isSubmitDisabled:', isSubmitDisabled)
              if (onSubmit) {
                console.log('🔘 Calling onSubmit function')
                onSubmit()
              } else {
                console.log('🔘 No onSubmit function provided')
              }
            }}
            disabled={isSubmitDisabled}
            className="min-w-[120px]"
          >
            {isSubmitting ? 'Creating...' : submitLabel}
          </Button>
        ) : (
          <Button
            type="button"
            onClick={onNext}
            disabled={isNextButtonDisabled}
            className="min-w-[100px]"
          >
            {nextLabel}
          </Button>
        )}
      </div>
    </div>
  )
}
