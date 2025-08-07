import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { 
  useDocIQSettings, 
  useUpdateDocIQSettings, 
  useResetDocIQSettings, 
  useTestDocIQConnection
} from '@/hooks/useDocIQSettings'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Switch } from '@/components/ui/switch'
import { Button } from '@/components/ui/button'
import { Separator } from '@/components/ui/separator'
import { Badge } from '@/components/ui/badge'
import { 
  Save, 
  RefreshCw, 
  Brain, 
  Settings, 
  Shield, 
  MessageSquare, 
  TrendingUp,
  Database,
  CheckCircle,
  AlertCircle
} from 'lucide-react'

// Zod schemas matching backend Pydantic models
const dociqLLMConfigSchema = z.object({
  provider: z.enum(['openai', 'anthropic', 'gemini']),
  model: z.string().min(1, 'Model is required'),
  temperature: z.number().min(0).max(1),
  max_tokens: z.number().min(1),
  timeout: z.number().min(1),
})

const dociqProcessingConfigSchema = z.object({
  max_file_size_mb: z.number().min(1),
  max_concurrent_jobs: z.number().min(1),
  extraction_timeout: z.number().min(1),
  retry_attempts: z.number().min(0),
  chunk_size: z.number().min(1),
  chunk_overlap: z.number().min(0),
})

const dociqValidationConfigSchema = z.object({
  strict_validation: z.boolean(),
  confidence_threshold: z.number().min(0).max(1),
  enable_cross_validation: z.boolean(),
  validation_timeout: z.number().min(1),
})

const dociqEmbeddingConfigSchema = z.object({
  provider: z.enum(['openai', 'huggingface', 'sentence_transformers']),
  model: z.string().min(1, 'Model is required'),
  dimension: z.number().min(1),
  batch_size: z.number().min(1),
})

const dociqQAConfigSchema = z.object({
  similarity_threshold: z.number().min(0).max(1),
  max_results: z.number().min(1),
  max_context_length: z.number().min(1),
  enable_follow_ups: z.boolean(),
})

const dociqChangeDetectionConfigSchema = z.object({
  change_threshold: z.number().min(0).max(1),
  enable_trend_analysis: z.boolean(),
})

const dociqChromaDBConfigSchema = z.object({
  host: z.string().min(1, 'Host is required'),
  port: z.number().min(1),
  persist_directory: z.string().min(1, 'Directory is required'),
  collection_prefix: z.string().min(1, 'Prefix is required'),
  max_batch_size: z.number().min(1),
})

const dociqSettingsSchema = z.object({
  llm: dociqLLMConfigSchema,
  processing: dociqProcessingConfigSchema,
  validation: dociqValidationConfigSchema,
  embedding: dociqEmbeddingConfigSchema,
  qa: dociqQAConfigSchema,
  change_detection: dociqChangeDetectionConfigSchema,
  chromadb: dociqChromaDBConfigSchema,
  enabled: z.boolean(),
})

type DocIQSettings = z.infer<typeof dociqSettingsSchema>

interface DocIQSettingsProps {
  onSave?: (settings: DocIQSettings) => void
  onReset?: () => void
}

export const DocIQSettings = ({ onSave, onReset }: DocIQSettingsProps) => {
  // React Query hooks
  const { data: settingsData, isLoading: isLoadingSettings, error: settingsError } = useDocIQSettings()
  const updateSettingsMutation = useUpdateDocIQSettings()
  const resetSettingsMutation = useResetDocIQSettings()
  const testConnectionMutation = useTestDocIQConnection()

  // Form configuration with default values
  const form = useForm<DocIQSettings>({
    resolver: zodResolver(dociqSettingsSchema),
    defaultValues: {
      llm: {
        provider: 'openai',
        model: 'gpt-4',
        temperature: 0.0,
        max_tokens: 8000,
        timeout: 300,
      },
      processing: {
        max_file_size_mb: 100,
        max_concurrent_jobs: 5,
        extraction_timeout: 300,
        retry_attempts: 3,
        chunk_size: 1000,
        chunk_overlap: 200,
      },
      validation: {
        strict_validation: true,
        confidence_threshold: 0.8,
        enable_cross_validation: true,
        validation_timeout: 120,
      },
      embedding: {
        provider: 'openai',
        model: 'text-embedding-ada-002',
        dimension: 1536,
        batch_size: 100,
      },
      qa: {
        similarity_threshold: 0.7,
        max_results: 10,
        max_context_length: 4000,
        enable_follow_ups: true,
      },
      change_detection: {
        change_threshold: 0.05,
        enable_trend_analysis: true,
      },
      chromadb: {
        host: 'localhost',
        port: 8000,
        persist_directory: '/app/data/chromadb',
        collection_prefix: 'dociq',
        max_batch_size: 1000,
      },
      enabled: true,
    }
  })

  // Update form when settings data is loaded
  useEffect(() => {
    if (settingsData?.settings) {
      form.reset(settingsData.settings)
    }
  }, [settingsData, form])

  const handleSave = async (data: DocIQSettings) => {
    try {
      await updateSettingsMutation.mutateAsync(data)
      onSave?.(data)
    } catch (error) {
      // Error handling is done in the mutation hook
      console.error('Failed to save settings:', error)
    }
  }

  const handleReset = async () => {
    try {
      await resetSettingsMutation.mutateAsync()
      onReset?.()
    } catch (error) {
      // Error handling is done in the mutation hook
      console.error('Failed to reset settings:', error)
    }
  }

  const testConnection = () => {
    testConnectionMutation.mutate()
  }

  // Determine connection status from test mutation
  const getConnectionStatus = () => {
    if (testConnectionMutation.isPending) return 'checking'
    if (testConnectionMutation.isSuccess) {
      const result = testConnectionMutation.data
      return result?.overall_status === 'healthy' ? 'connected' : 'disconnected'
    }
    return 'disconnected'
  }

  const connectionStatus = getConnectionStatus()
  const isLoading = updateSettingsMutation.isPending || resetSettingsMutation.isPending

  const getModelOptions = (provider: string) => {
    switch (provider) {
      case 'openai':
        return ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo']
      case 'anthropic':
        return ['claude-3-sonnet', 'claude-3-haiku', 'claude-2']
      case 'gemini':
        return ['gemini-pro', 'gemini-pro-vision']
      default:
        return []
    }
  }

  const getEmbeddingModelOptions = (provider: string) => {
    switch (provider) {
      case 'openai':
        return ['text-embedding-ada-002', 'text-embedding-3-small', 'text-embedding-3-large']
      case 'huggingface':
        return ['sentence-transformers/all-MiniLM-L6-v2', 'sentence-transformers/all-mpnet-base-v2']
      case 'sentence_transformers':
        return ['all-MiniLM-L6-v2', 'all-mpnet-base-v2', 'multi-qa-MiniLM-L6-cos-v1']
      default:
        return []
    }
  }

  // Show loading state while fetching settings
  if (isLoadingSettings) {
    return (
      <div className="space-y-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-center">
              <div className="flex items-center gap-2">
                <RefreshCw className="h-4 w-4 animate-spin" />
                <span>Loading DocIQ™ settings...</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  // Show error state if settings failed to load
  if (settingsError) {
    return (
      <div className="space-y-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-center text-red-500">
              <div className="flex items-center gap-2">
                <AlertCircle className="h-4 w-4" />
                <span>Failed to load DocIQ™ settings</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* System Status */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              DocIQ™ System Status
            </CardTitle>
            <div className="flex items-center gap-2">
              <Badge variant={connectionStatus === 'connected' ? 'default' : 'secondary'}>
                {connectionStatus === 'connected' && <CheckCircle className="h-3 w-3 mr-1" />}
                {connectionStatus === 'disconnected' && <AlertCircle className="h-3 w-3 mr-1" />}
                {connectionStatus === 'checking' ? 'Checking...' : connectionStatus}
              </Badge>
              <Button 
                variant="outline" 
                size="sm" 
                onClick={testConnection} 
                disabled={testConnectionMutation.isPending}
              >
                {testConnectionMutation.isPending ? 'Testing...' : 'Test Connection'}
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div className="space-y-0.5">
              <Label>Enable DocIQ™</Label>
              <p className="text-sm text-muted-foreground">
                Enable or disable the DocIQ™ financial document processing module
              </p>
            </div>
            <Switch
              checked={form.watch('enabled')}
              onCheckedChange={(checked) => form.setValue('enabled', checked)}
            />
          </div>
        </CardContent>
      </Card>

      <form onSubmit={form.handleSubmit(handleSave)} className="space-y-6">
        {/* LLM Configuration */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Brain className="h-5 w-5" />
              LLM Configuration
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="llm-provider">LLM Provider</Label>
                <Select 
                  value={form.watch('llm.provider')} 
                  onValueChange={(value) => {
                    form.setValue('llm.provider', value as 'openai' | 'anthropic' | 'gemini')
                    // Reset model when provider changes
                    const models = getModelOptions(value)
                    if (models.length > 0) {
                      form.setValue('llm.model', models[0])
                    }
                  }}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select provider" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="openai">OpenAI</SelectItem>
                    <SelectItem value="anthropic">Anthropic</SelectItem>
                    <SelectItem value="gemini">Google Gemini</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="llm-model">Model</Label>
                <Select 
                  value={form.watch('llm.model')} 
                  onValueChange={(value) => form.setValue('llm.model', value)}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select model" />
                  </SelectTrigger>
                  <SelectContent>
                    {getModelOptions(form.watch('llm.provider')).map((model) => (
                      <SelectItem key={model} value={model}>{model}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            
            <div className="grid grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label htmlFor="temperature">Temperature</Label>
                <Input 
                  id="temperature" 
                  type="number" 
                  min="0" 
                  max="1" 
                  step="0.1" 
                  {...form.register('llm.temperature', { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="max-tokens">Max Tokens</Label>
                <Input 
                  id="max-tokens" 
                  type="number" 
                  {...form.register('llm.max_tokens', { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="llm-timeout">Timeout (seconds)</Label>
                <Input 
                  id="llm-timeout" 
                  type="number" 
                  {...form.register('llm.timeout', { valueAsNumber: true })}
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Processing Configuration */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Settings className="h-5 w-5" />
              Processing Configuration
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="max-file-size">Max File Size (MB)</Label>
                <Input 
                  id="max-file-size" 
                  type="number" 
                  {...form.register('processing.max_file_size_mb', { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="concurrent-jobs">Max Concurrent Jobs</Label>
                <Input 
                  id="concurrent-jobs" 
                  type="number" 
                  {...form.register('processing.max_concurrent_jobs', { valueAsNumber: true })}
                />
              </div>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="extraction-timeout">Extraction Timeout (seconds)</Label>
                <Input 
                  id="extraction-timeout" 
                  type="number" 
                  {...form.register('processing.extraction_timeout', { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="retry-attempts">Retry Attempts</Label>
                <Input 
                  id="retry-attempts" 
                  type="number" 
                  {...form.register('processing.retry_attempts', { valueAsNumber: true })}
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="chunk-size">Chunk Size</Label>
                <Input 
                  id="chunk-size" 
                  type="number" 
                  {...form.register('processing.chunk_size', { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="chunk-overlap">Chunk Overlap</Label>
                <Input 
                  id="chunk-overlap" 
                  type="number" 
                  {...form.register('processing.chunk_overlap', { valueAsNumber: true })}
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Validation Settings */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              Validation Settings
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Strict Validation</Label>
                <p className="text-sm text-muted-foreground">
                  Enable strict Pydantic schema validation to prevent LLM hallucination
                </p>
              </div>
              <Switch
                checked={form.watch('validation.strict_validation')}
                onCheckedChange={(checked) => form.setValue('validation.strict_validation', checked)}
              />
            </div>
            
            <Separator />
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="confidence-threshold">Confidence Threshold</Label>
                <Input 
                  id="confidence-threshold" 
                  type="number" 
                  min="0" 
                  max="1" 
                  step="0.1" 
                  {...form.register('validation.confidence_threshold', { valueAsNumber: true })}
                />
                <p className="text-xs text-muted-foreground">
                  Minimum confidence score for extracted data (0.0 - 1.0)
                </p>
              </div>
              <div className="space-y-2">
                <Label htmlFor="validation-timeout">Validation Timeout (seconds)</Label>
                <Input 
                  id="validation-timeout" 
                  type="number" 
                  {...form.register('validation.validation_timeout', { valueAsNumber: true })}
                />
              </div>
            </div>
            
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Cross Validation</Label>
                <p className="text-sm text-muted-foreground">
                  Enable cross-statement validation for financial data consistency
                </p>
              </div>
              <Switch
                checked={form.watch('validation.enable_cross_validation')}
                onCheckedChange={(checked) => form.setValue('validation.enable_cross_validation', checked)}
              />
            </div>
          </CardContent>
        </Card>

        {/* Embedding Configuration */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              Embedding Configuration
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="embedding-provider">Embedding Provider</Label>
                <Select 
                  value={form.watch('embedding.provider')} 
                  onValueChange={(value) => {
                    form.setValue('embedding.provider', value as 'openai' | 'huggingface' | 'sentence_transformers')
                    // Reset model when provider changes
                    const models = getEmbeddingModelOptions(value)
                    if (models.length > 0) {
                      form.setValue('embedding.model', models[0])
                    }
                  }}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select provider" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="openai">OpenAI</SelectItem>
                    <SelectItem value="huggingface">Hugging Face</SelectItem>
                    <SelectItem value="sentence_transformers">Sentence Transformers</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="embedding-model">Embedding Model</Label>
                <Select 
                  value={form.watch('embedding.model')} 
                  onValueChange={(value) => form.setValue('embedding.model', value)}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select model" />
                  </SelectTrigger>
                  <SelectContent>
                    {getEmbeddingModelOptions(form.watch('embedding.provider')).map((model) => (
                      <SelectItem key={model} value={model}>{model}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="embedding-dimension">Dimension</Label>
                <Input 
                  id="embedding-dimension" 
                  type="number" 
                  {...form.register('embedding.dimension', { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="embedding-batch-size">Batch Size</Label>
                <Input 
                  id="embedding-batch-size" 
                  type="number" 
                  {...form.register('embedding.batch_size', { valueAsNumber: true })}
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Q&A Configuration */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <MessageSquare className="h-5 w-5" />
              Q&A Configuration
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="similarity-threshold">Similarity Threshold</Label>
                <Input 
                  id="similarity-threshold" 
                  type="number" 
                  min="0" 
                  max="1" 
                  step="0.1" 
                  {...form.register('qa.similarity_threshold', { valueAsNumber: true })}
                />
                <p className="text-xs text-muted-foreground">
                  Minimum similarity score for relevant content (0.0 - 1.0)
                </p>
              </div>
              <div className="space-y-2">
                <Label htmlFor="max-results">Max Results</Label>
                <Input 
                  id="max-results" 
                  type="number" 
                  {...form.register('qa.max_results', { valueAsNumber: true })}
                />
                <p className="text-xs text-muted-foreground">
                  Maximum number of search results to return
                </p>
              </div>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="max-context-length">Max Context Length</Label>
              <Input 
                id="max-context-length" 
                type="number" 
                {...form.register('qa.max_context_length', { valueAsNumber: true })}
              />
              <p className="text-xs text-muted-foreground">
                Maximum context length for Q&A responses
              </p>
            </div>
            
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Enable Follow-up Questions</Label>
                <p className="text-sm text-muted-foreground">
                  Suggest follow-up questions in Q&A responses
                </p>
              </div>
              <Switch
                checked={form.watch('qa.enable_follow_ups')}
                onCheckedChange={(checked) => form.setValue('qa.enable_follow_ups', checked)}
              />
            </div>
          </CardContent>
        </Card>

        {/* Change Detection */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5" />
              Change Detection
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="change-threshold">Change Threshold (%)</Label>
              <Input 
                id="change-threshold" 
                type="number" 
                min="0" 
                max="100" 
                step="1" 
                value={form.watch('change_detection.change_threshold') * 100}
                onChange={(e) => form.setValue('change_detection.change_threshold', parseFloat(e.target.value) / 100)}
              />
              <p className="text-xs text-muted-foreground">
                Minimum percentage change to flag as significant
              </p>
            </div>
            
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Enable Trend Analysis</Label>
                <p className="text-sm text-muted-foreground">
                  Analyze trends in financial changes over time
                </p>
              </div>
              <Switch
                checked={form.watch('change_detection.enable_trend_analysis')}
                onCheckedChange={(checked) => form.setValue('change_detection.enable_trend_analysis', checked)}
              />
            </div>
          </CardContent>
        </Card>

        {/* ChromaDB Configuration */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              ChromaDB Configuration
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="chromadb-host">Host</Label>
                <Input 
                  id="chromadb-host" 
                  {...form.register('chromadb.host')}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="chromadb-port">Port</Label>
                <Input 
                  id="chromadb-port" 
                  type="number" 
                  {...form.register('chromadb.port', { valueAsNumber: true })}
                />
              </div>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="persist-directory">Persist Directory</Label>
              <Input 
                id="persist-directory" 
                {...form.register('chromadb.persist_directory')}
              />
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="collection-prefix">Collection Prefix</Label>
                <Input 
                  id="collection-prefix" 
                  {...form.register('chromadb.collection_prefix')}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="max-batch-size">Max Batch Size</Label>
                <Input 
                  id="max-batch-size" 
                  type="number" 
                  {...form.register('chromadb.max_batch_size', { valueAsNumber: true })}
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Save Button */}
        <div className="flex justify-end gap-2">
          <Button 
            type="button" 
            variant="outline" 
            onClick={handleReset}
            disabled={resetSettingsMutation.isPending}
            className="flex items-center gap-2"
          >
            <RefreshCw className="h-4 w-4" />
            {resetSettingsMutation.isPending ? 'Resetting...' : 'Reset to Defaults'}
          </Button>
          <Button 
            type="submit" 
            disabled={isLoading || isLoadingSettings}
            className="flex items-center gap-2"
          >
            <Save className="h-4 w-4" />
            {isLoading ? 'Saving...' : 'Save DocIQ™ Settings'}
          </Button>
        </div>
      </form>
    </div>
  )
}