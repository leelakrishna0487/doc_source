"""
Company Data Profiles for CrawlMaster Demo

This module provides comprehensive company profiles with real financial data,
crawling simulation parameters, and document source metadata for the demo.
"""

from .ibm_profile import IBM_PROFILE
from .apple_profile import APPLE_PROFILE
from typing import Dict, List, Optional, Any


class CompanyProfileManager:
    """
    Manager class for handling company profiles in the demo.
    
    Provides methods to access company data, financial information,
    and crawling simulation parameters.
    """
    
    def __init__(self):
        self.profiles = {
            'IBM': IBM_PROFILE,
            'AAPL': APPLE_PROFILE,
            'Apple': APPLE_PROFILE,
            'International Business Machines Corporation': IBM_PROFILE,
            'Apple Inc.': APPLE_PROFILE
        }
    
    def get_profile(self, company_identifier: str) -> Optional[Dict[str, Any]]:
        """
        Get company profile by ticker, name, or other identifier.
        
        Args:
            company_identifier: Company ticker (IBM, AAPL) or name
            
        Returns:
            Company profile dictionary or None if not found
        """
        # Try exact match first
        profile = self.profiles.get(company_identifier)
        if profile:
            return profile
            
        # Try case-insensitive match
        for key, value in self.profiles.items():
            if key.lower() == company_identifier.lower():
                return value
                
        return None
    
    def list_companies(self) -> List[Dict[str, str]]:
        """
        List all available companies in the demo.
        
        Returns:
            List of company information dictionaries
        """
        return [
            {
                "name": "International Business Machines Corporation",
                "ticker": "IBM",
                "short_name": "IBM",
                "sector": "Technology",
                "industry": "Information Technology Services"
            },
            {
                "name": "Apple Inc.",
                "ticker": "AAPL", 
                "short_name": "Apple",
                "sector": "Technology",
                "industry": "Consumer Electronics"
            }
        ]
    
    def get_financial_data(self, company_identifier: str, year: int = 2024) -> Optional[Dict[str, Any]]:
        """
        Get financial data for a specific company and year.
        
        Args:
            company_identifier: Company ticker or name
            year: Financial year (default: 2024)
            
        Returns:
            Financial data dictionary or None if not found
        """
        profile = self.get_profile(company_identifier)
        if not profile:
            return None
            
        return profile.get('financial_data', {}).get(str(year))
    
    def get_crawl_simulation_params(self, company_identifier: str) -> Optional[Dict[str, Any]]:
        """
        Get crawling simulation parameters for a company.
        
        Args:
            company_identifier: Company ticker or name
            
        Returns:
            Crawling simulation parameters or None if not found
        """
        profile = self.get_profile(company_identifier)
        if not profile:
            return None
            
        return profile.get('crawl_simulation')
    
    def get_document_sources(self, company_identifier: str) -> Optional[Dict[str, Any]]:
        """
        Get document sources and metadata for a company.
        
        Args:
            company_identifier: Company ticker or name
            
        Returns:
            Document sources dictionary or None if not found
        """
        profile = self.get_profile(company_identifier)
        if not profile:
            return None
            
        return profile.get('document_sources')
    
    def get_context_strategies(self, company_identifier: str) -> Optional[Dict[str, Any]]:
        """
        Get context-specific crawling strategies for a company.
        
        Args:
            company_identifier: Company ticker or name
            
        Returns:
            Context strategies dictionary or None if not found
        """
        profile = self.get_profile(company_identifier)
        if not profile:
            return None
            
        return profile.get('context_strategies')
    
    def get_company_summary(self, company_identifier: str) -> Optional[Dict[str, Any]]:
        """
        Get a summary of company information for display.
        
        Args:
            company_identifier: Company ticker or name
            
        Returns:
            Company summary dictionary or None if not found
        """
        profile = self.get_profile(company_identifier)
        if not profile:
            return None
        
        financial_data = self.get_financial_data(company_identifier)
        crawl_params = self.get_crawl_simulation_params(company_identifier)
        
        summary = {
            "company_name": profile["company_name"],
            "ticker": profile["ticker"],
            "investor_relations_url": profile["investor_relations_url"],
            "base_urls": profile["base_urls"]
        }
        
        if financial_data:
            # Add key financial metrics
            balance_sheet = financial_data.get('balance_sheet')
            income_statement = financial_data.get('income_statement')
            
            if balance_sheet and balance_sheet.total_assets:
                summary["total_assets"] = {
                    "value": str(balance_sheet.total_assets.current_period.value),
                    "scale": balance_sheet.total_assets.current_period.scale,
                    "currency": balance_sheet.total_assets.current_period.currency.value
                }
            
            if balance_sheet and balance_sheet.cash_and_cash_equivalents:
                summary["cash"] = {
                    "value": str(balance_sheet.cash_and_cash_equivalents.current_period.value),
                    "scale": balance_sheet.cash_and_cash_equivalents.current_period.scale,
                    "currency": balance_sheet.cash_and_cash_equivalents.current_period.currency.value
                }
            
            if income_statement and income_statement.total_revenue:
                summary["revenue"] = {
                    "value": str(income_statement.total_revenue.current_period.value),
                    "scale": income_statement.total_revenue.current_period.scale,
                    "currency": income_statement.total_revenue.current_period.currency.value
                }
            
            if income_statement and income_statement.net_income:
                summary["net_income"] = {
                    "value": str(income_statement.net_income.current_period.value),
                    "scale": income_statement.net_income.current_period.scale,
                    "currency": income_statement.net_income.current_period.currency.value
                }
        
        if crawl_params:
            summary["crawl_info"] = {
                "typical_pages": crawl_params["typical_pages"],
                "documents_found": crawl_params["documents_found"],
                "relevant_docs": crawl_params["relevant_docs"],
                "processing_time": crawl_params["processing_time"],
                "success_rate": crawl_params["success_rate"]
            }
        
        return summary


# Global instance for easy access
company_manager = CompanyProfileManager()

# Convenience functions for backward compatibility
def get_company_profile(company_identifier: str) -> Optional[Dict[str, Any]]:
    """Get company profile by identifier."""
    return company_manager.get_profile(company_identifier)

def list_available_companies() -> List[Dict[str, str]]:
    """List all available companies."""
    return company_manager.list_companies()

def get_financial_summary(company_identifier: str) -> Optional[Dict[str, Any]]:
    """Get financial summary for a company."""
    return company_manager.get_company_summary(company_identifier)


# Demo scenarios for different contexts
DEMO_SCENARIOS = {
    "ibm_financial_data": {
        "title": "IBM Financial Data Extraction",
        "description": "Extract comprehensive financial statements from IBM's 2024 annual report",
        "company": "IBM",
        "context": "Get me the latest financial data for IBM",
        "base_url": "ibm.com",
        "expected_documents": [
            "IBM 2024 Annual Report",
            "IBM Form 10-K (2024)",
            "IBM Q4 2024 Earnings Release"
        ],
        "key_metrics": [
            "Total Revenue: $62.8B",
            "Net Income: $7.5B", 
            "Total Assets: $137.2B",
            "Cash: $13.9B"
        ]
    },
    "apple_quarterly_earnings": {
        "title": "Apple Quarterly Earnings Analysis",
        "description": "Extract Apple's quarterly financial performance and earnings data",
        "company": "AAPL",
        "context": "Get me Apple's quarterly earnings data",
        "base_url": "apple.com",
        "expected_documents": [
            "Apple Inc. Form 10-K (2024)",
            "Apple Q4 2024 Earnings Release",
            "Apple 2024 Annual Report"
        ],
        "key_metrics": [
            "Total Revenue: $383.3B",
            "Net Income: $99.9B",
            "Total Assets: $352.6B", 
            "Cash: $29.9B"
        ]
    },
    "comparative_analysis": {
        "title": "IBM vs Apple Financial Comparison",
        "description": "Compare financial performance between IBM and Apple",
        "companies": ["IBM", "AAPL"],
        "context": "Compare financial data between IBM and Apple",
        "comparison_metrics": [
            "Revenue Growth",
            "Profitability Ratios",
            "Asset Utilization",
            "Cash Position"
        ]
    }
}


def get_demo_scenario(scenario_name: str) -> Optional[Dict[str, Any]]:
    """
    Get a predefined demo scenario.
    
    Args:
        scenario_name: Name of the scenario
        
    Returns:
        Scenario configuration or None if not found
    """
    return DEMO_SCENARIOS.get(scenario_name)


def list_demo_scenarios() -> List[str]:
    """
    List all available demo scenarios.
    
    Returns:
        List of scenario names
    """
    return list(DEMO_SCENARIOS.keys())


# Export all public functions and classes
__all__ = [
    'CompanyProfileManager',
    'company_manager',
    'get_company_profile',
    'list_available_companies', 
    'get_financial_summary',
    'get_demo_scenario',
    'list_demo_scenarios',
    'DEMO_SCENARIOS',
    'IBM_PROFILE',
    'APPLE_PROFILE'
]