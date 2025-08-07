import { useState, useEffect } from 'react'

import { CrawlStrategy, OutputFormat, ExtractionStrategy } from '@/types/job'
import { FormField } from '@/components/forms/FormField'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'

interface UrlsConfigStepProps {
  form: any
}

const ALL_STRATEGY_OPTIONS = [
  { value: CrawlStrategy.BREADTH_FIRST, label: 'Breadth First' },
  { value: CrawlStrategy.DEPTH_FIRST, label: 'Depth First' },
  { value: CrawlStrategy.BEST_FIRST, label: 'Best First' },
  { value: CrawlStrategy.ADAPTIVE, label: 'Adaptive' },
  { value: CrawlStrategy.BASIC, label: 'Basic' },
];

function getStrategyOptions(jobType: string): { value: CrawlStrategy; label: string }[] {
  switch (jobType) {
    case 'ADAPTIVE':
      return [{ value: CrawlStrategy.ADAPTIVE, label: 'Adaptive' }];
    case 'SINGLE_PAGE':
      return [{ value: CrawlStrategy.BASIC, label: 'Basic' }];
    case 'DEEP_CRAWL':
      return ALL_STRATEGY_OPTIONS.filter(opt =>
        [CrawlStrategy.BREADTH_FIRST, CrawlStrategy.DEPTH_FIRST, CrawlStrategy.BEST_FIRST].includes(opt.value)
      );
    default:
      return ALL_STRATEGY_OPTIONS;
  }
}

const OUTPUT_FORMAT_OPTIONS = [
  { value: OutputFormat.JSON, label: 'JSON' },
  { value: OutputFormat.CSV, label: 'CSV' }
]

const EXTRACTION_STRATEGY_OPTIONS = [
  { value: ExtractionStrategy.LLM_EXTRACTION, label: 'LLM Extraction' },
  { value: ExtractionStrategy.REGEX_EXTRACTION, label: 'Regex Extraction' },
];

// Ensure your form defaultValues includes: urls: []
// Example:
// const form = useForm({
//   defaultValues: { urls: [], ... }
// })

export function UrlsConfigStep({ form }: UrlsConfigStepProps) {
  const { register, formState: { errors }, watch, setValue } = form;
  const [newUrl, setNewUrl] = useState('');

  // Defensive: always use array for urls
  const urls = Array.isArray(watch('urls')) ? watch('urls') : [];
  const crawlConfig = watch('crawl_config');
  const jobType = watch('job_type');

  // Auto-set crawl strategy based on job type
  useEffect(() => {
    if (jobType === 'ADAPTIVE' && crawlConfig?.strategy !== CrawlStrategy.ADAPTIVE) {
      setValue('crawl_config.strategy', CrawlStrategy.ADAPTIVE);
    } else if (jobType === 'SINGLE_PAGE' && crawlConfig?.strategy !== CrawlStrategy.BASIC) {
      setValue('crawl_config.strategy', CrawlStrategy.BASIC);
    } else if (jobType === 'DEEP_CRAWL' && ![CrawlStrategy.BREADTH_FIRST, CrawlStrategy.DEPTH_FIRST, CrawlStrategy.BEST_FIRST].includes(crawlConfig?.strategy)) {
      setValue('crawl_config.strategy', CrawlStrategy.BREADTH_FIRST);
    }
  }, [jobType, setValue, crawlConfig?.strategy]);

  // --- Strategy options and disabled state ---
  const strategyOptions = getStrategyOptions(jobType);
  const isStrategyDisabled = jobType === 'ADAPTIVE' || jobType === 'SINGLE_PAGE';

  // Add URL button handler
  const handleAddUrl = () => {
    if (newUrl.trim()) {
      try {
        new URL(newUrl.trim()); // Validate URL
        const updated = Array.isArray(urls) ? [...urls, newUrl.trim()] : [newUrl.trim()];
        setValue('urls', updated, { shouldDirty: true, shouldValidate: true });
        setNewUrl('');
      } catch {
        // Invalid URL - could show error message
      }
    }
  }

  const handleRemoveUrl = (index: number) => {
    const newUrls = urls.filter((_: any, i: number) => i !== index)
    setValue('urls', newUrls)
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault()
      handleAddUrl()
    }
  }

  return (
    <div className="space-y-6">
      {/* URLs Section */}
      <Card>
        <CardHeader>
          <CardTitle>Target URLs</CardTitle>
          <p className="text-sm text-muted-foreground">
            Add the URLs you want to crawl or extract content from
          </p>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex gap-2">
            <Input
              value={newUrl}
              onChange={(e) => setNewUrl(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="https://example.com"
              className="flex-1"
            />
            <Button type="button" onClick={handleAddUrl}>
              Add URL
            </Button>
          </div>

          {urls.length > 0 && (
            <div className="space-y-2">
              {urls.map((url: unknown, index: number) => (
                <div key={index} className="flex items-center gap-2 p-2 border rounded">
                  <span className="flex-1 text-sm">{String(url)}</span>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => handleRemoveUrl(index)}
                  >
                    Remove
                  </Button>
                </div>
              ))}
            </div>
          )}

          {errors.urls && (
            <p className="text-sm text-red-500">{errors.urls.message}</p>
          )}
        </CardContent>
      </Card>

      {/* Crawl Configuration */}
      <Card>
        <CardHeader>
          <CardTitle>Crawl Configuration</CardTitle>
          <p className="text-sm text-muted-foreground">
            Configure how the crawling process should behave
          </p>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <FormField
              label="Max Depth"
              required
              error={errors.crawl_config?.max_depth?.message}
              description="Maximum depth to crawl (1-10)"
            >
              <Input
                type="number"
                min="1"
                max="10"
                {...register('crawl_config.max_depth', { valueAsNumber: true })}
                error={errors.crawl_config?.max_depth?.message}
              />
            </FormField>

            <FormField
              label="Max URLs"
              required
              error={errors.crawl_config?.max_urls?.message}
              description="Maximum number of URLs to process"
            >
              <Input
                type="number"
                min="1"
                max="100000"
                {...register('crawl_config.max_urls', { valueAsNumber: true })}
                error={errors.crawl_config?.max_urls?.message}
              />
            </FormField>

            <div className="space-y-2">
              <Label htmlFor="crawl_strategy">
                Crawl Strategy <span className="text-red-500">*</span>
              </Label>
              <Select
                value={crawlConfig?.strategy}
                onValueChange={(value) => setValue('crawl_config.strategy', value as CrawlStrategy)}
                disabled={isStrategyDisabled}
              >
                <SelectTrigger className={errors.crawl_config?.strategy ? 'border-red-500' : ''}>
                  <SelectValue placeholder="Select crawl strategy" />
                </SelectTrigger>
                {/* Defensive: Only render SelectContent if options exist */}
                {Array.isArray(strategyOptions) && strategyOptions.length > 0 && (
                  <SelectContent>
                    {strategyOptions.map((option: { value: CrawlStrategy; label: string }) => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                )}
              </Select>
              {errors.crawl_config?.strategy && (
                <p className="text-sm text-red-500">{errors.crawl_config.strategy.message}</p>
              )}
              <p className="text-sm text-muted-foreground">
                Strategy for discovering and processing URLs
              </p>
            </div>

            <div className="space-y-2">
              <Label htmlFor="extraction_strategy">
                Extraction Strategy <span className="text-red-500">*</span>
              </Label>
              <Select
                value={crawlConfig?.extraction_strategy}
                onValueChange={(value) => setValue('crawl_config.extraction_strategy', value as ExtractionStrategy)}
              >
                <SelectTrigger className={errors.crawl_config?.extraction_strategy ? 'border-red-500' : ''}>
                  <SelectValue placeholder="Select extraction strategy" />
                </SelectTrigger>
                {/* Defensive: Only render SelectContent if options exist */}
                {Array.isArray(EXTRACTION_STRATEGY_OPTIONS) && EXTRACTION_STRATEGY_OPTIONS.length > 0 && (
                  <SelectContent>
                    {EXTRACTION_STRATEGY_OPTIONS.map((option: { value: ExtractionStrategy; label: string }) => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                )}
              </Select>
              {errors.crawl_config?.extraction_strategy && (
                <p className="text-sm text-red-500">{errors.crawl_config.extraction_strategy.message}</p>
              )}
              <p className="text-sm text-muted-foreground">
                Method for extracting content from crawled pages
              </p>
            </div>

            <FormField
              label="Request Timeout (seconds)"
              required
              error={errors.crawl_config?.request_timeout?.message}
              description="Timeout for individual requests (5-300)"
            >
              <Input
                type="number"
                min="5"
                max="300"
                {...register('crawl_config.request_timeout', { valueAsNumber: true })}
                error={errors.crawl_config?.request_timeout?.message}
              />
            </FormField>

            <FormField
              label="Delay Between Requests (seconds)"
              error={errors.crawl_config?.delay_between_requests?.message}
              description="Delay between requests to be respectful"
            >
              <Input
                type="number"
                min="0"
                max="60"
                step="0.1"
                {...register('crawl_config.delay_between_requests', { valueAsNumber: true })}
                error={errors.crawl_config?.delay_between_requests?.message}
              />
            </FormField>

            <FormField
              label="Max Concurrent Requests"
              error={errors.crawl_config?.max_concurrent_requests?.message}
              description="Number of simultaneous requests (1-50)"
            >
              <Input
                type="number"
                min="1"
                max="50"
                {...register('crawl_config.max_concurrent_requests', { valueAsNumber: true })}
                error={errors.crawl_config?.max_concurrent_requests?.message}
              />
            </FormField>
          </div>

          <div className="space-y-4">
            <h4 className="font-medium">Extraction Options</h4>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={crawlConfig.extract_text}
                  onCheckedChange={(checked) => 
                    setValue('crawl_config.extract_text', checked as boolean)
                  }
                />
                <span className="text-sm">Extract Text</span>
              </label>

              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={crawlConfig.extract_links}
                  onCheckedChange={(checked) => 
                    setValue('crawl_config.extract_links', checked as boolean)
                  }
                />
                <span className="text-sm">Extract Links</span>
              </label>

              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={crawlConfig.extract_metadata}
                  onCheckedChange={(checked) => 
                    setValue('crawl_config.extract_metadata', checked as boolean)
                  }
                />
                <span className="text-sm">Extract Metadata</span>
              </label>

              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={crawlConfig.extract_media}
                  onCheckedChange={(checked) => 
                    setValue('crawl_config.extract_media', checked as boolean)
                  }
                />
                <span className="text-sm">Extract Media</span>
              </label>
            </div>
          </div>

          <div className="space-y-4">
            <h4 className="font-medium">Behavior Options</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={crawlConfig.follow_redirects}
                  onCheckedChange={(checked) => 
                    setValue('crawl_config.follow_redirects', checked as boolean)
                  }
                />
                <span className="text-sm">Follow Redirects</span>
              </label>

              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={crawlConfig.respect_robots_txt}
                  onCheckedChange={(checked) => 
                    setValue('crawl_config.respect_robots_txt', checked as boolean)
                  }
                />
                <span className="text-sm">Respect robots.txt</span>
              </label>
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="output_format">
              Output Format <span className="text-red-500">*</span>
            </Label>
            <Select
              value={crawlConfig?.output_format}
              onValueChange={(value) => setValue('crawl_config.output_format', value as OutputFormat)}
            >
              <SelectTrigger className={errors.crawl_config?.output_format ? 'border-red-500' : ''}>
                <SelectValue placeholder="Select output format" />
              </SelectTrigger>
              <SelectContent>
                {OUTPUT_FORMAT_OPTIONS.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {errors.crawl_config?.output_format && (
              <p className="text-sm text-red-500">{errors.crawl_config.output_format.message}</p>
            )}
            <p className="text-sm text-muted-foreground">
              Format for extracted data
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}