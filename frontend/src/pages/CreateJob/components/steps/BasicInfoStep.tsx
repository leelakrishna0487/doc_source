import type { UseFormReturn } from 'react-hook-form'
import React from 'react'
import { CrawlType, JobType, JobPriority } from '@/types/job'
import type { JobConfigFormData } from '@/types/forms'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'

interface BasicInfoStepProps {
  form: UseFormReturn<JobConfigFormData>
}

const CRAWL_TYPE_OPTIONS = [
  { value: CrawlType.DEEP_CRAWL, label: 'Deep Crawl' },
  { value: CrawlType.SINGLE_PAGE, label: 'Single Page' },
  { value: CrawlType.ADAPTIVE, label: 'Adaptive' }
]

const PRIORITY_OPTIONS = [
  { value: JobPriority.LOW, label: 'Low' },
  { value: JobPriority.NORMAL, label: 'Normal' },
  { value: JobPriority.HIGH, label: 'High' },
  { value: JobPriority.URGENT, label: 'Urgent' }
]

export function BasicInfoStep({ form }: BasicInfoStepProps) {
  // Always set job_type to CRAWL_JOB for crawl jobs
  React.useEffect(() => {
    form.setValue('job_type', JobType.CRAWL_JOB)
  }, [form])
  const { register, formState: { errors }, watch } = form

  const crawlType = watch('crawl_type')

  const getCrawlTypeDescription = (type: CrawlType) => {
    switch (type) {
      case CrawlType.DEEP_CRAWL:
        return 'Recursively crawl websites to discover and extract content from multiple pages';
      case CrawlType.SINGLE_PAGE:
        return 'Extract content from specific URLs without following links';
      case CrawlType.ADAPTIVE:
        return 'Intelligently adapts crawling strategy based on website structure and content';
      default:
        return '';
    }
  }

  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Label htmlFor="job_name">
          Job Name <span className="text-red-500">*</span>
        </Label>
        <Input
          id="job_name"
          {...register('job_name')}
          placeholder="e.g., Financial Reports Q4 2024"
          className={errors.job_name ? 'border-red-500' : ''}
        />
        {errors.job_name && (
          <p className="text-sm text-red-500">{errors.job_name.message}</p>
        )}
        <p className="text-sm text-muted-foreground">
          A unique name to identify this job
        </p>
      </div>

      <div className="space-y-2">
        <Label htmlFor="description">Description</Label>
        <Textarea
          id="description"
          {...register('description')}
          placeholder="Describe the purpose and scope of this crawling job..."
          rows={3}
          className={errors.description ? 'border-red-500' : ''}
        />
        {errors.description && (
          <p className="text-sm text-red-500">{errors.description.message}</p>
        )}
        <p className="text-sm text-muted-foreground">
          Optional description of what this job will accomplish
        </p>
      </div>

      {/* Hidden field for job_type to ensure it's sent in payload */}
      <input type="hidden" {...form.register('job_type')} />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-2">
          <Label htmlFor="crawl_type">
            Crawl Type <span className="text-red-500">*</span>
          </Label>
          <Select
            value={form.watch('crawl_type')}
            onValueChange={(value) => form.setValue('crawl_type', value as CrawlType)}
          >
            <SelectTrigger className={errors.crawl_type ? 'border-red-500' : ''}>
              <SelectValue placeholder="Select crawl type" />
            </SelectTrigger>
            <SelectContent>
              {CRAWL_TYPE_OPTIONS.map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          {errors.crawl_type && (
            <p className="text-sm text-red-500">{errors.crawl_type.message}</p>
          )}
          <p className="text-sm text-muted-foreground">
            {getCrawlTypeDescription(crawlType)}
          </p>
        </div>

        <div className="space-y-2">
          <Label htmlFor="priority">
            Priority <span className="text-red-500">*</span>
          </Label>
          <Select
            value={form.watch('priority')}
            onValueChange={(value) => form.setValue('priority', value as JobPriority)}
          >
            <SelectTrigger className={errors.priority ? 'border-red-500' : ''}>
              <SelectValue placeholder="Select priority" />
            </SelectTrigger>
            <SelectContent>
              {PRIORITY_OPTIONS.map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          {errors.priority && (
            <p className="text-sm text-red-500">{errors.priority.message}</p>
          )}
          <p className="text-sm text-muted-foreground">
            Higher priority jobs are processed first
          </p>
        </div>
      </div>

      <div className="space-y-2">
        <Label htmlFor="tags">Tags</Label>
        <Input
          id="tags"
          placeholder="e.g., finance, quarterly, reports"
          onChange={(e) => {
            const tags = e.target.value.split(',').map(tag => tag.trim()).filter(Boolean)
            form.setValue('tags', tags)
          }}
        />
        <p className="text-sm text-muted-foreground">
          Optional tags to help organize and filter jobs (comma-separated)
        </p>
      </div>

      <div className="space-y-2">
        <Label htmlFor="category">Category</Label>
        <Input
          id="category"
          {...register('category')}
          placeholder="e.g., Financial Documents"
        />
        <p className="text-sm text-muted-foreground">
          Optional category for grouping related jobs
        </p>
      </div>
    </div>
  )
}