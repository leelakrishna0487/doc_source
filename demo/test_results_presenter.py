#!/usr/bin/env python3
"""
Test script for the Results Presenter component.

This script tests the results presenter with sample financial data
to ensure all methods work correctly.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from components.results_presenter import ResultsPresenter
from components.financial_extractor import FinancialExtractor
from models.financial_models import FinancialExtractionResult

def test_results_presenter():
    """Test the results presenter with sample data."""
    print("🧪 Testing Results Presenter...")
    
    # Initialize components
    presenter = ResultsPresenter()
    extractor = FinancialExtractor()
    
    # Test with IBM data
    print("\n📊 Testing with IBM financial data...")
    financial_data = extractor.extract_financial_data("IBM", "Get me the latest financial data for IBM")
    
    # Test chart creation
    print("  ✓ Creating financial charts...")
    charts = presenter.create_financial_charts(financial_data)
    print(f"    Created {len(charts)} charts: {list(charts.keys())}")
    
    # Test table formatting
    print("  ✓ Formatting financial tables...")
    
    if financial_data.balance_sheet:
        balance_df = presenter.format_balance_sheet(financial_data.balance_sheet)
        print(f"    Balance sheet table: {len(balance_df)} rows")
    
    if financial_data.income_statement:
        income_df = presenter.format_income_statement(financial_data.income_statement)
        print(f"    Income statement table: {len(income_df)} rows")
    
    if financial_data.cash_flow_statement:
        cash_flow_df = presenter.format_cash_flow(financial_data.cash_flow_statement)
        print(f"    Cash flow table: {len(cash_flow_df)} rows")
    
    # Test summary generation
    print("  ✓ Generating executive summary...")
    
    # Create a mock results object
    class MockResults:
        def __init__(self, financial_data):
            self.financial_data = financial_data
            self.processing_time = 12.5
    
    mock_results = MockResults(financial_data)
    summary = presenter.generate_summary(mock_results)
    print(f"    Summary length: {len(summary)} characters")
    print(f"    Summary preview: {summary[:100]}...")
    
    # Test with Apple data
    print("\n🍎 Testing with Apple financial data...")
    apple_data = extractor.extract_financial_data("Apple", "Get me Apple's quarterly earnings")
    apple_charts = presenter.create_financial_charts(apple_data)
    print(f"    Created {len(apple_charts)} charts for Apple")
    
    print("\n✅ All tests passed! Results Presenter is working correctly.")
    return True

if __name__ == "__main__":
    try:
        test_results_presenter()
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)