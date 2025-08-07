import React from 'react'
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import '@testing-library/jest-dom'
import FinancialResultsViewer, { type FinancialResultsData } from '../FinancialResultsViewer'

const mockFinancialData: FinancialResultsData = {
  document_id: 'test-doc-1',
  extraction_id: 'extraction-1',
  document_metadata: {
    document_title: 'Test Company - Form 10-K',
    company_name: 'Test Company Inc.',
    company_ticker: 'TEST',
    filing_date: '2024-03-15',
    filing_type: '10-K',
    period_ended_on: '2023-12-31',
    period_type: 'annual',
    language: 'en',
    currency_presentation: 'USD',
    preliminary_flag: false,
    amendment_flag: false,
    audit_report_indicator: true,
    confidence_score: 0.95,
    quality_score: 0.92,
    validation_errors: [],
    validation_warnings: ['Minor formatting issue']
  },
  balance_sheet: {
    cash_and_cash_equivalents: {
      name: 'Cash and Cash Equivalents',
      current_period: { value: 10000000, currency: 'USD', scale: 'thousands' },
      prior_period: { value: 8000000, currency: 'USD', scale: 'thousands' }
    },
    total_assets: {
      name: 'Total Assets',
      current_period: { value: 100000000, currency: 'USD', scale: 'thousands' },
      prior_period: { value: 90000000, currency: 'USD', scale: 'thousands' }
    },
    currency: 'USD',
    scale: 'thousands'
  },
  income_statement: {
    total_revenue: {
      name: 'Total Revenue',
      current_period: { value: 50000000, currency: 'USD', scale: 'thousands' },
      prior_period: { value: 45000000, currency: 'USD', scale: 'thousands' }
    },
    net_income: {
      name: 'Net Income',
      current_period: { value: 5000000, currency: 'USD', scale: 'thousands' },
      prior_period: { value: 4500000, currency: 'USD', scale: 'thousands' }
    },
    currency: 'USD',
    scale: 'thousands'
  },
  cash_flow_statement: {
    net_cash_from_operating_activities: {
      name: 'Net Cash from Operating Activities',
      current_period: { value: 8000000, currency: 'USD', scale: 'thousands' },
      prior_period: { value: 7000000, currency: 'USD', scale: 'thousands' }
    },
    currency: 'USD',
    scale: 'thousands'
  },
  extraction_metadata: {
    overall_confidence_score: 0.95,
    validation_passed: true,
    critical_issues_count: 0,
    error_issues_count: 0,
    warning_issues_count: 1,
    extraction_duration_seconds: 30.5,
    model_used: 'gpt-4'
  },
  status: 'completed',
  created_at: '2024-03-15T10:00:00Z'
}

describe('FinancialResultsViewer', () => {
  const mockOnExport = vi.fn()
  const mockOnSourceDocumentView = vi.fn()

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders financial results viewer with document metadata', () => {
    render(
      <FinancialResultsViewer
        data={mockFinancialData}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    expect(screen.getByText('Test Company - Form 10-K')).toBeInTheDocument()
    expect(screen.getByText('Test Company Inc.')).toBeInTheDocument()
    expect(screen.getByText('TEST')).toBeInTheDocument()
    expect(screen.getByText('Completed')).toBeInTheDocument()
  })

  it('displays validation status correctly', () => {
    render(
      <FinancialResultsViewer
        data={mockFinancialData}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    expect(screen.getByText('Validation Passed (Warnings)')).toBeInTheDocument()
    expect(screen.getByText('95%')).toBeInTheDocument() // Confidence score
  })

  it('renders financial statement tabs', () => {
    render(
      <FinancialResultsViewer
        data={mockFinancialData}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    expect(screen.getByText('Balance Sheet')).toBeInTheDocument()
    expect(screen.getByText('Income Statement')).toBeInTheDocument()
    expect(screen.getByText('Cash Flow')).toBeInTheDocument()
  })

  it('shows metadata when toggle is clicked', () => {
    render(
      <FinancialResultsViewer
        data={mockFinancialData}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    const showMetadataButton = screen.getByText('Show Metadata')
    fireEvent.click(showMetadataButton)

    expect(screen.getByText('Document Metadata')).toBeInTheDocument()
    expect(screen.getByText('Company Information')).toBeInTheDocument()
  })

  it('calls export function when export buttons are clicked', () => {
    render(
      <FinancialResultsViewer
        data={mockFinancialData}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    const csvButton = screen.getByText('CSV')
    const excelButton = screen.getByText('Excel')
    const jsonButton = screen.getByText('JSON')

    fireEvent.click(csvButton)
    expect(mockOnExport).toHaveBeenCalledWith('csv')

    fireEvent.click(excelButton)
    expect(mockOnExport).toHaveBeenCalledWith('excel')

    fireEvent.click(jsonButton)
    expect(mockOnExport).toHaveBeenCalledWith('json')
  })

  it('calls source document view function when view source is clicked', () => {
    render(
      <FinancialResultsViewer
        data={mockFinancialData}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    const viewSourceButton = screen.getByText('View Source')
    fireEvent.click(viewSourceButton)

    expect(mockOnSourceDocumentView).toHaveBeenCalledWith('test-doc-1')
  })

  it('displays regulatory flags correctly', () => {
    const dataWithFlags = {
      ...mockFinancialData,
      document_metadata: {
        ...mockFinancialData.document_metadata,
        preliminary_flag: true,
        amendment_flag: true
      }
    }

    render(
      <FinancialResultsViewer
        data={dataWithFlags}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    expect(screen.getByText('Preliminary')).toBeInTheDocument()
    expect(screen.getByText('Amendment')).toBeInTheDocument()
    expect(screen.getByText('Audited')).toBeInTheDocument()
  })

  it('handles missing financial statements gracefully', () => {
    const dataWithoutStatements = {
      ...mockFinancialData,
      balance_sheet: undefined,
      income_statement: undefined,
      cash_flow_statement: undefined
    }

    render(
      <FinancialResultsViewer
        data={dataWithoutStatements}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    // Tabs should be disabled when data is not available
    const balanceSheetTab = screen.getByText('Balance Sheet')
    const incomeStatementTab = screen.getByText('Income Statement')
    const cashFlowTab = screen.getByText('Cash Flow')

    expect(balanceSheetTab.closest('button')).toBeDisabled()
    expect(incomeStatementTab.closest('button')).toBeDisabled()
    expect(cashFlowTab.closest('button')).toBeDisabled()
  })

  it('displays validation errors when present', () => {
    const dataWithErrors = {
      ...mockFinancialData,
      document_metadata: {
        ...mockFinancialData.document_metadata,
        validation_errors: ['Critical validation error']
      },
      extraction_metadata: {
        ...mockFinancialData.extraction_metadata,
        validation_passed: false,
        critical_issues_count: 1,
        error_issues_count: 1
      }
    }

    render(
      <FinancialResultsViewer
        data={dataWithErrors}
        onExport={mockOnExport}
        onSourceDocumentView={mockOnSourceDocumentView}
      />
    )

    expect(screen.getByText('Validation Failed')).toBeInTheDocument()
    expect(screen.getByText('1 Critical')).toBeInTheDocument()
    expect(screen.getByText('1 Errors')).toBeInTheDocument()
  })
})