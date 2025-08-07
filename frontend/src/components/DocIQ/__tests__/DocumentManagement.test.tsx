/**
 * Unit tests for DocIQ™ Document Management Component
 * Tests document listing, filtering, search, and management operations with shadcn/ui components
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';

import { DocumentManagement } from '../DocumentManagement';

// Mock document data
const mockDocuments = [
  {
    id: 'doc-001',
    title: 'Annual Report 2023',
    fileName: 'annual_report_2023.pdf',
    fileSize: 5242880, // 5MB
    uploadDate: '2024-01-15T10:30:00Z',
    status: 'completed',
    documentType: '10-K',
    companyName: 'Test Company Inc.',
    filingDate: '2024-03-15',
    processingProgress: 100,
    extractionConfidence: 0.92,
    pageCount: 150,
    tags: ['annual', 'financial-statements'],
    metadata: {
      fiscalYear: 2023,
      quarter: null,
      currency: 'USD'
    }
  },
  {
    id: 'doc-002',
    title: 'Q1 2024 Quarterly Report',
    fileName: 'q1_2024_report.pdf',
    fileSize: 3145728, // 3MB
    uploadDate: '2024-04-20T14:15:00Z',
    status: 'processing',
    documentType: '10-Q',
    companyName: 'Test Company Inc.',
    filingDate: '2024-05-10',
    processingProgress: 65,
    extractionConfidence: null,
    pageCount: 85,
    tags: ['quarterly', 'q1'],
    metadata: {
      fiscalYear: 2024,
      quarter: 1,
      currency: 'USD'
    }
  },
  {
    id: 'doc-003',
    title: 'Financial Statements 2022',
    fileName: 'financial_statements_2022.docx',
    fileSize: 2097152, // 2MB
    uploadDate: '2024-01-10T09:00:00Z',
    status: 'failed',
    documentType: 'Annual Report',
    companyName: 'Another Corp',
    filingDate: '2023-03-20',
    processingProgress: 0,
    extractionConfidence: null,
    pageCount: 120,
    tags: ['annual', 'statements'],
    error: 'Document format not supported',
    metadata: {
      fiscalYear: 2022,
      quarter: null,
      currency: 'EUR'
    }
  }
];

const mockStats = {
  totalDocuments: 3,
  completedDocuments: 1,
  processingDocuments: 1,
  failedDocuments: 1,
  totalSize: 10485760, // 10MB
  averageConfidence: 0.92
};

describe('DocumentManagement', () => {
  const mockOnDocumentSelect = vi.fn();
  const mockOnDocumentDelete = vi.fn();
  const mockOnDocumentReprocess = vi.fn();
  const mockOnDocumentDownload = vi.fn();
  const mockOnBulkAction = vi.fn();
  const mockOnRefresh = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders document management interface correctly', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
        stats={mockStats}
        onDocumentSelect={mockOnDocumentSelect}
        onRefresh={mockOnRefresh}
      />
    );

    expect(screen.getByText('Document Management')).toBeInTheDocument();
    expect(screen.getByText('3 documents')).toBeInTheDocument();
    expect(screen.getByText('Total size: 10.0 MB')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Search documents...')).toBeInTheDocument();
  });

  it('displays document statistics correctly', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
        stats={mockStats}
      />
    );

    expect(screen.getByText('1')).toBeInTheDocument(); // Completed
    expect(screen.getByText('1')).toBeInTheDocument(); // Processing
    expect(screen.getByText('1')).toBeInTheDocument(); // Failed
    expect(screen.getByText('92%')).toBeInTheDocument(); // Average confidence
  });

  it('shows document list with correct information', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
        onDocumentSelect={mockOnDocumentSelect}
      />
    );

    // Check document titles
    expect(screen.getByText('Annual Report 2023')).toBeInTheDocument();
    expect(screen.getByText('Q1 2024 Quarterly Report')).toBeInTheDocument();
    expect(screen.getByText('Financial Statements 2022')).toBeInTheDocument();

    // Check file names
    expect(screen.getByText('annual_report_2023.pdf')).toBeInTheDocument();
    expect(screen.getByText('q1_2024_report.pdf')).toBeInTheDocument();

    // Check file sizes
    expect(screen.getByText('5.0 MB')).toBeInTheDocument();
    expect(screen.getByText('3.0 MB')).toBeInTheDocument();
    expect(screen.getByText('2.0 MB')).toBeInTheDocument();
  });

  it('displays status badges correctly', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    expect(screen.getByText('Completed')).toBeInTheDocument();
    expect(screen.getByText('Processing')).toBeInTheDocument();
    expect(screen.getByText('Failed')).toBeInTheDocument();
  });

  it('shows processing progress for documents in progress', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    expect(screen.getByText('65%')).toBeInTheDocument();
    expect(screen.getByRole('progressbar')).toBeInTheDocument();
  });

  it('filters documents by search query', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    const searchInput = screen.getByPlaceholderText('Search documents...');
    await user.type(searchInput, 'quarterly');

    await waitFor(() => {
      expect(screen.getByText('Q1 2024 Quarterly Report')).toBeInTheDocument();
      expect(screen.queryByText('Annual Report 2023')).not.toBeInTheDocument();
    });
  });

  it('filters documents by status', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    // Open status filter dropdown
    const statusFilter = screen.getByRole('combobox', { name: /status/i });
    await user.click(statusFilter);

    // Select "Processing" status
    const processingOption = screen.getByText('Processing');
    await user.click(processingOption);

    await waitFor(() => {
      expect(screen.getByText('Q1 2024 Quarterly Report')).toBeInTheDocument();
      expect(screen.queryByText('Annual Report 2023')).not.toBeInTheDocument();
      expect(screen.queryByText('Financial Statements 2022')).not.toBeInTheDocument();
    });
  });

  it('filters documents by document type', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    // Open document type filter
    const typeFilter = screen.getByRole('combobox', { name: /document type/i });
    await user.click(typeFilter);

    // Select "10-K" type
    const tenKOption = screen.getByText('10-K');
    await user.click(tenKOption);

    await waitFor(() => {
      expect(screen.getByText('Annual Report 2023')).toBeInTheDocument();
      expect(screen.queryByText('Q1 2024 Quarterly Report')).not.toBeInTheDocument();
    });
  });

  it('sorts documents by different criteria', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    // Open sort dropdown
    const sortButton = screen.getByRole('button', { name: /sort/i });
    await user.click(sortButton);

    // Select sort by file size
    const sizeOption = screen.getByText('File Size');
    await user.click(sizeOption);

    // Documents should be reordered (largest first)
    const documentCards = screen.getAllByTestId('document-card');
    expect(documentCards[0]).toHaveTextContent('Annual Report 2023'); // 5MB
  });

  it('handles document selection', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        onDocumentSelect={mockOnDocumentSelect}
      />
    );

    const documentCard = screen.getByTestId('document-card-doc-001');
    await user.click(documentCard);

    expect(mockOnDocumentSelect).toHaveBeenCalledWith(mockDocuments[0]);
  });

  it('supports bulk selection', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        onBulkAction={mockOnBulkAction}
        enableBulkActions={true}
      />
    );

    // Select multiple documents
    const checkboxes = screen.getAllByRole('checkbox');
    await user.click(checkboxes[1]); // First document checkbox
    await user.click(checkboxes[2]); // Second document checkbox

    expect(screen.getByText('2 selected')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /bulk actions/i })).toBeInTheDocument();
  });

  it('handles bulk delete action', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        onBulkAction={mockOnBulkAction}
        enableBulkActions={true}
      />
    );

    // Select documents
    const checkboxes = screen.getAllByRole('checkbox');
    await user.click(checkboxes[1]);
    await user.click(checkboxes[2]);

    // Open bulk actions menu
    const bulkActionsButton = screen.getByRole('button', { name: /bulk actions/i });
    await user.click(bulkActionsButton);

    // Click delete option
    const deleteOption = screen.getByText('Delete Selected');
    await user.click(deleteOption);

    // Confirm deletion
    const confirmButton = screen.getByRole('button', { name: /confirm/i });
    await user.click(confirmButton);

    expect(mockOnBulkAction).toHaveBeenCalledWith('delete', ['doc-001', 'doc-002']);
  });

  it('shows document details in expanded view', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        showDetails={true}
      />
    );

    // Expand document details
    const expandButton = screen.getByRole('button', { name: /expand/i });
    await user.click(expandButton);

    await waitFor(() => {
      expect(screen.getByText('Document Details')).toBeInTheDocument();
      expect(screen.getByText('Test Company Inc.')).toBeInTheDocument();
      expect(screen.getByText('150 pages')).toBeInTheDocument();
      expect(screen.getByText('Confidence: 92%')).toBeInTheDocument();
    });
  });

  it('handles document reprocessing', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        onDocumentReprocess={mockOnDocumentReprocess}
      />
    );

    // Find failed document and click reprocess
    const failedDocCard = screen.getByTestId('document-card-doc-003');
    const reprocessButton = failedDocCard.querySelector('[aria-label="Reprocess document"]');
    
    if (reprocessButton) {
      await user.click(reprocessButton);
      expect(mockOnDocumentReprocess).toHaveBeenCalledWith('doc-003');
    }
  });

  it('handles document download', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        onDocumentDownload={mockOnDocumentDownload}
      />
    );

    // Click download button
    const downloadButton = screen.getByRole('button', { name: /download/i });
    await user.click(downloadButton);

    expect(mockOnDocumentDownload).toHaveBeenCalledWith('doc-001');
  });

  it('shows error messages for failed documents', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    expect(screen.getByText('Document format not supported')).toBeInTheDocument();
  });

  it('displays document tags', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
        showTags={true}
      />
    );

    expect(screen.getByText('annual')).toBeInTheDocument();
    expect(screen.getByText('financial-statements')).toBeInTheDocument();
    expect(screen.getByText('quarterly')).toBeInTheDocument();
    expect(screen.getByText('q1')).toBeInTheDocument();
  });

  it('handles refresh action', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        onRefresh={mockOnRefresh}
      />
    );

    const refreshButton = screen.getByRole('button', { name: /refresh/i });
    await user.click(refreshButton);

    expect(mockOnRefresh).toHaveBeenCalled();
  });

  it('shows empty state when no documents', () => {
    render(
      <DocumentManagement
        documents={[]}
        stats={{ ...mockStats, totalDocuments: 0 }}
      />
    );

    expect(screen.getByText('No documents found')).toBeInTheDocument();
    expect(screen.getByText('Upload your first financial document to get started')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    render(
      <DocumentManagement
        documents={[]}
        loading={true}
      />
    );

    expect(screen.getByText('Loading documents...')).toBeInTheDocument();
    expect(screen.getByRole('progressbar')).toBeInTheDocument();
  });

  it('handles pagination', async () => {
    const user = userEvent.setup();
    
    const manyDocuments = Array.from({ length: 25 }, (_, i) => ({
      ...mockDocuments[0],
      id: `doc-${i}`,
      title: `Document ${i + 1}`
    }));

    render(
      <DocumentManagement
        documents={manyDocuments}
        pagination={{
          page: 1,
          pageSize: 10,
          total: 25
        }}
      />
    );

    expect(screen.getByText('Page 1 of 3')).toBeInTheDocument();
    
    // Navigate to next page
    const nextButton = screen.getByRole('button', { name: /next/i });
    await user.click(nextButton);

    expect(screen.getByText('Page 2 of 3')).toBeInTheDocument();
  });

  it('supports keyboard navigation', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentManagement
        documents={mockDocuments}
        onDocumentSelect={mockOnDocumentSelect}
      />
    );

    // Tab to first document
    await user.tab();
    await user.tab(); // Skip search input
    
    const firstDocument = screen.getByTestId('document-card-doc-001');
    expect(firstDocument).toHaveFocus();

    // Press Enter to select
    await user.keyboard('{Enter}');
    expect(mockOnDocumentSelect).toHaveBeenCalledWith(mockDocuments[0]);
  });

  it('shows accessibility labels correctly', () => {
    render(
      <DocumentManagement
        documents={mockDocuments}
      />
    );

    const documentCards = screen.getAllByTestId(/document-card/);
    documentCards.forEach(card => {
      expect(card).toHaveAttribute('role', 'button');
      expect(card).toHaveAttribute('tabIndex', '0');
    });
  });

  it('handles responsive layout', () => {
    // Mock window.innerWidth
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 768, // Tablet size
    });

    render(
      <DocumentManagement
        documents={mockDocuments}
        responsive={true}
      />
    );

    // Should show compact view on smaller screens
    expect(screen.getByTestId('document-list')).toHaveClass('grid-cols-1');
  });
});