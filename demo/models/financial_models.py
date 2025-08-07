"""
CrawlMaster Demo Financial Models

Subset of financial models extracted from the main application for demo purposes.
These models are self-contained and have no external dependencies.
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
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


class DocumentMetadata(BaseModel):
    """Document metadata for demo purposes"""
    
    # Basic Document Information
    document_id: str = Field(..., description="Unique document identifier")
    document_title: Optional[str] = Field(None, description="Document title")
    document_url: Optional[str] = Field(None, description="Source URL of document")
    file_name: Optional[str] = Field(None, description="Original file name")
    file_size_bytes: Optional[int] = Field(None, ge=0, description="File size in bytes")
    
    # Filing Information
    filing_date: Optional[date] = Field(None, description="Official filing date")
    filing_type: Optional[FilingType] = Field(None, description="Type of financial filing")
    filing_source: Optional[FilingSource] = Field(None, description="Source system/database")
    
    # Company Information
    company_name: Optional[str] = Field(None, description="Company name")
    company_ticker: Optional[str] = Field(None, description="Stock ticker symbol")
    company_cik: Optional[str] = Field(None, description="SEC Central Index Key (CIK)")
    
    # Period Information
    period_ended_on: Optional[date] = Field(None, description="Period end date")
    period_start_date: Optional[date] = Field(None, description="Period start date")
    period_type: Optional[PeriodType] = Field(None, description="Reporting period type")
    fiscal_year: Optional[int] = Field(None, ge=1900, le=2100, description="Fiscal year")
    fiscal_quarter: Optional[int] = Field(None, ge=1, le=4, description="Fiscal quarter (1-4)")
    
    # Processing Metadata
    extraction_timestamp: datetime = Field(default_factory=datetime.utcnow, description="When data was extracted")
    extraction_method: str = Field(default="automated", description="Extraction method used")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Overall extraction confidence")
    
    # Document Structure
    page_count: Optional[int] = Field(None, ge=1, description="Number of pages in document")
    table_count: Optional[int] = Field(None, ge=0, description="Number of tables extracted")
    processing_time_seconds: Optional[float] = Field(None, ge=0.0, description="Time taken to process document")
    
    @field_validator('filing_date', 'period_ended_on', 'period_start_date')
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


class BalanceSheetLineItem(BaseModel):
    """Individual balance sheet line item"""
    name: str = Field(..., description="Line item name")
    current_period: Optional[FinancialAmount] = None
    prior_period: Optional[FinancialAmount] = None
    two_years_prior: Optional[FinancialAmount] = None


class BalanceSheetSchema(BaseModel):
    """Balance Sheet schema for demo purposes"""
    
    # Current Assets
    cash_and_cash_equivalents: Optional[BalanceSheetLineItem] = Field(
        None, description="Cash, bank deposits, and short-term highly liquid investments"
    )
    short_term_investments: Optional[BalanceSheetLineItem] = Field(
        None, description="Marketable securities and investments with maturity < 1 year"
    )
    accounts_receivable_net: Optional[BalanceSheetLineItem] = Field(
        None, description="Net accounts receivable after allowances"
    )
    inventory_total: Optional[BalanceSheetLineItem] = Field(
        None, description="Total inventory (all categories)"
    )
    prepaid_expenses: Optional[BalanceSheetLineItem] = Field(
        None, description="Prepaid expenses and other prepaid items"
    )
    other_current_assets: Optional[BalanceSheetLineItem] = Field(
        None, description="Other current assets not elsewhere classified"
    )
    total_current_assets: Optional[BalanceSheetLineItem] = Field(
        None, description="Sum of all current assets"
    )
    
    # Non-Current Assets
    property_plant_equipment_net: Optional[BalanceSheetLineItem] = Field(
        None, description="Net property, plant and equipment after depreciation"
    )
    goodwill: Optional[BalanceSheetLineItem] = Field(
        None, description="Goodwill from acquisitions"
    )
    intangible_assets_net: Optional[BalanceSheetLineItem] = Field(
        None, description="Net intangible assets after amortization"
    )
    long_term_investments: Optional[BalanceSheetLineItem] = Field(
        None, description="Long-term investments and securities"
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


class IncomeStatementLineItem(BaseModel):
    """Individual income statement line item"""
    name: str = Field(..., description="Line item name")
    current_period: Optional[FinancialAmount] = None
    prior_period: Optional[FinancialAmount] = None
    two_years_prior: Optional[FinancialAmount] = None


class IncomeStatementSchema(BaseModel):
    """Income Statement schema for demo purposes"""
    
    # Revenue
    total_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Total revenue/net sales"
    )
    product_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Revenue from product sales"
    )
    service_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Revenue from services"
    )
    
    # Cost of Revenue
    cost_of_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Total cost of revenue/cost of goods sold"
    )
    cost_of_product_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Cost of product revenue"
    )
    cost_of_service_revenue: Optional[IncomeStatementLineItem] = Field(
        None, description="Cost of service revenue"
    )
    
    # Gross Profit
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
    total_operating_expenses: Optional[IncomeStatementLineItem] = Field(
        None, description="Total operating expenses"
    )
    
    # Operating Income
    operating_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Operating income (Gross Profit - Operating Expenses)"
    )
    
    # Non-Operating Items
    interest_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Interest income"
    )
    interest_expense: Optional[IncomeStatementLineItem] = Field(
        None, description="Interest expense"
    )
    other_income_expense: Optional[IncomeStatementLineItem] = Field(
        None, description="Other income (expense), net"
    )
    
    # Pre-Tax Income
    income_before_taxes: Optional[IncomeStatementLineItem] = Field(
        None, description="Income before income taxes"
    )
    
    # Tax Provision
    income_tax_expense: Optional[IncomeStatementLineItem] = Field(
        None, description="Income tax expense (benefit)"
    )
    
    # Net Income
    net_income: Optional[IncomeStatementLineItem] = Field(
        None, description="Net income"
    )
    
    # Earnings Per Share
    basic_earnings_per_share: Optional[IncomeStatementLineItem] = Field(
        None, description="Basic earnings per share"
    )
    diluted_earnings_per_share: Optional[IncomeStatementLineItem] = Field(
        None, description="Diluted earnings per share"
    )
    
    # Share Counts
    weighted_average_shares_basic: Optional[IncomeStatementLineItem] = Field(
        None, description="Weighted average shares outstanding - basic"
    )
    weighted_average_shares_diluted: Optional[IncomeStatementLineItem] = Field(
        None, description="Weighted average shares outstanding - diluted"
    )
    
    # Metadata
    accounting_standard: Optional[AccountingStandard] = Field(
        default=AccountingStandard.US_GAAP, description="Accounting standard used"
    )
    currency: CurrencyCode = Field(default=CurrencyCode.USD)
    scale: str = Field(default="thousands", description="Scale of financial amounts")


class CashFlowLineItem(BaseModel):
    """Individual cash flow statement line item"""
    name: str = Field(..., description="Line item name")
    current_period: Optional[FinancialAmount] = None
    prior_period: Optional[FinancialAmount] = None
    two_years_prior: Optional[FinancialAmount] = None


class CashFlowStatementSchema(BaseModel):
    """Cash Flow Statement schema for demo purposes"""
    
    # Operating Activities
    net_income: Optional[CashFlowLineItem] = Field(
        None, description="Net income (starting point for operating cash flow)"
    )
    depreciation_and_amortization: Optional[CashFlowLineItem] = Field(
        None, description="Depreciation and amortization"
    )
    stock_based_compensation: Optional[CashFlowLineItem] = Field(
        None, description="Stock-based compensation expense"
    )
    deferred_income_taxes: Optional[CashFlowLineItem] = Field(
        None, description="Deferred income taxes"
    )
    changes_in_working_capital: Optional[CashFlowLineItem] = Field(
        None, description="Changes in working capital"
    )
    accounts_receivable_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in accounts receivable"
    )
    inventory_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in inventory"
    )
    accounts_payable_change: Optional[CashFlowLineItem] = Field(
        None, description="Change in accounts payable"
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
    acquisitions: Optional[CashFlowLineItem] = Field(
        None, description="Acquisitions, net of cash acquired"
    )
    investments_purchased: Optional[CashFlowLineItem] = Field(
        None, description="Purchases of investments"
    )
    investments_sold: Optional[CashFlowLineItem] = Field(
        None, description="Sales and maturities of investments"
    )
    other_investing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Other investing activities"
    )
    net_cash_from_investing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Net cash provided by (used in) investing activities"
    )
    
    # Financing Activities
    debt_proceeds: Optional[CashFlowLineItem] = Field(
        None, description="Proceeds from debt issuance"
    )
    debt_repayments: Optional[CashFlowLineItem] = Field(
        None, description="Repayments of debt"
    )
    common_stock_issued: Optional[CashFlowLineItem] = Field(
        None, description="Proceeds from issuance of common stock"
    )
    common_stock_repurchased: Optional[CashFlowLineItem] = Field(
        None, description="Repurchases of common stock"
    )
    dividends_paid: Optional[CashFlowLineItem] = Field(
        None, description="Cash dividends paid"
    )
    other_financing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Other financing activities"
    )
    net_cash_from_financing_activities: Optional[CashFlowLineItem] = Field(
        None, description="Net cash provided by (used in) financing activities"
    )
    
    # Net Change in Cash
    net_change_in_cash: Optional[CashFlowLineItem] = Field(
        None, description="Net increase (decrease) in cash and cash equivalents"
    )
    cash_beginning_of_period: Optional[CashFlowLineItem] = Field(
        None, description="Cash and cash equivalents at beginning of period"
    )
    cash_end_of_period: Optional[CashFlowLineItem] = Field(
        None, description="Cash and cash equivalents at end of period"
    )
    
    # Supplemental Disclosures
    cash_paid_for_interest: Optional[CashFlowLineItem] = Field(
        None, description="Cash paid for interest"
    )
    cash_paid_for_income_taxes: Optional[CashFlowLineItem] = Field(
        None, description="Cash paid for income taxes"
    )
    
    # Metadata
    accounting_standard: Optional[AccountingStandard] = Field(
        default=AccountingStandard.US_GAAP, description="Accounting standard used"
    )
    currency: CurrencyCode = Field(default=CurrencyCode.USD)
    scale: str = Field(default="thousands", description="Scale of financial amounts")


# Validation and Results Classes for Demo

class ValidationResults(BaseModel):
    """Validation results for extracted financial data"""
    is_valid: bool = Field(default=True, description="Overall validation status")
    errors: List[str] = Field(default_factory=list, description="Validation errors")
    warnings: List[str] = Field(default_factory=list, description="Validation warnings")
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0, description="Validation confidence")


class FinancialExtractionResult(BaseModel):
    """Complete financial extraction result for demo"""
    company: str = Field(..., description="Company name")
    document_source: str = Field(..., description="Source document")
    balance_sheet: Optional[BalanceSheetSchema] = None
    income_statement: Optional[IncomeStatementSchema] = None
    cash_flow_statement: Optional[CashFlowStatementSchema] = None
    metadata: DocumentMetadata
    confidence_scores: Dict[str, float] = Field(default_factory=dict)
    validation_results: ValidationResults = Field(default_factory=ValidationResults)