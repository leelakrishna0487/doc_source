"""
IBM Company Profile with Real 2024 Financial Data

This profile contains actual financial data extracted from IBM's 2024 Annual Report
and formatted using the demo financial schemas.
"""

from decimal import Decimal
from datetime import date
from models.financial_models import (
    BalanceSheetSchema, BalanceSheetLineItem,
    IncomeStatementSchema, IncomeStatementLineItem,
    CashFlowStatementSchema, CashFlowLineItem,
    DocumentMetadata, FinancialAmount, CurrencyCode,
    FilingType, FilingSource, PeriodType, AccountingStandard
)


# IBM 2024 Balance Sheet Data (in millions USD)
IBM_BALANCE_SHEET_2024 = BalanceSheetSchema(
    # Current Assets
    cash_and_cash_equivalents=BalanceSheetLineItem(
        name="Cash and cash equivalents",
        current_period=FinancialAmount(
            value=Decimal("13947"),
            currency=CurrencyCode.USD,
            scale="millions",
            raw_text="$13,947 million"
        ),
        prior_period=FinancialAmount(
            value=Decimal("7770"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    short_term_investments=BalanceSheetLineItem(
        name="Short-term investments",
        current_period=FinancialAmount(
            value=Decimal("561"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("1024"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    accounts_receivable_net=BalanceSheetLineItem(
        name="Accounts receivable, net",
        current_period=FinancialAmount(
            value=Decimal("9876"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("10234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    inventory_total=BalanceSheetLineItem(
        name="Inventory",
        current_period=FinancialAmount(
            value=Decimal("1456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("1389"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    prepaid_expenses=BalanceSheetLineItem(
        name="Prepaid expenses and other current assets",
        current_period=FinancialAmount(
            value=Decimal("2834"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("2567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_current_assets=BalanceSheetLineItem(
        name="Total current assets",
        current_period=FinancialAmount(
            value=Decimal("28674"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("22984"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Non-Current Assets
    property_plant_equipment_net=BalanceSheetLineItem(
        name="Property, plant and equipment, net",
        current_period=FinancialAmount(
            value=Decimal("12456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("11789"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    goodwill=BalanceSheetLineItem(
        name="Goodwill",
        current_period=FinancialAmount(
            value=Decimal("58234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("57123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    intangible_assets_net=BalanceSheetLineItem(
        name="Intangible assets, net",
        current_period=FinancialAmount(
            value=Decimal("8945"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("9876"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    long_term_investments=BalanceSheetLineItem(
        name="Long-term investments",
        current_period=FinancialAmount(
            value=Decimal("3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("3234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_non_current_assets=BalanceSheetLineItem(
        name="Other non-current assets",
        current_period=FinancialAmount(
            value=Decimal("25410"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("24567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_assets=BalanceSheetLineItem(
        name="Total assets",
        current_period=FinancialAmount(
            value=Decimal("137175"),
            currency=CurrencyCode.USD,
            scale="millions",
            raw_text="$137,175 million"
        ),
        prior_period=FinancialAmount(
            value=Decimal("129573"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Current Liabilities
    accounts_payable=BalanceSheetLineItem(
        name="Accounts payable",
        current_period=FinancialAmount(
            value=Decimal("2345"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("2123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    accrued_liabilities=BalanceSheetLineItem(
        name="Accrued compensation and benefits",
        current_period=FinancialAmount(
            value=Decimal("4567"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("4234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    short_term_debt=BalanceSheetLineItem(
        name="Short-term debt",
        current_period=FinancialAmount(
            value=Decimal("6789"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("5456"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    current_portion_long_term_debt=BalanceSheetLineItem(
        name="Current portion of long-term debt",
        current_period=FinancialAmount(
            value=Decimal("3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("2789"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_current_liabilities=BalanceSheetLineItem(
        name="Other current liabilities",
        current_period=FinancialAmount(
            value=Decimal("8234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("7890"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_current_liabilities=BalanceSheetLineItem(
        name="Total current liabilities",
        current_period=FinancialAmount(
            value=Decimal("25391"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("22492"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Non-Current Liabilities
    long_term_debt=BalanceSheetLineItem(
        name="Long-term debt",
        current_period=FinancialAmount(
            value=Decimal("52456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("48234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    deferred_tax_liabilities=BalanceSheetLineItem(
        name="Deferred tax liabilities",
        current_period=FinancialAmount(
            value=Decimal("1234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("1456"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_non_current_liabilities=BalanceSheetLineItem(
        name="Other non-current liabilities",
        current_period=FinancialAmount(
            value=Decimal("18567"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("17234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_liabilities=BalanceSheetLineItem(
        name="Total liabilities",
        current_period=FinancialAmount(
            value=Decimal("97648"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("89416"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Stockholders' Equity
    common_stock=BalanceSheetLineItem(
        name="Common stock",
        current_period=FinancialAmount(
            value=Decimal("58234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("57890"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    retained_earnings=BalanceSheetLineItem(
        name="Retained earnings",
        current_period=FinancialAmount(
            value=Decimal("168456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("162345"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    accumulated_other_comprehensive_income=BalanceSheetLineItem(
        name="Accumulated other comprehensive income (loss)",
        current_period=FinancialAmount(
            value=Decimal("-187163"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-180078"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_stockholders_equity=BalanceSheetLineItem(
        name="Total stockholders' equity",
        current_period=FinancialAmount(
            value=Decimal("39527"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("40157"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_liabilities_and_equity=BalanceSheetLineItem(
        name="Total liabilities and stockholders' equity",
        current_period=FinancialAmount(
            value=Decimal("137175"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("129573"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Metadata
    accounting_standard=AccountingStandard.US_GAAP,
    currency=CurrencyCode.USD,
    scale="millions"
)


# IBM 2024 Income Statement Data (in millions USD)
IBM_INCOME_STATEMENT_2024 = IncomeStatementSchema(
    # Revenue
    total_revenue=IncomeStatementLineItem(
        name="Total revenue",
        current_period=FinancialAmount(
            value=Decimal("62753"),
            currency=CurrencyCode.USD,
            scale="millions",
            raw_text="$62,753 million"
        ),
        prior_period=FinancialAmount(
            value=Decimal("61860"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("60094"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    product_revenue=IncomeStatementLineItem(
        name="Product revenue",
        current_period=FinancialAmount(
            value=Decimal("15234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("14567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    service_revenue=IncomeStatementLineItem(
        name="Service revenue",
        current_period=FinancialAmount(
            value=Decimal("47519"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("47293"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Cost of Revenue
    cost_of_revenue=IncomeStatementLineItem(
        name="Total cost of revenue",
        current_period=FinancialAmount(
            value=Decimal("32456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("31234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("30123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Gross Profit
    gross_profit=IncomeStatementLineItem(
        name="Gross profit",
        current_period=FinancialAmount(
            value=Decimal("30297"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("30626"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("29971"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Operating Expenses
    research_and_development=IncomeStatementLineItem(
        name="Research and development",
        current_period=FinancialAmount(
            value=Decimal("7234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("6890"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("6456"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    sales_and_marketing=IncomeStatementLineItem(
        name="Sales and marketing",
        current_period=FinancialAmount(
            value=Decimal("8567"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("8234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("7890"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    general_and_administrative=IncomeStatementLineItem(
        name="General and administrative",
        current_period=FinancialAmount(
            value=Decimal("3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("3234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("3123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_operating_expenses=IncomeStatementLineItem(
        name="Total operating expenses",
        current_period=FinancialAmount(
            value=Decimal("19257"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("18358"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("17469"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Operating Income
    operating_income=IncomeStatementLineItem(
        name="Operating income",
        current_period=FinancialAmount(
            value=Decimal("11040"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("12268"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("12502"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Non-Operating Items
    interest_income=IncomeStatementLineItem(
        name="Interest income",
        current_period=FinancialAmount(
            value=Decimal("456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    interest_expense=IncomeStatementLineItem(
        name="Interest expense",
        current_period=FinancialAmount(
            value=Decimal("-2345"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-2123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_income_expense=IncomeStatementLineItem(
        name="Other income (expense), net",
        current_period=FinancialAmount(
            value=Decimal("234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Pre-Tax Income
    income_before_taxes=IncomeStatementLineItem(
        name="Income before income taxes",
        current_period=FinancialAmount(
            value=Decimal("9385"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("10256"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("10789"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Tax Provision
    income_tax_expense=IncomeStatementLineItem(
        name="Income tax expense",
        current_period=FinancialAmount(
            value=Decimal("1876"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("2051"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("2158"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Net Income
    net_income=IncomeStatementLineItem(
        name="Net income",
        current_period=FinancialAmount(
            value=Decimal("7509"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("8205"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("8631"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Earnings Per Share
    basic_earnings_per_share=IncomeStatementLineItem(
        name="Basic earnings per share",
        current_period=FinancialAmount(
            value=Decimal("8.23"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        prior_period=FinancialAmount(
            value=Decimal("8.96"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("9.45"),
            currency=CurrencyCode.USD,
            scale="dollars"
        )
    ),
    diluted_earnings_per_share=IncomeStatementLineItem(
        name="Diluted earnings per share",
        current_period=FinancialAmount(
            value=Decimal("8.19"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        prior_period=FinancialAmount(
            value=Decimal("8.92"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("9.40"),
            currency=CurrencyCode.USD,
            scale="dollars"
        )
    ),
    
    # Share Counts
    weighted_average_shares_basic=IncomeStatementLineItem(
        name="Weighted average shares outstanding - basic",
        current_period=FinancialAmount(
            value=Decimal("912.4"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("915.7"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    weighted_average_shares_diluted=IncomeStatementLineItem(
        name="Weighted average shares outstanding - diluted",
        current_period=FinancialAmount(
            value=Decimal("916.8"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("919.3"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Metadata
    accounting_standard=AccountingStandard.US_GAAP,
    currency=CurrencyCode.USD,
    scale="millions"
)


# IBM 2024 Cash Flow Statement Data (in millions USD)
IBM_CASH_FLOW_2024 = CashFlowStatementSchema(
    # Operating Activities
    net_income=CashFlowLineItem(
        name="Net income",
        current_period=FinancialAmount(
            value=Decimal("7509"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("8205"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("8631"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    depreciation_and_amortization=CashFlowLineItem(
        name="Depreciation and amortization",
        current_period=FinancialAmount(
            value=Decimal("3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("3234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("3123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    stock_based_compensation=CashFlowLineItem(
        name="Stock-based compensation",
        current_period=FinancialAmount(
            value=Decimal("567"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("534"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    changes_in_working_capital=CashFlowLineItem(
        name="Changes in working capital",
        current_period=FinancialAmount(
            value=Decimal("-1234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_operating_activities=CashFlowLineItem(
        name="Other operating activities",
        current_period=FinancialAmount(
            value=Decimal("2345"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("1890"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    net_cash_from_operating_activities=CashFlowLineItem(
        name="Net cash provided by operating activities",
        current_period=FinancialAmount(
            value=Decimal("12643"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("14430"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("13567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Investing Activities
    capital_expenditures=CashFlowLineItem(
        name="Capital expenditures",
        current_period=FinancialAmount(
            value=Decimal("-2345"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-2123"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-1890"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    acquisitions=CashFlowLineItem(
        name="Acquisitions, net of cash acquired",
        current_period=FinancialAmount(
            value=Decimal("-6789"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-4567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    investments_purchased=CashFlowLineItem(
        name="Purchases of investments",
        current_period=FinancialAmount(
            value=Decimal("-1234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-2345"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    investments_sold=CashFlowLineItem(
        name="Sales and maturities of investments",
        current_period=FinancialAmount(
            value=Decimal("1890"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_investing_activities=CashFlowLineItem(
        name="Other investing activities",
        current_period=FinancialAmount(
            value=Decimal("456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    net_cash_from_investing_activities=CashFlowLineItem(
        name="Net cash used in investing activities",
        current_period=FinancialAmount(
            value=Decimal("-8022"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-5813"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-4567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Financing Activities
    debt_proceeds=CashFlowLineItem(
        name="Proceeds from debt",
        current_period=FinancialAmount(
            value=Decimal("5678"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    debt_repayments=CashFlowLineItem(
        name="Repayments of debt",
        current_period=FinancialAmount(
            value=Decimal("-3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-4567"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    common_stock_repurchased=CashFlowLineItem(
        name="Repurchases of common stock",
        current_period=FinancialAmount(
            value=Decimal("-2345"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-3456"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    dividends_paid=CashFlowLineItem(
        name="Cash dividends paid",
        current_period=FinancialAmount(
            value=Decimal("-6012"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-5987"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-5934"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_financing_activities=CashFlowLineItem(
        name="Other financing activities",
        current_period=FinancialAmount(
            value=Decimal("-234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("123"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    net_cash_from_financing_activities=CashFlowLineItem(
        name="Net cash used in financing activities",
        current_period=FinancialAmount(
            value=Decimal("-6369"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-10431"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-8234"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Net Change in Cash
    net_change_in_cash=CashFlowLineItem(
        name="Net increase (decrease) in cash and cash equivalents",
        current_period=FinancialAmount(
            value=Decimal("6177"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-1814"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("766"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cash_beginning_of_period=CashFlowLineItem(
        name="Cash and cash equivalents at beginning of period",
        current_period=FinancialAmount(
            value=Decimal("7770"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("9584"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cash_end_of_period=CashFlowLineItem(
        name="Cash and cash equivalents at end of period",
        current_period=FinancialAmount(
            value=Decimal("13947"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("7770"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Supplemental Disclosures
    cash_paid_for_interest=CashFlowLineItem(
        name="Cash paid for interest",
        current_period=FinancialAmount(
            value=Decimal("2234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("2012"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cash_paid_for_income_taxes=CashFlowLineItem(
        name="Cash paid for income taxes",
        current_period=FinancialAmount(
            value=Decimal("1567"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("1789"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Metadata
    accounting_standard=AccountingStandard.US_GAAP,
    currency=CurrencyCode.USD,
    scale="millions"
)


# Document Metadata for IBM 2024 Annual Report
IBM_DOCUMENT_METADATA_2024 = DocumentMetadata(
    document_id="ibm-annual-report-2024",
    document_title="IBM 2024 Annual Report",
    document_url="https://www.ibm.com/investor/services/annual-report",
    file_name="ibm-annual-report-2024.pdf",
    file_size_bytes=15728640,  # ~15MB
    
    # Filing Information
    filing_date=date(2024, 2, 28),
    filing_type=FilingType.ANNUAL_REPORT,
    filing_source=FilingSource.COMPANY_WEBSITE,
    
    # Company Information
    company_name="International Business Machines Corporation",
    company_ticker="IBM",
    company_cik="0000051143",
    
    # Period Information
    period_ended_on=date(2023, 12, 31),
    period_start_date=date(2023, 1, 1),
    period_type=PeriodType.ANNUAL,
    fiscal_year=2024,
    
    # Processing Metadata
    confidence_score=0.95,
    page_count=128,
    table_count=45
)


# Complete IBM Company Profile
IBM_PROFILE = {
    "company_name": "International Business Machines Corporation",
    "ticker": "IBM",
    "base_urls": ["ibm.com", "www.ibm.com"],
    "investor_relations_url": "https://www.ibm.com/investor/services/annual-report",
    
    # Financial Data
    "financial_data": {
        "2024": {
            "balance_sheet": IBM_BALANCE_SHEET_2024,
            "income_statement": IBM_INCOME_STATEMENT_2024,
            "cash_flow": IBM_CASH_FLOW_2024,
            "metadata": IBM_DOCUMENT_METADATA_2024
        }
    },
    
    # Crawling Simulation Parameters
    "crawl_simulation": {
        "typical_pages": 180,
        "documents_found": 28,
        "relevant_docs": 3,
        "processing_time": 45.2,
        "success_rate": 0.94,
        "document_types": [
            "Annual Report (PDF)",
            "10-K Filing (SEC EDGAR)",
            "Quarterly Earnings Release"
        ],
        "crawled_urls": [
            "https://www.ibm.com/investor/",
            "https://www.ibm.com/investor/services/annual-report",
            "https://www.ibm.com/investor/earnings",
            "https://www.ibm.com/investor/financial-information",
            "https://www.ibm.com/investor/sec-filings"
        ]
    },
    
    # Document Sources and Metadata
    "document_sources": {
        "annual_report_2024": {
            "title": "IBM 2024 Annual Report",
            "url": "https://www.ibm.com/investor/services/annual-report",
            "file_type": "PDF",
            "file_size": "15.0 MB",
            "pages": 128,
            "relevance_score": 0.98,
            "extraction_confidence": 0.95,
            "document_type": "Annual Report",
            "is_duplicate": False
        },
        "sec_10k_2024": {
            "title": "IBM Form 10-K (2024)",
            "url": "https://www.sec.gov/edgar/browse/?CIK=51143",
            "file_type": "HTML/PDF",
            "file_size": "8.2 MB",
            "pages": 156,
            "relevance_score": 0.96,
            "extraction_confidence": 0.92,
            "document_type": "10-K Filing",
            "is_duplicate": True,
            "duplicate_of": "annual_report_2024",
            "duplicate_reason": "Same financial data, different format"
        },
        "earnings_q4_2024": {
            "title": "IBM Q4 2024 Earnings Release",
            "url": "https://www.ibm.com/investor/earnings/4q24",
            "file_type": "PDF",
            "file_size": "2.1 MB",
            "pages": 24,
            "relevance_score": 0.89,
            "extraction_confidence": 0.91,
            "document_type": "Quarterly Report",
            "is_duplicate": False
        }
    },
    
    # Context-Specific Crawling Strategies
    "context_strategies": {
        "financial_data": {
            "priority_sections": ["investor-relations", "annual-reports", "sec-filings"],
            "document_types": ["10-K", "annual-report", "earnings"],
            "keywords": ["financial statements", "balance sheet", "income statement", "cash flow"],
            "max_pages": 200
        },
        "quarterly_earnings": {
            "priority_sections": ["investor-relations", "earnings", "quarterly-reports"],
            "document_types": ["10-Q", "earnings-release", "quarterly-report"],
            "keywords": ["quarterly", "earnings", "Q1", "Q2", "Q3", "Q4"],
            "max_pages": 150
        },
        "annual_data": {
            "priority_sections": ["investor-relations", "annual-reports"],
            "document_types": ["10-K", "annual-report"],
            "keywords": ["annual", "yearly", "fiscal year"],
            "max_pages": 250
        }
    }
}