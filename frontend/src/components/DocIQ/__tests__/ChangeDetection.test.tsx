/**
 * Unit tests for ChangeDetection component
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { vi } from 'vitest';
import '@testing-library/jest-dom';
import ChangeDetection from '../ChangeDetection';

// Mock the lucide-react icons
vi.mock('lucide-react', () => ({
  AlertTriangle: () => <div data-testid="alert-triangle-icon" />,
  TrendingUp: () => <div data-testid="trending-up-icon" />,
  TrendingDown: () => <div data-testid="trending-down-icon" />,
  Minus: () => <div data-testid="minus-icon" />,
  Plus: () => <div data-testid="plus-icon" />,
  Eye: () => <div data-testid="eye-icon" />,
  Download: () => <div data-testid="download-icon" />,
  Filter: () => <div data-testid="filter-icon" />,
  RefreshCw: () => <div data-testid="refresh-icon" />
}));

describe('ChangeDetection', () => {
  const defaultProps = {
    oldDocumentId: 'doc-old-123',
    newDocumentId: 'doc-new-456'
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders loading state initially', () => {
    render(<ChangeDetection {...defaultProps} />);
    
    expect(screen.getByText('Analyzing Changes...')).toBeInTheDocument();
    expect(screen.getByText('Comparing financial statements and detecting changes...')).toBeInTheDocument();
    expect(screen.getByTestId('refresh-icon')).toBeInTheDocument();
  });

  it('renders change detection results after loading', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    // Wait for loading to complete
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Check summary cards
    expect(screen.getByText('Total Changes')).toBeInTheDocument();
    expect(screen.getByText('Critical Changes')).toBeInTheDocument();
    expect(screen.getByText('High Significance')).toBeInTheDocument();
    expect(screen.getByText('Confidence Score')).toBeInTheDocument();

    // Check assessment alert
    expect(screen.getByText(/Assessment:/)).toBeInTheDocument();
    expect(screen.getByText(/Significant changes detected/)).toBeInTheDocument();

    // Check tabs
    expect(screen.getByRole('tab', { name: 'Changes' })).toBeInTheDocument();
    expect(screen.getByRole('tab', { name: 'Summary' })).toBeInTheDocument();
    expect(screen.getByRole('tab', { name: 'Insights' })).toBeInTheDocument();
    expect(screen.getByRole('tab', { name: 'Side-by-Side' })).toBeInTheDocument();
  });

  it('displays correct summary metrics', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Check metric values from mock data
    expect(screen.getByText('15')).toBeInTheDocument(); // Total changes
    expect(screen.getByText('2')).toBeInTheDocument(); // Critical changes
    expect(screen.getByText('4')).toBeInTheDocument(); // High significance changes
    expect(screen.getByText('94%')).toBeInTheDocument(); // Confidence score
  });

  it('shows financial line item changes in table', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Check table headers
    expect(screen.getByText('Line Item')).toBeInTheDocument();
    expect(screen.getByText('Category')).toBeInTheDocument();
    expect(screen.getByText('Change')).toBeInTheDocument();
    expect(screen.getByText('Old Value')).toBeInTheDocument();
    expect(screen.getByText('New Value')).toBeInTheDocument();
    expect(screen.getByText('% Change')).toBeInTheDocument();
    expect(screen.getByText('Significance')).toBeInTheDocument();

    // Check specific line items from mock data
    expect(screen.getByText('Total Revenue')).toBeInTheDocument();
    expect(screen.getByText('Net Income')).toBeInTheDocument();
    expect(screen.getByText('Cash And Cash Equivalents')).toBeInTheDocument();

    // Check formatted values
    expect(screen.getByText('$960,000,000')).toBeInTheDocument();
    expect(screen.getByText('$1,200,000,000')).toBeInTheDocument();
    expect(screen.getByText('+25.0%')).toBeInTheDocument();
    expect(screen.getByText('-15.0%')).toBeInTheDocument();
  });

  it('filters changes by category', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Initially shows all changes
    expect(screen.getByText('Showing 3 of 3 changes')).toBeInTheDocument();

    // Filter by income statement
    const categorySelect = screen.getByDisplayValue('All Categories');
    fireEvent.click(categorySelect);
    
    const incomeStatementOption = screen.getByText('Income Statement');
    fireEvent.click(incomeStatementOption);

    // Should show filtered results
    await waitFor(() => {
      expect(screen.getByText('Showing 2 of 3 changes')).toBeInTheDocument();
    });

    // Should still show income statement items
    expect(screen.getByText('Total Revenue')).toBeInTheDocument();
    expect(screen.getByText('Net Income')).toBeInTheDocument();
    
    // Should not show balance sheet items
    expect(screen.queryByText('Cash And Cash Equivalents')).not.toBeInTheDocument();
  });

  it('filters changes by significance level', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Filter by high significance
    const significanceSelect = screen.getByDisplayValue('All Levels');
    fireEvent.click(significanceSelect);
    
    const highOption = screen.getByText('High');
    fireEvent.click(highOption);

    // Should show filtered results
    await waitFor(() => {
      expect(screen.getByText('Showing 2 of 3 changes')).toBeInTheDocument();
    });
  });

  it('toggles attention-only filter', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Click attention only button
    const attentionButton = screen.getByText('Attention Only');
    fireEvent.click(attentionButton);

    // Should show filtered results (only items requiring attention)
    await waitFor(() => {
      expect(screen.getByText('Showing 2 of 3 changes')).toBeInTheDocument();
    });
  });

  it('switches between tabs correctly', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Click Summary tab
    const summaryTab = screen.getByRole('tab', { name: 'Summary' });
    fireEvent.click(summaryTab);

    // Should show summary content
    expect(screen.getByText('Major Changes')).toBeInTheDocument();
    expect(screen.getByText('Requires Attention')).toBeInTheDocument();
    expect(screen.getByText('Changes by Category')).toBeInTheDocument();

    // Click Insights tab
    const insightsTab = screen.getByRole('tab', { name: 'Insights' });
    fireEvent.click(insightsTab);

    // Should show insights content
    expect(screen.getByText('Key Findings')).toBeInTheDocument();
    expect(screen.getByText('Recommendations')).toBeInTheDocument();
    expect(screen.getByText('Risk Factors')).toBeInTheDocument();

    // Click Side-by-Side tab
    const comparisonTab = screen.getByRole('tab', { name: 'Side-by-Side' });
    fireEvent.click(comparisonTab);

    // Should show comparison content
    expect(screen.getByText('Side-by-Side Comparison')).toBeInTheDocument();
    expect(screen.getByText('Previous Period (2023-12-31)')).toBeInTheDocument();
    expect(screen.getByText('Current Period (2024-12-31)')).toBeInTheDocument();
  });

  it('displays major changes in summary tab', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Click Summary tab
    const summaryTab = screen.getByRole('tab', { name: 'Summary' });
    fireEvent.click(summaryTab);

    // Check major changes from mock data
    expect(screen.getByText('Revenue increased by 25% to $1.2B')).toBeInTheDocument();
    expect(screen.getByText('Net income decreased by 15% due to higher expenses')).toBeInTheDocument();
    expect(screen.getByText('Cash position improved by 40%')).toBeInTheDocument();
  });

  it('displays attention items in summary tab', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Click Summary tab
    const summaryTab = screen.getByRole('tab', { name: 'Summary' });
    fireEvent.click(summaryTab);

    // Check attention items from mock data
    expect(screen.getByText('Significant increase in operating expenses')).toBeInTheDocument();
    expect(screen.getByText('Decline in profit margins')).toBeInTheDocument();
  });

  it('displays insights in insights tab', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Click Insights tab
    const insightsTab = screen.getByRole('tab', { name: 'Insights' });
    fireEvent.click(insightsTab);

    // Check key findings
    expect(screen.getByText('Strong revenue growth of 25% indicates business expansion')).toBeInTheDocument();
    expect(screen.getByText('Declining profit margins suggest cost management challenges')).toBeInTheDocument();

    // Check recommendations
    expect(screen.getByText('Investigate the causes of increased operating expenses')).toBeInTheDocument();
    expect(screen.getByText('Review cost structure and efficiency initiatives')).toBeInTheDocument();

    // Check risk factors
    expect(screen.getByText('Margin compression may impact profitability')).toBeInTheDocument();
    expect(screen.getByText('High growth may strain operational capacity')).toBeInTheDocument();
  });

  it('calls onComparisonComplete callback when analysis completes', async () => {
    const mockCallback = vi.fn();
    render(<ChangeDetection {...defaultProps} onComparisonComplete={mockCallback} />);
    
    await waitFor(() => {
      expect(mockCallback).toHaveBeenCalledTimes(1);
    }, { timeout: 2000 });

    expect(mockCallback).toHaveBeenCalledWith(expect.objectContaining({
      comparison_summary: expect.any(Object),
      line_item_changes: expect.any(Array),
      key_findings: expect.any(Array),
      recommendations: expect.any(Array),
      risk_factors: expect.any(Array)
    }));
  });

  it('displays correct significance badges', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Check significance badges
    const highBadges = screen.getAllByText('high');
    expect(highBadges).toHaveLength(2); // Two high significance changes

    const mediumBadges = screen.getAllByText('medium');
    expect(mediumBadges).toHaveLength(1); // One medium significance change
  });

  it('formats currency values correctly', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Check currency formatting
    expect(screen.getByText('$960,000,000')).toBeInTheDocument();
    expect(screen.getByText('$1,200,000,000')).toBeInTheDocument();
    expect(screen.getByText('$120,000,000')).toBeInTheDocument();
    expect(screen.getByText('$102,000,000')).toBeInTheDocument();
  });

  it('formats percentage changes correctly', async () => {
    render(<ChangeDetection {...defaultProps} />);
    
    await waitFor(() => {
      expect(screen.queryByText('Analyzing Changes...')).not.toBeInTheDocument();
    }, { timeout: 2000 });

    // Check percentage formatting
    expect(screen.getByText('+25.0%')).toBeInTheDocument();
    expect(screen.getByText('-15.0%')).toBeInTheDocument();
    expect(screen.getByText('+40.0%')).toBeInTheDocument();
  });
});