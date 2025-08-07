import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { DocIQSettings } from '../DocIQSettings'
import { vi } from 'vitest'

// Mock the API service
vi.mock('@/services/api', () => ({
  apiService: {
    getDocIQSettings: vi.fn(),
    updateDocIQSettings: vi.fn(),
    resetDocIQSettings: vi.fn(),
    testDocIQConnection: vi.fn(),
  }
}))

// Mock sonner toast
vi.mock('sonner', () => ({
  toast: {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
  }
}))

const createTestQueryClient = () => new QueryClient({
  defaultOptions: {
    queries: {
      retry: false,
    },
    mutations: {
      retry: false,
    },
  },
})

const renderWithQueryClient = (component: React.ReactElement) => {
  const queryClient = createTestQueryClient()
  return render(
    <QueryClientProvider client={queryClient}>
      {component}
    </QueryClientProvider>
  )
}

describe('DocIQSettings', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders loading state initially', () => {
    renderWithQueryClient(<DocIQSettings />)
    
    expect(screen.getByText('Loading DocIQ™ settings...')).toBeInTheDocument()
  })

  it('renders all configuration sections', async () => {
    const mockSettings = {
      settings: {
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
    }

    const { apiService } = await import('@/services/api')
    vi.mocked(apiService.getDocIQSettings).mockResolvedValue(mockSettings)

    renderWithQueryClient(<DocIQSettings />)

    await waitFor(() => {
      expect(screen.getByText('DocIQ™ System Status')).toBeInTheDocument()
      expect(screen.getByText('LLM Configuration')).toBeInTheDocument()
      expect(screen.getByText('Processing Configuration')).toBeInTheDocument()
      expect(screen.getByText('Validation Settings')).toBeInTheDocument()
      expect(screen.getByText('Embedding Configuration')).toBeInTheDocument()
      expect(screen.getByText('Q&A Configuration')).toBeInTheDocument()
      expect(screen.getByText('Change Detection')).toBeInTheDocument()
      expect(screen.getByText('ChromaDB Configuration')).toBeInTheDocument()
    })
  })

  it('handles form submission', async () => {
    const mockSettings = {
      settings: {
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
    }

    const { apiService } = await import('@/services/api')
    vi.mocked(apiService.getDocIQSettings).mockResolvedValue(mockSettings)
    vi.mocked(apiService.updateDocIQSettings).mockResolvedValue(mockSettings)

    renderWithQueryClient(<DocIQSettings />)

    await waitFor(() => {
      expect(screen.getByText('Save DocIQ™ Settings')).toBeInTheDocument()
    })

    const saveButton = screen.getByText('Save DocIQ™ Settings')
    fireEvent.click(saveButton)

    await waitFor(() => {
      expect(apiService.updateDocIQSettings).toHaveBeenCalled()
    })
  })

  it('handles connection test', async () => {
    const mockSettings = {
      settings: {
        llm: { provider: 'openai', model: 'gpt-4', temperature: 0.0, max_tokens: 8000, timeout: 300 },
        processing: { max_file_size_mb: 100, max_concurrent_jobs: 5, extraction_timeout: 300, retry_attempts: 3, chunk_size: 1000, chunk_overlap: 200 },
        validation: { strict_validation: true, confidence_threshold: 0.8, enable_cross_validation: true, validation_timeout: 120 },
        embedding: { provider: 'openai', model: 'text-embedding-ada-002', dimension: 1536, batch_size: 100 },
        qa: { similarity_threshold: 0.7, max_results: 10, max_context_length: 4000, enable_follow_ups: true },
        change_detection: { change_threshold: 0.05, enable_trend_analysis: true },
        chromadb: { host: 'localhost', port: 8000, persist_directory: '/app/data/chromadb', collection_prefix: 'dociq', max_batch_size: 1000 },
        enabled: true,
      }
    }

    const mockHealthStatus = {
      overall_status: 'healthy',
      services: [
        { service: 'chromadb', status: 'healthy', response_time_ms: 50 }
      ],
      chromadb_connected: true,
      settings_loaded: true,
      last_updated: new Date().toISOString()
    }

    const { apiService } = await import('@/services/api')
    vi.mocked(apiService.getDocIQSettings).mockResolvedValue(mockSettings)
    vi.mocked(apiService.testDocIQConnection).mockResolvedValue(mockHealthStatus)

    renderWithQueryClient(<DocIQSettings />)

    await waitFor(() => {
      expect(screen.getByText('Test Connection')).toBeInTheDocument()
    })

    const testButton = screen.getByText('Test Connection')
    fireEvent.click(testButton)

    await waitFor(() => {
      expect(apiService.testDocIQConnection).toHaveBeenCalled()
    })
  })
})