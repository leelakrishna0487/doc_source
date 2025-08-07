import React from 'react'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import FinancialComparison, { ComparisonData } from '../FinancialComparison'
import TrendAnalysis, { TrendAnalysisData } from '../TrendAnalysis'
import FinancialRatios from '../FinancialRatios'
import CustomReportGenerator, { ReportTemplate } from '../CustomReportGenerator'
import { FinancialResultsData } from '../FinancialResultsViewer'

// Mock data for testing
const mockFinancialData: FinancialResultsData = {
  document_id: 'doc-1',
  extraction_id: 'ext-1',
  document_metadata: {
    document_title: 'Test Company Annual Report 2023',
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
    validation_warnings: []
  },
  balance_sheet: {
    total_current_assets: { current_period: { value: 1000000, currency: 'USD', scale: 'thousands' } },
    total_current_liabilities: { current_period: { value: 500000, currency: 'USD', scale: 'thousands' } },
    total_assets: { current_period: { value: 2000000, currency: 'USD', scale: 'thousands' } },
    total_liabilities: { current_period: { value: 800000, currency: 'USD', scale: 'thousands' } },
    total_stockholders_equity: { current_period: { value: 1200000, currency: 'USD', scale: 'thousands' } },
    cash_and_cash_equivalents: { current_period: { value: 200000, currency: 'USD', scale: 'thousands' } },
    accounts_receivable_net: { current_period: { value: 150000, currency: 'USD', scale: 'thousands' } },
    inventory_total: { current_period: { value: 300000, currency: 'USD', scale: 'thousands' } }
  },
  income_statement: {
    total_revenue: { current_period: { value: 5000000, currency: 'USD', scale: 'thousands' } },
    gross_profit: { current_period: { value: 2000000, currency: 'USD', scale: 'thousands' } },
    operating_income: { current_period: { value: 800000, currency: 'USD', scale: 'thousands' } },
    net_income: { current_period: { value: 600000, currency: 'USD', scale: 'thousands' } },
    cost_of_revenue: { current_period: { value: 3000000, currency: 'USD', scale: 'thousands' } }
  },
  cash_flow_statement: {},
  extraction_metadata: {
    overall_confidence_score: 0.95,
    validation_passed: true,
    critical_issues_count: 0,
    error_issues_count: 0,
    warning_issues_count: 1,
    extraction_duration_seconds: 45,
    model_used: 'gpt-4'
  },
  status: 'completed',
  created_at: '2024-03-15T10:00:00Z'
}

const mockFinancialData2: FinancialResultsData = {
  ...mockFinancialData,
  document_id: 'doc-2',
  document_metadata: {
    ...mockFinancialData.document_metadata,
    period_ended_on: '2022-12-31',
    filing_date: '2023-03-15'
  },
  balance_sheet: {
    total_current_assets: { current_period: { value: 900000, currency: 'USD', scale: 'thousands' } },
    total_current_liabilities: { current_period: { value: 450000, currency: 'USD', scale: 'thousands' } },
    total_assets: { current_period: { value: 1800000, currency: 'USD', scale: 'thousands' } },
    total_liabilities: { current_period: { value: 700000, currency: 'USD', scale: 'thousands' } },
    total_stockholders_equity: { current_period: { value: 1100000, currency: 'USD', scale: 'thousands' } },
    cash_and_cash_equivalents: { current_period: { value: 180000, currency: 'USD', scale: 'thousands' } },
    accounts_receivable_net: { current_period: { value: 130000, currency: 'USD', scale: 'thousands' } },
    inventory_total: { current_period: { value: 280000, currency: 'USD', scale: 'thousands' } }
  },
  income_statement: {
    total_revenue: { current_period: { value: 4500000, currency: 'USD', scale: 'thousands' } },
    gross_profit: { current_period: { value: 1800000, currency: 'USD', scale: 'thousands' } },
    operating_income: { current_period: { value: 700000, currency: 'USD', scale: 'thousands' } },
    net_income: { current_period: { value: 500000, currency: 'USD', scale: 'thousands' } },
    cost_of_revenue: { current_period: { value: 2700000, currency: 'USD', scale: 'thousands' } }
  }
}

const mockComparisonData: ComparisonData = {
  baseDocument: mockFinancialData2,
  compareDocument: mockFinancialData
}

const mockTrendData: TrendAnalysisData = {
  documents: [mockFinancialData2, mockFinancialData],
  timeframe: 'annual'
}

const mockIndustryBenchmarks = {
  current_ratio: { min: 1.0, max: 3.0, median: 2.0 },
  quick_ratio: { min: 0.5, max: 2.0, median: 1.0 },
  gross_margin: { min: 20, max: 60, median: 40 },
  net_margin: { min: 5, max: 25, median: 12 },
  roa: { min: 2, max: 15, median: 8 },
  roe: { min: 5, max: 25, median: 15 }
}

const mockReportTemplate: ReportTemplate = {
  id: 'test-template',
  name: 'Test Report Template',
  description: 'Test template for unit testing',
  format: 'pdf',
  isDefault: false,
  createdAt: '2024-01-01T00:00:00Z',
  updatedAt: '2024-01-01T00:00:00Z',
  sections: [
    {
      id: 'summary',
      name: 'Executive Summary',
      type: 'summary',
      enabled: true,
      order: 1,
      config: { includeKeyMetrics: true }
    }
  ]
}

describe('FinancialComparison', () => {
  it('renders comparison data correctly', () => {
    render(<FinancialComparison data={mockComparisonData} />)
    
    expect(screen.getByText('Financial Statement Comparison')).toBeInTheDocument()
    expect(screen.getByText('Test Company Inc.')).toBeInTheDocument()
    expect(screen.getByText('2022-12-31 vs 2023-12-31')).toBeInTheDocument()
  })

  it('displays comparison summary statistics', () => {
    render(<FinancialComparison data={mockComparisonData} />)
    
    expect(screen.getByText('Comparison Summary')).toBeInTheDocument()
    expect(screen.getByText('High Impact Increases')).toBeInTheDocument()
    expect(screen.getByText('High Impact Decreases')).toBeInTheDocument()
    expect(screen.getByText('Medium Impact Changes')).toBeInTheDocument()
  })

  it('switches between comparison tabs', async () => {
    render(<FinancialComparison data={mockComparisonData} />)
    
    const incomeStatementTab = screen.getByRole('tab', { name: /income statement/i })
    fireEvent.click(incomeStatementTab)
    
    await waitFor(() => {
      expect(screen.getByText('Income Statement Comparison')).toBeInTheDocument()
    })
  })

  it('filters metrics by significance', async () => {
    render(<FinancialComparison data={mockComparisonData} />)
    
    const significanceFilter = screen.getByRole('combobox')
    fireEvent.click(significanceFilter)
    
    const highImpactOption = screen.getByText('High Impact')
    fireEvent.click(highImpactOption)
    
    // Should filter the displayed metrics
    await waitFor(() => {
      expect(screen.getByDisplayValue('High Impact')).toBeInTheDocument()
    })
  })

  it('calls onExport when export button is clicked', () => {
    const mockOnExport = vi.fn()
    render(<FinancialComparison data={mockComparisonData} onExport={mockOnExport} />)
    
    const exportButton = screen.getByText('Export Comparison')
    fireEvent.click(exportButton)
    
    expect(mockOnExport).toHaveBeenCalledTimes(1)
  })
})

describe('TrendAnalysis', () => {
  it('renders trend analysis correctly', () => {
    render(<TrendAnalysis data={mockTrendData} />)
    
    expect(screen.getByText('Financial Trend Analysis')).toBeInTheDocument()
    expect(screen.getByText('2 periods analyzed')).toBeInTheDocument()
    expect(screen.getByText('annual data')).toBeInTheDocument()
  })

  it('displays trend summary statistics', () => {
    render(<TrendAnalysis data={mockTrendData} />)
    
    expect(screen.getByText('Trend Summary')).toBeInTheDocument()
    // Should show percentage changes and CAGR
    expect(screen.getByText(/CAGR:/)).toBeInTheDocument()
  })

  it('switches between chart types', async () => {
    render(<TrendAnalysis data={mockTrendData} />)
    
    const chartTypeSelect = screen.getByRole('combobox')
    fireEvent.click(chartTypeSelect)
    
    const barOption = screen.getByText('Bar')
    fireEvent.click(barOption)
    
    await waitFor(() => {
      expect(screen.getByDisplayValue('bar')).toBeInTheDocument()
    })
  })

  it('toggles metric visibility', async () => {
    render(<TrendAnalysis data={mockTrendData} />)
    
    const totalRevenueCheckbox = screen.getByLabelText('Total Revenue')
    fireEvent.click(totalRevenueCheckbox)
    
    // Should toggle the checkbox state
    await waitFor(() => {
      expect(totalRevenueCheckbox).not.toBeChecked()
    })
  })

  it('switches between analysis categories', async () => {
    render(<TrendAnalysis data={mockTrendData} />)
    
    const assetsLiabilitiesTab = screen.getByRole('tab', { name: /assets & liabilities/i })
    fireEvent.click(assetsLiabilitiesTab)
    
    await waitFor(() => {
      expect(screen.getByLabelText('Total Assets')).toBeInTheDocument()
    })
  })
})

describe('FinancialRatios', () => {
  it('renders financial ratios correctly', () => {
    render(
      <FinancialRatios 
        data={[mockFinancialData]} 
        industryBenchmarks={mockIndustryBenchmarks}
      />
    )
    
    expect(screen.getByText('Financial Ratio Analysis')).toBeInTheDocument()
    expect(screen.getByText('Comprehensive financial ratio analysis with industry benchmarks')).toBeInTheDocument()
  })

  it('calculates and displays liquidity ratios', async () => {
    render(
      <FinancialRatios 
        data={[mockFinancialData]} 
        industryBenchmarks={mockIndustryBenchmarks}
      />
    )
    
    const liquidityTab = screen.getByRole('tab', { name: /liquidity/i })
    fireEvent.click(liquidityTab)
    
    await waitFor(() => {
      expect(screen.getByText('Current Ratio')).toBeInTheDocument()
      expect(screen.getByText('Quick Ratio')).toBeInTheDocument()
      expect(screen.getByText('Cash Ratio')).toBeInTheDocument()
    })
  })

  it('calculates and displays profitability ratios', async () => {
    render(
      <FinancialRatios 
        data={[mockFinancialData]} 
        industryBenchmarks={mockIndustryBenchmarks}
      />
    )
    
    const profitabilityTab = screen.getByRole('tab', { name: /profitability/i })
    fireEvent.click(profitabilityTab)
    
    await waitFor(() => {
      expect(screen.getByText('Gross Profit Margin')).toBeInTheDocument()
      expect(screen.getByText('Net Profit Margin')).toBeInTheDocument()
      expect(screen.getByText('Return on Assets (ROA)')).toBeInTheDocument()
      expect(screen.getByText('Return on Equity (ROE)')).toBeInTheDocument()
    })
  })

  it('shows benchmark comparisons when available', () => {
    render(
      <FinancialRatios 
        data={[mockFinancialData]} 
        industryBenchmarks={mockIndustryBenchmarks}
      />
    )
    
    // Should show progress bars for benchmark comparisons
    expect(screen.getAllByRole('progressbar')).toHaveLength(3) // Current ratio, quick ratio, cash ratio
  })

  it('shows warning when no benchmarks available', () => {
    render(<FinancialRatios data={[mockFinancialData]} />)
    
    expect(screen.getByText(/Industry benchmarks are not available/)).toBeInTheDocument()
  })

  it('switches between different periods', async () => {
    render(
      <FinancialRatios 
        data={[mockFinancialData, mockFinancialData2]} 
        industryBenchmarks={mockIndustryBenchmarks}
      />
    )
    
    const periodSelect = screen.getByRole('combobox')
    fireEvent.click(periodSelect)
    
    const period2Option = screen.getByText('2022-12-31')
    fireEvent.click(period2Option)
    
    await waitFor(() => {
      expect(screen.getByDisplayValue('2022-12-31')).toBeInTheDocument()
    })
  })
})

describe('CustomReportGenerator', () => {
  const mockOnGenerateReport = vi.fn()
  const mockOnSaveTemplate = vi.fn()
  const mockOnDeleteTemplate = vi.fn()

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders report generator correctly', () => {
    render(
      <CustomReportGenerator 
        data={[mockFinancialData]}
        templates={[mockReportTemplate]}
        onGenerateReport={mockOnGenerateReport}
      />
    )
    
    expect(screen.getByText('Custom Report Generator')).toBeInTheDocument()
    expect(screen.getByText('Generate customized financial reports using configurable templates')).toBeInTheDocument()
  })

  it('displays available templates', () => {
    render(
      <CustomReportGenerator 
        data={[mockFinancialData]}
        templates={[mockReportTemplate]}
        onGenerateReport={mockOnGenerateReport}
      />
    )
    
    expect(screen.getByText('Test Report Template')).toBeInTheDocument()
    expect(screen.getByText('Test template for unit testing')).toBeInTheDocument()
    expect(screen.getByText('PDF')).toBeInTheDocument()
  })

  it('selects template when clicked', async () => {
    render(
      <CustomReportGenerator 
        data={[mockFinancialData]}
        templates={[mockReportTemplate]}
        onGenerateReport={mockOnGenerateReport}
      />
    )
    
    const templateCard = screen.getByText('Test Report Template').closest('div')
    fireEvent.click(templateCard!)
    
    await waitFor(() => {
      expect(screen.getByText('Report Sections')).toBeInTheDocument()
      expect(screen.getByText('Executive Summary')).toBeInTheDocument()
    })
  })

  it('generates report when button clicked', async () => {
    render(
      <CustomReportGenerator 
        data={[mockFinancialData]}
        templates={[mockReportTemplate]}
        onGenerateReport={mockOnGenerateReport}
      />
    )
    
    // Select template first
    const templateCard = screen.getByText('Test Report Template').closest('div')
    fireEvent.click(templateCard!)
    
    await waitFor(() => {
      const generateButton = screen.getByText('Generate Report')
      fireEvent.click(generateButton)
      
      expect(mockOnGenerateReport).toHaveBeenCalledWith(mockReportTemplate, [mockFinancialData])
    })
  })

  it('opens template editor dialog', async () => {
    render(
      <CustomReportGenerator 
        data={[mockFinancialData]}
        templates={[mockReportTemplate]}
        onGenerateReport={mockOnGenerateReport}
        onSaveTemplate={mockOnSaveTemplate}
      />
    )
    
    const newTemplateButton = screen.getByText('New Template')
    fireEvent.click(newTemplateButton)
    
    await waitFor(() => {
      expect(screen.getByText('Create New Template')).toBeInTheDocument()
      expect(screen.getByLabelText('Template Name')).toBeInTheDocument()
      expect(screen.getByLabelText('Output Format')).toBeInTheDocument()
    })
  })

  it('saves template when save button clicked', async () => {
    render(
      <CustomReportGenerator 
        data={[mockFinancialData]}
        templates={[mockReportTemplate]}
        onGenerateReport={mockOnGenerateReport}
        onSaveTemplate={mockOnSaveTemplate}
      />
    )
    
    const newTemplateButton = screen.getByText('New Template')
    fireEvent.click(newTemplateButton)
    
    await waitFor(() => {
      const saveButton = screen.getByText('Save Template')
      fireEvent.click(saveButton)
      
      expect(mockOnSaveTemplate).toHaveBeenCalled()
    })
  })

  it('adds new section to template', async () => {
    render(
      <CustomReportGenerator 
        data={[mockFinancialData]}
        templates={[mockReportTemplate]}
        onGenerateReport={mockOnGenerateReport}
        onSaveTemplate={mockOnSaveTemplate}
      />
    )
    
    const newTemplateButton = screen.getByText('New Template')
    fireEvent.click(newTemplateButton)
    
    await waitFor(() => {
      const addSectionButton = screen.getByText('Add Section')
      fireEvent.click(addSectionButton)
      
      expect(screen.getByDisplayValue('New Section')).toBeInTheDocument()
    })
  })
})

// Integration test for all components working together
describe('Financial Analysis Components Integration', () => {
  it('components can be used together without conflicts', () => {
    const { container } = render(
      <div>
        <FinancialComparison data={mockComparisonData} />
        <TrendAnalysis data={mockTrendData} />
        <FinancialRatios data={[mockFinancialData]} industryBenchmarks={mockIndustryBenchmarks} />
        <CustomReportGenerator 
          data={[mockFinancialData]}
          templates={[mockReportTemplate]}
          onGenerateReport={vi.fn()}
        />
      </div>
    )
    
    expect(container).toBeInTheDocument()
    expect(screen.getByText('Financial Statement Comparison')).toBeInTheDocument()
    expect(screen.getByText('Financial Trend Analysis')).toBeInTheDocument()
    expect(screen.getByText('Financial Ratio Analysis')).toBeInTheDocument()
    expect(screen.getByText('Custom Report Generator')).toBeInTheDocument()
  })
})