import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { configGenerationRequestSchema, type ConfigGenerationRequestData, type JobConfigFormData } from '@/types/forms'
import { apiService } from '@/services/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { FormField } from '@/components/forms/FormField'
import { SimpleToast } from '@/components/ui/SimpleToast'

interface AIConfigGeneratorProps {
  onApply: (config: Partial<JobConfigFormData>) => void
  onClose: () => void
}

export function AIConfigGenerator({ onApply, onClose }: AIConfigGeneratorProps) {
  const [generatedConfig, setGeneratedConfig] = useState<Partial<JobConfigFormData> | null>(null)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  const form = useForm({
    resolver: zodResolver(configGenerationRequestSchema),
    defaultValues: {
      description: '',
      urls: [],
      requirements: [],
      constraints: []
    }
  })

  const generateConfigMutation = useMutation({
    mutationFn: (data: ConfigGenerationRequestData) => apiService.generateConfig(data),
    onSuccess: (response) => {
      setGeneratedConfig(response.job_config as any)
      setToast({ message: 'Configuration generated successfully!', type: 'success' })
    },
    onError: (error: any) => {
      setToast({ 
        message: error.getUserMessage?.() || 'Failed to generate configuration. Please try again.', 
        type: 'error' 
      })
    }
  })

  const handleSubmit = form.handleSubmit((data: any) => {
    generateConfigMutation.mutate(data as ConfigGenerationRequestData)
  })

  const handleApplyConfig = () => {
    if (generatedConfig) {
      onApply(generatedConfig)
    }
  }

  const addUrl = () => {
    const currentUrls = form.getValues('urls')
    form.setValue('urls', [...currentUrls, ''])
  }

  const removeUrl = (index: number) => {
    const currentUrls = form.getValues('urls')
    form.setValue('urls', currentUrls.filter((_, i) => i !== index))
  }

  const updateUrl = (index: number, value: string) => {
    const currentUrls = form.getValues('urls')
    const newUrls = [...currentUrls]
    newUrls[index] = value
    form.setValue('urls', newUrls)
  }

  const addRequirement = () => {
    const currentReqs = form.getValues('requirements') || []
    form.setValue('requirements', [...currentReqs, ''])
  }

  const removeRequirement = (index: number) => {
    const currentReqs = form.getValues('requirements') || []
    form.setValue('requirements', currentReqs.filter((_: any, i: number) => i !== index))
  }

  const updateRequirement = (index: number, value: string) => {
    const currentReqs = form.getValues('requirements') || []
    const newReqs = [...currentReqs]
    newReqs[index] = value
    form.setValue('requirements', newReqs)
  }

  const addConstraint = () => {
    const currentConstraints = form.getValues('constraints') || []
    form.setValue('constraints', [...currentConstraints, ''])
  }

  const removeConstraint = (index: number) => {
    const currentConstraints = form.getValues('constraints') || []
    form.setValue('constraints', currentConstraints.filter((_: any, i: number) => i !== index))
  }

  const updateConstraint = (index: number, value: string) => {
    const currentConstraints = form.getValues('constraints') || []
    const newConstraints = [...currentConstraints]
    newConstraints[index] = value
    form.setValue('constraints', newConstraints)
  }

  const { register, formState: { errors }, watch } = form
  const urls = watch('urls')
  const requirements = watch('requirements') || []
  const constraints = watch('constraints') || []

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        <Card className="border-0 shadow-none">
          <CardHeader className="border-b">
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="flex items-center gap-2">
                  <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                  AI Configuration Generator
                </CardTitle>
                <p className="text-sm text-muted-foreground">
                  Describe your crawling needs and let AI generate an optimized configuration
                </p>
              </div>
              <Button variant="outline" onClick={onClose}>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </Button>
            </div>
          </CardHeader>

          <CardContent className="p-6">
            {!generatedConfig ? (
              <form onSubmit={handleSubmit} className="space-y-6">
                <FormField
                  label="Description"
                  required
                  error={errors.description?.message}
                  description="Describe what you want to crawl and extract"
                >
                  <Textarea
                    {...register('description')}
                    placeholder="e.g., I want to crawl financial reports from company websites to extract quarterly earnings data..."
                    rows={4}
                    className={errors.description ? 'border-red-500' : ''}
                  />
                </FormField>

                <FormField
                  label="Sample URLs"
                  required
                  error={errors.urls?.message}
                  description="Provide 1-3 example URLs to help AI understand your target sites"
                >
                  <div className="space-y-2">
                    {urls.map((url, index) => (
                      <div key={index} className="flex gap-2">
                        <Input
                          value={url}
                          onChange={(e) => updateUrl(index, e.target.value)}
                          placeholder="https://example.com"
                          className="flex-1"
                        />
                        <Button
                          type="button"
                          variant="outline"
                          onClick={() => removeUrl(index)}
                          disabled={urls.length <= 1}
                        >
                          Remove
                        </Button>
                      </div>
                    ))}
                    <Button
                      type="button"
                      variant="outline"
                      onClick={addUrl}
                      disabled={urls.length >= 10}
                    >
                      Add URL
                    </Button>
                  </div>
                </FormField>

                <FormField
                  label="Requirements"
                  description="Specific requirements for the crawling job (optional)"
                >
                  <div className="space-y-2">
                    {requirements.map((req, index) => (
                      <div key={index} className="flex gap-2">
                        <Input
                          value={req}
                          onChange={(e) => updateRequirement(index, e.target.value)}
                          placeholder="e.g., Only crawl PDF documents"
                          className="flex-1"
                        />
                        <Button
                          type="button"
                          variant="outline"
                          onClick={() => removeRequirement(index)}
                        >
                          Remove
                        </Button>
                      </div>
                    ))}
                    <Button
                      type="button"
                      variant="outline"
                      onClick={addRequirement}
                    >
                      Add Requirement
                    </Button>
                  </div>
                </FormField>

                <FormField
                  label="Constraints"
                  description="Limitations or restrictions for the crawling job (optional)"
                >
                  <div className="space-y-2">
                    {constraints.map((constraint, index) => (
                      <div key={index} className="flex gap-2">
                        <Input
                          value={constraint}
                          onChange={(e) => updateConstraint(index, e.target.value)}
                          placeholder="e.g., Maximum 500 pages per site"
                          className="flex-1"
                        />
                        <Button
                          type="button"
                          variant="outline"
                          onClick={() => removeConstraint(index)}
                        >
                          Remove
                        </Button>
                      </div>
                    ))}
                    <Button
                      type="button"
                      variant="outline"
                      onClick={addConstraint}
                    >
                      Add Constraint
                    </Button>
                  </div>
                </FormField>

                <div className="flex justify-end gap-2 pt-4 border-t">
                  <Button type="button" variant="outline" onClick={onClose}>
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    disabled={generateConfigMutation.isPending}
                    className="min-w-[140px]"
                  >
                    {generateConfigMutation.isPending ? (
                      <div className="flex items-center gap-2">
                        <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                        Generating...
                      </div>
                    ) : (
                      'Generate Config'
                    )}
                  </Button>
                </div>
              </form>
            ) : (
              <div className="space-y-6">
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <div className="flex items-start">
                    <svg className="w-5 h-5 text-green-600 mt-0.5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <div>
                      <h4 className="text-sm font-medium text-green-800">Configuration Generated</h4>
                      <p className="text-sm text-green-700 mt-1">
                        AI has generated an optimized configuration based on your requirements.
                      </p>
                    </div>
                  </div>
                </div>

                <div className="bg-gray-50 rounded-lg p-4">
                  <h4 className="font-medium mb-3">Generated Configuration Preview</h4>
                  <pre className="text-sm bg-white p-3 rounded border overflow-x-auto">
                    {JSON.stringify(generatedConfig, null, 2)}
                  </pre>
                </div>

                <div className="flex justify-end gap-2 pt-4 border-t">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => setGeneratedConfig(null)}
                  >
                    Generate New
                  </Button>
                  <Button type="button" variant="outline" onClick={onClose}>
                    Cancel
                  </Button>
                  <Button onClick={handleApplyConfig}>
                    Apply Configuration
                  </Button>
                </div>
              </div>
            )}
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
  )
}