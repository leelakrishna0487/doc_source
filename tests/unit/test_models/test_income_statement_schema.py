"""
Unit tests for Income Statement schema validation and business rules.
Tests comprehensive validation including income statement relationships and calculations.
"""

import pytest
from decimal import Decimal
from datetime import date
from app.models.pydantic.financial_models import (
    IncomeStatementSchema,
    IncomeStatementLineItem,
    FinancialAmount,
    CurrencyCode,
    AccountingStandard,
    PeriodType
)


class TestIncomeStatementLineItem:
    """Test IncomeStatementLineItem model"""
    
    def test_create_line_item_minimal(self):
        """Test creating line item with minimal data"""
        item = IncomeStatementLineItem(name="Total Revenue")
        assert item.name == "Total Revenue"
        assert item.current_period is None
        assert item.prior_period is None
        assert item.two_years_prior is None
    
    def test_create_line_item_with_amounts(self):
        """Test creating line item with financial amounts"""
        current_amount = FinancialAmount(
            value=Decimal('1000000'),
            currency=CurrencyCode.USD,
            scale="thousands"
        )
        prior_amount = FinancialAmount(
            value=Decimal('950000'),
            currency=CurrencyCode.USD,
            scale="thousands"
        )
        
        item = IncomeStatementLineItem(
            name="Total Revenue",
            current_period=current_amount,
            prior_period=prior_amount
        )
        
        assert item.name == "Total Revenue"
        assert item.current_period.value == Decimal('1000000')
        assert item.prior_period.value == Decimal('950000')
        assert item.current_period.currency == CurrencyCode.USD


class TestIncomeStatementSchema:
    """Test IncomeStatementSchema model and validation"""
    
    def create_sample_income_statement(self) -> IncomeStatementSchema:
        """Create a sample income statement for testing"""
        return IncomeStatementSchema(
            # Revenue
            total_revenue=IncomeStatementLineItem(
                name="Total Revenue",
                current_period=FinancialAmount(value=Decimal('1000000'))
            ),
            cost_of_revenue=IncomeStatementLineItem(
                name="Cost of Revenue",
                current_period=FinancialAmount(value=Decimal('600000'))
            ),
            gross_profit=IncomeStatementLineItem(
                name="Gross Profit",
                current_period=FinancialAmount(value=Decimal('400000'))
            ),
            
            # Operating Expenses
            research_and_development=IncomeStatementLineItem(
                name="Research and Development",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            sales_and_marketing=IncomeStatementLineItem(
                name="Sales and Marketing",
                current_period=FinancialAmount(value=Decimal('80000'))
            ),
            general_and_administrative=IncomeStatementLineItem(
                name="General and Administrative",
                current_period=FinancialAmount(value=Decimal('60000'))
            ),
            other_operating_expenses=IncomeStatementLineItem(
                name="Other Operating Expenses",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            total_operating_expenses=IncomeStatementLineItem(
                name="Total Operating Expenses",
                current_period=FinancialAmount(value=Decimal('250000'))
            ),
            
            # Operating Income
            operating_income=IncomeStatementLineItem(
                name="Operating Income",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            
            # Non-Operating Items
            interest_income=IncomeStatementLineItem(
                name="Interest Income",
                current_period=FinancialAmount(value=Decimal('5000'))
            ),
            interest_expense=IncomeStatementLineItem(
                name="Interest Expense",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            other_non_operating_income=IncomeStatementLineItem(
                name="Other Non-Operating Income",
                current_period=FinancialAmount(value=Decimal('2000'))
            ),
            total_non_operating_income=IncomeStatementLineItem(
                name="Total Non-Operating Income",
                current_period=FinancialAmount(value=Decimal('-3000'))  # Net loss
            ),
            
            # Pre-Tax and Tax
            income_before_taxes=IncomeStatementLineItem(
                name="Income Before Taxes",
                current_period=FinancialAmount(value=Decimal('147000'))
            ),
            total_income_tax_expense=IncomeStatementLineItem(
                name="Total Income Tax Expense",
                current_period=FinancialAmount(value=Decimal('36750'))  # 25% tax rate
            ),
            effective_tax_rate=IncomeStatementLineItem(
                name="Effective Tax Rate",
                current_period=FinancialAmount(value=Decimal('25.0'))  # 25%
            ),
            
            # Net Income
            net_income=IncomeStatementLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('110250'))
            ),
            
            # Per Share Data
            weighted_average_shares_basic=IncomeStatementLineItem(
                name="Weighted Average Shares - Basic",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            weighted_average_shares_diluted=IncomeStatementLineItem(
                name="Weighted Average Shares - Diluted",
                current_period=FinancialAmount(value=Decimal('10500'))
            ),
            basic_earnings_per_share=IncomeStatementLineItem(
                name="Basic Earnings Per Share",
                current_period=FinancialAmount(value=Decimal('11.025'))
            ),
            diluted_earnings_per_share=IncomeStatementLineItem(
                name="Diluted Earnings Per Share",
                current_period=FinancialAmount(value=Decimal('10.5'))
            )
        )
    
    def test_create_income_statement_minimal(self):
        """Test creating income statement with minimal data"""
        is_stmt = IncomeStatementSchema()
        assert is_stmt.accounting_standard == AccountingStandard.US_GAAP
        assert is_stmt.currency == CurrencyCode.USD
        assert is_stmt.scale == "thousands"
        assert is_stmt.relationships_validated is False
    
    def test_create_income_statement_with_data(self):
        """Test creating income statement with sample data"""
        is_stmt = self.create_sample_income_statement()
        assert is_stmt.total_revenue.current_period.value == Decimal('1000000')
        assert is_stmt.cost_of_revenue.current_period.value == Decimal('600000')
        assert is_stmt.gross_profit.current_period.value == Decimal('400000')
        assert is_stmt.net_income.current_period.value == Decimal('110250')
    
    def test_gross_profit_validation_success(self):
        """Test successful gross profit calculation validation"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_gross_profit_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_gross_profit_validation_failure(self):
        """Test gross profit calculation validation failure"""
        is_stmt = self.create_sample_income_statement()
        # Modify gross profit to create calculation error
        is_stmt.gross_profit.current_period.value = Decimal('500000')
        
        is_valid, errors = is_stmt.validate_gross_profit_calculation()
        assert is_valid is False
        assert len(errors) == 1
        assert "Gross profit calculation failed" in errors[0]
    
    def test_operating_expenses_total_validation_success(self):
        """Test successful operating expenses total validation"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_operating_expenses_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_operating_expenses_total_validation_failure(self):
        """Test operating expenses total validation failure"""
        is_stmt = self.create_sample_income_statement()
        # Modify total to create mismatch
        is_stmt.total_operating_expenses.current_period.value = Decimal('300000')
        
        is_valid, errors = is_stmt.validate_operating_expenses_total()
        assert is_valid is False
        assert "Operating expenses components" in errors[0]
    
    def test_operating_income_validation_success(self):
        """Test successful operating income calculation validation"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_operating_income_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_operating_income_validation_failure(self):
        """Test operating income calculation validation failure"""
        is_stmt = self.create_sample_income_statement()
        # Modify operating income to create calculation error
        is_stmt.operating_income.current_period.value = Decimal('200000')
        
        is_valid, errors = is_stmt.validate_operating_income_calculation()
        assert is_valid is False
        assert "Operating income calculation failed" in errors[0]
    
    def test_income_before_taxes_validation_success(self):
        """Test successful income before taxes calculation validation"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_income_before_taxes_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_income_before_taxes_validation_failure(self):
        """Test income before taxes calculation validation failure"""
        is_stmt = self.create_sample_income_statement()
        # Modify income before taxes to create calculation error
        is_stmt.income_before_taxes.current_period.value = Decimal('200000')
        
        is_valid, errors = is_stmt.validate_income_before_taxes_calculation()
        assert is_valid is False
        assert "Income before taxes calculation failed" in errors[0]
    
    def test_net_income_validation_success(self):
        """Test successful net income calculation validation"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_net_income_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_net_income_validation_failure(self):
        """Test net income calculation validation failure"""
        is_stmt = self.create_sample_income_statement()
        # Modify net income to create calculation error
        is_stmt.net_income.current_period.value = Decimal('150000')
        
        is_valid, errors = is_stmt.validate_net_income_calculation()
        assert is_valid is False
        assert "Net income calculation failed" in errors[0]
    
    def test_earnings_per_share_validation_success(self):
        """Test successful EPS calculation validation"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_earnings_per_share_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_earnings_per_share_validation_failure(self):
        """Test EPS calculation validation failure"""
        is_stmt = self.create_sample_income_statement()
        # Modify basic EPS to create calculation error
        is_stmt.basic_earnings_per_share.current_period.value = Decimal('15.0')
        
        is_valid, errors = is_stmt.validate_earnings_per_share_calculation()
        assert is_valid is False
        assert "Basic EPS calculation failed" in errors[0]
    
    def test_diluted_shares_validation(self):
        """Test that diluted shares >= basic shares"""
        is_stmt = self.create_sample_income_statement()
        # Set diluted shares less than basic shares (invalid)
        is_stmt.weighted_average_shares_diluted.current_period.value = Decimal('9000')
        
        is_valid, errors = is_stmt.validate_earnings_per_share_calculation()
        assert is_valid is False
        # Should have multiple errors - one for diluted EPS calculation and one for shares comparison
        assert len(errors) >= 1
        # Check if any error mentions diluted shares validation
        diluted_shares_error_found = any("should be >=" in error for error in errors)
        assert diluted_shares_error_found or "Diluted EPS calculation failed" in errors[0]
    
    def test_effective_tax_rate_validation_success(self):
        """Test successful effective tax rate validation"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_effective_tax_rate()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_effective_tax_rate_validation_failure(self):
        """Test effective tax rate validation failure"""
        is_stmt = self.create_sample_income_statement()
        # Modify effective tax rate to create calculation error
        is_stmt.effective_tax_rate.current_period.value = Decimal('30.0')
        
        is_valid, errors = is_stmt.validate_effective_tax_rate()
        assert is_valid is False
        assert "Effective tax rate calculation failed" in errors[0]
    
    def test_validate_all_relationships_success(self):
        """Test comprehensive relationship validation success"""
        is_stmt = self.create_sample_income_statement()
        is_valid, errors = is_stmt.validate_all_relationships()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_all_relationships_multiple_failures(self):
        """Test comprehensive relationship validation with multiple failures"""
        is_stmt = self.create_sample_income_statement()
        # Create multiple validation failures
        is_stmt.gross_profit.current_period.value = Decimal('500000')  # Gross profit error
        is_stmt.operating_income.current_period.value = Decimal('200000')  # Operating income error
        is_stmt.net_income.current_period.value = Decimal('150000')  # Net income error
        
        is_valid, errors = is_stmt.validate_all_relationships()
        assert is_valid is False
        assert len(errors) >= 3
    
    def test_validation_with_tolerance(self):
        """Test validation with different tolerance levels"""
        is_stmt = self.create_sample_income_statement()
        # Create small calculation error within tolerance
        is_stmt.gross_profit.current_period.value = Decimal('402000')  # 0.5% difference
        
        # Should pass with 1% tolerance
        is_valid, errors = is_stmt.validate_gross_profit_calculation(tolerance=0.01)
        assert is_valid is True
        
        # Should fail with 0.1% tolerance
        is_valid, errors = is_stmt.validate_gross_profit_calculation(tolerance=0.001)
        assert is_valid is False
    
    def test_validation_with_missing_data(self):
        """Test validation gracefully handles missing data"""
        is_stmt = IncomeStatementSchema(
            total_revenue=IncomeStatementLineItem(
                name="Total Revenue",
                current_period=FinancialAmount(value=Decimal('1000000'))
            )
            # Missing cost_of_revenue and gross_profit
        )
        
        # Should skip validation when data is missing
        is_valid, errors = is_stmt.validate_gross_profit_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_multi_period_data(self):
        """Test income statement with multi-period data"""
        is_stmt = IncomeStatementSchema(
            total_revenue=IncomeStatementLineItem(
                name="Total Revenue",
                current_period=FinancialAmount(value=Decimal('1000000')),
                prior_period=FinancialAmount(value=Decimal('950000')),
                two_years_prior=FinancialAmount(value=Decimal('900000'))
            )
        )
        
        assert is_stmt.total_revenue.current_period.value == Decimal('1000000')
        assert is_stmt.total_revenue.prior_period.value == Decimal('950000')
        assert is_stmt.total_revenue.two_years_prior.value == Decimal('900000')
    
    def test_different_period_types(self):
        """Test income statement with different period types"""
        quarterly_stmt = IncomeStatementSchema(period_type=PeriodType.QUARTERLY)
        annual_stmt = IncomeStatementSchema(period_type=PeriodType.ANNUAL)
        
        assert quarterly_stmt.period_type == PeriodType.QUARTERLY
        assert annual_stmt.period_type == PeriodType.ANNUAL
    
    def test_different_accounting_standards(self):
        """Test income statement with different accounting standards"""
        gaap_stmt = IncomeStatementSchema(accounting_standard=AccountingStandard.US_GAAP)
        ifrs_stmt = IncomeStatementSchema(accounting_standard=AccountingStandard.IFRS)
        
        assert gaap_stmt.accounting_standard == AccountingStandard.US_GAAP
        assert ifrs_stmt.accounting_standard == AccountingStandard.IFRS
    
    def test_different_currencies(self):
        """Test income statement with different currencies"""
        usd_stmt = IncomeStatementSchema(currency=CurrencyCode.USD)
        eur_stmt = IncomeStatementSchema(currency=CurrencyCode.EUR)
        
        assert usd_stmt.currency == CurrencyCode.USD
        assert eur_stmt.currency == CurrencyCode.EUR
    
    def test_edge_case_zero_values(self):
        """Test income statement with zero values"""
        is_stmt = IncomeStatementSchema(
            total_revenue=IncomeStatementLineItem(
                name="Total Revenue",
                current_period=FinancialAmount(value=Decimal('0'))
            ),
            cost_of_revenue=IncomeStatementLineItem(
                name="Cost of Revenue",
                current_period=FinancialAmount(value=Decimal('0'))
            ),
            gross_profit=IncomeStatementLineItem(
                name="Gross Profit",
                current_period=FinancialAmount(value=Decimal('0'))
            )
        )
        
        # Zero calculations should be valid
        is_valid, errors = is_stmt.validate_gross_profit_calculation()
        assert is_valid is True
    
    def test_negative_values_handling(self):
        """Test income statement with negative values (losses)"""
        is_stmt = IncomeStatementSchema(
            total_revenue=IncomeStatementLineItem(
                name="Total Revenue",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            cost_of_revenue=IncomeStatementLineItem(
                name="Cost of Revenue",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            gross_profit=IncomeStatementLineItem(
                name="Gross Profit",
                current_period=FinancialAmount(value=Decimal('-50000'))  # Gross loss
            )
        )
        
        # Should handle negative gross profit correctly
        is_valid, errors = is_stmt.validate_gross_profit_calculation()
        assert is_valid is True
    
    def test_comprehensive_income_statement_example(self):
        """Test a comprehensive income statement with all major components"""
        is_stmt = IncomeStatementSchema(
            # Revenue
            total_revenue=IncomeStatementLineItem(
                name="Total Revenue",
                current_period=FinancialAmount(value=Decimal('2000000'))
            ),
            product_revenue=IncomeStatementLineItem(
                name="Product Revenue",
                current_period=FinancialAmount(value=Decimal('1500000'))
            ),
            service_revenue=IncomeStatementLineItem(
                name="Service Revenue",
                current_period=FinancialAmount(value=Decimal('500000'))
            ),
            
            # Cost of Revenue
            cost_of_revenue=IncomeStatementLineItem(
                name="Cost of Revenue",
                current_period=FinancialAmount(value=Decimal('1200000'))
            ),
            gross_profit=IncomeStatementLineItem(
                name="Gross Profit",
                current_period=FinancialAmount(value=Decimal('800000'))
            ),
            
            # Operating Expenses
            research_and_development=IncomeStatementLineItem(
                name="Research and Development",
                current_period=FinancialAmount(value=Decimal('200000'))
            ),
            sales_and_marketing=IncomeStatementLineItem(
                name="Sales and Marketing",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            general_and_administrative=IncomeStatementLineItem(
                name="General and Administrative",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            depreciation_and_amortization=IncomeStatementLineItem(
                name="Depreciation and Amortization",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            total_operating_expenses=IncomeStatementLineItem(
                name="Total Operating Expenses",
                current_period=FinancialAmount(value=Decimal('500000'))
            ),
            
            # Operating Income
            operating_income=IncomeStatementLineItem(
                name="Operating Income",
                current_period=FinancialAmount(value=Decimal('300000'))
            ),
            
            # Non-Operating Items
            interest_income=IncomeStatementLineItem(
                name="Interest Income",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            interest_expense=IncomeStatementLineItem(
                name="Interest Expense",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            other_non_operating_income=IncomeStatementLineItem(
                name="Other Non-Operating Income",
                current_period=FinancialAmount(value=Decimal('5000'))
            ),
            total_non_operating_income=IncomeStatementLineItem(
                name="Total Non-Operating Income",
                current_period=FinancialAmount(value=Decimal('-5000'))
            ),
            
            # Pre-Tax and Tax
            income_before_taxes=IncomeStatementLineItem(
                name="Income Before Taxes",
                current_period=FinancialAmount(value=Decimal('295000'))
            ),
            total_income_tax_expense=IncomeStatementLineItem(
                name="Total Income Tax Expense",
                current_period=FinancialAmount(value=Decimal('73750'))  # 25% tax rate
            ),
            effective_tax_rate=IncomeStatementLineItem(
                name="Effective Tax Rate",
                current_period=FinancialAmount(value=Decimal('25.0'))
            ),
            
            # Net Income
            net_income=IncomeStatementLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('221250'))
            ),
            
            # Per Share Data
            weighted_average_shares_basic=IncomeStatementLineItem(
                name="Weighted Average Shares - Basic",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            weighted_average_shares_diluted=IncomeStatementLineItem(
                name="Weighted Average Shares - Diluted",
                current_period=FinancialAmount(value=Decimal('21000'))
            ),
            basic_earnings_per_share=IncomeStatementLineItem(
                name="Basic Earnings Per Share",
                current_period=FinancialAmount(value=Decimal('11.0625'))
            ),
            diluted_earnings_per_share=IncomeStatementLineItem(
                name="Diluted Earnings Per Share",
                current_period=FinancialAmount(value=Decimal('10.535714'))
            ),
            
            # Metadata
            accounting_standard=AccountingStandard.US_GAAP,
            currency=CurrencyCode.USD,
            scale="thousands",
            period_type=PeriodType.ANNUAL
        )
        
        # Validate the comprehensive income statement
        is_valid, errors = is_stmt.validate_all_relationships()
        assert is_valid is True
        assert len(errors) == 0
        
        # Test individual validations
        gross_profit_valid, gp_errors = is_stmt.validate_gross_profit_calculation()
        assert gross_profit_valid is True
        
        operating_expenses_valid, oe_errors = is_stmt.validate_operating_expenses_total()
        assert operating_expenses_valid is True
        
        operating_income_valid, oi_errors = is_stmt.validate_operating_income_calculation()
        assert operating_income_valid is True
        
        net_income_valid, ni_errors = is_stmt.validate_net_income_calculation()
        assert net_income_valid is True
        
        eps_valid, eps_errors = is_stmt.validate_earnings_per_share_calculation()
        assert eps_valid is True
        
        tax_rate_valid, tr_errors = is_stmt.validate_effective_tax_rate()
        assert tax_rate_valid is True