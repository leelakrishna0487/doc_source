"""
DocIQ™ Change Detection Agent

PydanticAI-powered agent for intelligent financial document change detection.
Compares financial statements between different periods or document versions
to identify significant changes, trends, and areas requiring analyst attention.
"""

import asyncio
from typing import Dict, List, Any, Optional, Tuple
from decimal import Decimal
from datetime import datetime
import logging

from pydantic_ai import Agent
from pydantic_ai.tools import Tool

from app.agents.base import BaseAgent
from app.models.pydantic.change_detection_models import (
    ChangeDetectionResult,
    ChangeDetectionRequest,
    ChangeDetectionConfig,
    FinancialLineItemChange,
    MetadataChange,
    TrendAnalysis,
    ComparisonSummary,
    ChangeType,
    SignificanceLevel,
    ChangeCategory
)
from app.models.pydantic.financial_models import (
    BalanceSheetSchema,
    IncomeStatementSchema,
    CashFlowStatementSchema,
    DocumentMetadata,
    FinancialAmount
)
from app.config.settings import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ChangeDetectionAgent(BaseAgent):
    """
    PydanticAI-powered agent for financial document change detection.
    
    This agent uses advanced LLM capabilities to:
    - Compare financial statements between periods
    - Detect significant changes and trends
    - Categorize changes by significance and type
    - Generate analyst recommendations
    - Provide executive summaries of changes
    """
    
    def __init__(self, config: Optional[ChangeDetectionConfig] = None):
        """Initialize the change detection agent with PydanticAI"""
        super().__init__()
        
        # Configuration
        self.config = config or ChangeDetectionConfig()
        
        # Store configuration from settings (use defaults for now)
        self.llm_provider = "openai"  # Default provider
        self.temperature = 0.0
        self.max_tokens = 8000
        self.change_threshold = self.config.medium_change_threshold
        self.enable_trend_analysis = self.config.enable_trend_analysis
        
        # Initialize PydanticAI agent with default model
        # Note: In production, this would use DocIQ settings from the database
        self.pydantic_agent = Agent(
            model="gpt-4",  # Default model, can be configured via DocIQ settings
            output_type=ChangeDetectionResult,
            system_prompt=self._get_change_detection_system_prompt(),
            tools=[
                self._create_financial_comparison_tool(),
                self._create_significance_analysis_tool(),
                self._create_trend_analysis_tool(),
                self._create_metadata_comparison_tool(),
                self._create_summary_generation_tool()
            ]
        )
    
    def _get_change_detection_system_prompt(self) -> str:
        """Get the system prompt for change detection analysis"""
        return f"""
You are an expert financial analyst specializing in change detection and document comparison.
Your role is to analyze financial statements and identify significant changes between periods.

Key responsibilities:
1. Compare financial line items between different periods or document versions
2. Identify and categorize changes by significance level (critical, high, medium, low, negligible)
3. Analyze trends across multiple periods when available
4. Provide clear explanations of changes and their potential business impact
5. Flag items requiring analyst attention
6. Generate executive summaries and recommendations

Analysis guidelines:
- Critical changes (≥20%): Require immediate analyst attention
- High significance (≥10%): Should be reviewed by analysts
- Medium significance (≥5%): Worth noting in analysis
- Low significance (≥1%): For completeness
- Negligible (<1%): Likely rounding differences

Change threshold: {self.change_threshold:.1%}
Trend analysis enabled: {self.enable_trend_analysis}

Focus on:
- Revenue and profitability changes
- Balance sheet structure changes
- Cash flow variations
- Debt and liquidity changes
- Unusual or unexpected movements
- Regulatory or accounting changes

Provide clear, actionable insights that help analysts understand the financial story.
"""
    
    async def execute(self, *args, **kwargs) -> Dict[str, Any]:
        """
        Execute the change detection agent
        
        Args:
            *args: Positional arguments
            **kwargs: Keyword arguments including:
                - old_document_data: Financial data from older document
                - new_document_data: Financial data from newer document
                - request: Optional ChangeDetectionRequest
                
        Returns:
            Dictionary with change detection results
        """
        old_document_data = kwargs.get('old_document_data')
        new_document_data = kwargs.get('new_document_data')
        request = kwargs.get('request')
        
        if not old_document_data or not new_document_data:
            raise ValueError("Both old_document_data and new_document_data are required")
        
        result = await self.compare_documents(old_document_data, new_document_data, request)
        return result.model_dump()
    
    async def compare_documents(
        self,
        old_document_data: Dict[str, Any],
        new_document_data: Dict[str, Any],
        request: Optional[ChangeDetectionRequest] = None
    ) -> ChangeDetectionResult:
        """
        Compare two financial documents and detect changes
        
        Args:
            old_document_data: Financial data from older document
            new_document_data: Financial data from newer document
            request: Optional request configuration
            
        Returns:
            ChangeDetectionResult with detailed analysis
        """
        try:
            logger.info(f"Starting change detection between documents")
            start_time = datetime.utcnow()
            
            # Prepare comparison context
            comparison_context = {
                'old_document': old_document_data,
                'new_document': new_document_data,
                'config': self.config.model_dump(),
                'request': request.model_dump() if request else {}
            }
            
            # Create user prompt for comparison
            user_prompt = self._create_comparison_prompt(old_document_data, new_document_data, request)
            
            # Run PydanticAI analysis
            result = await self.pydantic_agent.run(
                user_prompt=user_prompt,
                message_history=[],
                deps=comparison_context
            )
            
            # Add processing metadata
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            result.data.processing_time_seconds = processing_time
            
            logger.info(f"Change detection completed in {processing_time:.2f}s")
            logger.info(f"Detected {len(result.data.line_item_changes)} line item changes")
            
            return result.data
            
        except Exception as e:
            logger.error(f"Error in change detection: {str(e)}")
            raise
    
    def _create_comparison_prompt(
        self,
        old_document: Dict[str, Any],
        new_document: Dict[str, Any],
        request: Optional[ChangeDetectionRequest]
    ) -> str:
        """Create a detailed prompt for document comparison"""
        
        # Extract key information
        old_metadata = old_document.get('metadata', {})
        new_metadata = new_document.get('metadata', {})
        
        old_period = old_metadata.get('period_ended_on', 'Unknown')
        new_period = new_metadata.get('period_ended_on', 'Unknown')
        
        company_name = new_metadata.get('company_name', 'Unknown Company')
        
        prompt = f"""
Analyze the financial changes between two documents for {company_name}:

OLD DOCUMENT:
- Period: {old_period}
- Document ID: {old_document.get('document_id', 'Unknown')}
- Filing Type: {old_metadata.get('filing_type', 'Unknown')}

NEW DOCUMENT:
- Period: {new_period}
- Document ID: {new_document.get('document_id', 'Unknown')}
- Filing Type: {new_metadata.get('filing_type', 'Unknown')}

COMPARISON REQUIREMENTS:
"""
        
        if request:
            prompt += f"""
- Significance threshold: {request.significance_threshold}
- Change threshold: {request.change_threshold_percentage:.1%}
- Include trend analysis: {request.include_trend_analysis}
- Compare metadata: {request.compare_metadata}
- Include recommendations: {request.include_recommendations}
"""
        
        prompt += """
ANALYSIS TASKS:
1. Compare all financial line items between the two periods
2. Calculate percentage and absolute changes
3. Categorize changes by significance level
4. Identify trends and patterns
5. Flag items requiring analyst attention
6. Generate executive summary and recommendations

Focus on material changes that could impact business performance, financial position, or investor decisions.
Provide clear explanations for significant changes and their potential implications.
"""
        
        return prompt
    
    def _create_financial_comparison_tool(self) -> Tool:
        """Tool for comparing financial line items between documents"""
        
        @Tool
        async def compare_financial_line_items(
            old_data: Dict[str, Any],
            new_data: Dict[str, Any]
        ) -> List[Dict[str, Any]]:
            """
            Compare financial line items between two documents
            
            Args:
                old_data: Financial data from older document
                new_data: Financial data from newer document
                
            Returns:
                List of detected changes
            """
            changes = []
            
            # Compare balance sheet items
            if 'balance_sheet' in old_data and 'balance_sheet' in new_data:
                balance_sheet_changes = await self._compare_balance_sheet(
                    old_data['balance_sheet'],
                    new_data['balance_sheet']
                )
                changes.extend(balance_sheet_changes)
            
            # Compare income statement items
            if 'income_statement' in old_data and 'income_statement' in new_data:
                income_changes = await self._compare_income_statement(
                    old_data['income_statement'],
                    new_data['income_statement']
                )
                changes.extend(income_changes)
            
            # Compare cash flow items
            if 'cash_flow' in old_data and 'cash_flow' in new_data:
                cash_flow_changes = await self._compare_cash_flow(
                    old_data['cash_flow'],
                    new_data['cash_flow']
                )
                changes.extend(cash_flow_changes)
            
            return changes
        
        return compare_financial_line_items
    
    def _create_significance_analysis_tool(self) -> Tool:
        """Tool for analyzing the significance of detected changes"""
        
        @Tool
        async def analyze_change_significance(
            changes: List[Dict[str, Any]]
        ) -> List[Dict[str, Any]]:
            """
            Analyze the significance level of detected changes
            
            Args:
                changes: List of detected changes
                
            Returns:
                Changes with significance levels assigned
            """
            analyzed_changes = []
            
            for change in changes:
                # Calculate significance based on percentage change
                pct_change = abs(change.get('percentage_change', 0))
                
                if pct_change >= self.config.critical_change_threshold:
                    significance = SignificanceLevel.CRITICAL
                    requires_attention = True
                elif pct_change >= self.config.high_change_threshold:
                    significance = SignificanceLevel.HIGH
                    requires_attention = True
                elif pct_change >= self.config.medium_change_threshold:
                    significance = SignificanceLevel.MEDIUM
                    requires_attention = False
                elif pct_change >= self.config.low_change_threshold:
                    significance = SignificanceLevel.LOW
                    requires_attention = False
                else:
                    significance = SignificanceLevel.NEGLIGIBLE
                    requires_attention = False
                
                # Add significance analysis
                change.update({
                    'significance_level': significance,
                    'requires_attention': requires_attention,
                    'significance_reasoning': self._get_significance_reasoning(pct_change, significance)
                })
                
                analyzed_changes.append(change)
            
            return analyzed_changes
        
        return analyze_change_significance
    
    def _create_trend_analysis_tool(self) -> Tool:
        """Tool for analyzing trends across multiple periods"""
        
        @Tool
        async def analyze_trends(
            historical_data: List[Dict[str, Any]]
        ) -> List[Dict[str, Any]]:
            """
            Analyze trends across multiple periods
            
            Args:
                historical_data: Historical financial data
                
            Returns:
                Trend analysis results
            """
            if not self.config.enable_trend_analysis or len(historical_data) < self.config.trend_analysis_min_periods:
                return []
            
            trends = []
            
            # Analyze key metrics trends
            key_metrics = [
                'total_revenue',
                'net_income',
                'total_assets',
                'total_liabilities',
                'cash_and_cash_equivalents',
                'operating_cash_flow'
            ]
            
            for metric in key_metrics:
                trend_data = self._extract_metric_trend(historical_data, metric)
                if trend_data:
                    trend_analysis = self._analyze_metric_trend(metric, trend_data)
                    trends.append(trend_analysis)
            
            return trends
        
        return analyze_trends
    
    def _create_metadata_comparison_tool(self) -> Tool:
        """Tool for comparing document metadata"""
        
        @Tool
        async def compare_metadata(
            old_metadata: Dict[str, Any],
            new_metadata: Dict[str, Any]
        ) -> List[Dict[str, Any]]:
            """
            Compare document metadata between two documents
            
            Args:
                old_metadata: Metadata from older document
                new_metadata: Metadata from newer document
                
            Returns:
                List of metadata changes
            """
            metadata_changes = []
            
            # Key metadata fields to compare
            key_fields = [
                'filing_type',
                'accounting_standard',
                'currency_presentation',
                'audit_firm_name',
                'audit_opinion',
                'preliminary_flag',
                'amendment_flag',
                'restatement_flag'
            ]
            
            for field in key_fields:
                old_value = old_metadata.get(field)
                new_value = new_metadata.get(field)
                
                if old_value != new_value:
                    change = {
                        'field_name': field,
                        'change_type': ChangeType.MODIFICATION,
                        'old_value': str(old_value) if old_value is not None else None,
                        'new_value': str(new_value) if new_value is not None else None,
                        'description': f"{field.replace('_', ' ').title()} changed from {old_value} to {new_value}",
                        'significance_level': self._get_metadata_significance(field)
                    }
                    metadata_changes.append(change)
            
            return metadata_changes
        
        return compare_metadata
    
    def _create_summary_generation_tool(self) -> Tool:
        """Tool for generating comparison summaries"""
        
        @Tool
        async def generate_comparison_summary(
            changes: List[Dict[str, Any]],
            metadata_changes: List[Dict[str, Any]],
            old_doc_id: str,
            new_doc_id: str
        ) -> Dict[str, Any]:
            """
            Generate a comprehensive comparison summary
            
            Args:
                changes: List of financial line item changes
                metadata_changes: List of metadata changes
                old_doc_id: ID of older document
                new_doc_id: ID of newer document
                
            Returns:
                Comparison summary data
            """
            # Count changes by significance
            significance_counts = {
                SignificanceLevel.CRITICAL: 0,
                SignificanceLevel.HIGH: 0,
                SignificanceLevel.MEDIUM: 0,
                SignificanceLevel.LOW: 0,
                SignificanceLevel.NEGLIGIBLE: 0
            }
            
            category_counts = {
                ChangeCategory.BALANCE_SHEET: 0,
                ChangeCategory.INCOME_STATEMENT: 0,
                ChangeCategory.CASH_FLOW: 0,
                ChangeCategory.METADATA: len(metadata_changes)
            }
            
            attention_items = []
            major_changes = []
            
            for change in changes:
                significance = change.get('significance_level', SignificanceLevel.LOW)
                category = change.get('category', ChangeCategory.BALANCE_SHEET)
                
                significance_counts[significance] += 1
                category_counts[category] += 1
                
                if change.get('requires_attention', False):
                    attention_items.append(change.get('description', ''))
                
                if significance in [SignificanceLevel.CRITICAL, SignificanceLevel.HIGH]:
                    major_changes.append(change.get('description', ''))
            
            # Determine overall change magnitude
            if significance_counts[SignificanceLevel.CRITICAL] > 0:
                overall_magnitude = SignificanceLevel.CRITICAL
            elif significance_counts[SignificanceLevel.HIGH] > 0:
                overall_magnitude = SignificanceLevel.HIGH
            elif significance_counts[SignificanceLevel.MEDIUM] > 0:
                overall_magnitude = SignificanceLevel.MEDIUM
            else:
                overall_magnitude = SignificanceLevel.LOW
            
            # Generate assessment
            total_changes = len(changes) + len(metadata_changes)
            assessment = self._generate_change_assessment(significance_counts, total_changes)
            
            return {
                'old_document_id': old_doc_id,
                'new_document_id': new_doc_id,
                'total_changes': total_changes,
                'critical_changes': significance_counts[SignificanceLevel.CRITICAL],
                'high_significance_changes': significance_counts[SignificanceLevel.HIGH],
                'medium_significance_changes': significance_counts[SignificanceLevel.MEDIUM],
                'low_significance_changes': significance_counts[SignificanceLevel.LOW],
                'balance_sheet_changes': category_counts[ChangeCategory.BALANCE_SHEET],
                'income_statement_changes': category_counts[ChangeCategory.INCOME_STATEMENT],
                'cash_flow_changes': category_counts[ChangeCategory.CASH_FLOW],
                'metadata_changes': category_counts[ChangeCategory.METADATA],
                'major_changes_summary': major_changes[:5],  # Top 5 major changes
                'analyst_attention_items': attention_items[:10],  # Top 10 attention items
                'overall_change_magnitude': overall_magnitude,
                'change_assessment': assessment
            }
        
        return generate_comparison_summary
    
    async def _compare_balance_sheet(
        self,
        old_balance_sheet: Dict[str, Any],
        new_balance_sheet: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Compare balance sheet line items"""
        changes = []
        
        # Key balance sheet items to compare
        balance_sheet_items = [
            'cash_and_cash_equivalents',
            'accounts_receivable_net',
            'inventory_total',
            'total_current_assets',
            'property_plant_equipment_net',
            'total_assets',
            'accounts_payable',
            'total_current_liabilities',
            'long_term_debt',
            'total_liabilities',
            'total_stockholders_equity'
        ]
        
        for item_name in balance_sheet_items:
            old_item = old_balance_sheet.get(item_name)
            new_item = new_balance_sheet.get(item_name)
            
            change = self._compare_line_item(
                item_name,
                old_item,
                new_item,
                ChangeCategory.BALANCE_SHEET
            )
            
            if change:
                changes.append(change)
        
        return changes
    
    async def _compare_income_statement(
        self,
        old_income: Dict[str, Any],
        new_income: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Compare income statement line items"""
        changes = []
        
        # Key income statement items to compare
        income_items = [
            'total_revenue',
            'cost_of_revenue',
            'gross_profit',
            'operating_expenses',
            'operating_income',
            'net_income',
            'earnings_per_share_basic',
            'earnings_per_share_diluted'
        ]
        
        for item_name in income_items:
            old_item = old_income.get(item_name)
            new_item = new_income.get(item_name)
            
            change = self._compare_line_item(
                item_name,
                old_item,
                new_item,
                ChangeCategory.INCOME_STATEMENT
            )
            
            if change:
                changes.append(change)
        
        return changes
    
    async def _compare_cash_flow(
        self,
        old_cash_flow: Dict[str, Any],
        new_cash_flow: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Compare cash flow statement line items"""
        changes = []
        
        # Key cash flow items to compare
        cash_flow_items = [
            'net_cash_from_operating_activities',
            'net_cash_from_investing_activities',
            'net_cash_from_financing_activities',
            'net_change_in_cash',
            'free_cash_flow'
        ]
        
        for item_name in cash_flow_items:
            old_item = old_cash_flow.get(item_name)
            new_item = new_cash_flow.get(item_name)
            
            change = self._compare_line_item(
                item_name,
                old_item,
                new_item,
                ChangeCategory.CASH_FLOW
            )
            
            if change:
                changes.append(change)
        
        return changes
    
    def _compare_line_item(
        self,
        item_name: str,
        old_item: Optional[Dict[str, Any]],
        new_item: Optional[Dict[str, Any]],
        category: ChangeCategory
    ) -> Optional[Dict[str, Any]]:
        """Compare a single line item between periods"""
        
        # Extract current period values
        old_value = self._extract_current_value(old_item)
        new_value = self._extract_current_value(new_item)
        
        # Skip if both values are None or zero
        if old_value is None and new_value is None:
            return None
        
        if old_value == 0 and new_value == 0:
            return None
        
        # Determine change type
        if old_value is None and new_value is not None:
            change_type = ChangeType.ADDITION
            percentage_change = None
            absolute_change = new_value
        elif old_value is not None and new_value is None:
            change_type = ChangeType.DELETION
            percentage_change = None
            absolute_change = -old_value
        elif old_value != new_value:
            change_type = ChangeType.MODIFICATION
            absolute_change = new_value - old_value
            
            # Calculate percentage change
            if old_value != 0:
                percentage_change = (absolute_change / abs(old_value)) * 100
            else:
                percentage_change = None
        else:
            return None  # No change
        
        # Create change description
        description = self._create_change_description(
            item_name, old_value, new_value, change_type, percentage_change
        )
        
        return {
            'line_item_name': item_name.replace('_', ' ').title(),
            'category': category,
            'change_type': change_type,
            'old_value': old_value,
            'new_value': new_value,
            'absolute_change': absolute_change,
            'percentage_change': percentage_change,
            'description': description
        }
    
    def _extract_current_value(self, item: Optional[Dict[str, Any]]) -> Optional[float]:
        """Extract current period value from a line item"""
        if not item:
            return None
        
        current_period = item.get('current_period')
        if not current_period:
            return None
        
        value = current_period.get('value')
        if value is None:
            return None
        
        # Convert Decimal to float for calculations
        if isinstance(value, Decimal):
            return float(value)
        
        return value
    
    def _create_change_description(
        self,
        item_name: str,
        old_value: Optional[float],
        new_value: Optional[float],
        change_type: ChangeType,
        percentage_change: Optional[float]
    ) -> str:
        """Create a human-readable description of the change"""
        
        item_display = item_name.replace('_', ' ').title()
        
        if change_type == ChangeType.ADDITION:
            return f"{item_display} was added with value {new_value:,.0f}"
        elif change_type == ChangeType.DELETION:
            return f"{item_display} was removed (previous value: {old_value:,.0f})"
        elif change_type == ChangeType.MODIFICATION:
            direction = "increased" if new_value > old_value else "decreased"
            
            if percentage_change is not None:
                return f"{item_display} {direction} from {old_value:,.0f} to {new_value:,.0f} ({percentage_change:+.1f}%)"
            else:
                return f"{item_display} {direction} from {old_value:,.0f} to {new_value:,.0f}"
        
        return f"{item_display} changed"
    
    def _get_significance_reasoning(
        self,
        percentage_change: float,
        significance: SignificanceLevel
    ) -> str:
        """Get reasoning for significance level assignment"""
        
        if significance == SignificanceLevel.CRITICAL:
            return f"Change of {percentage_change:.1f}% exceeds critical threshold ({self.config.critical_change_threshold:.1%})"
        elif significance == SignificanceLevel.HIGH:
            return f"Change of {percentage_change:.1f}% exceeds high significance threshold ({self.config.high_change_threshold:.1%})"
        elif significance == SignificanceLevel.MEDIUM:
            return f"Change of {percentage_change:.1f}% exceeds medium significance threshold ({self.config.medium_change_threshold:.1%})"
        elif significance == SignificanceLevel.LOW:
            return f"Change of {percentage_change:.1f}% exceeds low significance threshold ({self.config.low_change_threshold:.1%})"
        else:
            return f"Change of {percentage_change:.1f}% is below significance thresholds"
    
    def _get_metadata_significance(self, field_name: str) -> SignificanceLevel:
        """Determine significance level for metadata changes"""
        
        high_significance_fields = [
            'audit_opinion',
            'restatement_flag',
            'going_concern_flag',
            'material_weakness_flag'
        ]
        
        medium_significance_fields = [
            'filing_type',
            'accounting_standard',
            'audit_firm_name',
            'amendment_flag'
        ]
        
        if field_name in high_significance_fields:
            return SignificanceLevel.HIGH
        elif field_name in medium_significance_fields:
            return SignificanceLevel.MEDIUM
        else:
            return SignificanceLevel.LOW
    
    def _extract_metric_trend(
        self,
        historical_data: List[Dict[str, Any]],
        metric_name: str
    ) -> Optional[List[Tuple[str, float]]]:
        """Extract trend data for a specific metric"""
        trend_data = []
        
        for period_data in historical_data:
            period_id = period_data.get('period', 'Unknown')
            
            # Look for metric in different statement types
            value = None
            for statement_type in ['balance_sheet', 'income_statement', 'cash_flow']:
                statement = period_data.get(statement_type, {})
                item = statement.get(metric_name)
                if item:
                    value = self._extract_current_value(item)
                    break
            
            if value is not None:
                trend_data.append((period_id, value))
        
        return trend_data if len(trend_data) >= self.config.trend_analysis_min_periods else None
    
    def _analyze_metric_trend(
        self,
        metric_name: str,
        trend_data: List[Tuple[str, float]]
    ) -> Dict[str, Any]:
        """Analyze trend for a specific metric"""
        
        periods = [item[0] for item in trend_data]
        values = [item[1] for item in trend_data]
        
        # Calculate trend direction
        if len(values) >= 2:
            recent_change = values[-1] - values[-2]
            overall_change = values[-1] - values[0]
            
            if overall_change > 0:
                trend_direction = "increasing"
            elif overall_change < 0:
                trend_direction = "decreasing"
            else:
                trend_direction = "stable"
        else:
            trend_direction = "insufficient_data"
        
        # Calculate average change rate
        if len(values) >= 2:
            changes = [values[i] - values[i-1] for i in range(1, len(values))]
            avg_change_rate = sum(changes) / len(changes)
        else:
            avg_change_rate = 0
        
        # Calculate volatility (coefficient of variation)
        if len(values) >= 2:
            mean_value = sum(values) / len(values)
            if mean_value != 0:
                variance = sum((v - mean_value) ** 2 for v in values) / len(values)
                std_dev = variance ** 0.5
                volatility_score = std_dev / abs(mean_value)
            else:
                volatility_score = 0
        else:
            volatility_score = 0
        
        # Generate trend description
        trend_description = self._generate_trend_description(
            metric_name, trend_direction, avg_change_rate, volatility_score
        )
        
        return {
            'metric_name': metric_name,
            'periods': periods,
            'values': values,
            'trend_direction': trend_direction,
            'average_change_rate': avg_change_rate,
            'volatility_score': min(volatility_score, 1.0),  # Cap at 1.0
            'trend_description': trend_description
        }
    
    def _generate_trend_description(
        self,
        metric_name: str,
        direction: str,
        avg_change: float,
        volatility: float
    ) -> str:
        """Generate human-readable trend description"""
        
        metric_display = metric_name.replace('_', ' ').title()
        
        if direction == "increasing":
            base = f"{metric_display} shows an increasing trend"
        elif direction == "decreasing":
            base = f"{metric_display} shows a decreasing trend"
        elif direction == "stable":
            base = f"{metric_display} remains relatively stable"
        else:
            base = f"{metric_display} trend analysis inconclusive"
        
        # Add volatility context
        if volatility > 0.3:
            volatility_desc = " with high volatility"
        elif volatility > 0.1:
            volatility_desc = " with moderate volatility"
        else:
            volatility_desc = " with low volatility"
        
        return base + volatility_desc
    
    def _generate_change_assessment(
        self,
        significance_counts: Dict[SignificanceLevel, int],
        total_changes: int
    ) -> str:
        """Generate overall change assessment"""
        
        if total_changes == 0:
            return "No significant changes detected between the compared periods."
        
        critical = significance_counts[SignificanceLevel.CRITICAL]
        high = significance_counts[SignificanceLevel.HIGH]
        
        if critical > 0:
            return f"Critical changes detected requiring immediate analyst attention. {critical} critical and {high} high-significance changes identified."
        elif high > 0:
            return f"Significant changes detected that should be reviewed. {high} high-significance changes identified."
        elif significance_counts[SignificanceLevel.MEDIUM] > 0:
            return f"Moderate changes detected. {significance_counts[SignificanceLevel.MEDIUM]} medium-significance changes worth noting."
        else:
            return f"Minor changes detected. {total_changes} low-significance changes identified."