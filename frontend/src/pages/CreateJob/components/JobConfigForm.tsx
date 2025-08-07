
import { BasicInfoStep } from './steps/BasicInfoStep'
import { UrlsConfigStep } from './steps/UrlsConfigStep'
import { FiltersStep } from './steps/FiltersStep'
import { ScheduleNotificationsStep } from './steps/ScheduleNotificationsStep'
import { ReviewStep } from './steps/ReviewStep'

interface JobConfigFormProps {
  form: unknown
  currentStep: number
  onNext: () => void
  onPrevious: () => void
}

export function JobConfigForm({ form, currentStep }: JobConfigFormProps) {
  const renderStep = () => {
    console.log(`🎯 JobConfigForm rendering step ${currentStep}`)
    
    switch (currentStep) {
      case 0:
        console.log(`📝 Rendering BasicInfoStep`)
        return <BasicInfoStep form={form} />
      case 1:
        console.log(`🔗 Rendering UrlsConfigStep`)
        return <UrlsConfigStep form={form} />
      case 2:
        console.log(`🔍 Rendering FiltersStep`)
        return <FiltersStep form={form} />
      case 3:
        console.log(`⏰ Rendering ScheduleNotificationsStep`)
        return <ScheduleNotificationsStep form={form} />
      case 4:
        console.log(`✅ Rendering ReviewStep`)
        return <ReviewStep form={form} />
      default:
        console.log(`❌ Unknown step ${currentStep}`)
        return null
    }
  }

  return (
    <div className="space-y-6">
      {renderStep()}
    </div>
  )
}