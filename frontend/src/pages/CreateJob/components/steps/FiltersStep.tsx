import { useState } from 'react'

import { FormField } from '@/components/forms/FormField'
import { Input } from '@/components/ui/input'
import { COMMON_MIME_TYPES } from '@/types/job'
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '@/components/ui/select'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Textarea } from '@/components/ui/textarea'

import type { OutputSchemaField } from '@/types/job'
import type { UseFormReturn } from 'react-hook-form'

// Define the strict form type for Create Job
export interface CreateJobFormValues {
  filter_chain: {
    url_pattern?: {
      enabled?: boolean
      include_patterns?: string[]
      exclude_patterns?: string[]

      case_sensitive?: boolean
    }
    domain?: {
      enabled?: boolean
      include_domains?: string[]
      exclude_domains?: string[]
      block_social_media?: boolean
      block_advertising?: boolean
    }
    content_type?: {
      enabled?: boolean
      max_size_mb?: number
      mime_types?: string[]
    }
    content_relevance?: {
      enabled?: boolean
      query_text?: string
      keywords?: string[]
      priority_keywords?: string[]
      min_similarity_score?: number
      keyword_weight?: number
    }
    output_schema?: {
      enabled?: boolean
      format?: 'json' | 'csv' | 'xml'
      fields?: OutputSchemaField[]
    }
  }
}

interface FiltersStepProps {
  form: UseFormReturn<CreateJobFormValues>
}





export function FiltersStep({ form }: FiltersStepProps) {
  const { register, watch, setValue } = form
  const [newIncludePattern, setNewIncludePattern] = useState('')
  const [newExcludePattern, setNewExcludePattern] = useState('')
  const [newIncludeDomain, setNewIncludeDomain] = useState('')
  const [newExcludeDomain, setNewExcludeDomain] = useState('')
  const [newKeyword, setNewKeyword] = useState('')
  const [newPriorityKeyword, setNewPriorityKeyword] = useState('')

  const filterChain = watch('filter_chain') || {}

  // Get current filter values
  const includePatterns = filterChain.url_pattern?.include_patterns || []
  const excludePatterns = filterChain.url_pattern?.exclude_patterns || []
  const includeDomains = filterChain.domain?.include_domains || []
  const excludeDomains = filterChain.domain?.exclude_domains || []
  const keywords = filterChain.content_relevance?.keywords || []
  const priorityKeywords = filterChain.content_relevance?.priority_keywords || []

  const handleAddPattern = (type: 'include' | 'exclude') => {
    const value = type === 'include' ? newIncludePattern : newExcludePattern
    const setter = type === 'include' ? setNewIncludePattern : setNewExcludePattern
    const currentPatterns = type === 'include' ? includePatterns : excludePatterns
    const fieldName = type === 'include' ? 'filter_chain.url_pattern.include_patterns' : 'filter_chain.url_pattern.exclude_patterns'

    if (value.trim()) {
      setValue(fieldName as any, [...currentPatterns, value.trim()])
      setter('')
    }
  }

  const handleRemovePattern = (type: 'include' | 'exclude', index: number) => {
    const currentPatterns = type === 'include' ? includePatterns : excludePatterns
    const fieldName = type === 'include' ? 'filter_chain.url_pattern.include_patterns' : 'filter_chain.url_pattern.exclude_patterns'
    const newPatterns = currentPatterns.filter((_: unknown, i: number) => i !== index)
    setValue(fieldName as any, newPatterns)
  }

  const handleAddDomain = (type: 'include' | 'exclude') => {
    const value = type === 'include' ? newIncludeDomain : newExcludeDomain
    const setter = type === 'include' ? setNewIncludeDomain : setNewExcludeDomain
    const currentDomains = type === 'include' ? includeDomains : excludeDomains
    const fieldName = type === 'include' ? 'filter_chain.domain.include_domains' : 'filter_chain.domain.exclude_domains'

    if (value.trim()) {
      setValue(fieldName as any, [...currentDomains, value.trim()])
      setter('')
    }
  }

  const handleRemoveDomain = (type: 'include' | 'exclude', index: number) => {
    const currentDomains = type === 'include' ? includeDomains : excludeDomains
    const fieldName = type === 'include' ? 'filter_chain.domain.include_domains' : 'filter_chain.domain.exclude_domains'
    const newDomains = currentDomains.filter((_: unknown, i: number) => i !== index)
    setValue(fieldName as any, newDomains)
  }

  const handleAddKeyword = (type: 'normal' | 'priority') => {
    const value = type === 'normal' ? newKeyword : newPriorityKeyword
    const setter = type === 'normal' ? setNewKeyword : setNewPriorityKeyword
    const currentKeywords = type === 'normal' ? keywords : priorityKeywords
    const fieldName = type === 'normal' ? 'filter_chain.content_relevance.keywords' : 'filter_chain.content_relevance.priority_keywords'

    if (value.trim()) {
      setValue(fieldName as any, [...currentKeywords, value.trim()])
      setter('')
    }
  }

  const handleRemoveKeyword = (type: 'normal' | 'priority', index: number) => {
    const currentKeywords = type === 'normal' ? keywords : priorityKeywords
    const fieldName = type === 'normal' ? 'filter_chain.content_relevance.keywords' : 'filter_chain.content_relevance.priority_keywords'
    const newKeywords = currentKeywords.filter((_: unknown, i: number) => i !== index)
    setValue(fieldName as unknown, newKeywords)
  }

  return (
    <div className="space-y-6">
      {/* URL Pattern Filter */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>URL Pattern Filter</CardTitle>
              <p className="text-sm text-muted-foreground">
                Filter URLs based on patterns
              </p>
            </div>
            <Checkbox
              checked={filterChain.url_pattern?.enabled ?? true}
              onCheckedChange={(checked) => 
                setValue('filter_chain.url_pattern.enabled', Boolean(checked))
              }
            />
          </div>
        </CardHeader>
        {filterChain.url_pattern?.enabled !== false && (
          <CardContent className="space-y-4">

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <label className="text-sm font-medium">Include Patterns</label>
                <div className="flex gap-2">
                  <Input
                    value={newIncludePattern}
                    onChange={(e) => setNewIncludePattern(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault()
                        handleAddPattern('include')
                      }
                    }}
                    placeholder="e.g., */reports/*"
                    className="flex-1"
                  />
                  <Button type="button" onClick={() => handleAddPattern('include')}>
                    Add
                  </Button>
                </div>
                {includePatterns.map((pattern: string, index: number) => (
                  <div key={index} className="flex items-center gap-2 p-2 border rounded">
                    <span className="flex-1 text-sm">{pattern}</span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleRemovePattern('include', index)}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Exclude Patterns</label>
                <div className="flex gap-2">
                  <Input
                    value={newExcludePattern}
                    onChange={(e) => setNewExcludePattern(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault()
                        handleAddPattern('exclude')
                      }
                    }}
                    placeholder="e.g., */admin/*"
                    className="flex-1"
                  />
                  <Button type="button" onClick={() => handleAddPattern('exclude')}>
                    Add
                  </Button>
                </div>
                {excludePatterns.map((pattern: string, index: number) => (
                  <div key={index} className="flex items-center gap-2 p-2 border rounded">
                    <span className="flex-1 text-sm">{pattern}</span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleRemovePattern('exclude', index)}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>
            </div>

            <label className="flex items-center space-x-2">
              <Checkbox
                checked={filterChain.url_pattern?.case_sensitive ?? false}
                onCheckedChange={(checked) => 
                  setValue('filter_chain.url_pattern.case_sensitive', checked === true)
                }
              />
              <span className="text-sm">Case Sensitive</span>
            </label>
          </CardContent>
        )}
      </Card>

      {/* Domain Filter */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Domain Filter</CardTitle>
              <p className="text-sm text-muted-foreground">
                Control which domains to include or exclude
              </p>
            </div>
            <Checkbox
              checked={filterChain.domain?.enabled ?? true}
              onCheckedChange={(checked) => 
                setValue('filter_chain.domain.enabled', Boolean(checked))
              }
            />
          </div>
        </CardHeader>
        {filterChain.domain?.enabled !== false && (
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <label className="text-sm font-medium">Include Domains</label>
                <div className="flex gap-2">
                  <Input
                    value={newIncludeDomain}
                    onChange={(e) => setNewIncludeDomain(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault()
                        handleAddDomain('include')
                      }
                    }}
                    placeholder="e.g., example.com"
                    className="flex-1"
                  />
                  <Button type="button" onClick={() => handleAddDomain('include')}>
                    Add
                  </Button>
                </div>
                {includeDomains.map((domain: string, index: number) => (
                  <div key={index} className="flex items-center gap-2 p-2 border rounded">
                    <span className="flex-1 text-sm">{domain}</span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleRemoveDomain('include', index)}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Exclude Domains</label>
                <div className="flex gap-2">
                  <Input
                    value={newExcludeDomain}
                    onChange={(e) => setNewExcludeDomain(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault()
                        handleAddDomain('exclude')
                      }
                    }}
                    placeholder="e.g., spam.com"
                    className="flex-1"
                  />
                  <Button type="button" onClick={() => handleAddDomain('exclude')}>
                    Add
                  </Button>
                </div>
                {excludeDomains.map((domain: string, index: number) => (
                  <div key={index} className="flex items-center gap-2 p-2 border rounded">
                    <span className="flex-1 text-sm">{domain}</span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleRemoveDomain('exclude', index)}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>
            </div>

            <div className="space-y-2">
              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={!!filterChain.domain?.block_social_media}
                  onCheckedChange={(checked) => 
                    setValue('filter_chain.domain.block_social_media' as const, Boolean(checked))
                  }
                />
                <span className="text-sm">Block Social Media Domains</span>
              </label>

              <label className="flex items-center space-x-2">
                <Checkbox
                  checked={!!filterChain.domain?.block_advertising}
                  onCheckedChange={(checked) => 
                    setValue('filter_chain.domain.block_advertising' as const, Boolean(checked))
                  }
                />
                <span className="text-sm">Block Advertising Domains</span>
              </label>
            </div>
          </CardContent>
        )}
      </Card>

      {/* Content Type Filter */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Content Type Filter</CardTitle>
              <p className="text-sm text-muted-foreground">
                Filter content based on MIME types and file sizes
              </p>
            </div>
            <Checkbox
              checked={filterChain.content_type?.enabled ?? true}
              onCheckedChange={(checked) => 
                setValue('filter_chain.content_type.enabled', Boolean(checked))
              }
            />
          </div>
        </CardHeader>
        {filterChain.content_type?.enabled !== false && (
          <CardContent className="space-y-4">
            <FormField
              label="Max File Size (MB)"
              description="Maximum file size to download"
            >
              <Input
                type="number"
                min="0.1"
                max="500"
                step="0.1"
                {...register('filter_chain.content_type.max_size_mb' as const, { valueAsNumber: true })}
              />
            </FormField>

            {/* MIME Type Multi-select */}
            <div className="space-y-2">
              <label className="text-sm font-medium">MIME Types</label>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {Object.entries(COMMON_MIME_TYPES).map(([mime, label]) => (
                  <label key={mime} className="flex items-center space-x-2">
                    <Checkbox
                      checked={!!filterChain.content_type?.mime_types?.includes(mime)}
                      onCheckedChange={(checked) => {
                        const prev = filterChain.content_type?.mime_types ?? [];
                        const next = checked
                          ? [...prev, mime]
                          : prev.filter((m: string) => m !== mime);
                        setValue('filter_chain.content_type.mime_types' as const, next);
                      }}
                    />
                    <span className="text-sm">{label}</span>
                  </label>
                ))}
              </div>
              <p className="text-xs text-muted-foreground">Select allowed MIME types for downloaded files</p>
            </div>
          </CardContent>
        )}
      </Card>

      {/* Output Schema for Structured Data Extraction */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Output Schema</CardTitle>
              <p className="text-sm text-muted-foreground">
                Define the structure of extracted data (optional)
              </p>
            </div>
            <Checkbox
              checked={filterChain.output_schema?.enabled ?? false}
              onCheckedChange={(checked) => setValue('filter_chain.output_schema.enabled', Boolean(checked))}
            />
          </div>
        </CardHeader>
        {filterChain.output_schema?.enabled && (
          <CardContent className="space-y-4">
            <FormField
              label="Format"
              description="Select output format for structured data"
            >
              <Select
                value={filterChain.output_schema?.format ?? undefined}
                onValueChange={(value) => setValue('filter_chain.output_schema.format' as const, value as 'json' | 'csv' | 'xml')}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select format" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="json">JSON</SelectItem>
                  <SelectItem value="csv">CSV</SelectItem>
                  <SelectItem value="xml">XML</SelectItem>
                </SelectContent>
              </Select>
            </FormField>

            {/* Output Schema Fields Table */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium">Fields</label>
                <Button
                  type="button"
                  size="sm"
                  onClick={() => {
                    const prev = filterChain.output_schema?.fields ?? [];
                    setValue('filter_chain.output_schema.fields' as const, [
                      ...prev,
                      { name: '', type: 'string', description: '', required: false, example: '' },
                    ]);
                  }}
                >
                  Add Field
                </Button>
              </div>
              <div className="space-y-2">
                {(filterChain.output_schema?.fields ?? []).map((field: OutputSchemaField, idx: number) => (
                  <div key={idx} className="p-2 border rounded grid grid-cols-1 md:grid-cols-6 gap-2 items-center">
                    <Input
                      placeholder="Name"
                      value={field.name}
                      onChange={e => {
                        const fields = [...(filterChain.output_schema?.fields ?? [])];
                        fields[idx].name = e.target.value;
                        setValue('filter_chain.output_schema.fields' as const, fields as OutputSchemaField[]);
                      }}
                    />
                    <Select
                      value={field.type}
                      onValueChange={value => {
                        const fields = [...(filterChain.output_schema?.fields ?? [])];
                        fields[idx].type = value as OutputSchemaField['type'];
                        setValue('filter_chain.output_schema.fields', fields as OutputSchemaField[]);
                      }}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Type" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="string">String</SelectItem>
                        <SelectItem value="number">Number</SelectItem>
                        <SelectItem value="boolean">Boolean</SelectItem>
                        <SelectItem value="date">Date</SelectItem>
                        <SelectItem value="array">Array</SelectItem>
                        <SelectItem value="object">Object</SelectItem>
                      </SelectContent>
                    </Select>
                    <Input
                      placeholder="Description"
                      value={field.description}
                      onChange={e => {
                        const fields = [...(filterChain.output_schema?.fields ?? [])];
                        fields[idx].description = e.target.value;
                        setValue('filter_chain.output_schema.fields' as const, fields as OutputSchemaField[]);
                      }}
                    />
                    <Input
                      placeholder="Example"
                      value={field.example || ''}
                      onChange={e => {
                        const fields = [...(filterChain.output_schema?.fields ?? [])];
                        fields[idx].example = e.target.value;
                        setValue('filter_chain.output_schema.fields' as const, fields as OutputSchemaField[]);
                      }}
                    />
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        checked={!!field.required}
                        onCheckedChange={checked => {
                          const fields = [...(filterChain.output_schema?.fields ?? [])];
                          fields[idx].required = Boolean(checked);
                          setValue('filter_chain.output_schema.fields', fields as OutputSchemaField[]);
                        }}
                      />
                      <span className="text-xs">Required</span>
                    </div>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        const fields = [...(filterChain.output_schema?.fields ?? [])];
                        fields.splice(idx, 1);
                        setValue('filter_chain.output_schema.fields' as const, fields as OutputSchemaField[]);
                      }}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          </CardContent>
        )}
      </Card>

      {/* Content Relevance Filter */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Content Relevance Filter</CardTitle>
              <p className="text-sm text-muted-foreground">
                Filter content based on keywords and semantic similarity
              </p>
            </div>
            <Checkbox
              checked={filterChain.content_relevance?.enabled ?? false}
              onCheckedChange={(checked) => 
                setValue('filter_chain.content_relevance.enabled', Boolean(checked))
              }
            />
          </div>
        </CardHeader>
        {filterChain.content_relevance?.enabled && (
          <CardContent className="space-y-4">
            <FormField
              label="Query Text"
              description="Describe what kind of content you're looking for"
            >
              <Textarea
                {...register('filter_chain.content_relevance.query_text' as const)}
                placeholder="e.g., Financial reports and earnings statements"
                rows={2}
              />
            </FormField>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <label className="text-sm font-medium">Keywords</label>
                <div className="flex gap-2">
                  <Input
                    value={newKeyword}
                    onChange={(e) => setNewKeyword(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault()
                        handleAddKeyword('normal')
                      }
                    }}
                    placeholder="e.g., revenue"
                    className="flex-1"
                  />
                  <Button type="button" onClick={() => handleAddKeyword('normal')}>
                    Add
                  </Button>
                </div>
                {keywords.map((keyword: string, index: number) => (
                  <div key={index} className="flex items-center gap-2 p-2 border rounded">
                    <span className="flex-1 text-sm">{keyword}</span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleRemoveKeyword('normal', index)}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Priority Keywords</label>
                <div className="flex gap-2">
                  <Input
                    value={newPriorityKeyword}
                    onChange={(e) => setNewPriorityKeyword(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault()
                        handleAddKeyword('priority')
                      }
                    }}
                    placeholder="e.g., quarterly"
                    className="flex-1"
                  />
                  <Button type="button" onClick={() => handleAddKeyword('priority')}>
                    Add
                  </Button>
                </div>
                {priorityKeywords.map((keyword: string, index: number) => (
                  <div key={index} className="flex items-center gap-2 p-2 border rounded">
                    <span className="flex-1 text-sm">{keyword}</span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleRemoveKeyword('priority', index)}
                    >
                      Remove
                    </Button>
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <FormField
                label="Minimum Similarity Score"
                description="Minimum similarity score (0-1)"
              >
                <Input
                  type="number"
                  min="0"
                  max="1"
                  step="0.1"
                  {...register('filter_chain.content_relevance.min_similarity_score' as const, { valueAsNumber: true })}
                />
              </FormField>

              <FormField
                label="Keyword Weight"
                description="Weight for keyword matching (0-1)"
              >
                <Input
                  type="number"
                  min="0"
                  max="1"
                  step="0.1"
                  {...register('filter_chain.content_relevance.keyword_weight' as const, { valueAsNumber: true })}
                />
              </FormField>
            </div>

            
          </CardContent>
        )}
      </Card>
    </div>
  )
}