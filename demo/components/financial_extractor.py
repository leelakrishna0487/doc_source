"""
Financial Data Extractor for CrawlMaster Demo

This component extracts and validates financial data from company profiles,
mapping them to the standardized financial schemas for demo presentation.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, date
from decimal import Decimal
import random

from models.financial_models import (
    FinancialExtractionResult, ValidationResults, DocumentMetadata,
    BalanceSheetSchema, IncomeStatementSchema, CashFlowStatementSchema,
    FilingType, FilingSource, PeriodType, AccountingStandard, CurrencyCode
)
from data.ibm_profile import (
    IBM_PROFILE, IBM_BALANCE_SHEET_2024, IBM_INCOME_STATEMENT_2024, IBM_CASH_FLOW_2024
)
from data.apple_profile import (
    APPLE_PROFILE, APPLE_BALANCE_SHEET_2024, APPLE_INCOME_STATEMENT_2024, APPLE_CASH_FLOW_2024
)


class FinancialExtractor:
    """
    Financial data extractor that maps company profiles to financial schemas.
    
    This class simulates the extraction of financial data from documents by
    mapping pre-loaded company profiles to standardized financial schemas,
    including validation and confidence scoring.
    """
    
    def __init__(self):
        """Initialize the financial extractor with company data mappings."""
        self.company_data = {
            "IBM": {
                "profile": IBM_PROFILE,
                "balance_sheet": IBM_BALANCE_SHEET_2024,
                "income_statement": IBM_INCOME_STATEMENT_2024,
                "cash_flow": IBM_CASH_FLOW_2024
            },
            "Apple": {
                "profile": APPLE_PROFILE,
                "balance_sheet": APPLE_BALANCE_SHEET_2024,
                "income_statement": APPLE_INCOME_STATEMENT_2024,
                "cash_flow": APPLE_CASH_FLOW_2024
            }
        }
    
    def extract_financial_data(self, company: str, context: str, document_info: Optional[Dict] = None) -> FinancialExtractionResult:
        """
        Extract financial data for a company based on context.
        
        Args:
            company: Company name (IBM, Apple, etc.)
            context: Context string describing what data is needed
            
        Returns:
            FinancialExtractionResult with extracted financial data
        """
        # Normalize company name
        company_key = self._normalize_company_name(company)
        
        if company_key not in self.company_data:
            return self._create_fallback_result(company, context)
        
        company_info = self.company_data[company_key]
        profile = company_info["profile"]
        
        # Create document metadata
        metadata = self._create_document_metadata(company_key, profile, context, document_info)
        
        # Extract financial statements based on context
        balance_sheet = None
        income_statement = None
        cash_flow_statement = None
        
        # Determine which statements to include based on context
        context_lower = context.lower()
        
        if any(term in context_lower for term in ["balance sheet", "assets", "liabilities", "equity", "financial position"]):
            balance_sheet = company_info["balance_sheet"]
        
        if any(term in context_lower for term in ["income", "revenue", "profit", "earnings", "p&l", "statement"]):
            income_statement = company_info["income_statement"]
        
        if any(term in context_lower for term in ["cash flow", "cash", "operating activities", "investing", "financing"]):
            cash_flow_statement = company_info["cash_flow"]
        
        # If no specific statements mentioned, include all
        if not any([balance_sheet, income_statement, cash_flow_statement]):
            balance_sheet = company_info["balance_sheet"]
            income_statement = company_info["income_statement"]
            cash_flow_statement = company_info["cash_flow"]
        
        # Calculate confidence scores
        confidence_scores = self._calculate_confidence_scores(
            balance_sheet, income_statement, cash_flow_statement, context
        )
        
        # Create extraction result
        result = FinancialExtractionResult(
            company=profile["company_name"],
            document_source=profile.get("document_source", f"{company_key} Annual Report 2024"),
            balance_sheet=balance_sheet,
            income_statement=income_statement,
            cash_flow_statement=cash_flow_statement,
            metadata=metadata,
            confidence_scores=confidence_scores,
            validation_results=ValidationResults()  # Will be populated by validate_extraction
        )
        
        # Validate the extraction
        result.validation_results = self.validate_extraction(result)
        
        return result
    
    def extract_from_pdf_processing(self, company: str, context: str, document_info: Dict) -> FinancialExtractionResult:
        """
        Extract financial data from PDF processing results.
        
        Args:
            company: Company name
            context: Context string
            document_info: Dictionary with PDF processing information
            
        Returns:
            FinancialExtractionResult with PDF-based extraction
        """
        # Convert document_info to the format expected by extract_financial_data
        pdf_info = {
            "title": document_info.get("title", ""),
            "url": document_info.get("url", ""),
            "file_name": document_info.get("title", "").replace(" ", "-").lower() + ".pdf",
            "file_size": document_info.get("file_size", "2.0 MB"),
            "pages": document_info.get("pages", 150),
            "tables_found": document_info.get("tables_found", 30),
            "extraction_time": document_info.get("extraction_time", 15.0)
        }
        
        return self.extract_financial_data(company, context, pdf_info)
        
        # Create document metadata
        metadata = self._create_document_metadata(company_key, profile, context, document_info)
        
        # Extract financial statements based on context
        balance_sheet = None
        income_statement = None
        cash_flow_statement = None
        
        # Determine which statements to include based on context
        context_lower = context.lower()
        
        if any(term in context_lower for term in ["balance sheet", "assets", "liabilities", "equity", "financial position"]):
            balance_sheet = company_info["balance_sheet"]
        
        if any(term in context_lower for term in ["income", "revenue", "profit", "earnings", "p&l", "statement"]):
            income_statement = company_info["income_statement"]
        
        if any(term in context_lower for term in ["cash flow", "cash", "operating activities", "investing", "financing"]):
            cash_flow_statement = company_info["cash_flow"]
        
        # If no specific statements mentioned, include all
        if not any([balance_sheet, income_statement, cash_flow_statement]):
            balance_sheet = company_info["balance_sheet"]
            income_statement = company_info["income_statement"]
            cash_flow_statement = company_info["cash_flow"]
        
        # Calculate confidence scores
        confidence_scores = self._calculate_confidence_scores(
            balance_sheet, income_statement, cash_flow_statement, context
        )
        
        # Create extraction result
        result = FinancialExtractionResult(
            company=profile["company_name"],
            document_source=profile.get("document_source", f"{company_key} Annual Report 2024"),
            balance_sheet=balance_sheet,
            income_statement=income_statement,
            cash_flow_statement=cash_flow_statement,
            metadata=metadata,
            confidence_scores=confidence_scores,
            validation_results=ValidationResults()  # Will be populated by validate_extraction
        )
        
        # Validate the extraction
        result.validation_results = self.validate_extraction(result)
        
        return result
    
    def validate_extraction(self, data: FinancialExtractionResult) -> ValidationResults:
        """
        Validate extracted financial data using schema validation.
        
        Args:
            data: FinancialExtractionResult to validate
            
        Returns:
            ValidationResults with validation status and messages
        """
        errors = []
        warnings = []
        is_valid = True
        
        # Validate balance sheet
        if data.balance_sheet:
            balance_validation = self._validate_balance_sheet(data.balance_sheet)
            errors.extend(balance_validation["errors"])
            warnings.extend(balance_validation["warnings"])
            if balance_validation["errors"]:
                is_valid = False
        
        # Validate income statement
        if data.income_statement:
            income_validation = self._validate_income_statement(data.income_statement)
            errors.extend(income_validation["errors"])
            warnings.extend(income_validation["warnings"])
            if income_validation["errors"]:
                is_valid = False
        
        # Validate cash flow statement
        if data.cash_flow_statement:
            cash_flow_validation = self._validate_cash_flow_statement(data.cash_flow_statement)
            errors.extend(cash_flow_validation["errors"])
            warnings.extend(cash_flow_validation["warnings"])
            if cash_flow_validation["errors"]:
                is_valid = False
        
        # Cross-statement validation
        cross_validation = self._validate_cross_statements(data)
        errors.extend(cross_validation["errors"])
        warnings.extend(cross_validation["warnings"])
        if cross_validation["errors"]:
            is_valid = False
        
        # Calculate overall confidence score
        confidence_score = self.calculate_confidence(data)
        
        return ValidationResults(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            confidence_score=confidence_score
        )
    
    def calculate_confidence(self, data: FinancialExtractionResult) -> float:
        """
        Calculate confidence score for extracted financial data.
        
        Args:
            data: FinancialExtractionResult to score
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        confidence_factors = []
        
        # Data completeness factor
        completeness_score = self._calculate_completeness_score(data)
        confidence_factors.append(("completeness", completeness_score, 0.3))
        
        # Data consistency factor
        consistency_score = self._calculate_consistency_score(data)
        confidence_factors.append(("consistency", consistency_score, 0.25))
        
        # Schema validation factor
        validation_score = 1.0 if data.validation_results.is_valid else 0.7
        confidence_factors.append(("validation", validation_score, 0.2))
        
        # Source reliability factor (simulated)
        source_score = self._calculate_source_reliability(data.company)
        confidence_factors.append(("source", source_score, 0.15))
        
        # Extraction method factor (simulated)
        method_score = 0.95  # High confidence for demo data
        confidence_factors.append(("method", method_score, 0.1))
        
        # Calculate weighted average
        total_score = sum(score * weight for _, score, weight in confidence_factors)
        
        # Add some realistic variation
        variation = random.uniform(-0.05, 0.05)
        final_score = max(0.0, min(1.0, total_score + variation))
        
        return round(final_score, 3)
    
    def _normalize_company_name(self, company: str) -> str:
        """Normalize company name for lookup."""
        company_lower = company.lower().strip()
        
        if any(term in company_lower for term in ["ibm", "international business machines"]):
            return "IBM"
        elif any(term in company_lower for term in ["apple", "aapl"]):
            return "Apple"
        else:
            return company.strip()
    
    def _create_document_metadata(self, company_key: str, profile: Dict[str, Any], context: str, document_info: Optional[Dict] = None) -> DocumentMetadata:
        """Create document metadata for the extraction."""
        # Use document info from PDF processing if available
        if document_info:
            document_title = document_info.get("title", f"{profile['company_name']} Annual Report 2024")
            document_url = document_info.get("url", profile.get("investor_relations_url", ""))
            file_name = document_info.get("file_name", f"{company_key.lower()}-annual-report-2024.pdf")
            page_count = document_info.get("pages", 150)
            table_count = document_info.get("tables_found", 45)
            file_size_bytes = self._parse_file_size(document_info.get("file_size", "2.5 MB"))
            extraction_time = document_info.get("extraction_time", 0.0)
        else:
            document_title = f"{profile['company_name']} Annual Report 2024"
            document_url = profile.get("investor_relations_url", "")
            file_name = f"{company_key.lower()}-annual-report-2024.pdf"
            page_count = profile.get("page_count", 150)
            table_count = profile.get("table_count", 45)
            file_size_bytes = profile.get("file_size", 2500000)
            extraction_time = 0.0
        
        return DocumentMetadata(
            document_id=f"{company_key.lower()}-annual-2024",
            document_title=document_title,
            document_url=document_url,
            file_name=file_name,
            file_size_bytes=file_size_bytes,
            filing_date=date(2024, 12, 31),
            filing_type=FilingType.ANNUAL_REPORT,
            filing_source=FilingSource.COMPANY_WEBSITE,
            company_name=profile["company_name"],
            company_ticker=profile["ticker"],
            company_cik=profile.get("cik", ""),
            period_ended_on=date(2024, 12, 31),
            period_start_date=date(2024, 1, 1),
            period_type=PeriodType.ANNUAL,
            fiscal_year=2024,
            extraction_timestamp=datetime.utcnow(),
            extraction_method="pdf_extraction_simulation",
            page_count=page_count,
            table_count=table_count,
            processing_time_seconds=extraction_time
        )
    
    def _parse_file_size(self, file_size_str: str) -> int:
        """Parse file size string to bytes."""
        try:
            size_str = file_size_str.replace(" MB", "").replace(" KB", "").replace(" GB", "")
            size_num = float(size_str)
            
            if "GB" in file_size_str:
                return int(size_num * 1024 * 1024 * 1024)
            elif "MB" in file_size_str:
                return int(size_num * 1024 * 1024)
            elif "KB" in file_size_str:
                return int(size_num * 1024)
            else:
                return int(size_num)  # Assume bytes
        except (ValueError, AttributeError):
            return 2500000  # Default 2.5MB
    
    def _calculate_confidence_scores(
        self, 
        balance_sheet: Optional[BalanceSheetSchema],
        income_statement: Optional[IncomeStatementSchema],
        cash_flow_statement: Optional[CashFlowStatementSchema],
        context: str
    ) -> Dict[str, float]:
        """Calculate confidence scores for each financial statement."""
        scores = {}
        
        if balance_sheet:
            scores["balance_sheet"] = self._score_balance_sheet_confidence(balance_sheet)
        
        if income_statement:
            scores["income_statement"] = self._score_income_statement_confidence(income_statement)
        
        if cash_flow_statement:
            scores["cash_flow_statement"] = self._score_cash_flow_confidence(cash_flow_statement)
        
        # Overall extraction confidence
        if scores:
            scores["overall"] = sum(scores.values()) / len(scores)
        else:
            scores["overall"] = 0.0
        
        return scores
    
    def _score_balance_sheet_confidence(self, balance_sheet: BalanceSheetSchema) -> float:
        """Calculate confidence score for balance sheet data."""
        key_items = [
            balance_sheet.total_assets,
            balance_sheet.total_liabilities,
            balance_sheet.total_stockholders_equity,
            balance_sheet.cash_and_cash_equivalents
        ]
        
        populated_items = sum(1 for item in key_items if item and item.current_period)
        confidence = (populated_items / len(key_items)) * 0.9 + 0.1
        
        return round(confidence, 3)
    
    def _score_income_statement_confidence(self, income_statement: IncomeStatementSchema) -> float:
        """Calculate confidence score for income statement data."""
        key_items = [
            income_statement.total_revenue,
            income_statement.gross_profit,
            income_statement.operating_income,
            income_statement.net_income
        ]
        
        populated_items = sum(1 for item in key_items if item and item.current_period)
        confidence = (populated_items / len(key_items)) * 0.9 + 0.1
        
        return round(confidence, 3)
    
    def _score_cash_flow_confidence(self, cash_flow: CashFlowStatementSchema) -> float:
        """Calculate confidence score for cash flow statement data."""
        key_items = [
            cash_flow.net_cash_from_operating_activities,
            cash_flow.net_cash_from_investing_activities,
            cash_flow.net_cash_from_financing_activities,
            cash_flow.net_change_in_cash
        ]
        
        populated_items = sum(1 for item in key_items if item and item.current_period)
        confidence = (populated_items / len(key_items)) * 0.9 + 0.1
        
        return round(confidence, 3)
    
    def _validate_balance_sheet(self, balance_sheet: BalanceSheetSchema) -> Dict[str, List[str]]:
        """Validate balance sheet for common errors."""
        errors = []
        warnings = []
        
        # Check if assets = liabilities + equity
        if (balance_sheet.total_assets and balance_sheet.total_liabilities and 
            balance_sheet.total_stockholders_equity):
            
            assets = balance_sheet.total_assets.current_period
            liabilities = balance_sheet.total_liabilities.current_period
            equity = balance_sheet.total_stockholders_equity.current_period
            
            if assets and liabilities and equity:
                calculated_total = liabilities.value + equity.value
                if abs(assets.value - calculated_total) > 1:  # Allow for rounding
                    errors.append(f"Balance sheet doesn't balance: Assets ({assets.value}) != Liabilities + Equity ({calculated_total})")
        
        # Check for negative values where inappropriate
        if balance_sheet.cash_and_cash_equivalents and balance_sheet.cash_and_cash_equivalents.current_period:
            if balance_sheet.cash_and_cash_equivalents.current_period.value < 0:
                warnings.append("Negative cash and cash equivalents detected")
        
        return {"errors": errors, "warnings": warnings}
    
    def _validate_income_statement(self, income_statement: IncomeStatementSchema) -> Dict[str, List[str]]:
        """Validate income statement for common errors."""
        errors = []
        warnings = []
        
        # Check gross profit calculation
        if (income_statement.total_revenue and income_statement.cost_of_revenue and 
            income_statement.gross_profit):
            
            revenue = income_statement.total_revenue.current_period
            cost = income_statement.cost_of_revenue.current_period
            gross = income_statement.gross_profit.current_period
            
            if revenue and cost and gross:
                calculated_gross = revenue.value - cost.value
                if abs(gross.value - calculated_gross) > 1:  # Allow for rounding
                    warnings.append(f"Gross profit calculation may be incorrect: {gross.value} vs calculated {calculated_gross}")
        
        # Check for reasonable margins
        if income_statement.total_revenue and income_statement.net_income:
            revenue = income_statement.total_revenue.current_period
            net_income = income_statement.net_income.current_period
            
            if revenue and net_income and revenue.value > 0:
                margin = (net_income.value / revenue.value) * 100
                if margin > 50:
                    warnings.append(f"Unusually high profit margin: {margin:.1f}%")
                elif margin < -50:
                    warnings.append(f"Unusually low profit margin: {margin:.1f}%")
        
        return {"errors": errors, "warnings": warnings}
    
    def _validate_cash_flow_statement(self, cash_flow: CashFlowStatementSchema) -> Dict[str, List[str]]:
        """Validate cash flow statement for common errors."""
        errors = []
        warnings = []
        
        # Check if net change in cash equals sum of activities
        activities = [
            cash_flow.net_cash_from_operating_activities,
            cash_flow.net_cash_from_investing_activities,
            cash_flow.net_cash_from_financing_activities
        ]
        
        if all(activity and activity.current_period for activity in activities) and cash_flow.net_change_in_cash:
            total_activities = sum(activity.current_period.value for activity in activities)
            net_change = cash_flow.net_change_in_cash.current_period
            
            if net_change and abs(net_change.value - total_activities) > 1:  # Allow for rounding
                warnings.append(f"Net change in cash ({net_change.value}) doesn't match sum of activities ({total_activities})")
        
        return {"errors": errors, "warnings": warnings}
    
    def _validate_cross_statements(self, data: FinancialExtractionResult) -> Dict[str, List[str]]:
        """Validate consistency across financial statements."""
        errors = []
        warnings = []
        
        # Check net income consistency between income statement and cash flow
        if (data.income_statement and data.cash_flow_statement and
            data.income_statement.net_income and data.cash_flow_statement.net_income):
            
            is_net_income = data.income_statement.net_income.current_period
            cf_net_income = data.cash_flow_statement.net_income.current_period
            
            if is_net_income and cf_net_income:
                if abs(is_net_income.value - cf_net_income.value) > 1:  # Allow for rounding
                    errors.append(f"Net income mismatch: Income Statement ({is_net_income.value}) vs Cash Flow ({cf_net_income.value})")
        
        return {"errors": errors, "warnings": warnings}
    
    def _calculate_completeness_score(self, data: FinancialExtractionResult) -> float:
        """Calculate data completeness score."""
        total_statements = 3  # Balance sheet, income statement, cash flow
        present_statements = sum([
            1 if data.balance_sheet else 0,
            1 if data.income_statement else 0,
            1 if data.cash_flow_statement else 0
        ])
        
        return present_statements / total_statements
    
    def _calculate_consistency_score(self, data: FinancialExtractionResult) -> float:
        """Calculate data consistency score."""
        # For demo purposes, return high consistency for known good data
        if data.company in ["International Business Machines Corporation", "Apple Inc."]:
            return 0.95
        else:
            return 0.80
    
    def _calculate_source_reliability(self, company: str) -> float:
        """Calculate source reliability score."""
        # For demo purposes, return high reliability for known companies
        if any(term in company for term in ["IBM", "Apple"]):
            return 0.95
        else:
            return 0.85
    
    def _create_fallback_result(self, company: str, context: str) -> FinancialExtractionResult:
        """Create a fallback result for unknown companies."""
        metadata = DocumentMetadata(
            document_id=f"{company.lower().replace(' ', '-')}-unknown",
            document_title=f"{company} Financial Report",
            company_name=company,
            extraction_timestamp=datetime.utcnow(),
            extraction_method="demo_fallback",
            confidence_score=0.5
        )
        
        validation_results = ValidationResults(
            is_valid=False,
            errors=[f"No financial data available for company: {company}"],
            warnings=["Using fallback extraction method"],
            confidence_score=0.5
        )
        
        return FinancialExtractionResult(
            company=company,
            document_source="Unknown source",
            metadata=metadata,
            confidence_scores={"overall": 0.5},
            validation_results=validation_results
        )