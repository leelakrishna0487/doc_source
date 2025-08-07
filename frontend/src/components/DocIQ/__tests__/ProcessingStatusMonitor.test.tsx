/**
 * Unit tests for DocIQ™ Processing Status Monitor Component
 * Tests real-time status updates, progress tracking, and WebSocket integration
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';

import { ProcessingStatusMonitor } from '../ProcessingStatusMonitor';

// Mock WebSocket
const mockWebSocket = {
  send: vi.fn(),
  close: vi.fn(),
  addEventListener: vi.fn(),
  removeEventListener: vi.fn(),
  readyState: WebSocket.OPEN
};

// Mock processing jobs
const mockJobs = [
  {
    id: 'job-001',
    documentId: 'doc-001',
    documentName: 'Annual Report 2023.pdf',
    status: 'processing',
    progress: 65,
    currentStep: 'financial_extraction',
    startTime: '2024-01-15T10:30:00Z',
    estimatedCompletion: '2024-01-15T10:35:00Z',
    steps: [
      { name: 'document_parsing', status: 'completed', progress: 100, duration: 15 },
      { name: 'financial_extraction', status: 'in_progress', progress: 65, duration: null },
      { name: 'validation', status: 'pending', progress: 0, duration: null },
      { name: 'embedding_generation', status: 'pending', progress: 0, duration: null }
    ],
    metrics: {
      processingTime: 120,
      memoryUsage: 256,
      cpuUsage: 45
    }
  },
  {
    id: 'job-002',
    documentId: 'doc-002',
    documentName: 'Q1 Report 2024.pdf',
    status: 'completed',
    progress: 100,
    currentStep: 'completed',
    startTime: '2024-01-15T09:00:00Z',
    completionTime: '2024-01-15T09:05:00Z',
    steps: [
      { name: 'document_parsing', status: 'completed', progress: 100, duration: 12 },
      { name: 'financial_extraction', status: 'completed', progress: 100, duration: 180 },
      { name: 'validation', status: 'completed', progress: 100, duration: 30 },
      { name: 'embedding_generation', status: 'completed', progress: 100, duration: 45 }
    ],
    results: {
      extractionConfidence: 0.94,
      validationPassed: true,
      statementsExtracted: ['balance_sheet', 'income_statement', 'cash_flow']
    },
    metrics: {
      processingTime: 267,
      memoryUsage: 312,
      cpuUsage: 38
    }
  },
  {
    id: 'job-003',
    documentId: 'doc-003',
    documentName: 'Financial Statements 2022.docx',
    status: 'failed',
    progress: 25,
    currentStep: 'financial_extraction',
    startTime: '2024-01-15T08:00:00Z',
    failureTime: '2024-01-15T08:02:00Z',
    steps: [
      { name: 'document_parsing', status: 'completed', progress: 100, duration: 18 },
      { name: 'financial_extraction', status: 'failed', progress: 25, duration: null },
      { name: 'validation', status: 'pending', progress: 0, duration: null },
      { name: 'embedding_generation', status: 'pending', progress: 0, duration: null }
    ],
    error: {
      type: 'extraction_error',
      message: 'Unable to extract financial statements from document',
      details: 'Document format not supported for financial extraction'
    },
    metrics: {
      processingTime: 120,
      memoryUsage: 128,
      cpuUsage: 25
    }
  }
];

const mockSystemMetrics = {
  activeJobs: 2,
  queuedJobs: 1,
  completedJobs: 15,
  failedJobs: 2,
  averageProcessingTime: 180,
  systemLoad: 0.65,
  memoryUsage: 0.72,
  diskUsage: 0.45
};

describe('ProcessingStatusMonitor', () => {
  const mockOnJobCancel = vi.fn();
  const mockOnJobRetry = vi.fn();
  const mockOnJobDetails = vi.fn();
  const mockOnRefresh = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    // Mock WebSocket constructor
    global.WebSocket = vi.fn(() => mockWebSocket) as any;
  });

  it('renders processing status monitor correctly', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        systemMetrics={mockSystemMetrics}
        onJobCancel={mockOnJobCancel}
        onRefresh={mockOnRefresh}
      />
    );

    expect(screen.getByText('Processing Status Monitor')).toBeInTheDocument();
    expect(screen.getByText('2 Active Jobs')).toBeInTheDocument();
    expect(screen.getByText('1 Queued')).toBeInTheDocument();
  });

  it('displays system metrics correctly', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        systemMetrics={mockSystemMetrics}
      />
    );

    expect(screen.getByText('System Load')).toBeInTheDocument();
    expect(screen.getByText('65%')).toBeInTheDocument();
    expect(screen.getByText('Memory Usage')).toBeInTheDocument();
    expect(screen.getByText('72%')).toBeInTheDocument();
    expect(screen.getByText('Avg Processing Time')).toBeInTheDocument();
    expect(screen.getByText('3m 0s')).toBeInTheDocument();
  });

  it('shows job list with correct information', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    // Check job names
    expect(screen.getByText('Annual Report 2023.pdf')).toBeInTheDocument();
    expect(screen.getByText('Q1 Report 2024.pdf')).toBeInTheDocument();
    expect(screen.getByText('Financial Statements 2022.docx')).toBeInTheDocument();

    // Check statuses
    expect(screen.getByText('Processing')).toBeInTheDocument();
    expect(screen.getByText('Completed')).toBeInTheDocument();
    expect(screen.getByText('Failed')).toBeInTheDocument();
  });

  it('displays progress bars for active jobs', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    const progressBars = screen.getAllByRole('progressbar');
    expect(progressBars).toHaveLength(3); // One for each job

    // Check progress values
    expect(screen.getByText('65%')).toBeInTheDocument();
    expect(screen.getByText('100%')).toBeInTheDocument();
    expect(screen.getByText('25%')).toBeInTheDocument();
  });

  it('shows current processing step', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    expect(screen.getByText('Financial Extraction')).toBeInTheDocument();
    expect(screen.getByText('Completed')).toBeInTheDocument();
  });

  it('displays estimated completion time', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    expect(screen.getByText('ETA: 2 minutes')).toBeInTheDocument();
  });

  it('shows detailed step progress when expanded', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        showDetailedSteps={true}
      />
    );

    // Expand job details
    const expandButton = screen.getByRole('button', { name: /expand/i });
    await user.click(expandButton);

    await waitFor(() => {
      expect(screen.getByText('Document Parsing')).toBeInTheDocument();
      expect(screen.getByText('Financial Extraction')).toBeInTheDocument();
      expect(screen.getByText('Validation')).toBeInTheDocument();
      expect(screen.getByText('Embedding Generation')).toBeInTheDocument();
    });
  });

  it('handles job cancellation', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        onJobCancel={mockOnJobCancel}
      />
    );

    // Find and click cancel button for processing job
    const cancelButton = screen.getByRole('button', { name: /cancel job/i });
    await user.click(cancelButton);

    // Confirm cancellation
    const confirmButton = screen.getByRole('button', { name: /confirm/i });
    await user.click(confirmButton);

    expect(mockOnJobCancel).toHaveBeenCalledWith('job-001');
  });

  it('handles job retry for failed jobs', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        onJobRetry={mockOnJobRetry}
      />
    );

    // Find and click retry button for failed job
    const retryButton = screen.getByRole('button', { name: /retry job/i });
    await user.click(retryButton);

    expect(mockOnJobRetry).toHaveBeenCalledWith('job-003');
  });

  it('shows error details for failed jobs', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    // Click on failed job to see error details
    const failedJobCard = screen.getByTestId('job-card-job-003');
    await user.click(failedJobCard);

    await waitFor(() => {
      expect(screen.getByText('Error Details')).toBeInTheDocument();
      expect(screen.getByText('Unable to extract financial statements from document')).toBeInTheDocument();
      expect(screen.getByText('Document format not supported for financial extraction')).toBeInTheDocument();
    });
  });

  it('displays processing metrics', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        showMetrics={true}
      />
    );

    expect(screen.getByText('Processing Time')).toBeInTheDocument();
    expect(screen.getByText('2m 0s')).toBeInTheDocument();
    expect(screen.getByText('Memory Usage')).toBeInTheDocument();
    expect(screen.getByText('256 MB')).toBeInTheDocument();
    expect(screen.getByText('CPU Usage')).toBeInTheDocument();
    expect(screen.getByText('45%')).toBeInTheDocument();
  });

  it('filters jobs by status', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    // Open status filter
    const statusFilter = screen.getByRole('combobox', { name: /filter by status/i });
    await user.click(statusFilter);

    // Select "Processing" status
    const processingOption = screen.getByText('Processing');
    await user.click(processingOption);

    await waitFor(() => {
      expect(screen.getByText('Annual Report 2023.pdf')).toBeInTheDocument();
      expect(screen.queryByText('Q1 Report 2024.pdf')).not.toBeInTheDocument();
      expect(screen.queryByText('Financial Statements 2022.docx')).not.toBeInTheDocument();
    });
  });

  it('sorts jobs by different criteria', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    // Open sort dropdown
    const sortButton = screen.getByRole('button', { name: /sort/i });
    await user.click(sortButton);

    // Select sort by progress
    const progressOption = screen.getByText('Progress');
    await user.click(progressOption);

    // Jobs should be reordered by progress
    const jobCards = screen.getAllByTestId(/job-card/);
    expect(jobCards[0]).toHaveTextContent('Q1 Report 2024.pdf'); // 100%
  });

  it('handles real-time updates via WebSocket', async () => {
    const mockOnJobUpdate = vi.fn();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        onJobUpdate={mockOnJobUpdate}
        enableRealTimeUpdates={true}
      />
    );

    // Simulate WebSocket message
    const updateMessage = {
      type: 'job_update',
      jobId: 'job-001',
      progress: 75,
      currentStep: 'validation'
    };

    // Trigger WebSocket message event
    const messageHandler = mockWebSocket.addEventListener.mock.calls
      .find(call => call[0] === 'message')?.[1];
    
    if (messageHandler) {
      messageHandler({ data: JSON.stringify(updateMessage) });
    }

    expect(mockOnJobUpdate).toHaveBeenCalledWith(updateMessage);
  });

  it('shows auto-refresh toggle', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        enableAutoRefresh={true}
      />
    );

    const autoRefreshToggle = screen.getByRole('switch', { name: /auto refresh/i });
    expect(autoRefreshToggle).toBeInTheDocument();

    // Toggle auto-refresh
    await user.click(autoRefreshToggle);
    expect(autoRefreshToggle).toBeChecked();
  });

  it('handles manual refresh', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        onRefresh={mockOnRefresh}
      />
    );

    const refreshButton = screen.getByRole('button', { name: /refresh/i });
    await user.click(refreshButton);

    expect(mockOnRefresh).toHaveBeenCalled();
  });

  it('shows empty state when no jobs', () => {
    render(
      <ProcessingStatusMonitor
        jobs={[]}
        systemMetrics={mockSystemMetrics}
      />
    );

    expect(screen.getByText('No processing jobs')).toBeInTheDocument();
    expect(screen.getByText('Jobs will appear here when documents are being processed')).toBeInTheDocument();
  });

  it('displays loading state', () => {
    render(
      <ProcessingStatusMonitor
        jobs={[]}
        loading={true}
      />
    );

    expect(screen.getByText('Loading processing status...')).toBeInTheDocument();
    expect(screen.getByRole('progressbar')).toBeInTheDocument();
  });

  it('shows job queue information', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        systemMetrics={mockSystemMetrics}
        showQueue={true}
      />
    );

    expect(screen.getByText('Job Queue')).toBeInTheDocument();
    expect(screen.getByText('1 job waiting')).toBeInTheDocument();
  });

  it('handles job priority display', () => {
    const jobsWithPriority = mockJobs.map(job => ({
      ...job,
      priority: job.id === 'job-001' ? 'high' : 'normal'
    }));

    render(
      <ProcessingStatusMonitor
        jobs={jobsWithPriority}
        showPriority={true}
      />
    );

    expect(screen.getByText('High Priority')).toBeInTheDocument();
    expect(screen.getByText('Normal Priority')).toBeInTheDocument();
  });

  it('shows processing history', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        showHistory={true}
      />
    );

    // Switch to history tab
    const historyTab = screen.getByRole('tab', { name: /history/i });
    await user.click(historyTab);

    expect(screen.getByText('Processing History')).toBeInTheDocument();
    expect(screen.getByText('Q1 Report 2024.pdf')).toBeInTheDocument(); // Completed job
  });

  it('supports keyboard navigation', async () => {
    const user = userEvent.setup();
    
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        onJobDetails={mockOnJobDetails}
      />
    );

    // Tab to first job card
    await user.tab();
    const firstJobCard = screen.getByTestId('job-card-job-001');
    expect(firstJobCard).toHaveFocus();

    // Press Enter to view details
    await user.keyboard('{Enter}');
    expect(mockOnJobDetails).toHaveBeenCalledWith('job-001');
  });

  it('shows accessibility labels correctly', () => {
    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
      />
    );

    const jobCards = screen.getAllByTestId(/job-card/);
    jobCards.forEach(card => {
      expect(card).toHaveAttribute('role', 'button');
      expect(card).toHaveAttribute('tabIndex', '0');
    });

    const progressBars = screen.getAllByRole('progressbar');
    progressBars.forEach(bar => {
      expect(bar).toHaveAttribute('aria-label');
    });
  });

  it('handles responsive layout', () => {
    // Mock window.innerWidth for mobile
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 480,
    });

    render(
      <ProcessingStatusMonitor
        jobs={mockJobs}
        responsive={true}
      />
    );

    // Should show compact view on mobile
    expect(screen.getByTestId('job-list')).toHaveClass('space-y-2');
  });
});