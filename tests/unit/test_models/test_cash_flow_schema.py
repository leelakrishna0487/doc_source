"""
Unit tests for Cash Flow Statement schema validation and business rules.
Tests comprehensive validation including cash flow relationships and reconciliation.
"""

import pytest
from decimal import Decimal
from datetime import date
from app.models.pydantic.financial_models import (
    CashFlowStatementSchema,
    CashFlowLineItem,
    FinancialAmount,
    CurrencyCode,
    AccountingStandard
)


class TestCashFlowLineItem:
    """Test CashFlowLineItem model"""
    
    def test_create_line_item_minimal(self):
        """Test creating line item with minimal data"""
        item = CashFlowLineItem(name="Net Income")
        assert item.name == "Net Income"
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
        
        item = CashFlowLineItem(
            name="Net Income",
            current_period=current_amount,
            prior_period=prior_amount
        )
        
        assert item.name == "Net Income"
        assert item.current_period.value == Decimal('100000')
        assert item.prior_period.value == Decimal('95000')
        assert item.current_period.currency == CurrencyCode.USD


class TestCashFlowStatementSchema:
    """Test CashFlowStatementSchema model and validation"""
    
    def create_sample_cash_flow_statement(self) -> CashFlowStatementSchema:
        """Create a sample cash flow statement for testing"""
        return CashFlowStatementSchema(
            # Operating Activities
            net_income=CashFlowLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            depreciation_and_amortization=CashFlowLineItem(
                name="Depreciation and Amortization",
                current_period=FinancialAmount(value=Decimal('25000'))
            ),
            stock_based_compensation=CashFlowLineItem(
                name="Stock-based Compensation",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            
            # Working Capital Changes
            accounts_receivable_change=CashFlowLineItem(
                name="Change in Accounts Receivable",
                current_period=FinancialAmount(value=Decimal('-5000'))  # Increase in AR
            ),
            inventory_change=CashFlowLineItem(
                name="Change in Inventory",
                current_period=FinancialAmount(value=Decimal('-3000'))  # Increase in inventory
            ),
            accounts_payable_change=CashFlowLineItem(
                name="Change in Accounts Payable",
                current_period=FinancialAmount(value=Decimal('4000'))  # Increase in AP
            ),
            other_working_capital_changes=CashFlowLineItem(
                name="Other Working Capital Changes",
                current_period=FinancialAmount(value=Decimal('1000'))
            ),
            total_working_capital_changes=CashFlowLineItem(
                name="Total Working Capital Changes",
                current_period=FinancialAmount(value=Decimal('-3000'))  # Net use of cash
            ),
            
            other_operating_activities=CashFlowLineItem(
                name="Other Operating Activities",
                current_period=FinancialAmount(value=Decimal('2000'))
            ),
            net_cash_from_operating_activities=CashFlowLineItem(
                name="Net Cash from Operating Activities",
                current_period=FinancialAmount(value=Decimal('134000'))
            ),
            
            # Investing Activities
            capital_expenditures=CashFlowLineItem(
                name="Capital Expenditures",
                current_period=FinancialAmount(value=Decimal('-30000'))  # Cash outflow
            ),
            acquisitions_net_of_cash=CashFlowLineItem(
                name="Acquisitions, net of cash",
                current_period=FinancialAmount(value=Decimal('-20000'))  # Cash outflow
            ),
            investments_purchased=CashFlowLineItem(
                name="Investments Purchased",
                current_period=FinancialAmount(value=Decimal('-15000'))  # Cash outflow
            ),
            investments_sold=CashFlowLineItem(
                name="Investments Sold",
                current_period=FinancialAmount(value=Decimal('10000'))  # Cash inflow
            ),
            other_investing_activities=CashFlowLineItem(
                name="Other Investing Activities",
                current_period=FinancialAmount(value=Decimal('5000'))
            ),
            net_cash_from_investing_activities=CashFlowLineItem(
                name="Net Cash from Investing Activities",
                current_period=FinancialAmount(value=Decimal('-50000'))  # Net cash outflow
            ),
            
            # Financing Activities
            debt_proceeds=CashFlowLineItem(
                name="Debt Proceeds",
                current_period=FinancialAmount(value=Decimal('25000'))  # Cash inflow
            ),
            debt_repayments=CashFlowLineItem(
                name="Debt Repayments",
                current_period=FinancialAmount(value=Decimal('-15000'))  # Cash outflow
            ),
            share_repurchases=CashFlowLineItem(
                name="Share Repurchases",
                current_period=FinancialAmount(value=Decimal('-20000'))  # Cash outflow
            ),
            total_dividends_paid=CashFlowLineItem(
                name="Dividends Paid",
                current_period=FinancialAmount(value=Decimal('-8000'))  # Cash outflow
            ),
            other_financing_activities=CashFlowLineItem(
                name="Other Financing Activities",
                current_period=FinancialAmount(value=Decimal('3000'))
            ),
            net_cash_from_financing_activities=CashFlowLineItem(
                name="Net Cash from Financing Activities",
                current_period=FinancialAmount(value=Decimal('-15000'))  # Net cash outflow
            ),
            
            # Summary
            net_change_in_cash=CashFlowLineItem(
                name="Net Change in Cash",
                current_period=FinancialAmount(value=Decimal('69000'))  # 134000 - 50000 - 15000
            ),
            cash_beginning_of_period=CashFlowLineItem(
                name="Cash at Beginning of Period",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            cash_end_of_period=CashFlowLineItem(
                name="Cash at End of Period",
                current_period=FinancialAmount(value=Decimal('119000'))  # 50000 + 69000
            )
        )
    
    def test_create_cash_flow_statement_minimal(self):
        """Test creating cash flow statement with minimal data"""
        cf_stmt = CashFlowStatementSchema()
        assert cf_stmt.method == "indirect"
        assert cf_stmt.accounting_standard == AccountingStandard.US_GAAP
        assert cf_stmt.currency == CurrencyCode.USD
        assert cf_stmt.scale == "thousands"
        assert cf_stmt.reconciliation_validated is False
    
    def test_create_cash_flow_statement_with_data(self):
        """Test creating cash flow statement with sample data"""
        cf_stmt = self.create_sample_cash_flow_statement()
        assert cf_stmt.net_income.current_period.value == Decimal('100000')
        assert cf_stmt.net_cash_from_operating_activities.current_period.value == Decimal('134000')
        assert cf_stmt.net_cash_from_investing_activities.current_period.value == Decimal('-50000')
        assert cf_stmt.net_cash_from_financing_activities.current_period.value == Decimal('-15000')
    
    def test_method_validation(self):
        """Test cash flow method validation"""
        # Valid methods
        cf_indirect = CashFlowStatementSchema(method="indirect")
        cf_direct = CashFlowStatementSchema(method="direct")
        assert cf_indirect.method == "indirect"
        assert cf_direct.method == "direct"
        
        # Invalid method should raise validation error
        with pytest.raises(ValueError, match="Method must be 'direct' or 'indirect'"):
            CashFlowStatementSchema(method="invalid")
    
    def test_working_capital_changes_validation_success(self):
        """Test successful working capital changes validation"""
        cf_stmt = self.create_sample_cash_flow_statement()
        is_valid, errors = cf_stmt.validate_working_capital_changes_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_working_capital_changes_validation_failure(self):
        """Test working capital changes validation failure"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Modify total to create mismatch
        cf_stmt.total_working_capital_changes.current_period.value = Decimal('-10000')
        
        is_valid, errors = cf_stmt.validate_working_capital_changes_total()
        assert is_valid is False
        assert "Working capital components" in errors[0]
    
    def test_operating_activities_validation_success(self):
        """Test successful operating activities validation"""
        cf_stmt = self.create_sample_cash_flow_statement()
        is_valid, errors = cf_stmt.validate_operating_activities_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_operating_activities_validation_failure(self):
        """Test operating activities validation failure"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Modify operating cash flow to create calculation error
        cf_stmt.net_cash_from_operating_activities.current_period.value = Decimal('200000')
        
        is_valid, errors = cf_stmt.validate_operating_activities_total()
        assert is_valid is False
        assert "Operating activities calculation failed" in errors[0]
    
    def test_investing_activities_validation_success(self):
        """Test successful investing activities validation"""
        cf_stmt = self.create_sample_cash_flow_statement()
        is_valid, errors = cf_stmt.validate_investing_activities_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_investing_activities_validation_failure(self):
        """Test investing activities validation failure"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Modify investing total to create mismatch
        cf_stmt.net_cash_from_investing_activities.current_period.value = Decimal('-100000')
        
        is_valid, errors = cf_stmt.validate_investing_activities_total()
        assert is_valid is False
        assert "Investing activities components" in errors[0]
    
    def test_financing_activities_validation_success(self):
        """Test successful financing activities validation"""
        cf_stmt = self.create_sample_cash_flow_statement()
        is_valid, errors = cf_stmt.validate_financing_activities_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_financing_activities_validation_failure(self):
        """Test financing activities validation failure"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Modify financing total to create mismatch
        cf_stmt.net_cash_from_financing_activities.current_period.value = Decimal('-50000')
        
        is_valid, errors = cf_stmt.validate_financing_activities_total()
        assert is_valid is False
        assert "Financing activities components" in errors[0]
    
    def test_net_change_in_cash_validation_success(self):
        """Test successful net change in cash validation"""
        cf_stmt = self.create_sample_cash_flow_statement()
        is_valid, errors = cf_stmt.validate_net_change_in_cash_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_net_change_in_cash_validation_failure(self):
        """Test net change in cash validation failure"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Modify net change to create calculation error
        cf_stmt.net_change_in_cash.current_period.value = Decimal('100000')
        
        is_valid, errors = cf_stmt.validate_net_change_in_cash_calculation()
        assert is_valid is False
        assert "Net change in cash calculation failed" in errors[0]
    
    def test_cash_reconciliation_validation_success(self):
        """Test successful cash reconciliation validation"""
        cf_stmt = self.create_sample_cash_flow_statement()
        is_valid, errors = cf_stmt.validate_cash_reconciliation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_cash_reconciliation_validation_failure(self):
        """Test cash reconciliation validation failure"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Modify ending cash to create reconciliation error
        cf_stmt.cash_end_of_period.current_period.value = Decimal('150000')
        
        is_valid, errors = cf_stmt.validate_cash_reconciliation()
        assert is_valid is False
        assert "Cash reconciliation failed" in errors[0]
    
    def test_validate_all_relationships_success(self):
        """Test comprehensive relationship validation success"""
        cf_stmt = self.create_sample_cash_flow_statement()
        is_valid, errors = cf_stmt.validate_all_cash_flow_relationships()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_all_relationships_multiple_failures(self):
        """Test comprehensive relationship validation with multiple failures"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Create multiple validation failures
        cf_stmt.total_working_capital_changes.current_period.value = Decimal('-10000')  # Working capital error
        cf_stmt.net_cash_from_operating_activities.current_period.value = Decimal('200000')  # Operating error
        cf_stmt.cash_end_of_period.current_period.value = Decimal('150000')  # Reconciliation error
        
        is_valid, errors = cf_stmt.validate_all_cash_flow_relationships()
        assert is_valid is False
        assert len(errors) >= 3
    
    def test_validation_with_tolerance(self):
        """Test validation with different tolerance levels"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Create small calculation error within tolerance
        cf_stmt.total_working_capital_changes.current_period.value = Decimal('-3030')  # 1% difference
        
        # Should pass with 2% tolerance
        is_valid, errors = cf_stmt.validate_working_capital_changes_total(tolerance=0.02)
        assert is_valid is True
        
        # Should fail with 0.5% tolerance
        is_valid, errors = cf_stmt.validate_working_capital_changes_total(tolerance=0.005)
        assert is_valid is False
    
    def test_validation_with_missing_data(self):
        """Test validation gracefully handles missing data"""
        cf_stmt = CashFlowStatementSchema(
            net_income=CashFlowLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('100000'))
            )
            # Missing other components
        )
        
        # Should skip validation when data is missing
        is_valid, errors = cf_stmt.validate_operating_activities_total()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validation_with_fx_effects(self):
        """Test validation with foreign exchange effects"""
        cf_stmt = self.create_sample_cash_flow_statement()
        # Add FX effects
        cf_stmt.effect_of_exchange_rate_changes = CashFlowLineItem(
            name="Effect of Exchange Rate Changes",
            current_period=FinancialAmount(value=Decimal('1000'))
        )
        # Adjust net change to include FX effects
        cf_stmt.net_change_in_cash.current_period.value = Decimal('70000')  # 69000 + 1000
        
        is_valid, errors = cf_stmt.validate_net_change_in_cash_calculation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_multi_period_data(self):
        """Test cash flow statement with multi-period data"""
        cf_stmt = CashFlowStatementSchema(
            net_income=CashFlowLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('100000')),
                prior_period=FinancialAmount(value=Decimal('95000')),
                two_years_prior=FinancialAmount(value=Decimal('90000'))
            )
        )
        
        assert cf_stmt.net_income.current_period.value == Decimal('100000')
        assert cf_stmt.net_income.prior_period.value == Decimal('95000')
        assert cf_stmt.net_income.two_years_prior.value == Decimal('90000')
    
    def test_different_methods(self):
        """Test cash flow statement with different methods"""
        indirect_stmt = CashFlowStatementSchema(method="indirect")
        direct_stmt = CashFlowStatementSchema(method="direct")
        
        assert indirect_stmt.method == "indirect"
        assert direct_stmt.method == "direct"
    
    def test_different_accounting_standards(self):
        """Test cash flow statement with different accounting standards"""
        gaap_stmt = CashFlowStatementSchema(accounting_standard=AccountingStandard.US_GAAP)
        ifrs_stmt = CashFlowStatementSchema(accounting_standard=AccountingStandard.IFRS)
        
        assert gaap_stmt.accounting_standard == AccountingStandard.US_GAAP
        assert ifrs_stmt.accounting_standard == AccountingStandard.IFRS
    
    def test_different_currencies(self):
        """Test cash flow statement with different currencies"""
        usd_stmt = CashFlowStatementSchema(currency=CurrencyCode.USD)
        eur_stmt = CashFlowStatementSchema(currency=CurrencyCode.EUR)
        
        assert usd_stmt.currency == CurrencyCode.USD
        assert eur_stmt.currency == CurrencyCode.EUR
    
    def test_edge_case_zero_values(self):
        """Test cash flow statement with zero values"""
        cf_stmt = CashFlowStatementSchema(
            net_change_in_cash=CashFlowLineItem(
                name="Net Change in Cash",
                current_period=FinancialAmount(value=Decimal('0'))
            ),
            cash_beginning_of_period=CashFlowLineItem(
                name="Cash at Beginning",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            cash_end_of_period=CashFlowLineItem(
                name="Cash at End",
                current_period=FinancialAmount(value=Decimal('100000'))
            )
        )
        
        # Zero net change should be valid
        is_valid, errors = cf_stmt.validate_cash_reconciliation()
        assert is_valid is True
    
    def test_negative_cash_flows(self):
        """Test cash flow statement with negative cash flows (cash usage)"""
        cf_stmt = CashFlowStatementSchema(
            net_cash_from_operating_activities=CashFlowLineItem(
                name="Net Cash from Operating Activities",
                current_period=FinancialAmount(value=Decimal('-10000'))  # Cash usage
            ),
            net_cash_from_investing_activities=CashFlowLineItem(
                name="Net Cash from Investing Activities",
                current_period=FinancialAmount(value=Decimal('-50000'))  # Cash usage
            ),
            net_cash_from_financing_activities=CashFlowLineItem(
                name="Net Cash from Financing Activities",
                current_period=FinancialAmount(value=Decimal('80000'))  # Cash generation
            ),
            net_change_in_cash=CashFlowLineItem(
                name="Net Change in Cash",
                current_period=FinancialAmount(value=Decimal('20000'))  # Net cash generation
            )
        )
        
        # Should handle negative cash flows correctly
        is_valid, errors = cf_stmt.validate_net_change_in_cash_calculation()
        assert is_valid is True
    
    def test_comprehensive_cash_flow_statement_example(self):
        """Test a comprehensive cash flow statement with all major components"""
        cf_stmt = CashFlowStatementSchema(
            # Operating Activities
            net_income=CashFlowLineItem(
                name="Net Income",
                current_period=FinancialAmount(value=Decimal('200000'))
            ),
            depreciation_and_amortization=CashFlowLineItem(
                name="Depreciation and Amortization",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            stock_based_compensation=CashFlowLineItem(
                name="Stock-based Compensation",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            impairment_charges=CashFlowLineItem(
                name="Impairment Charges",
                current_period=FinancialAmount(value=Decimal('5000'))
            ),
            deferred_tax_expense=CashFlowLineItem(
                name="Deferred Tax Expense",
                current_period=FinancialAmount(value=Decimal('8000'))
            ),
            
            # Working Capital Changes
            accounts_receivable_change=CashFlowLineItem(
                name="Change in Accounts Receivable",
                current_period=FinancialAmount(value=Decimal('-10000'))
            ),
            inventory_change=CashFlowLineItem(
                name="Change in Inventory",
                current_period=FinancialAmount(value=Decimal('-8000'))
            ),
            prepaid_expenses_change=CashFlowLineItem(
                name="Change in Prepaid Expenses",
                current_period=FinancialAmount(value=Decimal('-2000'))
            ),
            accounts_payable_change=CashFlowLineItem(
                name="Change in Accounts Payable",
                current_period=FinancialAmount(value=Decimal('12000'))
            ),
            accrued_liabilities_change=CashFlowLineItem(
                name="Change in Accrued Liabilities",
                current_period=FinancialAmount(value=Decimal('6000'))
            ),
            deferred_revenue_change=CashFlowLineItem(
                name="Change in Deferred Revenue",
                current_period=FinancialAmount(value=Decimal('4000'))
            ),
            other_working_capital_changes=CashFlowLineItem(
                name="Other Working Capital Changes",
                current_period=FinancialAmount(value=Decimal('1000'))
            ),
            total_working_capital_changes=CashFlowLineItem(
                name="Total Working Capital Changes",
                current_period=FinancialAmount(value=Decimal('3000'))
            ),
            
            other_operating_activities=CashFlowLineItem(
                name="Other Operating Activities",
                current_period=FinancialAmount(value=Decimal('4000'))
            ),
            net_cash_from_operating_activities=CashFlowLineItem(
                name="Net Cash from Operating Activities",
                current_period=FinancialAmount(value=Decimal('290000'))
            ),
            
            # Investing Activities
            capital_expenditures=CashFlowLineItem(
                name="Capital Expenditures",
                current_period=FinancialAmount(value=Decimal('-75000'))
            ),
            acquisitions_net_of_cash=CashFlowLineItem(
                name="Acquisitions, net of cash",
                current_period=FinancialAmount(value=Decimal('-50000'))
            ),
            asset_sales=CashFlowLineItem(
                name="Asset Sales",
                current_period=FinancialAmount(value=Decimal('15000'))
            ),
            investments_purchased=CashFlowLineItem(
                name="Investments Purchased",
                current_period=FinancialAmount(value=Decimal('-30000'))
            ),
            investments_sold=CashFlowLineItem(
                name="Investments Sold",
                current_period=FinancialAmount(value=Decimal('25000'))
            ),
            other_investing_activities=CashFlowLineItem(
                name="Other Investing Activities",
                current_period=FinancialAmount(value=Decimal('5000'))
            ),
            net_cash_from_investing_activities=CashFlowLineItem(
                name="Net Cash from Investing Activities",
                current_period=FinancialAmount(value=Decimal('-110000'))
            ),
            
            # Financing Activities
            debt_proceeds=CashFlowLineItem(
                name="Debt Proceeds",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            debt_repayments=CashFlowLineItem(
                name="Debt Repayments",
                current_period=FinancialAmount(value=Decimal('-60000'))
            ),
            equity_issued=CashFlowLineItem(
                name="Equity Issued",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            share_repurchases=CashFlowLineItem(
                name="Share Repurchases",
                current_period=FinancialAmount(value=Decimal('-40000'))
            ),
            total_dividends_paid=CashFlowLineItem(
                name="Dividends Paid",
                current_period=FinancialAmount(value=Decimal('-25000'))
            ),
            employee_stock_plan_activity=CashFlowLineItem(
                name="Employee Stock Plan Activity",
                current_period=FinancialAmount(value=Decimal('8000'))
            ),
            tax_withholding_stock_plans=CashFlowLineItem(
                name="Tax Withholding on Stock Plans",
                current_period=FinancialAmount(value=Decimal('-3000'))
            ),
            other_financing_activities=CashFlowLineItem(
                name="Other Financing Activities",
                current_period=FinancialAmount(value=Decimal('2000'))
            ),
            net_cash_from_financing_activities=CashFlowLineItem(
                name="Net Cash from Financing Activities",
                current_period=FinancialAmount(value=Decimal('2000'))
            ),
            
            # Summary
            effect_of_exchange_rate_changes=CashFlowLineItem(
                name="Effect of Exchange Rate Changes",
                current_period=FinancialAmount(value=Decimal('3000'))
            ),
            net_change_in_cash=CashFlowLineItem(
                name="Net Change in Cash",
                current_period=FinancialAmount(value=Decimal('185000'))  # 290000 - 110000 + 2000 + 3000
            ),
            cash_beginning_of_period=CashFlowLineItem(
                name="Cash at Beginning of Period",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            cash_end_of_period=CashFlowLineItem(
                name="Cash at End of Period",
                current_period=FinancialAmount(value=Decimal('285000'))  # 100000 + 185000
            ),
            
            # Metadata
            method="indirect",
            accounting_standard=AccountingStandard.US_GAAP,
            currency=CurrencyCode.USD,
            scale="thousands"
        )
        
        # Validate the comprehensive cash flow statement
        is_valid, errors = cf_stmt.validate_all_cash_flow_relationships()
        assert is_valid is True
        assert len(errors) == 0
        
        # Test individual validations
        operating_valid, op_errors = cf_stmt.validate_operating_activities_total()
        assert operating_valid is True
        
        working_capital_valid, wc_errors = cf_stmt.validate_working_capital_changes_total()
        assert working_capital_valid is True
        
        investing_valid, inv_errors = cf_stmt.validate_investing_activities_total()
        assert investing_valid is True
        
        financing_valid, fin_errors = cf_stmt.validate_financing_activities_total()
        assert financing_valid is True
        
        net_change_valid, nc_errors = cf_stmt.validate_net_change_in_cash_calculation()
        assert net_change_valid is True
        
        reconciliation_valid, rec_errors = cf_stmt.validate_cash_reconciliation()
        assert reconciliation_valid is True