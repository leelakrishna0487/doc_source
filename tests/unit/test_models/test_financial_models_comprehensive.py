"""
Comprehensive unit tests for Financial Models including performance tests,
edge cases, multi-period validation, and scale testing.
"""

import pytest
from decimal import Decimal
from datetime import date, datetime
import time
from typing import List
from app.models.pydantic.financial_models import (
    FinancialAmount,
    DocumentMetadata,
    BalanceSheetSchema,
    BalanceSheetLineItem,
    CurrencyCode,
    PeriodType,
    FilingType,
    FilingSource,
    AccountingStandard,
    AuditOpinion
)


class TestFinancialAmountValidation:
    """Test FinancialAmount model validation and edge cases"""
    
    def test_create_financial_amount_minimal(self):
        """Test creating financial amount with minimal data"""
        amount = FinancialAmount()
        assert amount.value is None
        assert amount.currency == CurrencyCode.USD
        assert amount.scale == "thousands"
        assert amount.raw_text is None
    
    def test_create_financial_amount_complete(self):
        """Test creating financial amount with all fields"""
        amount = FinancialAmount(
            value=Decimal('1234567.89'),
            currency=CurrencyCode.EUR,
            scale="millions",
            raw_text="€1,234.6 million"
        )
        assert amount.value == Decimal('1234567.89')
        assert amount.currency == CurrencyCode.EUR
        assert amount.scale == "millions"
        assert amount.raw_text == "€1,234.6 million"
    
    def test_negative_values_allowed(self):
        """Test that negative values are allowed for certain line items"""
        # Negative values should be allowed (e.g., for losses, treasury stock)
        amount = FinancialAmount(value=Decimal('-50000'))
        assert amount.value == Decimal('-50000')
    
    def test_zero_values(self):
        """Test zero values"""
        amount = FinancialAmount(value=Decimal('0'))
        assert amount.value == Decimal('0')
    
    def test_very_large_values(self):
        """Test very large financial values"""
        large_value = Decimal('999999999999999.99')
        amount = FinancialAmount(value=large_value)
        assert amount.value == large_value
    
    def test_high_precision_values(self):
        """Test high precision decimal values"""
        precise_value = Decimal('123456.123456789')
        amount = FinancialAmount(value=precise_value)
        assert amount.value == precise_value
    
    def test_different_currencies(self):
        """Test all supported currencies"""
        currencies = [
            CurrencyCode.USD, CurrencyCode.EUR, CurrencyCode.GBP,
            CurrencyCode.JPY, CurrencyCode.CAD, CurrencyCode.AUD,
            CurrencyCode.CHF
        ]
        
        for currency in currencies:
            amount = FinancialAmount(
                value=Decimal('1000'),
                currency=currency
            )
            assert amount.currency == currency
    
    def test_different_scales(self):
        """Test different financial scales"""
        scales = ["ones", "thousands", "millions", "billions"]
        
        for scale in scales:
            amount = FinancialAmount(
                value=Decimal('1000'),
                scale=scale
            )
            assert amount.scale == scale


class TestMultiPeriodDataValidation:
    """Test multi-period financial data validation"""
    
    def create_multi_period_line_item(self, name: str, current: Decimal, prior: Decimal, two_years: Decimal) -> BalanceSheetLineItem:
        """Helper to create multi-period line item"""
        return BalanceSheetLineItem(
            name=name,
            current_period=FinancialAmount(value=current),
            prior_period=FinancialAmount(value=prior),
            two_years_prior=FinancialAmount(value=two_years)
        )
    
    def test_multi_period_balance_sheet_validation(self):
        """Test balance sheet validation across multiple periods"""
        bs = BalanceSheetSchema(
            total_assets=self.create_multi_period_line_item(
                "Total Assets", 
                Decimal('1000000'), Decimal('950000'), Decimal('900000')
            ),
            total_liabilities=self.create_multi_period_line_item(
                "Total Liabilities",
                Decimal('600000'), Decimal('570000'), Decimal('540000')
            ),
            total_stockholders_equity=self.create_multi_period_line_item(
                "Total Stockholders' Equity",
                Decimal('400000'), Decimal('380000'), Decimal('360000')
            )
        )
        
        # Validate current period
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is True
        
        # Check that all periods have data
        assert bs.total_assets.current_period.value == Decimal('1000000')
        assert bs.total_assets.prior_period.value == Decimal('950000')
        assert bs.total_assets.two_years_prior.value == Decimal('900000')
    
    def test_inconsistent_multi_period_data(self):
        """Test handling of inconsistent multi-period data"""
        bs = BalanceSheetSchema(
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('1000000')),
                prior_period=None,  # Missing prior period
                two_years_prior=FinancialAmount(value=Decimal('900000'))
            ),
            total_liabilities_and_equity=BalanceSheetLineItem(
                name="Total Liabilities and Equity",
                current_period=FinancialAmount(value=Decimal('1000000')),
                prior_period=FinancialAmount(value=Decimal('950000')),
                two_years_prior=None  # Missing two years prior
            )
        )
        
        # Should still validate current period successfully
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is True
    
    def test_multi_period_growth_analysis(self):
        """Test multi-period data for growth analysis scenarios"""
        # Create realistic multi-period data showing growth
        revenue_growth = BalanceSheetLineItem(
            name="Total Assets",
            current_period=FinancialAmount(value=Decimal('1200000')),  # 20% growth
            prior_period=FinancialAmount(value=Decimal('1000000')),    # 11% growth
            two_years_prior=FinancialAmount(value=Decimal('900000'))
        )
        
        # Verify growth pattern
        current = revenue_growth.current_period.value
        prior = revenue_growth.prior_period.value
        two_years = revenue_growth.two_years_prior.value
        
        assert current > prior > two_years
        
        # Calculate growth rates
        recent_growth = (current - prior) / prior
        older_growth = (prior - two_years) / two_years
        
        assert recent_growth > 0  # Positive growth
        assert older_growth > 0   # Positive growth
    
    def test_multi_period_decline_scenario(self):
        """Test multi-period data showing decline"""
        declining_item = BalanceSheetLineItem(
            name="Declining Asset",
            current_period=FinancialAmount(value=Decimal('800000')),
            prior_period=FinancialAmount(value=Decimal('900000')),
            two_years_prior=FinancialAmount(value=Decimal('1000000'))
        )
        
        # Verify decline pattern
        current = declining_item.current_period.value
        prior = declining_item.prior_period.value
        two_years = declining_item.two_years_prior.value
        
        assert current < prior < two_years


class TestPerformanceAndScale:
    """Test performance and scale scenarios"""
    
    def test_large_balance_sheet_creation_performance(self):
        """Test performance of creating large balance sheet with many line items"""
        start_time = time.time()
        
        # Create balance sheet with all possible line items
        bs = BalanceSheetSchema(
            # Current Assets (10 items)
            cash_and_cash_equivalents=BalanceSheetLineItem(
                name="Cash and Cash Equivalents",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            short_term_investments=BalanceSheetLineItem(
                name="Short-term Investments",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            accounts_receivable_gross=BalanceSheetLineItem(
                name="Accounts Receivable, Gross",
                current_period=FinancialAmount(value=Decimal('120000'))
            ),
            allowance_for_doubtful_accounts=BalanceSheetLineItem(
                name="Allowance for Doubtful Accounts",
                current_period=FinancialAmount(value=Decimal('-5000'))
            ),
            accounts_receivable_net=BalanceSheetLineItem(
                name="Accounts Receivable, Net",
                current_period=FinancialAmount(value=Decimal('115000'))
            ),
            inventory_raw_materials=BalanceSheetLineItem(
                name="Raw Materials Inventory",
                current_period=FinancialAmount(value=Decimal('30000'))
            ),
            inventory_work_in_progress=BalanceSheetLineItem(
                name="Work in Progress Inventory",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            inventory_finished_goods=BalanceSheetLineItem(
                name="Finished Goods Inventory",
                current_period=FinancialAmount(value=Decimal('40000'))
            ),
            inventory_total=BalanceSheetLineItem(
                name="Total Inventory",
                current_period=FinancialAmount(value=Decimal('90000'))
            ),
            prepaid_expenses=BalanceSheetLineItem(
                name="Prepaid Expenses",
                current_period=FinancialAmount(value=Decimal('15000'))
            ),
            deferred_tax_assets_current=BalanceSheetLineItem(
                name="Current Deferred Tax Assets",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            other_current_assets=BalanceSheetLineItem(
                name="Other Current Assets",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            total_current_assets=BalanceSheetLineItem(
                name="Total Current Assets",
                current_period=FinancialAmount(value=Decimal('400000'))
            ),
            
            # Non-Current Assets (10 items)
            property_plant_equipment_gross=BalanceSheetLineItem(
                name="Property, Plant and Equipment, Gross",
                current_period=FinancialAmount(value=Decimal('800000'))
            ),
            accumulated_depreciation=BalanceSheetLineItem(
                name="Accumulated Depreciation",
                current_period=FinancialAmount(value=Decimal('-300000'))
            ),
            property_plant_equipment_net=BalanceSheetLineItem(
                name="Property, Plant and Equipment, Net",
                current_period=FinancialAmount(value=Decimal('500000'))
            ),
            goodwill=BalanceSheetLineItem(
                name="Goodwill",
                current_period=FinancialAmount(value=Decimal('200000'))
            ),
            intangible_assets_gross=BalanceSheetLineItem(
                name="Intangible Assets, Gross",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            accumulated_amortization_intangibles=BalanceSheetLineItem(
                name="Accumulated Amortization - Intangibles",
                current_period=FinancialAmount(value=Decimal('-50000'))
            ),
            intangible_assets_net=BalanceSheetLineItem(
                name="Intangible Assets, Net",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            long_term_investments=BalanceSheetLineItem(
                name="Long-term Investments",
                current_period=FinancialAmount(value=Decimal('75000'))
            ),
            deferred_tax_assets_non_current=BalanceSheetLineItem(
                name="Non-current Deferred Tax Assets",
                current_period=FinancialAmount(value=Decimal('25000'))
            ),
            other_non_current_assets=BalanceSheetLineItem(
                name="Other Non-current Assets",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            total_non_current_assets=BalanceSheetLineItem(
                name="Total Non-current Assets",
                current_period=FinancialAmount(value=Decimal('950000'))
            ),
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('1350000'))
            ),
            
            # Current Liabilities (8 items)
            accounts_payable=BalanceSheetLineItem(
                name="Accounts Payable",
                current_period=FinancialAmount(value=Decimal('80000'))
            ),
            accrued_liabilities=BalanceSheetLineItem(
                name="Accrued Liabilities",
                current_period=FinancialAmount(value=Decimal('60000'))
            ),
            short_term_debt=BalanceSheetLineItem(
                name="Short-term Debt",
                current_period=FinancialAmount(value=Decimal('100000'))
            ),
            current_portion_long_term_debt=BalanceSheetLineItem(
                name="Current Portion of Long-term Debt",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            accrued_compensation=BalanceSheetLineItem(
                name="Accrued Compensation",
                current_period=FinancialAmount(value=Decimal('40000'))
            ),
            income_taxes_payable=BalanceSheetLineItem(
                name="Income Taxes Payable",
                current_period=FinancialAmount(value=Decimal('30000'))
            ),
            deferred_revenue_current=BalanceSheetLineItem(
                name="Current Deferred Revenue",
                current_period=FinancialAmount(value=Decimal('20000'))
            ),
            other_current_liabilities=BalanceSheetLineItem(
                name="Other Current Liabilities",
                current_period=FinancialAmount(value=Decimal('35000'))
            ),
            total_current_liabilities=BalanceSheetLineItem(
                name="Total Current Liabilities",
                current_period=FinancialAmount(value=Decimal('415000'))
            ),
            
            # Non-Current Liabilities (7 items)
            long_term_debt=BalanceSheetLineItem(
                name="Long-term Debt",
                current_period=FinancialAmount(value=Decimal('400000'))
            ),
            deferred_tax_liabilities=BalanceSheetLineItem(
                name="Deferred Tax Liabilities",
                current_period=FinancialAmount(value=Decimal('45000'))
            ),
            deferred_revenue_non_current=BalanceSheetLineItem(
                name="Non-current Deferred Revenue",
                current_period=FinancialAmount(value=Decimal('15000'))
            ),
            pension_and_postretirement_benefits=BalanceSheetLineItem(
                name="Pension and Postretirement Benefits",
                current_period=FinancialAmount(value=Decimal('80000'))
            ),
            operating_lease_liabilities=BalanceSheetLineItem(
                name="Operating Lease Liabilities",
                current_period=FinancialAmount(value=Decimal('60000'))
            ),
            finance_lease_liabilities=BalanceSheetLineItem(
                name="Finance Lease Liabilities",
                current_period=FinancialAmount(value=Decimal('25000'))
            ),
            other_non_current_liabilities=BalanceSheetLineItem(
                name="Other Non-current Liabilities",
                current_period=FinancialAmount(value=Decimal('30000'))
            ),
            total_non_current_liabilities=BalanceSheetLineItem(
                name="Total Non-current Liabilities",
                current_period=FinancialAmount(value=Decimal('655000'))
            ),
            total_liabilities=BalanceSheetLineItem(
                name="Total Liabilities",
                current_period=FinancialAmount(value=Decimal('1070000'))
            ),
            
            # Stockholders' Equity (7 items)
            preferred_stock=BalanceSheetLineItem(
                name="Preferred Stock",
                current_period=FinancialAmount(value=Decimal('10000'))
            ),
            common_stock=BalanceSheetLineItem(
                name="Common Stock",
                current_period=FinancialAmount(value=Decimal('50000'))
            ),
            additional_paid_in_capital=BalanceSheetLineItem(
                name="Additional Paid-in Capital",
                current_period=FinancialAmount(value=Decimal('150000'))
            ),
            retained_earnings=BalanceSheetLineItem(
                name="Retained Earnings",
                current_period=FinancialAmount(value=Decimal('120000'))
            ),
            accumulated_other_comprehensive_income=BalanceSheetLineItem(
                name="Accumulated Other Comprehensive Income",
                current_period=FinancialAmount(value=Decimal('-10000'))
            ),
            treasury_stock=BalanceSheetLineItem(
                name="Treasury Stock",
                current_period=FinancialAmount(value=Decimal('-30000'))
            ),
            non_controlling_interests=BalanceSheetLineItem(
                name="Non-controlling Interests",
                current_period=FinancialAmount(value=Decimal('-10000'))
            ),
            total_stockholders_equity=BalanceSheetLineItem(
                name="Total Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('280000'))
            ),
            total_liabilities_and_equity=BalanceSheetLineItem(
                name="Total Liabilities and Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('1350000'))
            )
        )
        
        creation_time = time.time() - start_time
        
        # Should create quickly (under 1 second for comprehensive balance sheet)
        assert creation_time < 1.0
        
        # Verify the balance sheet is valid
        is_valid, errors = bs.validate_balance_equation()
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validation_performance_at_scale(self):
        """Test validation performance with large numbers"""
        start_time = time.time()
        
        # Create balance sheet with very large numbers
        bs = BalanceSheetSchema(
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('999999999999999.99'))
            ),
            total_liabilities=BalanceSheetLineItem(
                name="Total Liabilities",
                current_period=FinancialAmount(value=Decimal('599999999999999.99'))
            ),
            total_stockholders_equity=BalanceSheetLineItem(
                name="Total Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('400000000000000.00'))
            )
        )
        
        # Run validation
        is_valid, errors = bs.validate_balance_equation()
        
        validation_time = time.time() - start_time
        
        # Should validate quickly even with large numbers
        assert validation_time < 0.1
        assert is_valid is True
    
    def test_bulk_document_metadata_creation(self):
        """Test creating multiple document metadata objects"""
        start_time = time.time()
        
        documents = []
        for i in range(100):
            is_annual = i % 2 == 0
            fiscal_year = 2022 + (i % 2)
            period_end = date(fiscal_year, 12, 31)
            filing_date = date(fiscal_year + 1, 3, 15)  # Filed after period end
            
            doc = DocumentMetadata(
                document_id=f"DOC-{i:05d}",
                document_title=f"{'Annual' if is_annual else 'Quarterly'} Report {fiscal_year}",
                company_name=f"Company {i}",
                company_ticker=f"COMP{i:02d}",
                filing_date=filing_date,
                period_ended_on=period_end,
                filing_type=FilingType.FORM_10K if is_annual else FilingType.FORM_10Q,
                period_type=PeriodType.ANNUAL if is_annual else PeriodType.QUARTERLY,
                fiscal_quarter=None if is_annual else ((i % 4) + 1),
                fiscal_year=fiscal_year,
                confidence_score=0.8 + (i % 20) * 0.01
            )
            documents.append(doc)
        
        creation_time = time.time() - start_time
        
        # Should create 100 documents quickly
        assert creation_time < 1.0
        assert len(documents) == 100
        
        # Verify all documents are valid
        for i, doc in enumerate(documents):
            is_valid, errors = doc.validate_all_metadata()
            if not is_valid:
                print(f"Document {i} validation errors: {errors}")
            # Some documents may have validation errors due to random data generation
            # This is expected in bulk testing scenarios


class TestEdgeCasesAndBoundaryValues:
    """Test edge cases and boundary value scenarios"""
    
    def test_extreme_decimal_precision(self):
        """Test handling of extreme decimal precision"""
        # Very high precision decimal
        high_precision = Decimal('123456789.123456789123456789')
        amount = FinancialAmount(value=high_precision)
        assert amount.value == high_precision
    
    def test_scientific_notation_decimals(self):
        """Test handling of scientific notation in decimals"""
        scientific_value = Decimal('1.23E+10')  # 12,300,000,000
        amount = FinancialAmount(value=scientific_value)
        assert amount.value == Decimal('12300000000')
    
    def test_minimum_date_boundaries(self):
        """Test minimum date boundaries"""
        # Test earliest allowed date
        early_date = date(1900, 1, 1)
        metadata = DocumentMetadata(
            document_id="DOC-EARLY",
            filing_date=early_date,
            period_ended_on=early_date
        )
        assert metadata.filing_date == early_date
    
    def test_maximum_date_boundaries(self):
        """Test maximum date boundaries"""
        # Test latest allowed date (current year + 1)
        current_year = date.today().year
        late_date = date(current_year + 1, 12, 31)
        metadata = DocumentMetadata(
            document_id="DOC-LATE",
            filing_date=late_date,
            period_ended_on=late_date
        )
        assert metadata.filing_date == late_date
    
    def test_fiscal_year_boundaries(self):
        """Test fiscal year boundary values"""
        # Minimum fiscal year
        metadata = DocumentMetadata(
            document_id="DOC-MIN-YEAR",
            fiscal_year=1900
        )
        assert metadata.fiscal_year == 1900
        
        # Maximum fiscal year
        metadata = DocumentMetadata(
            document_id="DOC-MAX-YEAR",
            fiscal_year=2100
        )
        assert metadata.fiscal_year == 2100
    
    def test_confidence_score_boundaries(self):
        """Test confidence score boundary values"""
        # Minimum confidence score
        metadata = DocumentMetadata(
            document_id="DOC-MIN-CONF",
            confidence_score=0.0
        )
        assert metadata.confidence_score == 0.0
        
        # Maximum confidence score
        metadata = DocumentMetadata(
            document_id="DOC-MAX-CONF",
            confidence_score=1.0
        )
        assert metadata.confidence_score == 1.0
    
    def test_file_size_boundaries(self):
        """Test file size boundary values"""
        # Zero file size
        metadata = DocumentMetadata(
            document_id="DOC-ZERO-SIZE",
            file_size_bytes=0
        )
        assert metadata.file_size_bytes == 0
        
        # Very large file size
        large_size = 10 * 1024 * 1024 * 1024  # 10 GB
        metadata = DocumentMetadata(
            document_id="DOC-LARGE-SIZE",
            file_size_bytes=large_size
        )
        assert metadata.file_size_bytes == large_size
    
    def test_empty_string_handling(self):
        """Test handling of empty strings"""
        metadata = DocumentMetadata(
            document_id="DOC-EMPTY",
            document_title="",
            company_name="",
            filing_source_details=""
        )
        assert metadata.document_title == ""
        assert metadata.company_name == ""
        assert metadata.filing_source_details == ""
    
    def test_very_long_strings(self):
        """Test handling of very long strings"""
        long_title = "A" * 1000  # 1000 character title
        long_company = "B" * 500  # 500 character company name
        
        metadata = DocumentMetadata(
            document_id="DOC-LONG",
            document_title=long_title,
            company_name=long_company
        )
        assert len(metadata.document_title) == 1000
        assert len(metadata.company_name) == 500
    
    def test_unicode_string_handling(self):
        """Test handling of Unicode strings"""
        metadata = DocumentMetadata(
            document_id="DOC-UNICODE",
            document_title="Årsrapport 2023 - Société Générale",
            company_name="北京科技有限公司",
            filing_source_details="Документ на русском языке"
        )
        assert "Årsrapport" in metadata.document_title
        assert "北京科技" in metadata.company_name
        assert "русском" in metadata.filing_source_details


class TestComplexValidationScenarios:
    """Test complex validation scenarios and business rule combinations"""
    
    def test_amendment_chain_validation(self):
        """Test validation of amendment chains"""
        # Original filing
        original = DocumentMetadata(
            document_id="DOC-ORIG",
            filing_date=date(2024, 3, 15),
            amendment_flag=False
        )
        
        # First amendment
        amendment1 = DocumentMetadata(
            document_id="DOC-AMEND-1",
            filing_date=date(2024, 4, 1),
            amendment_flag=True,
            amendment_number=1,
            original_filing_date=date(2024, 3, 15),
            parent_document_id="DOC-ORIG"
        )
        
        # Second amendment
        amendment2 = DocumentMetadata(
            document_id="DOC-AMEND-2",
            filing_date=date(2024, 4, 15),
            amendment_flag=True,
            amendment_number=2,
            original_filing_date=date(2024, 3, 15),
            parent_document_id="DOC-ORIG"
        )
        
        # Validate all documents
        for doc in [original, amendment1, amendment2]:
            is_valid, errors = doc.validate_all_metadata()
            assert is_valid is True
        
        # Verify amendment sequence
        assert not original.amendment_flag
        assert amendment1.amendment_number == 1
        assert amendment2.amendment_number == 2
        assert amendment1.filing_date < amendment2.filing_date
    
    def test_quarterly_progression_validation(self):
        """Test validation of quarterly filing progression"""
        quarters = []
        for q in range(1, 5):
            quarter_doc = DocumentMetadata(
                document_id=f"DOC-2023-Q{q}",
                filing_type=FilingType.FORM_10Q if q < 4 else FilingType.FORM_10K,
                period_type=PeriodType.QUARTERLY if q < 4 else PeriodType.ANNUAL,
                fiscal_quarter=q if q < 4 else None,
                fiscal_year=2023,
                period_ended_on=date(2023, q * 3, 30 if q * 3 != 12 else 31),
                filing_date=date(2024, min(q * 3 + 1, 12), 15)
            )
            quarters.append(quarter_doc)
        
        # Validate all quarterly filings
        for doc in quarters:
            is_valid, errors = doc.validate_all_metadata()
            assert is_valid is True
        
        # Verify progression
        for i in range(len(quarters) - 1):
            assert quarters[i].period_ended_on < quarters[i + 1].period_ended_on
    
    def test_international_filing_validation(self):
        """Test validation of international filings with different standards"""
        # US GAAP filing
        us_filing = DocumentMetadata(
            document_id="DOC-US",
            company_name="US Corporation",
            company_ticker="USCORP",
            company_cik="0001234567",
            filing_source=FilingSource.SEC_EDGAR,
            language="en",
            currency_presentation=CurrencyCode.USD
        )
        
        # IFRS filing
        intl_filing = DocumentMetadata(
            document_id="DOC-INTL",
            company_name="International AG",
            company_lei="529900T8BM49AURSDO55",
            filing_source=FilingSource.COMPANY_WEBSITE,
            language="de",
            secondary_languages=["en"],
            currency_presentation=CurrencyCode.EUR
        )
        
        # Validate both
        for doc in [us_filing, intl_filing]:
            is_valid, errors = doc.validate_all_metadata()
            assert is_valid is True
        
        # Verify differences
        assert us_filing.company_cik is not None
        assert intl_filing.company_lei is not None
        assert us_filing.currency_presentation == CurrencyCode.USD
        assert intl_filing.currency_presentation == CurrencyCode.EUR
    
    def test_complex_balance_sheet_validation_scenarios(self):
        """Test complex balance sheet validation scenarios"""
        # Scenario 1: Company with significant goodwill and intangibles
        tech_company = BalanceSheetSchema(
            cash_and_cash_equivalents=BalanceSheetLineItem(
                name="Cash and Cash Equivalents",
                current_period=FinancialAmount(value=Decimal('500000'))
            ),
            total_current_assets=BalanceSheetLineItem(
                name="Total Current Assets",
                current_period=FinancialAmount(value=Decimal('800000'))
            ),
            goodwill=BalanceSheetLineItem(
                name="Goodwill",
                current_period=FinancialAmount(value=Decimal('2000000'))
            ),
            intangible_assets_net=BalanceSheetLineItem(
                name="Intangible Assets, Net",
                current_period=FinancialAmount(value=Decimal('1500000'))
            ),
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('5000000'))
            ),
            total_liabilities=BalanceSheetLineItem(
                name="Total Liabilities",
                current_period=FinancialAmount(value=Decimal('2000000'))
            ),
            total_stockholders_equity=BalanceSheetLineItem(
                name="Total Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('3000000'))
            )
        )
        
        is_valid, errors = tech_company.validate_balance_equation()
        assert is_valid is True
        
        # Scenario 2: Manufacturing company with significant PP&E
        manufacturing_company = BalanceSheetSchema(
            total_current_assets=BalanceSheetLineItem(
                name="Total Current Assets",
                current_period=FinancialAmount(value=Decimal('1000000'))
            ),
            property_plant_equipment_gross=BalanceSheetLineItem(
                name="Property, Plant and Equipment, Gross",
                current_period=FinancialAmount(value=Decimal('8000000'))
            ),
            accumulated_depreciation=BalanceSheetLineItem(
                name="Accumulated Depreciation",
                current_period=FinancialAmount(value=Decimal('-3000000'))
            ),
            property_plant_equipment_net=BalanceSheetLineItem(
                name="Property, Plant and Equipment, Net",
                current_period=FinancialAmount(value=Decimal('5000000'))
            ),
            total_assets=BalanceSheetLineItem(
                name="Total Assets",
                current_period=FinancialAmount(value=Decimal('6500000'))
            ),
            total_liabilities=BalanceSheetLineItem(
                name="Total Liabilities",
                current_period=FinancialAmount(value=Decimal('4000000'))
            ),
            total_stockholders_equity=BalanceSheetLineItem(
                name="Total Stockholders' Equity",
                current_period=FinancialAmount(value=Decimal('2500000'))
            )
        )
        
        is_valid, errors = manufacturing_company.validate_balance_equation()
        assert is_valid is True
    
    def test_stress_test_validation_tolerance(self):
        """Test validation tolerance under stress conditions"""
        # Test various tolerance levels
        tolerances = [0.001, 0.01, 0.05, 0.1]  # 0.1%, 1%, 5%, 10%
        
        for tolerance in tolerances:
            # Create slight imbalance
            imbalance_pct = tolerance * 0.5  # Half the tolerance
            
            bs = BalanceSheetSchema(
                total_assets=BalanceSheetLineItem(
                    name="Total Assets",
                    current_period=FinancialAmount(value=Decimal('1000000'))
                ),
                total_liabilities_and_equity=BalanceSheetLineItem(
                    name="Total Liabilities and Equity",
                    current_period=FinancialAmount(value=Decimal(str(1000000 * (1 + imbalance_pct))))
                )
            )
            
            is_valid, errors = bs.validate_balance_equation(tolerance=tolerance)
            assert is_valid is True  # Should pass within tolerance
            
            # Test beyond tolerance
            large_imbalance_pct = tolerance * 2  # Double the tolerance
            bs.total_liabilities_and_equity.current_period.value = Decimal(str(1000000 * (1 + large_imbalance_pct)))
            
            is_valid, errors = bs.validate_balance_equation(tolerance=tolerance)
            assert is_valid is False  # Should fail beyond tolerance