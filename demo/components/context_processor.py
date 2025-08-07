"""
Context Processing Engine

Analyzes user context to determine intelligent crawling strategy.
Extracts intent, company information, and data type requirements.
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Any
from enum import Enum

class DataType(str, Enum):
    """Types of financial data that can be extracted"""
    BALANCE_SHEET = "balance_sheet"
    INCOME_STATEMENT = "income_statement"
    CASH_FLOW = "cash_flow"
    QUARTERLY_EARNINGS = "quarterly_earnings"
    ANNUAL_REPORT = "annual_report"

class Intent(str, Enum):
    """User intent categories"""
    FINANCIAL_DATA = "financial_data"
    QUARTERLY_EARNINGS = "quarterly_earnings"
    ANNUAL_REPORT = "annual_report"
    COMPARISON = "comparison"
    TREND_ANALYSIS = "trend_analysis"

@dataclass
class ContextAnalysis:
    """Results of context analysis"""
    intent: Intent
    company: str
    data_types: List[DataType]
    time_period: str
    confidence: float
    keywords: List[str]

@dataclass
class CrawlingStrategy:
    """Strategy for contextual crawling"""
    target_sections: List[str]
    document_types: List[str]
    max_pages: int
    priority_keywords: List[str]
    url_patterns: List[str]

class ContextProcessor:
    """Processes user context to determine crawling strategy"""
    
    def __init__(self):
        """Initialize the context processor"""
        self.company_keywords = {
            "ibm": ["international business machines", "ibm", "big blue"],
            "apple": ["apple inc", "apple", "aapl", "cupertino"],
            "microsoft": ["microsoft", "msft", "redmond"],
            "google": ["alphabet", "google", "googl", "mountain view"]
        }
        
        self.financial_keywords = {
            DataType.BALANCE_SHEET: ["balance sheet", "assets", "liabilities", "equity"],
            DataType.INCOME_STATEMENT: ["income statement", "revenue", "profit", "earnings"],
            DataType.CASH_FLOW: ["cash flow", "operating activities", "investing", "financing"],
            DataType.QUARTERLY_EARNINGS: ["quarterly", "q1", "q2", "q3", "q4", "earnings"],
            DataType.ANNUAL_REPORT: ["annual report", "10-k", "yearly", "annual"]
        }
        
        # Predefined context scenarios with specific strategies
        self.predefined_scenarios = {
            "ibm_financial_data": {
                "context": "Get me the latest financial data for IBM",
                "company": "IBM",
                "intent": Intent.FINANCIAL_DATA,
                "data_types": [DataType.BALANCE_SHEET, DataType.INCOME_STATEMENT, DataType.CASH_FLOW],
                "time_period": "2024",
                "strategy_focus": "comprehensive_financial",
                "priority_documents": ["annual-report", "10-k", "financial-statements"],
                "crawl_depth": "deep"
            },
            "apple_quarterly_earnings": {
                "context": "Get me Apple's quarterly earnings",
                "company": "APPLE",
                "intent": Intent.QUARTERLY_EARNINGS,
                "data_types": [DataType.QUARTERLY_EARNINGS, DataType.INCOME_STATEMENT],
                "time_period": "quarterly",
                "strategy_focus": "earnings_focused",
                "priority_documents": ["10-q", "earnings-release", "quarterly-report"],
                "crawl_depth": "targeted"
            },
            "ibm_annual_comprehensive": {
                "context": "Extract comprehensive financial data from IBM's 2024 annual report",
                "company": "IBM",
                "intent": Intent.ANNUAL_REPORT,
                "data_types": [DataType.ANNUAL_REPORT, DataType.BALANCE_SHEET, DataType.INCOME_STATEMENT, DataType.CASH_FLOW],
                "time_period": "2024",
                "strategy_focus": "annual_deep_dive",
                "priority_documents": ["annual-report", "10-k"],
                "crawl_depth": "comprehensive"
            },
            "apple_10k_filing": {
                "context": "Get Apple's latest 10-K filing financial statements",
                "company": "APPLE",
                "intent": Intent.ANNUAL_REPORT,
                "data_types": [DataType.BALANCE_SHEET, DataType.INCOME_STATEMENT, DataType.CASH_FLOW],
                "time_period": "latest",
                "strategy_focus": "sec_filing_focused",
                "priority_documents": ["10-k", "sec-filing"],
                "crawl_depth": "regulatory_focused"
            }
        }
    
    def parse_context(self, context: str) -> ContextAnalysis:
        """
        Parse user context to extract intent and requirements
        
        Args:
            context: User input describing what they want to extract
            
        Returns:
            ContextAnalysis with parsed information
        """
        context_lower = context.lower()
        
        # Extract company
        company = self._extract_company(context_lower)
        
        # Determine intent
        intent = self._determine_intent(context_lower)
        
        # Extract data types
        data_types = self._extract_data_types(context_lower)
        
        # Extract time period
        time_period = self._extract_time_period(context_lower)
        
        # Extract keywords
        keywords = self._extract_keywords(context_lower)
        
        # Calculate confidence
        confidence = self._calculate_confidence(context_lower, company, intent, data_types)
        
        return ContextAnalysis(
            intent=intent,
            company=company,
            data_types=data_types,
            time_period=time_period,
            confidence=confidence,
            keywords=keywords
        )
    
    def determine_strategy(self, analysis: ContextAnalysis, base_url: str) -> CrawlingStrategy:
        """
        Determine crawling strategy based on context analysis
        
        Args:
            analysis: Results from context parsing
            base_url: Base URL for crawling
            
        Returns:
            CrawlingStrategy with specific crawling parameters
        """
        # Determine target sections based on intent
        target_sections = self._get_target_sections(analysis.intent)
        
        # Determine document types based on data types
        document_types = self._get_document_types(analysis.data_types)
        
        # Set crawling parameters
        max_pages = self._get_max_pages(analysis.intent)
        
        # Generate priority keywords
        priority_keywords = self._get_priority_keywords(analysis)
        
        # Generate URL patterns
        url_patterns = self._get_url_patterns(base_url, analysis)
        
        return CrawlingStrategy(
            target_sections=target_sections,
            document_types=document_types,
            max_pages=max_pages,
            priority_keywords=priority_keywords,
            url_patterns=url_patterns
        )
    
    def prioritize_urls(self, strategy: CrawlingStrategy) -> List[str]:
        """
        Generate prioritized list of URLs to crawl
        
        Args:
            strategy: Crawling strategy
            
        Returns:
            List of URLs in priority order
        """
        prioritized_urls = []
        
        # Add high-priority URLs based on strategy
        for pattern in strategy.url_patterns:
            prioritized_urls.append(pattern)
        
        return prioritized_urls
    
    def get_predefined_scenarios(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all predefined context scenarios
        
        Returns:
            Dictionary of scenario configurations
        """
        return self.predefined_scenarios.copy()
    
    def parse_predefined_scenario(self, scenario_key: str) -> Optional[ContextAnalysis]:
        """
        Parse a predefined scenario into ContextAnalysis
        
        Args:
            scenario_key: Key of the predefined scenario
            
        Returns:
            ContextAnalysis for the scenario or None if not found
        """
        if scenario_key not in self.predefined_scenarios:
            return None
        
        scenario = self.predefined_scenarios[scenario_key]
        
        return ContextAnalysis(
            intent=scenario["intent"],
            company=scenario["company"],
            data_types=scenario["data_types"],
            time_period=scenario["time_period"],
            confidence=1.0,  # Predefined scenarios have perfect confidence
            keywords=self._extract_keywords(scenario["context"].lower())
        )
    
    def compare_context_strategies(self, context1: str, context2: str) -> Dict[str, Any]:
        """
        Compare crawling strategies for different contexts
        
        Args:
            context1: First context to analyze
            context2: Second context to analyze
            
        Returns:
            Dictionary containing strategy comparison
        """
        # Analyze both contexts
        analysis1 = self.parse_context(context1)
        analysis2 = self.parse_context(context2)
        
        # Determine strategies (using dummy base URL for comparison)
        strategy1 = self.determine_strategy(analysis1, "example.com")
        strategy2 = self.determine_strategy(analysis2, "example.com")
        
        # Compare strategies
        comparison = {
            "context1": {
                "context": context1,
                "analysis": analysis1,
                "strategy": strategy1
            },
            "context2": {
                "context": context2,
                "analysis": analysis2,
                "strategy": strategy2
            },
            "differences": {
                "intent_difference": analysis1.intent != analysis2.intent,
                "data_types_difference": set(analysis1.data_types) != set(analysis2.data_types),
                "target_sections_difference": set(strategy1.target_sections) != set(strategy2.target_sections),
                "document_types_difference": set(strategy1.document_types) != set(strategy2.document_types),
                "max_pages_difference": strategy1.max_pages != strategy2.max_pages
            },
            "strategy_focus_comparison": {
                "context1_focus": self._get_strategy_focus(analysis1),
                "context2_focus": self._get_strategy_focus(analysis2)
            }
        }
        
        return comparison
    
    def get_context_specific_adaptations(self, analysis: ContextAnalysis) -> Dict[str, Any]:
        """
        Get context-specific adaptations for crawling strategy
        
        Args:
            analysis: Context analysis results
            
        Returns:
            Dictionary of context-specific adaptations
        """
        adaptations = {
            "document_prioritization": self._get_document_prioritization(analysis),
            "extraction_focus": self._get_extraction_focus(analysis),
            "crawl_parameters": self._get_adaptive_crawl_parameters(analysis),
            "quality_thresholds": self._get_quality_thresholds(analysis)
        }
        
        return adaptations
    
    def _extract_company(self, context: str) -> str:
        """Extract company name from context"""
        for company, keywords in self.company_keywords.items():
            for keyword in keywords:
                if keyword in context:
                    return company.upper()
        return "UNKNOWN"
    
    def _determine_intent(self, context: str) -> Intent:
        """Determine user intent from context"""
        if any(word in context for word in ["quarterly", "earnings", "q1", "q2", "q3", "q4"]):
            return Intent.QUARTERLY_EARNINGS
        elif any(word in context for word in ["annual", "yearly", "10-k"]):
            return Intent.ANNUAL_REPORT
        elif any(word in context for word in ["compare", "comparison", "vs", "versus"]):
            return Intent.COMPARISON
        elif any(word in context for word in ["trend", "historical", "over time"]):
            return Intent.TREND_ANALYSIS
        else:
            return Intent.FINANCIAL_DATA
    
    def _extract_data_types(self, context: str) -> List[DataType]:
        """Extract requested data types from context"""
        data_types = []
        
        for data_type, keywords in self.financial_keywords.items():
            if any(keyword in context for keyword in keywords):
                data_types.append(data_type)
        
        # Default to all financial statements if none specified
        if not data_types:
            data_types = [DataType.BALANCE_SHEET, DataType.INCOME_STATEMENT, DataType.CASH_FLOW]
        
        return data_types
    
    def _extract_time_period(self, context: str) -> str:
        """Extract time period from context"""
        if "2024" in context:
            return "2024"
        elif "2023" in context:
            return "2023"
        elif any(word in context for word in ["latest", "recent", "current"]):
            return "latest"
        elif any(word in context for word in ["q1", "q2", "q3", "q4"]):
            return "quarterly"
        else:
            return "latest"
    
    def _extract_keywords(self, context: str) -> List[str]:
        """Extract relevant keywords from context"""
        keywords = []
        
        # Financial keywords
        financial_terms = ["financial", "data", "report", "statement", "earnings", "revenue", "profit"]
        keywords.extend([term for term in financial_terms if term in context])
        
        return keywords
    
    def _calculate_confidence(self, context: str, company: str, intent: Intent, data_types: List[DataType]) -> float:
        """Calculate confidence score for context analysis"""
        confidence = 0.0
        
        # Company recognition
        if company != "UNKNOWN":
            confidence += 0.3
        
        # Intent clarity
        if intent != Intent.FINANCIAL_DATA:
            confidence += 0.2
        
        # Data type specificity
        if data_types:
            confidence += 0.3
        
        # Context completeness
        if len(context.split()) > 5:
            confidence += 0.2
        
        return min(confidence, 1.0)
    
    def _get_target_sections(self, intent: Intent) -> List[str]:
        """Get target website sections based on intent"""
        base_sections = ["investor-relations", "investors", "financial-information"]
        
        if intent == Intent.QUARTERLY_EARNINGS:
            return base_sections + ["quarterly-results", "earnings", "financial-results"]
        elif intent == Intent.ANNUAL_REPORT:
            return base_sections + ["annual-reports", "sec-filings", "10-k"]
        else:
            return base_sections + ["financial-statements", "reports"]
    
    def _get_document_types(self, data_types: List[DataType]) -> List[str]:
        """Get document types to look for based on data types"""
        doc_types = ["pdf", "10-k", "annual-report"]
        
        if DataType.QUARTERLY_EARNINGS in data_types:
            doc_types.extend(["10-q", "quarterly-report", "earnings-report"])
        
        return doc_types
    
    def _get_max_pages(self, intent: Intent) -> int:
        """Get maximum pages to crawl based on intent"""
        if intent == Intent.QUARTERLY_EARNINGS:
            return 150
        elif intent == Intent.ANNUAL_REPORT:
            return 200
        else:
            return 180
    
    def _get_priority_keywords(self, analysis: ContextAnalysis) -> List[str]:
        """Get priority keywords for crawling"""
        keywords = ["financial", "investor", "annual", "report"]
        
        # Add company-specific keywords
        if analysis.company.lower() in self.company_keywords:
            keywords.extend(self.company_keywords[analysis.company.lower()])
        
        # Add data type keywords
        for data_type in analysis.data_types:
            if data_type in self.financial_keywords:
                keywords.extend(self.financial_keywords[data_type][:2])  # Top 2 keywords
        
        return list(set(keywords))  # Remove duplicates
    
    def _get_url_patterns(self, base_url: str, analysis: ContextAnalysis) -> List[str]:
        """Generate URL patterns to prioritize"""
        patterns = []
        
        # Clean base URL
        clean_url = base_url.replace("http://", "").replace("https://", "").replace("www.", "")
        
        # Add investor relations patterns
        patterns.extend([
            f"https://www.{clean_url}/investor",
            f"https://www.{clean_url}/investors",
            f"https://investor.{clean_url}",
            f"https://www.{clean_url}/investor-relations"
        ])
        
        # Add specific patterns based on intent
        if analysis.intent == Intent.QUARTERLY_EARNINGS:
            patterns.extend([
                f"https://www.{clean_url}/quarterly-results",
                f"https://www.{clean_url}/earnings"
            ])
        elif analysis.intent == Intent.ANNUAL_REPORT:
            patterns.extend([
                f"https://www.{clean_url}/annual-report",
                f"https://www.{clean_url}/sec-filings"
            ])
        
        return patterns
    
    def _get_strategy_focus(self, analysis: ContextAnalysis) -> str:
        """Determine the strategic focus based on context analysis"""
        if analysis.intent == Intent.QUARTERLY_EARNINGS:
            return "earnings_focused"
        elif analysis.intent == Intent.ANNUAL_REPORT:
            return "comprehensive_annual"
        elif analysis.intent == Intent.COMPARISON:
            return "comparative_analysis"
        elif analysis.intent == Intent.TREND_ANALYSIS:
            return "historical_trends"
        else:
            return "general_financial"
    
    def _get_document_prioritization(self, analysis: ContextAnalysis) -> List[Dict[str, Any]]:
        """Get document prioritization based on context"""
        prioritization = []
        
        if analysis.intent == Intent.QUARTERLY_EARNINGS:
            prioritization = [
                {"type": "10-Q", "priority": 1, "reason": "Primary quarterly filing"},
                {"type": "earnings-release", "priority": 2, "reason": "Official earnings announcement"},
                {"type": "quarterly-report", "priority": 3, "reason": "Detailed quarterly analysis"},
                {"type": "investor-presentation", "priority": 4, "reason": "Management commentary"}
            ]
        elif analysis.intent == Intent.ANNUAL_REPORT:
            prioritization = [
                {"type": "10-K", "priority": 1, "reason": "Comprehensive annual filing"},
                {"type": "annual-report", "priority": 2, "reason": "Shareholder-focused report"},
                {"type": "proxy-statement", "priority": 3, "reason": "Governance information"},
                {"type": "8-K", "priority": 4, "reason": "Material events"}
            ]
        else:
            prioritization = [
                {"type": "10-K", "priority": 1, "reason": "Most comprehensive data"},
                {"type": "10-Q", "priority": 2, "reason": "Recent quarterly data"},
                {"type": "annual-report", "priority": 3, "reason": "Accessible format"},
                {"type": "earnings-release", "priority": 4, "reason": "Latest updates"}
            ]
        
        return prioritization
    
    def _get_extraction_focus(self, analysis: ContextAnalysis) -> Dict[str, Any]:
        """Get extraction focus based on context"""
        focus = {
            "primary_statements": [],
            "key_metrics": [],
            "analysis_depth": "standard"
        }
        
        if analysis.intent == Intent.QUARTERLY_EARNINGS:
            focus.update({
                "primary_statements": ["income_statement"],
                "key_metrics": ["revenue", "earnings_per_share", "operating_income", "net_income"],
                "analysis_depth": "earnings_focused",
                "time_comparison": "quarter_over_quarter"
            })
        elif analysis.intent == Intent.ANNUAL_REPORT:
            focus.update({
                "primary_statements": ["balance_sheet", "income_statement", "cash_flow"],
                "key_metrics": ["total_assets", "total_revenue", "net_income", "cash_flow_operations"],
                "analysis_depth": "comprehensive",
                "time_comparison": "year_over_year"
            })
        else:
            focus.update({
                "primary_statements": ["balance_sheet", "income_statement", "cash_flow"],
                "key_metrics": ["revenue", "net_income", "total_assets", "cash"],
                "analysis_depth": "balanced"
            })
        
        return focus
    
    def _get_adaptive_crawl_parameters(self, analysis: ContextAnalysis) -> Dict[str, Any]:
        """Get adaptive crawling parameters based on context"""
        base_params = {
            "max_pages": 180,
            "depth_limit": 3,
            "timeout": 30,
            "retry_attempts": 2
        }
        
        if analysis.intent == Intent.QUARTERLY_EARNINGS:
            base_params.update({
                "max_pages": 150,  # More focused crawl
                "depth_limit": 2,  # Shallower depth
                "priority_boost": 0.3  # Boost for earnings-related pages
            })
        elif analysis.intent == Intent.ANNUAL_REPORT:
            base_params.update({
                "max_pages": 250,  # More comprehensive crawl
                "depth_limit": 4,  # Deeper exploration
                "priority_boost": 0.2  # Moderate boost for annual reports
            })
        
        return base_params
    
    def _get_quality_thresholds(self, analysis: ContextAnalysis) -> Dict[str, float]:
        """Get quality thresholds based on context"""
        thresholds = {
            "relevance_score": 0.7,
            "confidence_score": 0.8,
            "completeness_score": 0.6
        }
        
        if analysis.intent == Intent.QUARTERLY_EARNINGS:
            thresholds.update({
                "relevance_score": 0.8,  # Higher relevance required
                "timeliness_score": 0.9   # Recent data is critical
            })
        elif analysis.intent == Intent.ANNUAL_REPORT:
            thresholds.update({
                "completeness_score": 0.8,  # Higher completeness required
                "accuracy_score": 0.85       # Higher accuracy for comprehensive data
            })
        
        return thresholds