"""
Demo Data Module

Contains company profiles with real financial data for the CrawlMaster demo.
"""

from .ibm_profile import IBM_PROFILE
from .apple_profile import APPLE_PROFILE
from .company_profiles import (
    CompanyProfileManager,
    company_manager,
    get_company_profile,
    list_available_companies,
    get_financial_summary,
    get_demo_scenario,
    list_demo_scenarios,
    DEMO_SCENARIOS
)

__all__ = [
    'IBM_PROFILE',
    'APPLE_PROFILE',
    'CompanyProfileManager',
    'company_manager',
    'get_company_profile',
    'list_available_companies',
    'get_financial_summary',
    'get_demo_scenario',
    'list_demo_scenarios',
    'DEMO_SCENARIOS'
]