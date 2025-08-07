"""
DocIQ™ Financial Models

Comprehensive Pydantic models for financial statement extraction and validation.
These models ensure structured data extraction and prevent LLM hallucination
through strict schema validation.
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, date
from decimal import Decimal
from enum import Enum


class CurrencyCode(str, Enum):
    """ISO 4217 currency codes"""
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    JPY = "JPY"
    CAD = "CAD"
    AUD = "AUD"
    CHF = "CHF"


class PeriodType(str, Enum):
    """Financial reporting period types"""
    ANNUAL = "annual"
    QUARTERLY = "quarterly"
    SEMI_ANNUAL = "semi_annual"
    MONTHLY = "monthly"


class FilingType(str, Enum):
    """Financial document filing types"""
    FORM_10K = "10-K"
    FORM_10Q = "10-Q"
    FORM_6K = "6-K"
    FORM_8K = "8-K"
    EARNINGS_RELEASE = "earnings_release"
    ANNUAL_REPORT = "annual_report"
    QUARTERLY_REPORT = "quarterly_report"
    PROXY_STATEMENT = "proxy_statement"
    OTHER = "other"


class AccountingStandard(str, Enum):
    """Accounting standards"""
    US_GAAP = "US_GAAP"
    IFRS = "IFRS"
    OTHER = "OTHER"


class FinancialAmount(BaseModel):
    """Standardized financial amount with currency and scale"""
    value: Optional[Decimal] = Field(None, description="Numerical value")
    currency: CurrencyCode = Field(default=CurrencyCode.USD)
    scale: str = Field(default="thousands", description="thousands, millions, billions")
    raw_text: Optional[str] = Field(None, description="Original text from document")
    
    @field_validator('value')
    @classmethod
    def validate_value(cls, v):
        if v is not None and v < 0:
            # Allow negative values for certain line items
            pass
        return v


class FilingSource(str, Enum):
    """Filing source systems"""
    SEC_EDGAR = "SEC_EDGAR"
    COMPANY_WEBSITE = "COMPANY_WEBSITE"
    INVESTOR_RELATIONS = "INVESTOR_RELATIONS"
    THIRD_PARTY_PROVIDER = "THIRD_PARTY_PROVIDER"
    MANUAL_UPLOAD = "MANUAL_UPLOAD"
    OTHER = "OTHER"


class AuditOpinion(str, Enum):
    """Audit opinion types"""
    UNQUALIFIED = "unqualified"
    QUALIFIED = "qualified"
    ADVERSE = "adverse"
    DISCLAIMER = "disclaimer"
    NOT_APPLICABLE = "not_applicable"
    UNKNOWN = "unknown"


class DocumentMetadata(BaseModel):
    """Comprehensive document metadata with regulatory information and validation"""
    
    # Basic Document Information
    document_id: str = Field(..., description="Unique document identifier")
    document_title: Optional[str] = Field(None, description="Document title")
    document_url: Optional[str] = Field(None, description="Source URL of document")
    file_name: Optional[str] = Field(None, description="Original file name")
    file_size_bytes: Optional[int] = Field(None, ge=0, description="File size in bytes")
    file_hash: Optional[str] = Field(None, description="File hash for integrity verification")
    
    # Filing Information
    filing_date: Optional[date] = Field(None, description="Official filing date with SEC or regulator")
    filing_date_source: Optional[str] = Field(
        None, description="Source of filing date (e.g., 'SEC EDGAR', 'Document Header', 'Metadata')"
    )
    filing_type: Optional[FilingType] = Field(None, description="Type of financial filing")
    filing_source: Optional[FilingSource] = Field(None, description="Source system/database")
    filing_source_details: Optional[str] = Field(None, description="Additional source details")
    
    # Company Information
    company_name: Optional[str] = Field(None, description="Company name")
    company_ticker: Optional[str] = Field(None, description="Stock ticker symbol")
    company_cik: Optional[str] = Field(None, description="SEC Central Index Key (CIK)")
    company_lei: Optional[str] = Field(None, description="Legal Entity Identifier (LEI)")
    company_industry: Optional[str] = Field(None, description="Industry classification")
    company_sector: Optional[str] = Field(None, description="Business sector")
    
    # Document Language and Localization
    language: str = Field(default="en", description="Primary document language (ISO 639-1 code)")
    secondary_languages: List[str] = Field(default_factory=list, description="Additional languages present")
    currency_presentation: Optional[CurrencyCode] = Field(None, description="Primary currency used in document")
    
    # Regulatory Flags and Indicators
    preliminary_flag: bool = Field(default=False, description="Preliminary filing indicator")
    amendment_flag: bool = Field(default=False, description="Amendment filing indicator")
    errata_amendment_flag: bool = Field(default=False, description="Errata amendment indicator")
    restatement_flag: bool = Field(default=False, description="Financial restatement indicator")
    going_concern_flag: bool = Field(default=False, description="Going concern qualification present")
    material_weakness_flag: bool = Field(default=False, description="Material weakness in internal controls")
    
    # Amendment Details
    amendment_number: Optional[int] = Field(None, ge=1, description="Amendment number (1, 2, 3, etc.)")
    original_filing_date: Optional[date] = Field(None, description="Date of original filing being amended")
    amendment_reason: Optional[str] = Field(None, description="Reason for amendment")
    
    # Period Information
    period_ended_on: Optional[date] = Field(None, description="Period end date (PEO)")
    period_start_date: Optional[date] = Field(None, description="Period start date")
    period_type: Optional[PeriodType] = Field(None, description="Reporting period type")
    fiscal_year: Optional[int] = Field(None, ge=1900, le=2100, description="Fiscal year")
    fiscal_quarter: Optional[int] = Field(None, ge=1, le=4, description="Fiscal quarter (1-4)")
    fiscal_year_end_month: Optional[int] = Field(None, ge=1, le=12, description="Fiscal year end month")
    
    # Audit Information
    audit_report_indicator: bool = Field(default=False, description="Independent audit report present")
    audit_firm_name: Optional[str] = Field(None, description="Name of auditing firm")
    audit_opinion: Optional[AuditOpinion] = Field(None, description="Type of audit opinion")
    audit_report_date: Optional[date] = Field(None, description="Date of audit report")
    internal_control_opinion: Optional[AuditOpinion] = Field(
        None, description="Auditor opinion on internal controls (SOX 404)"
    )
    
    # Notes and Disclosures
    notes_extraction_available: bool = Field(default=False, description="Financial statement notes extracted")
    notes_count: Optional[int] = Field(None, ge=0, description="Number of notes to financial statements")
    significant_accounting_policies_present: bool = Field(
        default=False, description="Significant accounting policies disclosed"
    )
    subsequent_events_present: bool = Field(default=False, description="Subsequent events disclosed")
    related_party_transactions_present: bool = Field(
        default=False, description="Related party transactions disclosed"
    )
    
    # Compliance and Certifications
    sarbanes_oxley_certification: bool = Field(
        default=False, description="Sarbanes-Oxley CEO/CFO certifications present"
    )
    management_discussion_analysis: bool = Field(
        default=False, description="Management Discussion & Analysis (MD&A) present"
    )
    controls_procedures_disclosure: bool = Field(
        default=False, description="Controls and procedures disclosure present"
    )
    
    # Processing and Quality Metadata
    extraction_timestamp: datetime = Field(default_factory=datetime.utcnow, description="When data was extracted")
    extraction_method: str = Field(default="automated", description="Extraction method used")
    extraction_version: str = Field(default="1.0.0", description="Version of extraction system")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Overall extraction confidence")
    quality_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Document quality score")
    
    # Validation and Review
    human_reviewed: bool = Field(default=False, description="Document reviewed by human analyst")
    reviewer_name: Optional[str] = Field(None, description="Name of human reviewer")
    review_date: Optional[datetime] = Field(None, description="Date of human review")
    validation_errors: List[str] = Field(default_factory=list, description="Validation errors found")
    validation_warnings: List[str] = Field(default_factory=list, description="Validation warnings")
    
    # Document Structure and Content
    page_count: Optional[int] = Field(None, ge=1, description="Number of pages in document")
    table_count: Optional[int] = Field(None, ge=0, description="Number of tables extracted")
    financial_statement_pages: List[int] = Field(
        default_factory=list, description="Page numbers containing financial statements"
    )
    notes_pages: List[int] = Field(default_factory=list, description="Page numbers containing notes")
    
    # Cross-References and Relationships
    parent_document_id: Optional[str] = Field(None, description="ID of parent document (for amendments)")
    related_document_ids: List[str] = Field(
        default_factory=list, description="IDs of related documents"
    )
    superseded_document_ids: List[str] = Field(
        default_factory=list, description="IDs of documents superseded by this filing"
    )
    
    @field_validator('filing_date', 'period_ended_on', 'period_start_date', 'original_filing_date', 'audit_report_date')
    @classmethod
    def validate_dates(cls, v):
        """Validate that dates are reasonable"""
        if v is not None:
            current_date = date.today()
            # Allow dates from 1900 to 1 year in the future
            min_date = date(1900, 1, 1)
            max_date = date(current_date.year + 1, 12, 31)
            
            if v < min_date or v > max_date:
                raise ValueError(f"Date {v} is outside reasonable range ({min_date} to {max_date})")
        return v
    
    @field_validator('period_start_date')
    @classmethod
    def validate_period_start_before_end(cls, v, info):
        """Validate that period start date is before end date"""
        if v is not None and 'period_ended_on' in info.data and info.data['period_ended_on'] is not None:
            if v > info.data['period_ended_on']:
                raise ValueError("Period start date must be before period end date")
        return v
    
    @field_validator('amendment_number')
    @classmethod
    def validate_amendment_number_with_flag(cls, v, info):
        """Validate amendment number consistency with amendment flag"""
        if v is not None and not info.data.get('amendment_flag', False):
            raise ValueError("Amendment number provided but amendment_flag is False")
        if v is None and info.data.get('amendment_flag', False):
            # Allow None amendment number with amendment flag (could be unknown)
            pass
        return v
    
    @field_validator('fiscal_quarter')
    @classmethod
    def validate_fiscal_quarter_with_period_type(cls, v, info):
        """Validate fiscal quarter consistency with period type"""
        if v is not None:
            period_type = info.data.get('period_type')
            if period_type == PeriodType.ANNUAL and v is not None:
                raise ValueError("Fiscal quarter should not be specified for annual periods")
            elif period_type == PeriodType.QUARTERLY and v is None:
                # Allow None for quarterly (could be unknown)
                pass
        return v
    
    @field_validator('company_ticker')
    @classmethod
    def validate_ticker_format(cls, v):
        """Validate ticker symbol format"""
        if v is not None:
            # Basic ticker validation - alphanumeric, 1-5 characters typically
            if not v.replace('.', '').replace('-', '').isalnum() or len(v) > 10:
                raise ValueError("Invalid ticker symbol format")
        return v
    
    @field_validator('company_cik')
    @classmethod
    def validate_cik_format(cls, v):
        """Validate CIK format (10 digits, can be zero-padded)"""
        if v is not None:
            # Remove leading zeros and validate
            cik_clean = v.lstrip('0')
            if not cik_clean.isdigit() or len(v) > 10:
                raise ValueError("CIK must be numeric and up to 10 digits")
        return v
    
    def validate_regulatory_consistency(self) -> tuple[bool, List[str]]:
        """Validate consistency of regulatory metadata"""
        errors = []
        
        # Check amendment consistency
        if self.amendment_flag and not self.original_filing_date:
            errors.append("Amendment flag is True but original filing date is missing")
        
        if self.errata_amendment_flag and not self.amendment_flag:
            errors.append("Errata amendment flag is True but amendment flag is False")
        
        # Check period consistency
        if self.period_type == PeriodType.QUARTERLY and not self.fiscal_quarter:
            errors.append("Period type is quarterly but fiscal quarter is not specified")
        
        if self.period_type == PeriodType.ANNUAL and self.fiscal_quarter:
            errors.append("Period type is annual but fiscal quarter is specified")
        
        # Check audit consistency
        if self.audit_opinion and not self.audit_report_indicator:
            errors.append("Audit opinion specified but audit report indicator is False")
        
        if self.audit_firm_name and not self.audit_report_indicator:
            errors.append("Audit firm specified but audit report indicator is False")
        
        # Check filing type consistency
        if self.filing_type in [FilingType.FORM_10K, FilingType.ANNUAL_REPORT] and self.period_type != PeriodType.ANNUAL:
            errors.append(f"Filing type {self.filing_type} should have annual period type")
        
        if self.filing_type == FilingType.FORM_10Q and self.period_type != PeriodType.QUARTERLY:
            errors.append("Form 10-Q should have quarterly period type")
        
        return len(errors) == 0, errors
    
    def validate_date_consistency(self) -> tuple[bool, List[str]]:
        """Validate consistency of dates"""
        errors = []
        
        # Filing date should be after period end date
        if self.filing_date and self.period_ended_on:
            if self.filing_date < self.period_ended_on:
                errors.append("Filing date should be after period end date")
        
        # Audit report date should be close to filing date
        if self.audit_report_date and self.filing_date:
            days_diff = abs((self.audit_report_date - self.filing_date).days)
            if days_diff > 90:  # Allow up to 90 days difference
                errors.append("Audit report date is more than 90 days from filing date")
        
        # Amendment should be after original filing
        if self.amendment_flag and self.original_filing_date and self.filing_date:
            if self.filing_date <= self.original_filing_date:
                errors.append("Amendment filing date should be after original filing date")
        
        return len(errors) == 0, errors
    
    def validate_all_metadata(self) -> tuple[bool, List[str]]:
        """Run all metadata validations"""
        all_errors = []
        all_valid = True
        
        # Regulatory consistency validation
        is_valid, errors = self.validate_regulatory_consistency()
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Date consistency validation
        is_valid, errors = self.validate_date_consistency()
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        return all_valid, all_errors


class BalanceSheetLineItem(BaseModel):
    """Individual balance sheet line item"""
    name: str = Field(..., description="Line item name")
    current_period: Optional[FinancialAmount] = None
    prior_period: Optional[FinancialAmount] = None
    two_years_prior: Optional[FinancialAmount] = None


class BalanceSheetSchema(BaseModel):
    """Comprehensive Balance Sheet schema with validation and balance equation checking"""
    
    # Current Assets
    cash_and_cash_equivalents: Optional[BalanceSheetLineItem] = Field(
        None, description="Cash, bank deposits, and short-term highly liquid investments"
    )
    short_term_investments: Optional[BalanceSheetLineItem] = Field(
        None, description="Marketable securities and investments with maturity < 1 year"
    )
    accounts_receivable_gross: Optional[BalanceSheetLineItem] = Field(
        None, description="Gross accounts receivable before allowances"
    )
    allowance_for_doubtful_accounts: Optional[BalanceSheetLineItem] = Field(
        None, description="Allowance for uncollectible accounts receivable"
    )
    accounts_receivable_net: Optional[BalanceSheetLineItem] = Field(
        None, description="Net accounts receivable after allowances"
    )
    inventory_raw_materials: Optional[BalanceSheetLineItem] = Field(
        None, description="Raw materials inventory"
    )
    inventory_work_in_progress: Optional[BalanceSheetLineItem] = Field(
        None, description="Work in progress inventory"
    )
    inventory_finished_goods: Optional[BalanceSheetLineItem] = Field(
        None, description="Finished goods inventory"
    )
    inventory_total: Optional[BalanceSheetLineItem] = Field(
        None, description="Total inventory (all categories)"
    )
    prepaid_expenses: Optional[BalanceSheetLineItem] = Field(
        None, description="Prepaid expenses and other prepaid items"
    )
    deferred_tax_assets_current: Optional[BalanceSheetLineItem] = Field(
        None, description="Current deferred tax assets"
    )
    other_current_assets: Optional[BalanceSheetLineItem] = Field(
        None, description="Other current assets not elsewhere classified"
    )
    total_current_assets: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of all current assets"
    )
    
    # Non-Current Assets
    property_plant_equipment_gross: Optional[BalanceSheetLineItem] = Field(
        None, description="Gross property, plant and equipment before depreciation"
    )
    accumulated_depreciation: Optional[BalanceSheetLineItem] = Field(
        None, description="Accumulated depreciation on PP&E"
    )
    property_plant_equipment_net: Optional[BalanceSheetLineItem] = Field(
        None, description="Net property, plant and equipment after depreciation"
    )
    goodwill: Optional[BalanceSheetLineItem] = Field(
        None, description="Goodwill from acquisitions"
    )
    intangible_assets_gross: Optional[BalanceSheetLineItem] = Field(
        None, description="Gross intangible assets before amortization"
    )
    accumulated_amortization_intangibles: Optional[BalanceSheetLineItem] = Field(
        None, description="Accumulated amortization on intangible assets"
    )
    intangible_assets_net: Optional[BalanceSheetLineItem] = Field(
        None, description="Net intangible assets after amortization"
    )
    long_term_investments: Optional[BalanceSheetLineItem] = Field(
        None, description="Long-term investments and securities"
    )
    deferred_tax_assets_non_current: Optional[BalanceSheetLineItem] = Field(
        None, description="Non-current deferred tax assets"
    )
    other_non_current_assets: Optional[BalanceSheetLineItem] = Field(
        None, description="Other non-current assets"
    )
    total_non_current_assets: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of all non-current assets"
    )
    total_assets: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of current and non-current assets"
    )
    
    # Current Liabilities
    accounts_payable: Optional[BalanceSheetLineItem] = Field(
        None, description="Trade accounts payable"
    )
    accrued_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Accrued expenses and other payables"
    )
    short_term_debt: Optional[BalanceSheetLineItem] = Field(
        None, description="Short-term borrowings and notes payable"
    )
    current_portion_long_term_debt: Optional[BalanceSheetLineItem] = Field(
        None, description="Current portion of long-term debt"
    )
    accrued_compensation: Optional[BalanceSheetLineItem] = Field(
        None, description="Accrued wages, salaries, and benefits"
    )
    income_taxes_payable: Optional[BalanceSheetLineItem] = Field(
        None, description="Current income taxes payable"
    )
    deferred_revenue_current: Optional[BalanceSheetLineItem] = Field(
        None, description="Current deferred revenue and unearned income"
    )
    other_current_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Other current liabilities"
    )
    total_current_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of all current liabilities"
    )
    
    # Non-Current Liabilities
    long_term_debt: Optional[BalanceSheetLineItem] = Field(
        None, description="Long-term debt excluding current portion"
    )
    deferred_tax_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Deferred tax liabilities"
    )
    deferred_revenue_non_current: Optional[BalanceSheetLineItem] = Field(
        None, description="Non-current deferred revenue"
    )
    pension_and_postretirement_benefits: Optional[BalanceSheetLineItem] = Field(
        None, description="Pension and other postretirement benefit obligations"
    )
    operating_lease_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Operating lease liabilities (ASC 842)"
    )
    finance_lease_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Finance lease liabilities (ASC 842)"
    )
    other_non_current_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Other non-current liabilities"
    )
    total_non_current_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of all non-current liabilities"
    )
    total_liabilities: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of current and non-current liabilities"
    )
    
    # Stockholders' Equity
    preferred_stock: Optional[BalanceSheetLineItem] = Field(
        None, description="Preferred stock at par value"
    )
    common_stock: Optional[BalanceSheetLineItem] = Field(
        None, description="Common stock at par value"
    )
    additional_paid_in_capital: Optional[BalanceSheetLineItem] = Field(
        None, description="Additional paid-in capital above par value"
    )
    retained_earnings: Optional[BalanceSheetLineItem] = Field(
        None, description="Accumulated retained earnings"
    )
    accumulated_other_comprehensive_income: Optional[BalanceSheetLineItem] = Field(
        None, description="Accumulated other comprehensive income (loss)"
    )
    treasury_stock: Optional[BalanceSheetLineItem] = Field(
        None, description="Treasury stock at cost (typically negative)"
    )
    non_controlling_interests: Optional[BalanceSheetLineItem] = Field(
        None, description="Non-controlling interests in subsidiaries"
    )
    total_stockholders_equity: Optional[BalanceSheetLineItem] = Field(
        None, description="Total stockholders' equity"
    )
    total_liabilities_and_equity: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of total liabilities and stockholders' equity"
    )
    
    # Metadata
    accounting_standard: Optional[AccountingStandard] = Field(
        default=AccountingStandard.US_GAAP, description="Accounting standard used"
    )
    currency: CurrencyCode = Field(default=CurrencyCode.USD)
    scale: str = Field(default="thousands", description="Scale of financial amounts")
    
    # Validation flags
    balance_equation_validated: bool = Field(default=False, description="Whether balance equation was validated")
    validation_tolerance: float = Field(default=0.01, description="Tolerance for balance equation validation")
    
    @field_validator('treasury_stock')
    @classmethod
    def validate_treasury_stock(cls, v):
        """Treasury stock should typically be negative or zero"""
        if v and v.current_period and v.current_period.value and v.current_period.value > 0:
            # Log warning but don't fail validation as some companies may report differently
            pass
        return v
    
    def validate_balance_equation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """
        Validate the fundamental balance sheet equation: Assets = Liabilities + Equity
        
        Args:
            tolerance: Acceptable difference as a percentage (default 1%)
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Get current period values for validation
        def get_current_value(item: Optional[BalanceSheetLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        total_assets = get_current_value(self.total_assets)
        total_liabilities = get_current_value(self.total_liabilities)
        total_equity = get_current_value(self.total_stockholders_equity)
        total_liab_equity = get_current_value(self.total_liabilities_and_equity)
        
        # Check if we have the required totals
        if total_assets is None:
            errors.append("Total assets is required for balance equation validation")
            return False, errors
            
        if total_liabilities is None and total_equity is None and total_liab_equity is None:
            errors.append("At least one of total liabilities, total equity, or total liabilities and equity is required")
            return False, errors
        
        # Calculate expected total liabilities + equity
        if total_liab_equity is not None:
            expected_total = total_liab_equity
        elif total_liabilities is not None and total_equity is not None:
            expected_total = total_liabilities + total_equity
        elif total_liabilities is not None:
            expected_total = total_liabilities
        else:
            expected_total = total_equity
        
        # Check balance equation
        if abs(total_assets) > 0:  # Avoid division by zero
            difference_pct = abs(total_assets - expected_total) / abs(total_assets)
            if difference_pct > tolerance:
                errors.append(
                    f"Balance equation validation failed: Assets ({total_assets}) != "
                    f"Liabilities + Equity ({expected_total}). "
                    f"Difference: {difference_pct:.2%} (tolerance: {tolerance:.2%})"
                )
                return False, errors
        
        return True, errors
    
    def validate_current_assets_total(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate that current assets components sum to total current assets"""
        errors = []
        
        def get_current_value(item: Optional[BalanceSheetLineItem]) -> Decimal:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return Decimal('0')
        
        total_current_assets = get_current_value(self.total_current_assets)
        if total_current_assets == 0:
            return True, errors  # No validation needed if total is not provided
        
        # Sum individual current asset components
        components_sum = (
            get_current_value(self.cash_and_cash_equivalents) +
            get_current_value(self.short_term_investments) +
            get_current_value(self.accounts_receivable_net) +
            get_current_value(self.inventory_total) +
            get_current_value(self.prepaid_expenses) +
            get_current_value(self.deferred_tax_assets_current) +
            get_current_value(self.other_current_assets)
        )
        
        if abs(total_current_assets) > 0:
            difference_pct = abs(total_current_assets - components_sum) / abs(total_current_assets)
            if difference_pct > tolerance:
                errors.append(
                    f"Current assets components ({components_sum}) do not sum to "
                    f"total current assets ({total_current_assets}). "
                    f"Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_current_liabilities_total(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate that current liabilities components sum to total current liabilities"""
        errors = []
        
        def get_current_value(item: Optional[BalanceSheetLineItem]) -> Decimal:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return Decimal('0')
        
        total_current_liabilities = get_current_value(self.total_current_liabilities)
        if total_current_liabilities == 0:
            return True, errors
        
        # Sum individual current liability components
        components_sum = (
            get_current_value(self.accounts_payable) +
            get_current_value(self.accrued_liabilities) +
            get_current_value(self.short_term_debt) +
            get_current_value(self.current_portion_long_term_debt) +
            get_current_value(self.accrued_compensation) +
            get_current_value(self.income_taxes_payable) +
            get_current_value(self.deferred_revenue_current) +
            get_current_value(self.other_current_liabilities)
        )
        
        if abs(total_current_liabilities) > 0:
            difference_pct = abs(total_current_liabilities - components_sum) / abs(total_current_liabilities)
            if difference_pct > tolerance:
                errors.append(
                    f"Current liabilities components ({components_sum}) do not sum to "
                    f"total current liabilities ({total_current_liabilities}). "
                    f"Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_all(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Run all validation checks"""
        all_errors = []
        all_valid = True
        
        # Balance equation validation
        is_valid, errors = self.validate_balance_equation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Current assets validation
        is_valid, errors = self.validate_current_assets_total(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Current liabilities validation
        is_valid, errors = self.validate_current_liabilities_total(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        return all_valid, all_errors


class IncomeStatementLineItem(BaseModel):
    """Individual income statement line item"""
    name: str = Field(..., description="Line item name")
    current_period: Optional[FinancialAmount] = None
    prior_period: Optional[FinancialAmount] = None
    two_years_prior: Optional[FinancialAmount] = None


class IncomeStatementSchema(BaseModel):
    """Comprehensive Income Statement schema with validation and relationship checking"""
    
    # Revenue and Cost of Revenue
    total_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Total revenue from all sources"
    )
    product_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Revenue from product sales"
    )
    service_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Revenue from services"
    )
    other_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Other revenue sources"
    )
    
    cost_of_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Total cost of revenue/cost of goods sold"
    )
    cost_of_product_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Cost of product revenue"
    )
    cost_of_service_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Cost of service revenue"
    )
    
    gross_profit: Optional[IncomeStatementLineItem] = Field(
        None, description="Gross profit (Revenue - Cost of Revenue)"
    )
    
    # Operating Expenses
    research_and_development: Optional[IncomeStatementLineItem] = Field(
        None, description="Research and development expenses"
    )
    sales_and_marketing: Optional[IncomeStatementLineItem] = Field(
        None, description="Sales and marketing expenses"
    )
    general_and_administrative: Optional[IncomeStatementLineItem] = Field(
        None, description="General and administrative expenses"
    )
    depreciation_and_amortization: Optional[IncomeStatementLineItem] = Field(
        None, description="Depreciation and amortization expenses"
    )
    impairment_charges: Optional[IncomeStatementLineItem] = Field(
        None, description="Asset impairment charges"
    )
    restructuring_charges: Optional[IncomeStatementLineItem] = Field(
        None, description="Restructuring and related charges"
    )
    stock_based_compensation: Optional[IncomeStatementLineItem] = Field(
        None, description="Stock-based compensation expense"
    )
    other_operating_expenses: Optional[IncomeStatementLineItem] = Field(
        None, description="Other operating expenses"
    )
    total_operating_expenses: Optional[IncomeStatementLineItem] = Field(
        None, description="Total operating expenses"
    )
    
    # Operating Income
    operating_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Operating income (Gross Profit - Operating Expenses)"
    )
    operating_margin: Optional[IncomeStatementLineItem] = Field(
        None, description="Operating margin as percentage"
    )
    
    # Non-Operating Items
    interest_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Interest income from investments"
    )
    interest_expense: Optional[IncomeStatementLineItem] = Field(
        None, description="Interest expense on debt"
    )
    net_interest_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Net interest income (Interest Income - Interest Expense)"
    )
    investment_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Income from investments"
    )
    foreign_exchange_gain_loss: Optional[IncomeStatementLineItem] = Field(
        None, description="Foreign exchange gains or losses"
    )
    gain_loss_on_sale_of_assets: Optional[IncomeStatementLineItem] = Field(
        None, description="Gains or losses on sale of assets"
    )
    other_non_operating_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Other non-operating income"
    )
    total_non_operating_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Total non-operating income"
    )
    
    # Pre-Tax Income
    income_before_taxes: Optional[IncomeStatementLineItem] = Field(
        None, description="Income before income taxes"
    )
    
    # Tax Provision
    current_income_tax_expense: Optional[IncomeStatementLineItem] = Field(
        None, description="Current income tax expense"
    )
    deferred_income_tax_expense: Optional[IncomeStatementLineItem] = Field(
        None, description="Deferred income tax expense"
    )
    total_income_tax_expense: Optional[IncomeStatementLineItem] = Field(
        None, description="Total income tax expense"
    )
    effective_tax_rate: Optional[IncomeStatementLineItem] = Field(
        None, description="Effective tax rate as percentage"
    )
    
    # Net Income
    net_income_before_extraordinary: Optional[IncomeStatementLineItem] = Field(
        None, description="Net income before extraordinary items"
    )
    extraordinary_items: Optional[IncomeStatementLineItem] = Field(
        None, description="Extraordinary items (rare)"
    )
    net_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Net income attributable to shareholders"
    )
    net_income_attributable_to_noncontrolling: Optional[IncomeStatementLineItem] = Field(
        None, description="Net income attributable to non-controlling interests"
    )
    
    # Comprehensive Income
    other_comprehensive_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Other comprehensive income"
    )
    comprehensive_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Total comprehensive income"
    )
    
    # Per Share Data
    basic_earnings_per_share: Optional[IncomeStatementLineItem] = Field(
        None, description="Basic earnings per share"
    )
    diluted_earnings_per_share: Optional[IncomeStatementLineItem] = Field(
        None, description="Diluted earnings per share"
    )
    weighted_average_shares_basic: Optional[IncomeStatementLineItem] = Field(
        None, description="Weighted average shares outstanding - basic"
    )
    weighted_average_shares_diluted: Optional[IncomeStatementLineItem] = Field(
        None, description="Weighted average shares outstanding - diluted"
    )
    
    # Dividend Information
    dividends_per_share: Optional[IncomeStatementLineItem] = Field(
        None, description="Dividends per share"
    )
    
    # Metadata
    accounting_standard: Optional[AccountingStandard] = Field(
        default=AccountingStandard.US_GAAP, description="Accounting standard used"
    )
    currency: CurrencyCode = Field(default=CurrencyCode.USD)
    scale: str = Field(default="thousands", description="Scale of financial amounts")
    period_type: Optional[PeriodType] = Field(None, description="Reporting period type")
    
    # Validation flags
    relationships_validated: bool = Field(default=False, description="Whether relationships were validated")
    validation_tolerance: float = Field(default=0.01, description="Tolerance for relationship validation")
    
    def validate_gross_profit_calculation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate Gross Profit = Revenue - Cost of Revenue"""
        errors = []
        
        def get_current_value(item: Optional[IncomeStatementLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        revenue = get_current_value(self.total_revenue)
        cost_of_revenue = get_current_value(self.cost_of_revenue)
        gross_profit = get_current_value(self.gross_profit)
        
        if revenue is None or cost_of_revenue is None or gross_profit is None:
            return True, errors  # Skip validation if data is missing
        
        expected_gross_profit = revenue - cost_of_revenue
        
        if abs(revenue) > 0:
            difference_pct = abs(gross_profit - expected_gross_profit) / abs(revenue)
            if difference_pct > tolerance:
                errors.append(
                    f"Gross profit calculation failed: Revenue ({revenue}) - "
                    f"Cost of Revenue ({cost_of_revenue}) != Gross Profit ({gross_profit}). "
                    f"Expected: {expected_gross_profit}, Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_operating_income_calculation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate Operating Income = Gross Profit - Total Operating Expenses"""
        errors = []
        
        def get_current_value(item: Optional[IncomeStatementLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        gross_profit = get_current_value(self.gross_profit)
        total_operating_expenses = get_current_value(self.total_operating_expenses)
        operating_income = get_current_value(self.operating_income)
        
        if gross_profit is None or total_operating_expenses is None or operating_income is None:
            return True, errors  # Skip validation if data is missing
        
        expected_operating_income = gross_profit - total_operating_expenses
        
        if abs(gross_profit) > 0:
            difference_pct = abs(operating_income - expected_operating_income) / abs(gross_profit)
            if difference_pct > tolerance:
                errors.append(
                    f"Operating income calculation failed: Gross Profit ({gross_profit}) - "
                    f"Total Operating Expenses ({total_operating_expenses}) != Operating Income ({operating_income}). "
                    f"Expected: {expected_operating_income}, Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_operating_expenses_total(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate that operating expense components sum to total operating expenses"""
        errors = []
        
        def get_current_value(item: Optional[IncomeStatementLineItem]) -> Decimal:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return Decimal('0')
        
        total_operating_expenses = get_current_value(self.total_operating_expenses)
        if total_operating_expenses == 0:
            return True, errors  # No validation needed if total is not provided
        
        # Sum individual operating expense components
        components_sum = (
            get_current_value(self.research_and_development) +
            get_current_value(self.sales_and_marketing) +
            get_current_value(self.general_and_administrative) +
            get_current_value(self.depreciation_and_amortization) +
            get_current_value(self.impairment_charges) +
            get_current_value(self.restructuring_charges) +
            get_current_value(self.stock_based_compensation) +
            get_current_value(self.other_operating_expenses)
        )
        
        if abs(total_operating_expenses) > 0:
            difference_pct = abs(total_operating_expenses - components_sum) / abs(total_operating_expenses)
            if difference_pct > tolerance:
                errors.append(
                    f"Operating expenses components ({components_sum}) do not sum to "
                    f"total operating expenses ({total_operating_expenses}). "
                    f"Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_income_before_taxes_calculation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate Income Before Taxes = Operating Income + Non-Operating Income"""
        errors = []
        
        def get_current_value(item: Optional[IncomeStatementLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        operating_income = get_current_value(self.operating_income)
        total_non_operating_income = get_current_value(self.total_non_operating_income)
        income_before_taxes = get_current_value(self.income_before_taxes)
        
        # Alternative calculation using individual non-operating items if total is not available
        if total_non_operating_income is None:
            interest_income = get_current_value(self.interest_income) or Decimal('0')
            interest_expense = get_current_value(self.interest_expense) or Decimal('0')
            other_non_operating = get_current_value(self.other_non_operating_income) or Decimal('0')
            total_non_operating_income = interest_income - interest_expense + other_non_operating
        
        if operating_income is None or income_before_taxes is None:
            return True, errors  # Skip validation if data is missing
        
        expected_income_before_taxes = operating_income + total_non_operating_income
        
        if abs(operating_income) > 0:
            difference_pct = abs(income_before_taxes - expected_income_before_taxes) / abs(operating_income)
            if difference_pct > tolerance:
                errors.append(
                    f"Income before taxes calculation failed: Operating Income ({operating_income}) + "
                    f"Non-Operating Income ({total_non_operating_income}) != Income Before Taxes ({income_before_taxes}). "
                    f"Expected: {expected_income_before_taxes}, Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_net_income_calculation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate Net Income = Income Before Taxes - Tax Expense"""
        errors = []
        
        def get_current_value(item: Optional[IncomeStatementLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        income_before_taxes = get_current_value(self.income_before_taxes)
        tax_expense = get_current_value(self.total_income_tax_expense)
        net_income = get_current_value(self.net_income)
        
        if income_before_taxes is None or tax_expense is None or net_income is None:
            return True, errors  # Skip validation if data is missing
        
        expected_net_income = income_before_taxes - tax_expense
        
        if abs(income_before_taxes) > 0:
            difference_pct = abs(net_income - expected_net_income) / abs(income_before_taxes)
            if difference_pct > tolerance:
                errors.append(
                    f"Net income calculation failed: Income Before Taxes ({income_before_taxes}) - "
                    f"Tax Expense ({tax_expense}) != Net Income ({net_income}). "
                    f"Expected: {expected_net_income}, Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_earnings_per_share_calculation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate EPS = Net Income / Weighted Average Shares"""
        errors = []
        
        def get_current_value(item: Optional[IncomeStatementLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        net_income = get_current_value(self.net_income)
        basic_shares = get_current_value(self.weighted_average_shares_basic)
        diluted_shares = get_current_value(self.weighted_average_shares_diluted)
        basic_eps = get_current_value(self.basic_earnings_per_share)
        diluted_eps = get_current_value(self.diluted_earnings_per_share)
        
        # Validate basic EPS
        if net_income is not None and basic_shares is not None and basic_eps is not None and basic_shares != 0:
            expected_basic_eps = net_income / basic_shares
            difference_pct = abs(basic_eps - expected_basic_eps) / abs(expected_basic_eps) if expected_basic_eps != 0 else 0
            if difference_pct > tolerance:
                errors.append(
                    f"Basic EPS calculation failed: Net Income ({net_income}) / "
                    f"Basic Shares ({basic_shares}) != Basic EPS ({basic_eps}). "
                    f"Expected: {expected_basic_eps}, Difference: {difference_pct:.2%}"
                )
        
        # Validate diluted EPS
        if net_income is not None and diluted_shares is not None and diluted_eps is not None and diluted_shares != 0:
            expected_diluted_eps = net_income / diluted_shares
            difference_pct = abs(diluted_eps - expected_diluted_eps) / abs(expected_diluted_eps) if expected_diluted_eps != 0 else 0
            if difference_pct > tolerance:
                errors.append(
                    f"Diluted EPS calculation failed: Net Income ({net_income}) / "
                    f"Diluted Shares ({diluted_shares}) != Diluted EPS ({diluted_eps}). "
                    f"Expected: {expected_diluted_eps}, Difference: {difference_pct:.2%}"
                )
        
        # Validate that diluted shares >= basic shares
        if basic_shares is not None and diluted_shares is not None and diluted_shares < basic_shares:
            errors.append(
                f"Diluted shares ({diluted_shares}) should be >= basic shares ({basic_shares})"
            )
        
        return len(errors) == 0, errors
    
    def validate_effective_tax_rate(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate Effective Tax Rate = Tax Expense / Income Before Taxes"""
        errors = []
        
        def get_current_value(item: Optional[IncomeStatementLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        tax_expense = get_current_value(self.total_income_tax_expense)
        income_before_taxes = get_current_value(self.income_before_taxes)
        effective_tax_rate = get_current_value(self.effective_tax_rate)
        
        if tax_expense is None or income_before_taxes is None or effective_tax_rate is None:
            return True, errors  # Skip validation if data is missing
        
        if income_before_taxes != 0:
            expected_tax_rate = (tax_expense / income_before_taxes) * 100  # Convert to percentage
            difference_pct = abs(effective_tax_rate - expected_tax_rate) / abs(expected_tax_rate) if expected_tax_rate != 0 else 0
            if difference_pct > tolerance:
                errors.append(
                    f"Effective tax rate calculation failed: Tax Expense ({tax_expense}) / "
                    f"Income Before Taxes ({income_before_taxes}) * 100 != Effective Tax Rate ({effective_tax_rate}%). "
                    f"Expected: {expected_tax_rate}%, Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_all_relationships(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Run all income statement relationship validations"""
        all_errors = []
        all_valid = True
        
        # Gross profit validation
        is_valid, errors = self.validate_gross_profit_calculation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Operating expenses total validation
        is_valid, errors = self.validate_operating_expenses_total(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Operating income validation
        is_valid, errors = self.validate_operating_income_calculation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Income before taxes validation
        is_valid, errors = self.validate_income_before_taxes_calculation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Net income validation
        is_valid, errors = self.validate_net_income_calculation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # EPS validation
        is_valid, errors = self.validate_earnings_per_share_calculation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Effective tax rate validation
        is_valid, errors = self.validate_effective_tax_rate(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        return all_valid, all_errors


class CashFlowLineItem(BaseModel):
    """Individual cash flow statement line item"""
    name: str = Field(..., description="Line item name")
    current_period: Optional[FinancialAmount] = None
    prior_period: Optional[FinancialAmount] = None
    two_years_prior: Optional[FinancialAmount] = None


class CashFlowStatementSchema(BaseModel):
    """Comprehensive Cash Flow Statement schema with validation and reconciliation checking"""
    
    # Operating Activities (Indirect Method)
    net_income: Optional[CashFlowLineItem] = Field(
        None, description="Net income from income statement"
    )
    
    # Non-cash adjustments
    depreciation_and_amortization: Optional[CashFlowLineItem] = Field(
        None, description="Depreciation and amortization expense"
    )
    stock_based_compensation: Optional[CashFlowLineItem] = Field(
        None, description="Stock-based compensation expense"
    )
    impairment_charges: Optional[CashFlowLineItem] = Field(
        None, description="Asset impairment charges"
    )
    deferred_tax_expense: Optional[CashFlowLineItem] = Field(
        None, description="Deferred tax expense (benefit)"
    )
    gain_loss_on_sale_of_assets: Optional[CashFlowLineItem] = Field(
        None, description="Gain (loss) on sale of assets"
    )
    other_non_cash_items: Optional[CashFlowLineItem] = Field(
        None, description="Other non-cash items"
    )
    
    # Working capital changes
    accounts_receivable_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in accounts receivable (increase is negative)"
    )
    inventory_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in inventory (increase is negative)"
    )
    prepaid_expenses_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in prepaid expenses and other assets"
    )
    accounts_payable_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in accounts payable (increase is positive)"
    )
    accrued_liabilities_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in accrued liabilities (increase is positive)"
    )
    deferred_revenue_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in deferred revenue (increase is positive)"
    )
    other_working_capital_changes: Optional[CashFlowLineItem] = Field(
        None, description="Other working capital changes"
    )
    total_working_capital_changes: Optional[CashFlowLineItem] = Field(
        None, description="Total changes in working capital"
    )
    
    # Other operating activities
    income_tax_payments: Optional[CashFlowLineItem] = Field(
        None, description="Cash payments for income taxes"
    )
    interest_payments: Optional[CashFlowLineItem] = Field(
        None, description="Cash payments for interest"
    )
    other_operating_activities: Optional[CashFlowLineItem] = Field(
        None, description="Other operating activities"
    )
    
    net_cash_from_operating_activities: Optional[CashFlowLineItem] = Field(
        None, description="Net cash provided by (used in) operating activities"
    )
    
    # Investing Activities
    capital_expenditures: Optional[CashFlowLineItem] = Field(
        None, description="Capital expenditures (typically negative)"
    )
    acquisitions_net_of_cash: Optional[CashFlowLineItem] = Field(
        None, description="Acquisitions, net of cash acquired"
    )
    asset_sales: Optional[CashFlowLineItem] = Field(
        None, description="Proceeds from sale of assets"
    )
    investments_purchased: Optional[CashFlowLineItem] = Field(
        None, description="Purchases of investments (typically negative)"
    )
    investments_sold: Optional[CashFlowLineItem] = Field(
        None, description="Proceeds from sale/maturity of investments"
    )
    loans_made: Optional[CashFlowLineItem] = Field(
        None, description="Loans made to others (typically negative)"
    )
    loan_collections: Optional[CashFlowLineItem] = Field(
        None, description="Collections of loans made to others"
    )
    other_investing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Other investing activities"
    )
    
    net_cash_from_investing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Net cash provided by (used in) investing activities"
    )
    
    # Financing Activities
    debt_proceeds: Optional[CashFlowLineItem] = Field(
        None, description="Proceeds from issuance of debt"
    )
    debt_repayments: Optional[CashFlowLineItem] = Field(
        None, description="Repayments of debt (typically negative)"
    )
    net_debt_activity: Optional[CashFlowLineItem] = Field(
        None, description="Net borrowings (repayments) of debt"
    )
    
    equity_issued: Optional[CashFlowLineItem] = Field(
        None, description="Proceeds from issuance of common stock"
    )
    share_repurchases: Optional[CashFlowLineItem] = Field(
        None, description="Repurchases of common stock (typically negative)"
    )
    
    dividends_paid_common: Optional[CashFlowLineItem] = Field(
        None, description="Dividends paid on common stock (typically negative)"
    )
    dividends_paid_preferred: Optional[CashFlowLineItem] = Field(
        None, description="Dividends paid on preferred stock (typically negative)"
    )
    total_dividends_paid: Optional[CashFlowLineItem] = Field(
        None, description="Total dividends paid (typically negative)"
    )
    
    employee_stock_plan_activity: Optional[CashFlowLineItem] = Field(
        None, description="Proceeds from employee stock plans"
    )
    tax_withholding_stock_plans: Optional[CashFlowLineItem] = Field(
        None, description="Tax withholding on stock-based compensation"
    )
    
    other_financing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Other financing activities"
    )
    
    net_cash_from_financing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Net cash provided by (used in) financing activities"
    )
    
    # Summary and Reconciliation
    net_change_in_cash: Optional[CashFlowLineItem] = Field(
        None, description="Net increase (decrease) in cash and cash equivalents"
    )
    effect_of_exchange_rate_changes: Optional[CashFlowLineItem] = Field(
        None, description="Effect of exchange rate changes on cash"
    )
    cash_beginning_of_period: Optional[CashFlowLineItem] = Field(
        None, description="Cash and cash equivalents at beginning of period"
    )
    cash_end_of_period: Optional[CashFlowLineItem] = Field(
        None, description="Cash and cash equivalents at end of period"
    )
    
    # Supplemental Disclosures (Non-cash activities)
    non_cash_acquisitions: Optional[CashFlowLineItem] = Field(
        None, description="Non-cash acquisitions"
    )
    capital_lease_obligations: Optional[CashFlowLineItem] = Field(
        None, description="Capital lease obligations incurred"
    )
    conversion_of_debt_to_equity: Optional[CashFlowLineItem] = Field(
        None, description="Conversion of debt to equity"
    )
    other_non_cash_activities: Optional[CashFlowLineItem] = Field(
        None, description="Other significant non-cash activities"
    )
    
    # Metadata
    method: str = Field(
        default="indirect", 
        description="Cash flow method: 'direct' or 'indirect'"
    )
    accounting_standard: Optional[AccountingStandard] = Field(
        default=AccountingStandard.US_GAAP, description="Accounting standard used"
    )
    currency: CurrencyCode = Field(default=CurrencyCode.USD)
    scale: str = Field(default="thousands", description="Scale of financial amounts")
    
    # Validation flags
    reconciliation_validated: bool = Field(default=False, description="Whether cash reconciliation was validated")
    validation_tolerance: float = Field(default=0.01, description="Tolerance for reconciliation validation")
    
    @field_validator('method')
    @classmethod
    def validate_method(cls, v):
        """Validate cash flow method"""
        if v not in ['direct', 'indirect']:
            raise ValueError("Method must be 'direct' or 'indirect'")
        return v
    
    def validate_operating_activities_total(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate operating activities calculation (indirect method)"""
        errors = []
        
        def get_current_value(item: Optional[CashFlowLineItem]) -> Decimal:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return Decimal('0')
        
        net_cash_operating = get_current_value(self.net_cash_from_operating_activities)
        if net_cash_operating == 0:
            return True, errors  # Skip validation if total is not provided
        
        # Calculate expected operating cash flow (indirect method)
        net_income = get_current_value(self.net_income)
        depreciation = get_current_value(self.depreciation_and_amortization)
        stock_comp = get_current_value(self.stock_based_compensation)
        impairment = get_current_value(self.impairment_charges)
        deferred_tax = get_current_value(self.deferred_tax_expense)
        gain_loss_assets = get_current_value(self.gain_loss_on_sale_of_assets)
        other_non_cash = get_current_value(self.other_non_cash_items)
        working_capital_changes = get_current_value(self.total_working_capital_changes)
        other_operating = get_current_value(self.other_operating_activities)
        
        expected_operating_cash = (
            net_income + 
            depreciation + 
            stock_comp + 
            impairment + 
            deferred_tax - 
            gain_loss_assets +  # Subtract gains, add losses
            other_non_cash + 
            working_capital_changes + 
            other_operating
        )
        
        if abs(net_cash_operating) > 0:
            difference_pct = abs(net_cash_operating - expected_operating_cash) / abs(net_cash_operating)
            if difference_pct > tolerance:
                errors.append(
                    f"Operating activities calculation failed: Expected {expected_operating_cash}, "
                    f"got {net_cash_operating}. Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_working_capital_changes_total(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate that working capital components sum to total working capital changes"""
        errors = []
        
        def get_current_value(item: Optional[CashFlowLineItem]) -> Decimal:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return Decimal('0')
        
        total_working_capital = get_current_value(self.total_working_capital_changes)
        if total_working_capital == 0:
            return True, errors  # Skip validation if total is not provided
        
        # Sum individual working capital components
        components_sum = (
            get_current_value(self.accounts_receivable_change) +
            get_current_value(self.inventory_change) +
            get_current_value(self.prepaid_expenses_change) +
            get_current_value(self.accounts_payable_change) +
            get_current_value(self.accrued_liabilities_change) +
            get_current_value(self.deferred_revenue_change) +
            get_current_value(self.other_working_capital_changes)
        )
        
        if abs(total_working_capital) > 0:
            difference_pct = abs(total_working_capital - components_sum) / abs(total_working_capital)
            if difference_pct > tolerance:
                errors.append(
                    f"Working capital components ({components_sum}) do not sum to "
                    f"total working capital changes ({total_working_capital}). "
                    f"Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_net_change_in_cash_calculation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate Net Change in Cash = Operating + Investing + Financing + FX Effects"""
        errors = []
        
        def get_current_value(item: Optional[CashFlowLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        net_change_cash = get_current_value(self.net_change_in_cash)
        operating_cash = get_current_value(self.net_cash_from_operating_activities)
        investing_cash = get_current_value(self.net_cash_from_investing_activities)
        financing_cash = get_current_value(self.net_cash_from_financing_activities)
        fx_effects = get_current_value(self.effect_of_exchange_rate_changes) or Decimal('0')
        
        if net_change_cash is None:
            return True, errors  # Skip validation if net change is not provided
        
        # Calculate expected net change
        if operating_cash is not None and investing_cash is not None and financing_cash is not None:
            expected_net_change = operating_cash + investing_cash + financing_cash + fx_effects
            
            if abs(net_change_cash) > 0:
                difference_pct = abs(net_change_cash - expected_net_change) / abs(net_change_cash)
                if difference_pct > tolerance:
                    errors.append(
                        f"Net change in cash calculation failed: Operating ({operating_cash}) + "
                        f"Investing ({investing_cash}) + Financing ({financing_cash}) + "
                        f"FX Effects ({fx_effects}) != Net Change ({net_change_cash}). "
                        f"Expected: {expected_net_change}, Difference: {difference_pct:.2%}"
                    )
                    return False, errors
        
        return True, errors
    
    def validate_cash_reconciliation(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate Cash Reconciliation: Beginning Cash + Net Change = Ending Cash"""
        errors = []
        
        def get_current_value(item: Optional[CashFlowLineItem]) -> Optional[Decimal]:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return None
        
        beginning_cash = get_current_value(self.cash_beginning_of_period)
        net_change_cash = get_current_value(self.net_change_in_cash)
        ending_cash = get_current_value(self.cash_end_of_period)
        
        if beginning_cash is None or net_change_cash is None or ending_cash is None:
            return True, errors  # Skip validation if data is missing
        
        expected_ending_cash = beginning_cash + net_change_cash
        
        if abs(ending_cash) > 0:
            difference_pct = abs(ending_cash - expected_ending_cash) / abs(ending_cash)
            if difference_pct > tolerance:
                errors.append(
                    f"Cash reconciliation failed: Beginning Cash ({beginning_cash}) + "
                    f"Net Change ({net_change_cash}) != Ending Cash ({ending_cash}). "
                    f"Expected: {expected_ending_cash}, Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_investing_activities_total(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate investing activities total"""
        errors = []
        
        def get_current_value(item: Optional[CashFlowLineItem]) -> Decimal:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return Decimal('0')
        
        net_investing = get_current_value(self.net_cash_from_investing_activities)
        if net_investing == 0:
            return True, errors  # Skip validation if total is not provided
        
        # Sum individual investing components
        components_sum = (
            get_current_value(self.capital_expenditures) +
            get_current_value(self.acquisitions_net_of_cash) +
            get_current_value(self.asset_sales) +
            get_current_value(self.investments_purchased) +
            get_current_value(self.investments_sold) +
            get_current_value(self.loans_made) +
            get_current_value(self.loan_collections) +
            get_current_value(self.other_investing_activities)
        )
        
        if abs(net_investing) > 0:
            difference_pct = abs(net_investing - components_sum) / abs(net_investing)
            if difference_pct > tolerance:
                errors.append(
                    f"Investing activities components ({components_sum}) do not sum to "
                    f"net investing activities ({net_investing}). "
                    f"Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_financing_activities_total(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Validate financing activities total"""
        errors = []
        
        def get_current_value(item: Optional[CashFlowLineItem]) -> Decimal:
            if item and item.current_period and item.current_period.value is not None:
                return item.current_period.value
            return Decimal('0')
        
        net_financing = get_current_value(self.net_cash_from_financing_activities)
        if net_financing == 0:
            return True, errors  # Skip validation if total is not provided
        
        # Sum individual financing components
        components_sum = (
            get_current_value(self.debt_proceeds) +
            get_current_value(self.debt_repayments) +
            get_current_value(self.equity_issued) +
            get_current_value(self.share_repurchases) +
            get_current_value(self.total_dividends_paid) +
            get_current_value(self.employee_stock_plan_activity) +
            get_current_value(self.tax_withholding_stock_plans) +
            get_current_value(self.other_financing_activities)
        )
        
        if abs(net_financing) > 0:
            difference_pct = abs(net_financing - components_sum) / abs(net_financing)
            if difference_pct > tolerance:
                errors.append(
                    f"Financing activities components ({components_sum}) do not sum to "
                    f"net financing activities ({net_financing}). "
                    f"Difference: {difference_pct:.2%}"
                )
                return False, errors
        
        return True, errors
    
    def validate_all_cash_flow_relationships(self, tolerance: float = 0.01) -> tuple[bool, List[str]]:
        """Run all cash flow statement validations"""
        all_errors = []
        all_valid = True
        
        # Operating activities validation
        is_valid, errors = self.validate_operating_activities_total(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Working capital changes validation
        is_valid, errors = self.validate_working_capital_changes_total(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Investing activities validation
        is_valid, errors = self.validate_investing_activities_total(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Financing activities validation
        is_valid, errors = self.validate_financing_activities_total(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Net change in cash validation
        is_valid, errors = self.validate_net_change_in_cash_calculation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        # Cash reconciliation validation
        is_valid, errors = self.validate_cash_reconciliation(tolerance)
        if not is_valid:
            all_valid = False
        all_errors.extend(errors)
        
        return all_valid, all_errors


class ExtractionStatus(str, Enum):
    """Extraction status values"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIALLY_COMPLETED = "partially_completed"
    REQUIRES_REVIEW = "requires_review"


class ValidationSeverity(str, Enum):
    """Validation issue severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ValidationIssue(BaseModel):
    """Individual validation issue"""
    severity: ValidationSeverity
    code: str = Field(..., description="Error/warning code")
    message: str = Field(..., description="Human-readable message")
    field_path: Optional[str] = Field(None, description="Path to the field with issue")
    suggested_fix: Optional[str] = Field(None, description="Suggested fix for the issue")
    context: Dict[str, Any] = Field(default_factory=dict, description="Additional context")


class ExtractionMetadata(BaseModel):
    """Comprehensive metadata about the extraction process"""
    
    # Timing Information
    extraction_timestamp: datetime = Field(default_factory=datetime.utcnow)
    extraction_start_time: Optional[datetime] = None
    extraction_end_time: Optional[datetime] = None
    extraction_duration_seconds: Optional[float] = None
    
    # System Information
    agent_version: str = Field(default="2.0.0", description="Version of extraction agent")
    model_used: str = Field(..., description="LLM model used for extraction")
    model_provider: str = Field(default="openai", description="LLM provider")
    extraction_method: str = Field(default="pydantic_ai", description="Extraction method used")
    
    # Confidence and Quality Scores
    overall_confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    balance_sheet_confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    income_statement_confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    cash_flow_confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    metadata_confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    
    # Processing Statistics
    total_tokens_used: Optional[int] = Field(None, ge=0)
    input_tokens: Optional[int] = Field(None, ge=0)
    output_tokens: Optional[int] = Field(None, ge=0)
    api_calls_made: Optional[int] = Field(None, ge=0)
    retry_attempts: Optional[int] = Field(None, ge=0)
    
    # Validation Results
    validation_issues: List[ValidationIssue] = Field(default_factory=list)
    validation_passed: bool = Field(default=False)
    critical_issues_count: int = Field(default=0, ge=0)
    error_issues_count: int = Field(default=0, ge=0)
    warning_issues_count: int = Field(default=0, ge=0)
    
    # Processing Notes
    processing_notes: List[str] = Field(default_factory=list)
    extraction_challenges: List[str] = Field(default_factory=list)
    data_quality_notes: List[str] = Field(default_factory=list)
    
    # Source Document Information
    source_pages_processed: List[int] = Field(default_factory=list)
    tables_extracted: Optional[int] = Field(None, ge=0)
    text_blocks_processed: Optional[int] = Field(None, ge=0)
    
    def add_validation_issue(self, severity: ValidationSeverity, code: str, message: str, 
                           field_path: Optional[str] = None, suggested_fix: Optional[str] = None,
                           context: Optional[Dict[str, Any]] = None):
        """Add a validation issue and update counters"""
        issue = ValidationIssue(
            severity=severity,
            code=code,
            message=message,
            field_path=field_path,
            suggested_fix=suggested_fix,
            context=context or {}
        )
        self.validation_issues.append(issue)
        
        # Update counters
        if severity == ValidationSeverity.CRITICAL:
            self.critical_issues_count += 1
        elif severity == ValidationSeverity.ERROR:
            self.error_issues_count += 1
        elif severity == ValidationSeverity.WARNING:
            self.warning_issues_count += 1
    
    def has_critical_issues(self) -> bool:
        """Check if there are any critical validation issues"""
        return self.critical_issues_count > 0
    
    def calculate_overall_confidence(self) -> float:
        """Calculate overall confidence score from individual components"""
        scores = []
        if self.balance_sheet_confidence is not None:
            scores.append(self.balance_sheet_confidence)
        if self.income_statement_confidence is not None:
            scores.append(self.income_statement_confidence)
        if self.cash_flow_confidence is not None:
            scores.append(self.cash_flow_confidence)
        if self.metadata_confidence is not None:
            scores.append(self.metadata_confidence)
        
        if scores:
            self.overall_confidence_score = sum(scores) / len(scores)
            return self.overall_confidence_score
        return 0.0


class DocIQExtractionResult(BaseModel):
    """Complete DocIQ™ extraction result combining all financial statements with comprehensive metadata"""
    
    # Document Identification
    document_id: str = Field(..., description="Unique document identifier")
    extraction_id: str = Field(..., description="Unique extraction job identifier")
    document_metadata: DocumentMetadata
    
    # Extraction Status
    status: ExtractionStatus = Field(default=ExtractionStatus.PENDING)
    status_message: Optional[str] = Field(None, description="Human-readable status message")
    
    # Financial Statements
    balance_sheet: Optional[BalanceSheetSchema] = None
    income_statement: Optional[IncomeStatementSchema] = None
    cash_flow_statement: Optional[CashFlowStatementSchema] = None
    
    # Additional Financial Data
    segment_information: Optional[Dict[str, Any]] = Field(None, description="Business segment data")
    key_metrics: Optional[Dict[str, Any]] = Field(None, description="Key financial ratios and metrics")
    notes_summary: Optional[Dict[str, Any]] = Field(None, description="Summary of financial statement notes")
    
    # Extraction Metadata
    extraction_metadata: ExtractionMetadata
    
    # Cross-Statement Validation
    cross_validation_results: Optional[Dict[str, Any]] = Field(None, description="Cross-statement validation results")
    consistency_checks: List[str] = Field(default_factory=list, description="Consistency check results")
    
    # Version Management
    schema_version: str = Field(default="2.0.0", description="Schema version")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    
    # Relationships
    parent_extraction_id: Optional[str] = Field(None, description="Parent extraction for amendments")
    related_extraction_ids: List[str] = Field(default_factory=list, description="Related extractions")
    
    def validate_cross_statement_consistency(self, tolerance: float = 0.01) -> Dict[str, Any]:
        """Validate consistency across financial statements"""
        results = {
            "checks_performed": [],
            "issues_found": [],
            "overall_consistent": True
        }
        
        # Check if net income matches between income statement and cash flow
        if self.income_statement and self.cash_flow_statement:
            is_net_income = self.income_statement.net_income
            cf_net_income = self.cash_flow_statement.net_income
            
            if (is_net_income and is_net_income.current_period and 
                cf_net_income and cf_net_income.current_period):
                
                is_value = is_net_income.current_period.value
                cf_value = cf_net_income.current_period.value
                
                if is_value and cf_value:
                    difference_pct = abs(is_value - cf_value) / abs(is_value) if is_value != 0 else 0
                    
                    results["checks_performed"].append("net_income_consistency")
                    
                    if difference_pct > tolerance:
                        results["issues_found"].append({
                            "check": "net_income_consistency",
                            "issue": f"Net income mismatch between IS ({is_value}) and CF ({cf_value})",
                            "difference_pct": difference_pct
                        })
                        results["overall_consistent"] = False
        
        # Check cash consistency between balance sheet and cash flow
        if self.balance_sheet and self.cash_flow_statement:
            bs_cash = self.balance_sheet.cash_and_cash_equivalents
            cf_ending_cash = self.cash_flow_statement.cash_end_of_period
            
            if (bs_cash and bs_cash.current_period and 
                cf_ending_cash and cf_ending_cash.current_period):
                
                bs_value = bs_cash.current_period.value
                cf_value = cf_ending_cash.current_period.value
                
                if bs_value and cf_value:
                    difference_pct = abs(bs_value - cf_value) / abs(bs_value) if bs_value != 0 else 0
                    
                    results["checks_performed"].append("cash_consistency")
                    
                    if difference_pct > tolerance:
                        results["issues_found"].append({
                            "check": "cash_consistency",
                            "issue": f"Cash mismatch between BS ({bs_value}) and CF ({cf_value})",
                            "difference_pct": difference_pct
                        })
                        results["overall_consistent"] = False
        
        self.cross_validation_results = results
        return results
    
    def get_extraction_summary(self) -> Dict[str, Any]:
        """Get a summary of the extraction results"""
        return {
            "document_id": self.document_id,
            "extraction_id": self.extraction_id,
            "status": self.status,
            "statements_extracted": {
                "balance_sheet": self.balance_sheet is not None,
                "income_statement": self.income_statement is not None,
                "cash_flow_statement": self.cash_flow_statement is not None
            },
            "confidence_scores": {
                "overall": self.extraction_metadata.overall_confidence_score,
                "balance_sheet": self.extraction_metadata.balance_sheet_confidence,
                "income_statement": self.extraction_metadata.income_statement_confidence,
                "cash_flow": self.extraction_metadata.cash_flow_confidence
            },
            "validation": {
                "passed": self.extraction_metadata.validation_passed,
                "critical_issues": self.extraction_metadata.critical_issues_count,
                "errors": self.extraction_metadata.error_issues_count,
                "warnings": self.extraction_metadata.warning_issues_count
            },
            "processing": {
                "duration_seconds": self.extraction_metadata.extraction_duration_seconds,
                "model_used": self.extraction_metadata.model_used,
                "tokens_used": self.extraction_metadata.total_tokens_used
            }
        }


class ChangeType(str, Enum):
    """Types of changes detected"""
    ADDITION = "addition"
    MODIFICATION = "modification"
    DELETION = "deletion"
    RECLASSIFICATION = "reclassification"
    RESTATEMENT = "restatement"


class ChangeSignificance(str, Enum):
    """Significance levels for changes"""
    MINOR = "minor"
    MODERATE = "moderate"
    SIGNIFICANT = "significant"
    MATERIAL = "material"


class FinancialChange(BaseModel):
    """Individual financial change detected"""
    field_name: str = Field(..., description="Name of the changed field")
    change_type: ChangeType
    significance: ChangeSignificance
    
    # Values
    old_value: Optional[Decimal] = None
    new_value: Optional[Decimal] = None
    absolute_change: Optional[Decimal] = None
    percentage_change: Optional[float] = None
    
    # Context
    statement_type: str = Field(..., description="balance_sheet, income_statement, or cash_flow")
    period: Optional[str] = None
    currency: Optional[CurrencyCode] = None
    
    # Analysis
    impact_assessment: Optional[str] = None
    potential_reasons: List[str] = Field(default_factory=list)
    requires_attention: bool = Field(default=False)
    
    # Metadata
    detection_confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    detection_method: str = Field(default="automated")


class ChangeDetectionResult(BaseModel):
    """Comprehensive result of change detection between document versions"""
    
    # Document Information
    comparison_id: str = Field(..., description="Unique comparison identifier")
    document_id_1: str = Field(..., description="Earlier document ID")
    document_id_2: str = Field(..., description="Later document ID")
    comparison_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Document Metadata
    document_1_metadata: Optional[DocumentMetadata] = None
    document_2_metadata: Optional[DocumentMetadata] = None
    
    # Change Summary
    total_changes: int = Field(default=0, ge=0)
    significant_changes: int = Field(default=0, ge=0)
    material_changes: int = Field(default=0, ge=0)
    
    # Changes by Category
    change_categories: Dict[str, int] = Field(default_factory=dict)
    changes_by_statement: Dict[str, int] = Field(default_factory=dict)
    changes_by_significance: Dict[str, int] = Field(default_factory=dict)
    
    # Detailed Changes
    balance_sheet_changes: List[FinancialChange] = Field(default_factory=list)
    income_statement_changes: List[FinancialChange] = Field(default_factory=list)
    cash_flow_changes: List[FinancialChange] = Field(default_factory=list)
    metadata_changes: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Analysis Results
    significance_analysis: Dict[str, Any] = Field(default_factory=dict)
    trend_analysis: Optional[Dict[str, Any]] = None
    impact_assessment: Optional[str] = None
    
    # Key Insights
    major_changes_summary: List[str] = Field(default_factory=list)
    analyst_attention_items: List[str] = Field(default_factory=list)
    potential_red_flags: List[str] = Field(default_factory=list)
    
    # Processing Metadata
    comparison_method: str = Field(default="pydantic_ai")
    model_used: str = Field(..., description="Model used for change detection")
    processing_time_seconds: Optional[float] = None
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    
    def add_change(self, change: FinancialChange):
        """Add a change and update summary statistics"""
        # Add to appropriate statement list
        if change.statement_type == "balance_sheet":
            self.balance_sheet_changes.append(change)
        elif change.statement_type == "income_statement":
            self.income_statement_changes.append(change)
        elif change.statement_type == "cash_flow":
            self.cash_flow_changes.append(change)
        
        # Update counters
        self.total_changes += 1
        
        if change.significance in [ChangeSignificance.SIGNIFICANT, ChangeSignificance.MATERIAL]:
            self.significant_changes += 1
        
        if change.significance == ChangeSignificance.MATERIAL:
            self.material_changes += 1
        
        # Update category counters
        change_type_key = change.change_type.value
        self.change_categories[change_type_key] = self.change_categories.get(change_type_key, 0) + 1
        
        statement_key = change.statement_type
        self.changes_by_statement[statement_key] = self.changes_by_statement.get(statement_key, 0) + 1
        
        significance_key = change.significance.value
        self.changes_by_significance[significance_key] = self.changes_by_significance.get(significance_key, 0) + 1
    
    def get_material_changes(self) -> List[FinancialChange]:
        """Get all material changes across all statements"""
        material_changes = []
        for changes in [self.balance_sheet_changes, self.income_statement_changes, self.cash_flow_changes]:
            material_changes.extend([c for c in changes if c.significance == ChangeSignificance.MATERIAL])
        return material_changes


class CitationSource(BaseModel):
    """Source citation for Q&A answers"""
    document_id: str
    document_title: Optional[str] = None
    page_number: Optional[int] = None
    section: Optional[str] = None
    table_number: Optional[int] = None
    text_excerpt: Optional[str] = None
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0)


class QAAnswer(BaseModel):
    """Comprehensive Q&A answer with citations and metadata"""
    
    # Question and Answer
    question_id: str = Field(..., description="Unique question identifier")
    question: str = Field(..., description="Original question text")
    answer: str = Field(..., description="Generated answer")
    
    # Quality Metrics
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Answer confidence")
    completeness_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Answer completeness")
    relevance_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Answer relevance")
    
    # Citations and Sources
    citations: List[CitationSource] = Field(default_factory=list)
    source_documents: List[str] = Field(default_factory=list)
    primary_sources: List[str] = Field(default_factory=list, description="Most relevant sources")
    
    # Context and Limitations
    answer_scope: Optional[str] = Field(None, description="Scope of the answer")
    limitations: List[str] = Field(default_factory=list, description="Answer limitations")
    assumptions: List[str] = Field(default_factory=list, description="Assumptions made")
    
    # Follow-up and Related
    follow_up_questions: List[str] = Field(default_factory=list)
    related_topics: List[str] = Field(default_factory=list)
    suggested_analysis: List[str] = Field(default_factory=list)
    
    # Processing Metadata
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    model_used: str = Field(..., description="Model used for Q&A")
    processing_time_seconds: Optional[float] = None
    retrieval_method: str = Field(default="vector_search")
    
    # User Context
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    question_context: Optional[str] = None
    
    # Feedback and Learning
    user_rating: Optional[int] = Field(None, ge=1, le=5, description="User rating 1-5")
    user_feedback: Optional[str] = None
    feedback_timestamp: Optional[datetime] = None
    
    def add_citation(self, document_id: str, page_number: Optional[int] = None, 
                    section: Optional[str] = None, text_excerpt: Optional[str] = None,
                    confidence: float = 1.0):
        """Add a citation source"""
        citation = CitationSource(
            document_id=document_id,
            page_number=page_number,
            section=section,
            text_excerpt=text_excerpt,
            confidence_score=confidence
        )
        self.citations.append(citation)
        
        if document_id not in self.source_documents:
            self.source_documents.append(document_id)


class DocumentVersion(BaseModel):
    """Document version management"""
    version_id: str = Field(..., description="Unique version identifier")
    document_id: str = Field(..., description="Base document identifier")
    version_number: int = Field(..., ge=1, description="Version number")
    
    # Version Information
    version_type: str = Field(..., description="original, amendment, restatement, etc.")
    version_date: datetime = Field(default_factory=datetime.utcnow)
    supersedes_version_id: Optional[str] = None
    superseded_by_version_id: Optional[str] = None
    
    # Content References
    extraction_result_id: Optional[str] = None
    file_path: Optional[str] = None
    file_hash: Optional[str] = None
    
    # Status
    is_current: bool = Field(default=True)
    is_archived: bool = Field(default=False)
    
    # Metadata
    created_by: Optional[str] = None
    notes: Optional[str] = None


class DocumentVersionHistory(BaseModel):
    """Complete version history for a document"""
    document_id: str = Field(..., description="Base document identifier")
    versions: List[DocumentVersion] = Field(default_factory=list)
    current_version_id: Optional[str] = None
    
    def add_version(self, version: DocumentVersion):
        """Add a new version and update current version"""
        # Mark previous versions as not current
        for v in self.versions:
            v.is_current = False
        
        # Add new version as current
        version.is_current = True
        self.versions.append(version)
        self.current_version_id = version.version_id
    
    def get_current_version(self) -> Optional[DocumentVersion]:
        """Get the current version"""
        for version in self.versions:
            if version.is_current:
                return version
        return None
    
    def get_version_by_id(self, version_id: str) -> Optional[DocumentVersion]:
        """Get a specific version by ID"""
        for version in self.versions:
            if version.version_id == version_id:
                return version
        return None


class SchemaVersion(BaseModel):
    """Schema versioning and migration support"""
    schema_name: str = Field(..., description="Name of the schema")
    version: str = Field(..., description="Version string (e.g., '2.1.0')")
    release_date: date
    
    # Compatibility
    backward_compatible: bool = Field(default=True)
    migration_required: bool = Field(default=False)
    deprecated_fields: List[str] = Field(default_factory=list)
    new_fields: List[str] = Field(default_factory=list)
    
    # Migration Information
    migration_script: Optional[str] = None
    migration_notes: Optional[str] = None
    
    # Validation
    validation_rules: Dict[str, Any] = Field(default_factory=dict)
    
    @classmethod
    def get_current_version(cls) -> "SchemaVersion":
        """Get current schema version"""
        return cls(
            schema_name="DocIQ Financial Models",
            version="2.0.0",
            release_date=date.today(),
            backward_compatible=False,
            migration_required=True,
            new_fields=[
                "comprehensive_regulatory_metadata",
                "enhanced_validation",
                "cross_statement_validation",
                "change_detection_integration",
                "qa_integration"
            ],
            migration_notes="Major update with comprehensive regulatory metadata and enhanced validation"
        )


class PDFExtractionResult(BaseModel):
    """Result model for PDF financial document extraction"""
    
    # Document metadata
    document_id: Optional[str] = Field(None, description="Unique document identifier")
    extraction_timestamp: datetime = Field(default_factory=datetime.utcnow, description="When extraction was performed")
    
    # Extracted financial statements
    balance_sheet: Optional[BalanceSheetSchema] = Field(None, description="Extracted balance sheet data")
    income_statement: Optional[IncomeStatementSchema] = Field(None, description="Extracted income statement data")
    cash_flow_statement: Optional[CashFlowStatementSchema] = Field(None, description="Extracted cash flow statement data")
    
    # Document metadata
    metadata: Optional[DocumentMetadata] = Field(None, description="Document metadata and regulatory information")
    
    # Extraction quality metrics
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Overall extraction confidence")
    extraction_method: str = Field(default="automated", description="Method used for extraction")
    
    # Raw extracted data for debugging
    raw_data: Optional[Dict[str, Any]] = Field(None, description="Raw extracted data before processing")
    
    # Validation results
    validation_errors: List[str] = Field(default_factory=list, description="Validation errors found")
    validation_warnings: List[str] = Field(default_factory=list, description="Validation warnings")
    
    def validate_extraction(self) -> tuple[bool, List[str]]:
        """Validate the extraction results"""
        errors = []
        
        # Check if at least one financial statement was extracted
        if not any([self.balance_sheet, self.income_statement, self.cash_flow_statement]):
            errors.append("No financial statements were successfully extracted")
        
        # Validate individual statements if present
        if self.balance_sheet:
            is_valid, balance_errors = self.balance_sheet.validate_balance_equation()
            if not is_valid:
                errors.extend([f"Balance Sheet: {error}" for error in balance_errors])
        
        if self.income_statement:
            is_valid, income_errors = self.income_statement.validate_income_statement_equation()
            if not is_valid:
                errors.extend([f"Income Statement: {error}" for error in income_errors])
        
        if self.cash_flow_statement:
            is_valid, cf_errors = self.cash_flow_statement.validate_cash_flow_equation()
            if not is_valid:
                errors.extend([f"Cash Flow Statement: {error}" for error in cf_errors])
        
        return len(errors) == 0, errors