"""
Unit tests for Balance Sheet schema validation and business rules.
Tests comprehensive validation including balance equation and component totals.
"""

import pytest
from decimal import Decimal
from datetime import date
from app.models.pydantic.financial_models import (
    BalanceSheetSchema,
    BalanceSheetLineItem,
    FinancialAmount,
    CurrencyCode,
    AccountingStandard
)


class TestBalanceSheetLineItem:
    """Test BalanceSheetLineItem model"""
    
    def test_create_line_item_minimal(self):
        """Test creating line item with minimal data"""
        item = BalanceSheetLineItem(name="Cash and Cash Equivalents")
        assert item.name == "Cash and Cash Equivalents"
        assert item.current_period is None
        assert item.prior_period is None
        assert item.two_years_prior is None
    
    def test_create_line_item_with_amounts(self):
        """Test creating line item with financial amounts"""
        current_amount = FinancialAmount(
            value=Decimal('100000'),
            currency=CurrencyCode.USD,
            scale="thousands"
        )
        prior_amount = FinancialAmount(
            value=Decimal('95000'),
            currency=CurrencyCode.USD,
            scale="thousands"
        )
        
        item = BalanceSheetLineItem(
            name="Cash and Cash Equivalents",
            current_period=current_amount,
            prior_period=prior_amount
        )
        
        assert item.name == "Cash and Cash Equivalents"
        assert item.current_period.value == Decimal('100000')
        assert item.prior_period.value == Decimal('95000')
        assert item.current_period.currency == CurrencyCode.USD


class TestBalanceSheetSchema:
    """Test BalanceSheetSchema model and validation"""
    
    def create_sample_balance_sheet(self) -> BalanceSheetSchema:
        """Create a sample balance sheet for testing"""
        return BalanceSheetSchema(
            cash_and_cash_equivalents=BalanceSheetLineItem(
                name="Cash and Cash Equivalents",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            accounts_receivable_net=BalanceSheetLineItem(
                name="Accounts Receivable, Net",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            inventory_total=BalanceSheetLineItem(
                name="Total Inventory",
                current_period=FinancialAmount(value=Decimal('75000'))
            ),
            other_current_assets=BalanceSheetLineItem(
                name="Other Current Assets",
                current_period=FinancialAmount(value=Decimal('25000'))
            ),
            total_current_assets=BalanceSheetLineItem(
                name="Total Current Assets",
                current_period=FinancialAmount(value=Decimal('250000'))
            ),
            property_plant_equipment_net=BalanceSheetLineItem(
                name="Property, Plant and Equipment, Net",
                current_period=FinancialAmount(value=Decimal('200000'))
            ),
            goodwill=BalanceSheetLineItem(
                name="Goodwill",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('500000'))
            ),
            accounts_payable=BalanceSheetLineItem(
                name="Accounts Payable",
                current_period=FinancialAmount(value=Decimal('30000'))
            ),
            accrued_liabilities=BalanceSheetLineItem(
                name="Accrued Liabilities",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            short_term_debt=BalanceSheetLineItem(
                name="Short-term Debt",
                current_period=FinancialAmount(value=Decimal('25000'))
            ),
            total_current_liabilities=BalanceSheetLineItem(
                name="Total Current Liabilities",
                current_period=FinancialAmount(value=Decimal('75000'))
            ),
            long_term_debt=BalanceSheetLineItem(
                name="Long-term Debt",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            total_liabilities=BalanceSheetLineItem(
                name="Total Liabilities",
                current_period=FinancialAmount(value=Decimal('225000'))
            ),
            common_stock=BalanceSheetLineItem(
                name="Common Stock",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            retained_earnings=BalanceSheetLineItem(
                name="Retained Earnings",
                current_period=FinancialAmount(value=Decimal('265000'))
            ),
            total_stockholders_equity=BalanceSheetLineItem(
                name="Total Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('275000'))
            ),
            total_liabilities_and_equity=BalanceSheetLineItem(
                name="Total Liabilities and Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('500000'))
            )
        )
    
    def test_create_balance_sheet_minimal(self):
        """Test creating balance sheet with minimal data"""
        bs = BalanceSheetSchema()
        assert bs.accounting_standard == AccountingStandard.US_GAAP
        assert bs.currency == CurrencyCode.USD
        assert bs.scale == "thousands"
        assert bs.balance_equation_validated is False
    
    def test_create_balance_sheet_with_data(self):
        """Test creating balance sheet with sample data"""
        bs = self.create_sample_balance_sheet()
        assert bs.total_assets.current_period.value == Decimal('500000')
        assert bs.total_liabilities.current_period.value == Decimal('225000')
        assert bs.total_stockholders_equity.current_period.value == Decimal('275000')
    
    def test_balance_equation_validation_success(self):
        """Test successful balance equation validation"""
        bs = self.create_sample_balance_sheet()
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_balance_equation_validation_failure(self):
        """Test balance equation validation failure"""
        bs = self.create_sample_balance_sheet()
        # Modify total assets to create imbalance
        bs.total_assets.current_period.value = Decimal('600000')
        
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is False
        assert len(errors) == 1
        assert "Balance equation validation failed" in errors[0]
    
    def test_balance_equation_validation_with_tolerance(self):
        """Test balance equation validation with tolerance"""
        bs = self.create_sample_balance_sheet()
        # Create small imbalance within tolerance
        bs.total_assets.current_period.value = Decimal('502000')  # 0.4% difference
        
        is_valid, errors = bs.validate_balance_equation(tolerance=0.01)  # 1% tolerance
        assert is_valid is True
        assert len(errors) == 0
        
        # Test with stricter tolerance
        is_valid, errors = bs.validate_balance_equation(tolerance=0.001)  # 0.1% tolerance
        assert is_valid is False
        assert len(errors) == 1
    
    def test_balance_equation_validation_missing_assets(self):
        """Test balance equation validation with missing total assets"""
        bs = BalanceSheetSchema(
            total_liabilities=BalanceSheetLineItem(
                name="Total Liabilities",
                current_period=FinancialAmount(value=Decimal('225000'))
            )
        )
        
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is False
        assert "Total assets is required" in errors[0]
    
    def test_balance_equation_validation_missing_liabilities_and_equity(self):
        """Test balance equation validation with missing liabilities and equity"""
        bs = BalanceSheetSchema(
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('500000'))
            )
        )
        
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is False
        assert "At least one of total liabilities" in errors[0]
    
    def test_current_assets_total_validation_success(self):
        """Test successful current assets total validation"""
        bs = self.create_sample_balance_sheet()
        is_valid, errors = bs.validate_current_assets_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_current_assets_total_validation_failure(self):
        """Test current assets total validation failure"""
        bs = self.create_sample_balance_sheet()
        # Modify total to create mismatch
        bs.total_current_assets.current_period.value = Decimal('300000')
        
        is_valid, errors = bs.validate_current_assets_total()
        assert is_valid is False
        assert "Current assets components" in errors[0]
    
    def test_current_liabilities_total_validation_success(self):
        """Test successful current liabilities total validation"""
        bs = self.create_sample_balance_sheet()
        is_valid, errors = bs.validate_current_liabilities_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_current_liabilities_total_validation_failure(self):
        """Test current liabilities total validation failure"""
        bs = self.create_sample_balance_sheet()
        # Modify total to create mismatch
        bs.total_current_liabilities.current_period.value = Decimal('100000')
        
        is_valid, errors = bs.validate_current_liabilities_total()
        assert is_valid is False
        assert "Current liabilities components" in errors[0]
    
    def test_validate_all_success(self):
        """Test comprehensive validation success"""
        bs = self.create_sample_balance_sheet()
        is_valid, errors = bs.validate_all()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_all_multiple_failures(self):
        """Test comprehensive validation with multiple failures"""
        bs = self.create_sample_balance_sheet()
        # Create multiple validation failures
        bs.total_assets.current_period.value = Decimal('600000')  # Balance equation failure
        bs.total_current_assets.current_period.value = Decimal('300000')  # Current assets failure
        
        is_valid, errors = bs.validate_all()
        assert is_valid is False
        assert len(errors) >= 2
    
    def test_treasury_stock_validation(self):
        """Test treasury stock validation (should typically be negative)"""
        # Positive treasury stock (unusual but allowed)
        bs = BalanceSheetSchema(
            treasury_stock=BalanceSheetLineItem(
                name="Treasury Stock",
                current_period=FinancialAmount(value=Decimal('10000'))
            )
        )
        # Should not raise validation error, just log warning
        assert bs.treasury_stock.current_period.value == Decimal('10000')
        
        # Negative treasury stock (typical)
        bs = BalanceSheetSchema(
            treasury_stock=BalanceSheetLineItem(
                name="Treasury Stock",
                current_period=FinancialAmount(value=Decimal('-10000'))
            )
        )
        assert bs.treasury_stock.current_period.value == Decimal('-10000')
    
    def test_multi_period_data(self):
        """Test balance sheet with multi-period data"""
        bs = BalanceSheetSchema(
            cash_and_cash_equivalents=BalanceSheetLineItem(
                name="Cash and Cash Equivalents",
                current_period=FinancialAmount(value=Decimal('100000')),
                prior_period=FinancialAmount(value=Decimal('95000')),
                two_years_prior=FinancialAmount(value=Decimal('90000'))
            )
        )
        
        assert bs.cash_and_cash_equivalents.current_period.value == Decimal('100000')
        assert bs.cash_and_cash_equivalents.prior_period.value == Decimal('95000')
        assert bs.cash_and_cash_equivalents.two_years_prior.value == Decimal('90000')
    
    def test_different_accounting_standards(self):
        """Test balance sheet with different accounting standards"""
        bs_gaap = BalanceSheetSchema(accounting_standard=AccountingStandard.US_GAAP)
        bs_ifrs = BalanceSheetSchema(accounting_standard=AccountingStandard.IFRS)
        
        assert bs_gaap.accounting_standard == AccountingStandard.US_GAAP
        assert bs_ifrs.accounting_standard == AccountingStandard.IFRS
    
    def test_different_currencies(self):
        """Test balance sheet with different currencies"""
        bs_usd = BalanceSheetSchema(currency=CurrencyCode.USD)
        bs_eur = BalanceSheetSchema(currency=CurrencyCode.EUR)
        
        assert bs_usd.currency == CurrencyCode.USD
        assert bs_eur.currency == CurrencyCode.EUR
    
    def test_edge_case_zero_values(self):
        """Test balance sheet with zero values"""
        bs = BalanceSheetSchema(
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('0'))
            ),
            total_liabilities_and_equity=BalanceSheetLineItem(
                name="Total Liabilities and Equity",
                current_period=FinancialAmount(value=Decimal('0'))
            )
        )
        
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is True  # Zero = Zero should be valid
    
    def test_edge_case_none_values(self):
        """Test balance sheet with None values in validation"""
        bs = BalanceSheetSchema(
            cash_and_cash_equivalents=BalanceSheetLineItem(
                name="Cash and Cash Equivalents",
                current_period=None  # None value
            ),
            total_current_assets=BalanceSheetLineItem(
                name="Total Current Assets",
                current_period=FinancialAmount(value=Decimal('100000'))
            )
        )
        
        # Should handle None values gracefully in validation
        is_valid, errors = bs.validate_current_assets_total()
        assert is_valid is False  # Should fail because components don't sum to total
    
    def test_comprehensive_balance_sheet_example(self):
        """Test a comprehensive balance sheet with all major components"""
        bs = BalanceSheetSchema(
            # Current Assets
            cash_and_cash_equivalents=BalanceSheetLineItem(
                name="Cash and Cash Equivalents",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            short_term_investments=BalanceSheetLineItem(
                name="Short-term Investments",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            accounts_receivable_net=BalanceSheetLineItem(
                name="Accounts Receivable, Net",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            inventory_total=BalanceSheetLineItem(
                name="Total Inventory",
                current_period=FinancialAmount(value=Decimal('80000'))
            ),
            prepaid_expenses=BalanceSheetLineItem(
                name="Prepaid Expenses",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            total_current_assets=BalanceSheetLineItem(
                name="Total Current Assets",
                current_period=FinancialAmount(value=Decimal('400000'))
            ),
            
            # Non-Current Assets
            property_plant_equipment_net=BalanceSheetLineItem(
                name="Property, Plant and Equipment, Net",
                current_period=FinancialAmount(value=Decimal('300000'))
            ),
            goodwill=BalanceSheetLineItem(
                name="Goodwill",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            intangible_assets_net=BalanceSheetLineItem(
                name="Intangible Assets, Net",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('850000'))
            ),
            
            # Current Liabilities
            accounts_payable=BalanceSheetLineItem(
                name="Accounts Payable",
                current_period=FinancialAmount(value=Decimal('60000'))
            ),
            accrued_liabilities=BalanceSheetLineItem(
                name="Accrued Liabilities",
                current_period=FinancialAmount(value=Decimal('40000'))
            ),
            short_term_debt=BalanceSheetLineItem(
                name="Short-term Debt",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            total_current_liabilities=BalanceSheetLineItem(
                name="Total Current Liabilities",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            
            # Non-Current Liabilities
            long_term_debt=BalanceSheetLineItem(
                name="Long-term Debt",
                current_period=FinancialAmount(value=Decimal('200000'))
            ),
            deferred_tax_liabilities=BalanceSheetLineItem(
                name="Deferred Tax Liabilities",
                current_period=FinancialAmount(value=Decimal('30000'))
            ),
            total_liabilities=BalanceSheetLineItem(
                name="Total Liabilities",
                current_period=FinancialAmount(value=Decimal('380000'))
            ),
            
            # Stockholders' Equity
            common_stock=BalanceSheetLineItem(
                name="Common Stock",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            additional_paid_in_capital=BalanceSheetLineItem(
                name="Additional Paid-in Capital",
                current_period=FinancialAmount(value=Decimal('200000'))
            ),
            retained_earnings=BalanceSheetLineItem(
                name="Retained Earnings",
                current_period=FinancialAmount(value=Decimal('250000'))
            ),
            treasury_stock=BalanceSheetLineItem(
                name="Treasury Stock",
                current_period=FinancialAmount(value=Decimal('-30000'))
            ),
            total_stockholders_equity=BalanceSheetLineItem(
                name="Total Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('470000'))
            ),
            total_liabilities_and_equity=BalanceSheetLineItem(
                name="Total Liabilities and Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('850000'))
            ),
            
            accounting_standard=AccountingStandard.US_GAAP,
            currency=CurrencyCode.USD,
            scale="thousands"
        )
        
        # Validate the comprehensive balance sheet
        is_valid, errors = bs.validate_all()
        assert is_valid is True
        assert len(errors) == 0
        
        # Test individual validations
        balance_valid, balance_errors = bs.validate_balance_equation()
        assert balance_valid is True
        
        current_assets_valid, ca_errors = bs.validate_current_assets_total()
        assert current_assets_valid is True
        
        current_liab_valid, cl_errors = bs.validate_current_liabilities_total()
        assert current_liab_valid is True