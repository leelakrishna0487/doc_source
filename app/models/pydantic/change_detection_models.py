"""
DocIQ™ Change Detection Models

Pydantic models for financial document change detection and comparison.
These models structure the output of change detection analysis between
different versions of financial documents.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, date
from decimal import Decimal
from enum import Enum

from .financial_models import FinancialAmount, CurrencyCode, PeriodType, FilingType


class ChangeType(str, Enum):
    """Types of changes detected between documents"""
    ADDITION = "addition"
    MODIFICATION = "modification"
    DELETION = "deletion"
    RECLASSIFICATION = "reclassification"
    NO_CHANGE = "no_change"


class SignificanceLevel(str, Enum):
    """Significance levels for detected changes"""
    CRITICAL = "critical"      # Changes requiring immediate attention
    HIGH = "high"             # Significant changes that should be reviewed
    MEDIUM = "medium"         # Moderate changes worth noting
    LOW = "low"              # Minor changes for completeness
    NEGLIGIBLE = "negligible" # Very small changes, likely rounding


class ChangeCategory(str, Enum):
    """Categories of financial statement changes"""
    BALANCE_SHEET = "balance_sheet"
    INCOME_STATEMENT = "income_statement"
    CASH_FLOW = "cash_flow"
    METADATA = "metadata"
    REGULATORY = "regulatory"
    ACCOUNTING_POLICY = "accounting_policy"
    NOTES = "notes"


class FinancialLineItemChange(BaseModel):
    """Change detected in a specific financial line item"""
    
    # Line item identification
    line_item_name: str = Field(..., description="Name of the financial line item")
    category: ChangeCategory = Field(..., description="Category of financial statement")
    
    # Change details
    change_type: ChangeType = Field(..., description="Type of change detected")
    significance_level: SignificanceLevel = Field(..., description="Significance of the change")
    
    # Values
    old_value: Optional[FinancialAmount] = Field(None, description="Previous value")
    new_value: Optional[FinancialAmount] = Field(None, description="New value")
    absolute_change: Optional[FinancialAmount] = Field(None, description="Absolute change amount")
    percentage_change: Optional[float] = Field(None, description="Percentage change")
    
    # Context
    description: str = Field(..., description="Human-readable description of the change")
    potential_impact: Optional[str] = Field(None, description="Potential business impact")
    requires_attention: bool = Field(default=False, description="Whether change requires analyst attention")
    
    # Source information
    old_document_reference: Optional[str] = Field(None, description="Reference to old document section")
    new_document_reference: Optional[str] = Field(None, description="Reference to new document section")
    
    # Analysis metadata
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0, description="Confidence in change detection")
    detection_method: str = Field(default="automated", description="Method used to detect change")


class MetadataChange(BaseModel):
    """Change detected in document metadata"""
    
    field_name: str = Field(..., description="Name of the metadata field")
    change_type: ChangeType = Field(..., description="Type of change detected")
    old_value: Optional[str] = Field(None, description="Previous value")
    new_value: Optional[str] = Field(None, description="New value")
    description: str = Field(..., description="Description of the metadata change")
    significance_level: SignificanceLevel = Field(default=SignificanceLevel.LOW)


class TrendAnalysis(BaseModel):
    """Trend analysis for a specific metric across multiple periods"""
    
    metric_name: str = Field(..., description="Name of the financial metric")
    category: ChangeCategory = Field(..., description="Category of the metric")
    
    # Trend data
    values: List[FinancialAmount] = Field(..., description="Historical values")
    periods: List[str] = Field(..., description="Period identifiers")
    
    # Trend analysis
    trend_direction: str = Field(..., description="Overall trend direction (increasing, decreasing, stable, volatile)")
    average_change_rate: Optional[float] = Field(None, description="Average period-over-period change rate")
    volatility_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Volatility measure")
    
    # Insights
    trend_description: str = Field(..., description="Human-readable trend description")
    notable_periods: List[str] = Field(default_factory=list, description="Periods with notable changes")
    outliers: List[str] = Field(default_factory=list, description="Periods identified as outliers")


class ComparisonSummary(BaseModel):
    """Summary of comparison between two documents"""
    
    # Document information
    old_document_id: str = Field(..., description="ID of the older document")
    new_document_id: str = Field(..., description="ID of the newer document")
    old_document_period: Optional[str] = Field(None, description="Period of older document")
    new_document_period: Optional[str] = Field(None, description="Period of newer document")
    
    # Comparison metadata
    comparison_timestamp: datetime = Field(default_factory=datetime.utcnow)
    comparison_method: str = Field(default="automated", description="Method used for comparison")
    
    # Summary statistics
    total_changes: int = Field(default=0, description="Total number of changes detected")
    critical_changes: int = Field(default=0, description="Number of critical changes")
    high_significance_changes: int = Field(default=0, description="Number of high significance changes")
    medium_significance_changes: int = Field(default=0, description="Number of medium significance changes")
    low_significance_changes: int = Field(default=0, description="Number of low significance changes")
    
    # Change breakdown by category
    balance_sheet_changes: int = Field(default=0)
    income_statement_changes: int = Field(default=0)
    cash_flow_changes: int = Field(default=0)
    metadata_changes: int = Field(default=0)
    
    # Key insights
    major_changes_summary: List[str] = Field(default_factory=list, description="Summary of major changes")
    analyst_attention_items: List[str] = Field(default_factory=list, description="Items requiring analyst attention")
    
    # Overall assessment
    overall_change_magnitude: SignificanceLevel = Field(default=SignificanceLevel.LOW)
    change_assessment: str = Field(..., description="Overall assessment of changes")


class ChangeDetectionResult(BaseModel):
    """Complete result of change detection analysis"""
    
    # Comparison information
    comparison_summary: ComparisonSummary = Field(..., description="Summary of the comparison")
    
    # Detailed changes
    line_item_changes: List[FinancialLineItemChange] = Field(
        default_factory=list, description="Changes in financial line items"
    )
    metadata_changes: List[MetadataChange] = Field(
        default_factory=list, description="Changes in document metadata"
    )
    
    # Trend analysis (if multiple periods available)
    trend_analyses: List[TrendAnalysis] = Field(
        default_factory=list, description="Trend analysis for key metrics"
    )
    
    # Analysis insights
    key_findings: List[str] = Field(default_factory=list, description="Key findings from the analysis")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations for analysts")
    risk_factors: List[str] = Field(default_factory=list, description="Identified risk factors")
    
    # Quality and confidence
    analysis_confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Overall confidence in analysis")
    data_quality_score: float = Field(default=1.0, ge=0.0, le=1.0, description="Quality of input data")
    
    # Processing metadata
    processing_time_seconds: Optional[float] = Field(None, description="Time taken for analysis")
    model_version: str = Field(default="1.0.0", description="Version of change detection model")
    
    def get_changes_by_significance(self, significance: SignificanceLevel) -> List[FinancialLineItemChange]:
        """Get changes filtered by significance level"""
        return [change for change in self.line_item_changes if change.significance_level == significance]
    
    def get_changes_by_category(self, category: ChangeCategory) -> List[FinancialLineItemChange]:
        """Get changes filtered by category"""
        return [change for change in self.line_item_changes if change.category == category]
    
    def get_critical_changes(self) -> List[FinancialLineItemChange]:
        """Get all critical changes requiring immediate attention"""
        return self.get_changes_by_significance(SignificanceLevel.CRITICAL)
    
    def has_significant_changes(self) -> bool:
        """Check if there are any significant changes (critical or high)"""
        return any(
            change.significance_level in [SignificanceLevel.CRITICAL, SignificanceLevel.HIGH]
            for change in self.line_item_changes
        )
    
    def generate_executive_summary(self) -> str:
        """Generate an executive summary of changes"""
        if not self.line_item_changes:
            return "No significant changes detected between the compared documents."
        
        critical_count = len(self.get_critical_changes())
        high_count = len(self.get_changes_by_significance(SignificanceLevel.HIGH))
        
        summary_parts = []
        
        if critical_count > 0:
            summary_parts.append(f"{critical_count} critical change{'s' if critical_count != 1 else ''}")
        
        if high_count > 0:
            summary_parts.append(f"{high_count} high-significance change{'s' if high_count != 1 else ''}")
        
        if summary_parts:
            summary = f"Detected {' and '.join(summary_parts)} requiring analyst attention. "
        else:
            summary = "Detected moderate to minor changes. "
        
        if self.comparison_summary.major_changes_summary:
            summary += "Key changes include: " + "; ".join(self.comparison_summary.major_changes_summary[:3])
        
        return summary


class ChangeDetectionRequest(BaseModel):
    """Request model for change detection analysis"""
    
    old_document_id: str = Field(..., description="ID of the older document to compare")
    new_document_id: str = Field(..., description="ID of the newer document to compare")
    
    # Analysis options
    include_trend_analysis: bool = Field(default=True, description="Whether to include trend analysis")
    significance_threshold: SignificanceLevel = Field(
        default=SignificanceLevel.LOW, description="Minimum significance level to report"
    )
    change_threshold_percentage: float = Field(
        default=0.05, ge=0.0, le=1.0, description="Minimum percentage change to consider significant"
    )
    
    # Comparison options
    compare_metadata: bool = Field(default=True, description="Whether to compare document metadata")
    compare_line_items: bool = Field(default=True, description="Whether to compare financial line items")
    normalize_currencies: bool = Field(default=True, description="Whether to normalize different currencies")
    
    # Output options
    include_recommendations: bool = Field(default=True, description="Whether to include analyst recommendations")
    max_changes_to_report: Optional[int] = Field(None, gt=0, description="Maximum number of changes to report")


class ChangeDetectionConfig(BaseModel):
    """Configuration for change detection system"""
    
    # Thresholds
    critical_change_threshold: float = Field(default=0.20, description="Threshold for critical changes (20%)")
    high_change_threshold: float = Field(default=0.10, description="Threshold for high significance (10%)")
    medium_change_threshold: float = Field(default=0.05, description="Threshold for medium significance (5%)")
    low_change_threshold: float = Field(default=0.01, description="Threshold for low significance (1%)")
    
    # Analysis settings
    enable_trend_analysis: bool = Field(default=True, description="Enable trend analysis")
    trend_analysis_min_periods: int = Field(default=3, description="Minimum periods for trend analysis")
    outlier_detection_enabled: bool = Field(default=True, description="Enable outlier detection")
    
    # Comparison settings
    currency_normalization: bool = Field(default=True, description="Normalize currencies for comparison")
    scale_normalization: bool = Field(default=True, description="Normalize scales (thousands, millions)")
    rounding_tolerance: float = Field(default=0.001, description="Tolerance for rounding differences")
    
    # Output settings
    max_changes_per_category: int = Field(default=50, description="Maximum changes to report per category")
    include_negligible_changes: bool = Field(default=False, description="Include negligible changes in output")
    generate_visualizations: bool = Field(default=True, description="Generate change visualization data")