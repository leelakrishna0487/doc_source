import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router-dom'
import Dashboard from '../Dashboard'

// Mock the hooks
vi.mock('@/hooks/useJobs', () => ({
  useJobs: vi.fn(() => ({
    data: [],
    isLoading: false,
    error: null,
    refetch: vi.fn()
  })),
  useJobStats: vi.fn(() => ({
    total: 0,
    running: 0,
    completed: 0,
    failed: 0,
    pending: 0
  }))
}))

vi.mock('@/hooks/useWebSocket', () => ({
  useWebSocketConnection: vi.fn(() => ({
    isConnected: false
  }))
}))

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  })

  return ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        {children}
      </BrowserRouter>
    </QueryClientProvider>
  )
}

describe('Dashboard', () => {
  it('renders dashboard title and description', () => {
    render(<Dashboard />, { wrapper: createWrapper() })
    
    expect(screen.getByRole('heading', { name: 'Dashboard', level: 1 })).toBeInTheDocument()
    expect(screen.getByText('Monitor and manage your crawling jobs')).toBeInTheDocument()
  })

  it('renders metric cards', () => {
    render(<Dashboard />, { wrapper: createWrapper() })
    
    expect(screen.getByText('Total Jobs')).toBeInTheDocument()
    expect(screen.getByText('Running Jobs')).toBeInTheDocument()
    expect(screen.getByText('Completed Jobs')).toBeInTheDocument()
    expect(screen.getByText('Failed Jobs')).toBeInTheDocument()
  })

  it('renders create job button', () => {
    render(<Dashboard />, { wrapper: createWrapper() })
    
    expect(screen.getByRole('button', { name: 'Create Job' })).toBeInTheDocument()
  })

  it('renders jobs section', () => {
    render(<Dashboard />, { wrapper: createWrapper() })
    
    expect(screen.getByText('Jobs')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('Search jobs...')).toBeInTheDocument()
  })

  it('renders system status section', () => {
    render(<Dashboard />, { wrapper: createWrapper() })
    
    expect(screen.getByText('System Status')).toBeInTheDocument()
    expect(screen.getByText('Frontend')).toBeInTheDocument()
    expect(screen.getByText('Backend API')).toBeInTheDocument()
    expect(screen.getByText('WebSocket')).toBeInTheDocument()
  })

  it('shows no jobs message when no jobs are available', () => {
    render(<Dashboard />, { wrapper: createWrapper() })
    
    expect(screen.getByText('No jobs found')).toBeInTheDocument()
    expect(screen.getByText('Create Your First Job')).toBeInTheDocument()
  })
})