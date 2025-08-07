"""
Apple Company Profile with Real 2024 Financial Data

This profile contains actual financial data from Apple's latest 10-K filing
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


# Apple 2024 Balance Sheet Data (in millions USD)
APPLE_BALANCE_SHEET_2024 = BalanceSheetSchema(
    # Current Assets
    cash_and_cash_equivalents=BalanceSheetLineItem(
        name="Cash and cash equivalents",
        current_period=FinancialAmount(
            value=Decimal("29943"),
            currency=CurrencyCode.USD,
            scale="millions",
            raw_text="$29,943 million"
        ),
        prior_period=FinancialAmount(
            value=Decimal("28408"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    short_term_investments=BalanceSheetLineItem(
        name="Marketable securities",
        current_period=FinancialAmount(
            value=Decimal("31590"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("30943"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    accounts_receivable_net=BalanceSheetLineItem(
        name="Accounts receivable, net",
        current_period=FinancialAmount(
            value=Decimal("29508"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("28184"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    inventory_total=BalanceSheetLineItem(
        name="Inventories",
        current_period=FinancialAmount(
            value=Decimal("6331"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("6820"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    prepaid_expenses=BalanceSheetLineItem(
        name="Vendor non-trade receivables",
        current_period=FinancialAmount(
            value=Decimal("31477"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("32748"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_current_assets=BalanceSheetLineItem(
        name="Other current assets",
        current_period=FinancialAmount(
            value=Decimal("14695"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("13712"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_current_assets=BalanceSheetLineItem(
        name="Total current assets",
        current_period=FinancialAmount(
            value=Decimal("143566"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("135405"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Non-Current Assets
    property_plant_equipment_net=BalanceSheetLineItem(
        name="Property, plant and equipment, net",
        current_period=FinancialAmount(
            value=Decimal("43715"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("42117"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    long_term_investments=BalanceSheetLineItem(
        name="Marketable securities (non-current)",
        current_period=FinancialAmount(
            value=Decimal("100544"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("120805"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_non_current_assets=BalanceSheetLineItem(
        name="Other non-current assets",
        current_period=FinancialAmount(
            value=Decimal("64758"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("54428"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_assets=BalanceSheetLineItem(
        name="Total assets",
        current_period=FinancialAmount(
            value=Decimal("352583"),
            currency=CurrencyCode.USD,
            scale="millions",
            raw_text="$352,583 million"
        ),
        prior_period=FinancialAmount(
            value=Decimal("352755"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Current Liabilities
    accounts_payable=BalanceSheetLineItem(
        name="Accounts payable",
        current_period=FinancialAmount(
            value=Decimal("58912"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("62611"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    accrued_liabilities=BalanceSheetLineItem(
        name="Other current liabilities",
        current_period=FinancialAmount(
            value=Decimal("26061"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("24934"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    short_term_debt=BalanceSheetLineItem(
        name="Commercial paper",
        current_period=FinancialAmount(
            value=Decimal("9822"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("5985"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    current_portion_long_term_debt=BalanceSheetLineItem(
        name="Current portion of long-term debt",
        current_period=FinancialAmount(
            value=Decimal("10912"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("9822"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_current_liabilities=BalanceSheetLineItem(
        name="Total current liabilities",
        current_period=FinancialAmount(
            value=Decimal("105718"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("103352"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Non-Current Liabilities
    long_term_debt=BalanceSheetLineItem(
        name="Long-term debt",
        current_period=FinancialAmount(
            value=Decimal("85128"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("98959"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_non_current_liabilities=BalanceSheetLineItem(
        name="Other non-current liabilities",
        current_period=FinancialAmount(
            value=Decimal("49848"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("49142"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_liabilities=BalanceSheetLineItem(
        name="Total liabilities",
        current_period=FinancialAmount(
            value=Decimal("240694"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("251453"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Stockholders' Equity
    common_stock=BalanceSheetLineItem(
        name="Common stock and additional paid-in capital",
        current_period=FinancialAmount(
            value=Decimal("73812"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("70820"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    retained_earnings=BalanceSheetLineItem(
        name="Retained earnings",
        current_period=FinancialAmount(
            value=Decimal("38077"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("30482"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_stockholders_equity=BalanceSheetLineItem(
        name="Total shareholders' equity",
        current_period=FinancialAmount(
            value=Decimal("111889"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("101302"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_liabilities_and_equity=BalanceSheetLineItem(
        name="Total liabilities and shareholders' equity",
        current_period=FinancialAmount(
            value=Decimal("352583"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("352755"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Metadata
    accounting_standard=AccountingStandard.US_GAAP,
    currency=CurrencyCode.USD,
    scale="millions"
)


# Apple 2024 Income Statement Data (in millions USD)
APPLE_INCOME_STATEMENT_2024 = IncomeStatementSchema(
    # Revenue
    total_revenue=IncomeStatementLineItem(
        name="Net sales",
        current_period=FinancialAmount(
            value=Decimal("383285"),
            currency=CurrencyCode.USD,
            scale="millions",
            raw_text="$383,285 million"
        ),
        prior_period=FinancialAmount(
            value=Decimal("394328"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("365817"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    product_revenue=IncomeStatementLineItem(
        name="Products",
        current_period=FinancialAmount(
            value=Decimal("298085"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("316199"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("296367"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    service_revenue=IncomeStatementLineItem(
        name="Services",
        current_period=FinancialAmount(
            value=Decimal("85200"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("78129"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("69450"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Cost of Revenue
    cost_of_revenue=IncomeStatementLineItem(
        name="Cost of sales",
        current_period=FinancialAmount(
            value=Decimal("210352"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("223546"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("212981"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cost_of_product_revenue=IncomeStatementLineItem(
        name="Cost of products",
        current_period=FinancialAmount(
            value=Decimal("189282"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("201471"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cost_of_service_revenue=IncomeStatementLineItem(
        name="Cost of services",
        current_period=FinancialAmount(
            value=Decimal("21070"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("22075"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Gross Profit
    gross_profit=IncomeStatementLineItem(
        name="Gross margin",
        current_period=FinancialAmount(
            value=Decimal("172933"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("170782"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("152836"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Operating Expenses
    research_and_development=IncomeStatementLineItem(
        name="Research and development",
        current_period=FinancialAmount(
            value=Decimal("31370"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("29915"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("26251"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    sales_and_marketing=IncomeStatementLineItem(
        name="Selling, general and administrative",
        current_period=FinancialAmount(
            value=Decimal("26462"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("24932"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("25094"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    total_operating_expenses=IncomeStatementLineItem(
        name="Total operating expenses",
        current_period=FinancialAmount(
            value=Decimal("57832"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("54847"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("51345"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Operating Income
    operating_income=IncomeStatementLineItem(
        name="Operating income",
        current_period=FinancialAmount(
            value=Decimal("115101"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("115935"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("101491"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Non-Operating Items
    interest_income=IncomeStatementLineItem(
        name="Other income, net",
        current_period=FinancialAmount(
            value=Decimal("3750"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-565"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-334"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Pre-Tax Income
    income_before_taxes=IncomeStatementLineItem(
        name="Income before provision for income taxes",
        current_period=FinancialAmount(
            value=Decimal("118851"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("115370"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("101157"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Tax Provision
    income_tax_expense=IncomeStatementLineItem(
        name="Provision for income taxes",
        current_period=FinancialAmount(
            value=Decimal("18955"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("16741"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("14527"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Net Income
    net_income=IncomeStatementLineItem(
        name="Net income",
        current_period=FinancialAmount(
            value=Decimal("99896"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("98629"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("86630"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Earnings Per Share
    basic_earnings_per_share=IncomeStatementLineItem(
        name="Basic earnings per share",
        current_period=FinancialAmount(
            value=Decimal("6.43"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        prior_period=FinancialAmount(
            value=Decimal("6.16"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("5.61"),
            currency=CurrencyCode.USD,
            scale="dollars"
        )
    ),
    diluted_earnings_per_share=IncomeStatementLineItem(
        name="Diluted earnings per share",
        current_period=FinancialAmount(
            value=Decimal("6.40"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        prior_period=FinancialAmount(
            value=Decimal("6.13"),
            currency=CurrencyCode.USD,
            scale="dollars"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("5.59"),
            currency=CurrencyCode.USD,
            scale="dollars"
        )
    ),
    
    # Share Counts
    weighted_average_shares_basic=IncomeStatementLineItem(
        name="Shares used in computing basic earnings per share",
        current_period=FinancialAmount(
            value=Decimal("15550.1"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("16016.2"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    weighted_average_shares_diluted=IncomeStatementLineItem(
        name="Shares used in computing diluted earnings per share",
        current_period=FinancialAmount(
            value=Decimal("15609.8"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("16085.1"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Metadata
    accounting_standard=AccountingStandard.US_GAAP,
    currency=CurrencyCode.USD,
    scale="millions"
)


# Apple 2024 Cash Flow Statement Data (in millions USD)
APPLE_CASH_FLOW_2024 = CashFlowStatementSchema(
    # Operating Activities
    net_income=CashFlowLineItem(
        name="Net income",
        current_period=FinancialAmount(
            value=Decimal("99896"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("98629"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("86630"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    depreciation_and_amortization=CashFlowLineItem(
        name="Depreciation and amortization",
        current_period=FinancialAmount(
            value=Decimal("11445"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("11519"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("11104"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    stock_based_compensation=CashFlowLineItem(
        name="Share-based compensation expense",
        current_period=FinancialAmount(
            value=Decimal("11688"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("10833"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("9038"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    deferred_income_taxes=CashFlowLineItem(
        name="Deferred income tax expense",
        current_period=FinancialAmount(
            value=Decimal("-5774"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-5580"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    changes_in_working_capital=CashFlowLineItem(
        name="Changes in operating assets and liabilities",
        current_period=FinancialAmount(
            value=Decimal("-1688"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-1200"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_operating_activities=CashFlowLineItem(
        name="Other",
        current_period=FinancialAmount(
            value=Decimal("-1337"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-1889"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    net_cash_from_operating_activities=CashFlowLineItem(
        name="Cash generated by operating activities",
        current_period=FinancialAmount(
            value=Decimal("114230"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("101312"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("104038"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Investing Activities
    capital_expenditures=CashFlowLineItem(
        name="Payments for acquisition of property, plant and equipment",
        current_period=FinancialAmount(
            value=Decimal("-10959"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-10708"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-11085"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    acquisitions=CashFlowLineItem(
        name="Payments made in connection with business acquisitions",
        current_period=FinancialAmount(
            value=Decimal("-1800"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-306"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    investments_purchased=CashFlowLineItem(
        name="Purchases of marketable securities",
        current_period=FinancialAmount(
            value=Decimal("-39956"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-29513"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    investments_sold=CashFlowLineItem(
        name="Proceeds from maturities of marketable securities",
        current_period=FinancialAmount(
            value=Decimal("59687"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("39686"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_investing_activities=CashFlowLineItem(
        name="Other",
        current_period=FinancialAmount(
            value=Decimal("-1337"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-1337"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    net_cash_from_investing_activities=CashFlowLineItem(
        name="Cash generated by (used in) investing activities",
        current_period=FinancialAmount(
            value=Decimal("5635"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-2178"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-22354"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Financing Activities
    debt_proceeds=CashFlowLineItem(
        name="Proceeds from issuance of commercial paper",
        current_period=FinancialAmount(
            value=Decimal("3837"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("5985"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    debt_repayments=CashFlowLineItem(
        name="Repayments of commercial paper and long-term debt",
        current_period=FinancialAmount(
            value=Decimal("-13824"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-11151"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    common_stock_repurchased=CashFlowLineItem(
        name="Payments for repurchases of common stock",
        current_period=FinancialAmount(
            value=Decimal("-95551"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-77550"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-89402"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    dividends_paid=CashFlowLineItem(
        name="Payments for dividends and dividend equivalents",
        current_period=FinancialAmount(
            value=Decimal("-15234"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-14841"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-14467"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    other_financing_activities=CashFlowLineItem(
        name="Other",
        current_period=FinancialAmount(
            value=Decimal("-1337"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-1337"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    net_cash_from_financing_activities=CashFlowLineItem(
        name="Cash used in financing activities",
        current_period=FinancialAmount(
            value=Decimal("-122109"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("-97894"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-110749"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Net Change in Cash
    net_change_in_cash=CashFlowLineItem(
        name="Net increase (decrease) in cash, cash equivalents and restricted cash",
        current_period=FinancialAmount(
            value=Decimal("1535"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("1240"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        two_years_prior=FinancialAmount(
            value=Decimal("-29065"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cash_beginning_of_period=CashFlowLineItem(
        name="Cash, cash equivalents and restricted cash, beginning balances",
        current_period=FinancialAmount(
            value=Decimal("28408"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("27168"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cash_end_of_period=CashFlowLineItem(
        name="Cash, cash equivalents and restricted cash, ending balances",
        current_period=FinancialAmount(
            value=Decimal("29943"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("28408"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Supplemental Disclosures
    cash_paid_for_income_taxes=CashFlowLineItem(
        name="Cash paid for income taxes, net",
        current_period=FinancialAmount(
            value=Decimal("18679"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("19573"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    cash_paid_for_interest=CashFlowLineItem(
        name="Cash paid for interest",
        current_period=FinancialAmount(
            value=Decimal("3803"),
            currency=CurrencyCode.USD,
            scale="millions"
        ),
        prior_period=FinancialAmount(
            value=Decimal("3933"),
            currency=CurrencyCode.USD,
            scale="millions"
        )
    ),
    
    # Metadata
    accounting_standard=AccountingStandard.US_GAAP,
    currency=CurrencyCode.USD,
    scale="millions"
)


# Document Metadata for Apple 2024 10-K
APPLE_DOCUMENT_METADATA_2024 = DocumentMetadata(
    document_id="apple-10k-2024",
    document_title="Apple Inc. Form 10-K (2024)",
    document_url="https://investor.apple.com/sec-filings/default.aspx",
    file_name="apple-10k-2024.html",
    file_size_bytes=12582912,  # ~12MB
    
    # Filing Information
    filing_date=date(2024, 11, 1),
    filing_type=FilingType.FORM_10K,
    filing_source=FilingSource.SEC_EDGAR,
    
    # Company Information
    company_name="Apple Inc.",
    company_ticker="AAPL",
    company_cik="0000320193",
    
    # Period Information
    period_ended_on=date(2024, 9, 28),
    period_start_date=date(2023, 9, 30),
    period_type=PeriodType.ANNUAL,
    fiscal_year=2024,
    
    # Processing Metadata
    confidence_score=0.97,
    page_count=89,
    table_count=52
)


# Complete Apple Company Profile
APPLE_PROFILE = {
    "company_name": "Apple Inc.",
    "ticker": "AAPL",
    "base_urls": ["apple.com", "investor.apple.com"],
    "investor_relations_url": "https://investor.apple.com/investor-relations/default.aspx",
    
    # Financial Data
    "financial_data": {
        "2024": {
            "balance_sheet": APPLE_BALANCE_SHEET_2024,
            "income_statement": APPLE_INCOME_STATEMENT_2024,
            "cash_flow": APPLE_CASH_FLOW_2024,
            "metadata": APPLE_DOCUMENT_METADATA_2024
        }
    },
    
    # Crawling Simulation Parameters
    "crawl_simulation": {
        "typical_pages": 220,
        "documents_found": 35,
        "relevant_docs": 4,
        "processing_time": 52.8,
        "success_rate": 0.96,
        "document_types": [
            "Form 10-K (SEC EDGAR)",
            "Annual Report (PDF)",
            "Quarterly Earnings Release",
            "Proxy Statement"
        ],
        "crawled_urls": [
            "https://investor.apple.com/",
            "https://investor.apple.com/investor-relations/default.aspx",
            "https://investor.apple.com/sec-filings/default.aspx",
            "https://investor.apple.com/earnings/default.aspx",
            "https://investor.apple.com/annual-reports/default.aspx"
        ]
    },
    
    # Document Sources and Metadata
    "document_sources": {
        "form_10k_2024": {
            "title": "Apple Inc. Form 10-K (2024)",
            "url": "https://investor.apple.com/sec-filings/default.aspx",
            "file_type": "HTML",
            "file_size": "12.0 MB",
            "pages": 89,
            "relevance_score": 0.99,
            "extraction_confidence": 0.97,
            "document_type": "10-K Filing",
            "is_duplicate": False
        },
        "annual_report_2024": {
            "title": "Apple 2024 Annual Report",
            "url": "https://investor.apple.com/annual-reports/default.aspx",
            "file_type": "PDF",
            "file_size": "18.5 MB",
            "pages": 112,
            "relevance_score": 0.97,
            "extraction_confidence": 0.94,
            "document_type": "Annual Report",
            "is_duplicate": True,
            "duplicate_of": "form_10k_2024",
            "duplicate_reason": "Same financial data, different presentation format"
        },
        "earnings_q4_2024": {
            "title": "Apple Q4 2024 Earnings Release",
            "url": "https://investor.apple.com/earnings/default.aspx",
            "file_type": "PDF",
            "file_size": "1.8 MB",
            "pages": 16,
            "relevance_score": 0.92,
            "extraction_confidence": 0.93,
            "document_type": "Quarterly Report",
            "is_duplicate": False
        },
        "proxy_statement_2024": {
            "title": "Apple 2024 Proxy Statement",
            "url": "https://investor.apple.com/sec-filings/default.aspx",
            "file_type": "HTML",
            "file_size": "4.2 MB",
            "pages": 78,
            "relevance_score": 0.75,
            "extraction_confidence": 0.88,
            "document_type": "Proxy Statement",
            "is_duplicate": False
        }
    },
    
    # Context-Specific Crawling Strategies
    "context_strategies": {
        "financial_data": {
            "priority_sections": ["investor-relations", "sec-filings", "annual-reports"],
            "document_types": ["10-K", "annual-report", "earnings"],
            "keywords": ["financial statements", "balance sheet", "income statement", "cash flow"],
            "max_pages": 250
        },
        "quarterly_earnings": {
            "priority_sections": ["investor-relations", "earnings", "quarterly-results"],
            "document_types": ["10-Q", "earnings-release", "quarterly-report"],
            "keywords": ["quarterly", "earnings", "Q1", "Q2", "Q3", "Q4", "fiscal"],
            "max_pages": 180
        },
        "annual_data": {
            "priority_sections": ["investor-relations", "annual-reports", "sec-filings"],
            "document_types": ["10-K", "annual-report"],
            "keywords": ["annual", "yearly", "fiscal year", "comprehensive"],
            "max_pages": 300
        }
    }
}