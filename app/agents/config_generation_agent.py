# Configuration Generation Agents using Pydantic AI
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from typing import List, Optional, Dict, Any
from datetime import datetime
import os

from app.models.pydantic.crawl_models import CrawlConfig, CrawlStrategy, OutputFormat
from app.tools.config_generation_tools import (
    ConfigGenerationDependencies,
    DomainValidationResult,
    SimilarTaskSuggestion,
    TaskComplexityAnalysis,
    FieldValidationResult,
    ConfigQualityAssessment,
    check_domain_accessibility,
    suggest_similar_patterns,
    analyze_task_complexity,
    get_field_examples_by_type,
    validate_field_name,
    assess_configuration_quality,
    generate_user_instructions
)


# Enhanced Pydantic models for structured agent responses
class TaskAnalysisResult(BaseModel):
    """Structured result from task analysis agent"""
    task_type: str = Field(description="Type of crawling task (e.g., 'executive_contacts', 'financial_reports')")
    target_domains: List[str] = Field(description="Inferred target domains for crawling")
    crawl_depth: int = Field(description="Recommended crawling depth", ge=1, le=5)
    url_patterns: List[str] = Field(description="URL patterns to include in crawling")
    keywords: List[str] = Field(description="Relevant keywords for content filtering")
    priority_keywords: List[str] = Field(description="High-priority keywords for ranking")
    content_types: List[str] = Field(description="Relevant content types to process")
    crawl_strategy: CrawlStrategy = Field(description="Recommended crawling strategy")
    confidence_score: float = Field(description="Confidence in analysis (0.0-1.0)", ge=0.0, le=1.0)
    reasoning: str = Field(description="Explanation of analysis decisions")


class OutputFieldDefinition(BaseModel):
    """Definition of an output field for structured extraction"""
    name: str = Field(description="Field name in snake_case")
    field_type: str = Field(description="Data type (string, number, boolean, array, object)")
    description: str = Field(description="Human-readable field description")
    required: bool = Field(default=False, description="Whether field is required")
    example_values: List[str] = Field(default_factory=list, description="Example values for this field")
    validation_pattern: Optional[str] = Field(default=None, description="Regex pattern for validation")


class GeneratedOutputSchema(BaseModel):
    """Generated output schema for structured extraction"""
    schema_name: str = Field(description="Descriptive name for the schema")
    description: str = Field(description="Purpose and scope of this schema")
    format: OutputFormat = Field(description="Output format (json, csv, table)")
    fields: List[OutputFieldDefinition] = Field(description="List of field definitions")
    metadata_fields: List[str] = Field(
        default=["source_url", "extracted_date", "crawl_session_id"],
        description="Standard metadata fields to include"
    )


class ConfigurationRecommendation(BaseModel):
    """Complete configuration recommendation from orchestrator agent"""
    task_analysis: TaskAnalysisResult
    output_schema: GeneratedOutputSchema
    crawl_config: Dict[str, Any]  # Serialized CrawlConfig
    instructions: str = Field(description="User instructions and guidance")
    confidence_assessment: str = Field(description="Overall confidence assessment")
    next_steps: List[str] = Field(description="Recommended next steps for user")


class DomainValidationResult(BaseModel):
    """Result from domain validation tool"""
    domain: str
    is_accessible: bool
    robots_txt_allows: bool
    estimated_pages: Optional[int] = None
    notes: str = Field(default="", description="Additional notes about domain")


class SimilarTaskSuggestion(BaseModel):
    """Suggestion for similar task patterns"""
    pattern_name: str
    similarity_score: float = Field(ge=0.0, le=1.0)
    description: str
    suggested_modifications: List[str] = Field(default_factory=list)


# Dependencies are now imported from tools


# Task Analysis Agent
task_analysis_agent = Agent(
    model=os.getenv('TASK_ANALYSIS_MODEL', 'openai:gpt-4o'),
    deps_type=ConfigGenerationDependencies,
    result_type=TaskAnalysisResult,
    system_prompt=(
        'You are an expert web crawling configuration analyst with deep knowledge of '
        'web scraping, data extraction, and crawling strategies. Analyze natural language '
        'task descriptions and infer optimal crawling parameters including domains, depth, '
        'strategy, keywords, and content types. Provide detailed reasoning for your decisions '
        'and high confidence scores for clear, well-defined tasks.'
    ),
)


@task_analysis_agent.system_prompt
async def add_task_patterns_context(ctx: RunContext[ConfigGenerationDependencies]) -> str:
    """Add context about known task patterns"""
    patterns = list(ctx.deps.task_patterns.keys())
    pattern_descriptions = []
    
    for pattern_name, pattern_info in ctx.deps.task_patterns.items():
        keywords = ', '.join(pattern_info.get('keywords', [])[:3])
        pattern_descriptions.append(f"- {pattern_name}: {keywords}")
    
    return f"""
Known task patterns for reference:
{chr(10).join(pattern_descriptions)}

Use these patterns to inform your analysis, but don't be limited by them.
Consider the specific requirements of the user's task description.
"""


# Register tools with agents
task_analysis_agent.tool(check_domain_accessibility)


task_analysis_agent.tool(suggest_similar_patterns)


task_analysis_agent.tool(analyze_task_complexity)


# Schema Generation Agent
schema_generation_agent = Agent(
    model=os.getenv('SCHEMA_GENERATION_MODEL', 'openai:gpt-4o'),
    deps_type=ConfigGenerationDependencies,
    result_type=GeneratedOutputSchema,
    system_prompt=(
        'You are an expert at designing data extraction schemas for web crawling. '
        'Create comprehensive, well-structured output schemas with appropriate field types, '
        'validation rules, and metadata. Consider the specific domain and data types being '
        'extracted. Include proper field naming, type safety, and example values.'
    ),
)


schema_generation_agent.tool(get_field_examples_by_type)


schema_generation_agent.tool(validate_field_name)


# Configuration Orchestrator Agent
config_orchestrator_agent = Agent(
    model=os.getenv('CONFIG_ORCHESTRATOR_MODEL', 'openai:gpt-4o'),
    deps_type=ConfigGenerationDependencies,
    result_type=ConfigurationRecommendation,
    system_prompt=(
        'You are a master configuration orchestrator for web crawling systems. '
        'Combine task analysis and schema generation into complete, actionable '
        'crawling configurations. Provide clear instructions, assess overall confidence, '
        'and recommend next steps for users. Consider technical constraints, '
        'performance implications, and user experience.'
    ),
)


@config_orchestrator_agent.tool
async def generate_crawl_config(
    ctx: RunContext[ConfigGenerationDependencies],
    task_analysis: TaskAnalysisResult,
    output_schema: GeneratedOutputSchema
) -> Dict[str, Any]:
    """Generate technical crawling configuration from analysis and schema."""
    
    # Convert URL patterns to safe regex patterns
    safe_url_patterns = []
    for pattern in task_analysis.url_patterns:
        if '*' in pattern:
            # Convert wildcard patterns to regex
            safe_pattern = re.escape(pattern).replace(r'\*', '.*')
            safe_url_patterns.append(safe_pattern)
        else:
            safe_url_patterns.append(pattern)
    
    # Create content filters
    content_filters = {
        "url_include_patterns": safe_url_patterns,
        "url_exclude_patterns": [],
        "content_types": task_analysis.content_types,
        "keywords": task_analysis.keywords,
        "priority_keywords": task_analysis.priority_keywords,
        "max_file_size_mb": 10.0
    }
    
    # Determine max URLs based on task complexity
    max_urls = 1000
    if task_analysis.task_type == "financial_reports":
        max_urls = 500  # Financial reports are typically fewer but more valuable
    elif task_analysis.task_type == "executive_contacts":
        max_urls = 200  # Contact info is usually on specific pages
    elif task_analysis.crawl_depth > 3:
        max_urls = 2000  # Deep crawling may need more URLs
    
    crawl_config = {
        "url_patterns": safe_url_patterns or ["*"],
        "depth": task_analysis.crawl_depth,
        "max_urls": max_urls,
        "crawl_strategy": task_analysis.crawl_strategy.value,
        "content_filters": content_filters,
        "extraction_config": {
            "extract_text": True,
            "extract_metadata": True,
            "extract_links": True,
            "output_format": output_schema.format.value
        },
        "timeout_seconds": 3600,
        "target_domains": task_analysis.target_domains
    }
    
    return crawl_config


@config_orchestrator_agent.tool
async def assess_configuration_quality(
    ctx: RunContext[ConfigGenerationDependencies],
    task_analysis: TaskAnalysisResult,
    output_schema: GeneratedOutputSchema
) -> Dict[str, Any]:
    """Assess the overall quality and completeness of the configuration."""
    
    quality_score = 0
    max_score = 10
    issues = []
    strengths = []
    
    # Task analysis quality (0-4 points)
    if task_analysis.confidence_score >= 0.8:
        quality_score += 2
        strengths.append("High confidence task analysis")
    elif task_analysis.confidence_score >= 0.6:
        quality_score += 1
        strengths.append("Moderate confidence task analysis")
    else:
        issues.append("Low confidence in task analysis - may need clarification")
    
    if len(task_analysis.target_domains) > 0:
        quality_score += 1
        strengths.append("Specific target domains identified")
    else:
        issues.append("No specific domains identified - may be too generic")
    
    if len(task_analysis.priority_keywords) >= 2:
        quality_score += 1
        strengths.append("Good keyword prioritization")
    else:
        issues.append("Limited keyword prioritization")
    
    # Schema quality (0-4 points)
    required_fields = sum(1 for field in output_schema.fields if field.required)
    if required_fields >= 2:
        quality_score += 2
        strengths.append("Well-defined required fields")
    elif required_fields >= 1:
        quality_score += 1
    else:
        issues.append("No required fields defined - output may be inconsistent")
    
    if len(output_schema.fields) >= 5:
        quality_score += 1
        strengths.append("Comprehensive field coverage")
    elif len(output_schema.fields) >= 3:
        quality_score += 0.5
    else:
        issues.append("Limited field coverage")
    
    # Metadata and tracking (0-2 points)
    if "source_url" in output_schema.metadata_fields:
        quality_score += 1
        strengths.append("Source tracking included")
    
    if "extracted_date" in output_schema.metadata_fields:
        quality_score += 1
        strengths.append("Temporal tracking included")
    
    return {
        "quality_score": quality_score,
        "max_score": max_score,
        "quality_percentage": (quality_score / max_score) * 100,
        "issues": issues,
        "strengths": strengths,
        "overall_assessment": (
            "Excellent" if quality_score >= 8 else
            "Good" if quality_score >= 6 else
            "Fair" if quality_score >= 4 else
            "Needs Improvement"
        )
    }


@config_orchestrator_agent.tool
async def generate_user_instructions(
    ctx: RunContext[ConfigGenerationDependencies],
    task_analysis: TaskAnalysisResult,
    output_schema: GeneratedOutputSchema,
    quality_assessment: Dict[str, Any]
) -> str:
    """Generate comprehensive user instructions."""
    
    instructions = f"""# Configuration Instructions

## Generated Configuration Summary
- **Task Type**: {task_analysis.task_type}
- **Confidence**: {task_analysis.confidence_score:.1%}
- **Quality Assessment**: {quality_assessment['overall_assessment']} ({quality_assessment['quality_percentage']:.0f}%)
- **Crawling Strategy**: {task_analysis.crawl_strategy.value}
- **Recommended Depth**: {task_analysis.crawl_depth}
- **Output Fields**: {len(output_schema.fields)} fields defined

## Configuration Strengths
{chr(10).join(f"✅ {strength}" for strength in quality_assessment['strengths'])}

## Areas for Review
{chr(10).join(f"⚠️ {issue}" for issue in quality_assessment['issues'])}

## Next Steps

### 1. Add Target URLs
Add specific URLs to crawl:
```json
"target_urls": [
    "https://example.com/start-page",
    "https://another-site.com/relevant-section"
]
```

### 2. Review Configuration
- **Target Domains**: {', '.join(task_analysis.target_domains) if task_analysis.target_domains else 'None specified - add specific domains'}
- **URL Patterns**: {', '.join(task_analysis.url_patterns) if task_analysis.url_patterns else 'Generic patterns - consider more specific paths'}
- **Keywords**: Focus on {', '.join(task_analysis.priority_keywords[:3])}

### 3. Test Configuration
Before running full crawl:
1. Set max_urls to 10 for testing
2. Test with 1-2 representative URLs
3. Verify extracted data quality
4. Adjust patterns and keywords as needed

### 4. Monitor and Refine
- Check extraction accuracy
- Monitor crawling performance
- Adjust depth if needed (current: {task_analysis.crawl_depth})
- Refine keywords based on results

## Output Schema Details
The generated schema will extract:
{chr(10).join(f"- **{field.name}** ({field.field_type}): {field.description}" for field in output_schema.fields)}

## Performance Expectations
- **Estimated Pages**: Based on depth {task_analysis.crawl_depth} and domains
- **Processing Time**: Depends on content complexity and network speed
- **Success Rate**: Higher with specific domains and patterns

## Troubleshooting
- **Too few results**: Increase depth, reduce keyword filtering
- **Too many irrelevant results**: Add exclude patterns, refine keywords
- **Poor extraction quality**: Adjust output schema, add field examples
- **Slow performance**: Reduce max_urls, optimize patterns

## Support
For additional help:
1. Review generated configuration file
2. Test with sample URLs
3. Adjust based on initial results
4. Contact support if issues persist
"""
    
    return instructions.strip()


# Main Configuration Generation Service
class PydanticAIConfigGenerator:
    """Enhanced configuration generator using Pydantic AI agents"""
    
    def __init__(self):
        self.task_patterns = {
            "executive_contacts": {
                "description": "Extract executive and leadership contact information",
                "keywords": ["executive", "ceo", "cfo", "president", "director", "contact", "leadership", "management"],
                "domains": ["fortune.com", "forbes.com", "bloomberg.com"],
                "strategy": CrawlStrategy.BEST_FIRST,
                "depth": 3
            },
            "financial_reports": {
                "description": "Extract financial data from quarterly and annual reports",
                "keywords": ["financial", "earnings", "revenue", "quarterly", "annual", "10-k", "10-q", "cash flow", "income"],
                "domains": ["sec.gov", "edgar.sec.gov", "investor.com"],
                "strategy": CrawlStrategy.BREADTH_FIRST,
                "depth": 2
            },
            "product_information": {
                "description": "Gather product specifications, pricing, and features",
                "keywords": ["product", "specification", "price", "features", "catalog", "shop"],
                "domains": [],
                "strategy": CrawlStrategy.BEST_FIRST,
                "depth": 2
            },
            "news_articles": {
                "description": "Collect news articles and press releases",
                "keywords": ["news", "article", "press", "release", "announcement", "media"],
                "domains": ["reuters.com", "bloomberg.com", "wsj.com"],
                "strategy": CrawlStrategy.BREADTH_FIRST,
                "depth": 2
            },
            "research_papers": {
                "description": "Find academic research papers and technical documentation",
                "keywords": ["research", "paper", "study", "academic", "journal", "publication"],
                "domains": ["arxiv.org", "scholar.google.com", "pubmed.ncbi.nlm.nih.gov"],
                "strategy": CrawlStrategy.DEPTH_FIRST,
                "depth": 3
            }
        }
        
        self.dependencies = ConfigGenerationDependencies(
            task_patterns=self.task_patterns,
            confidence_threshold=0.5
        )
    
    async def generate_configuration(self, task_description: str) -> ConfigurationRecommendation:
        """Generate complete configuration using Pydantic AI agents"""
        
        # Step 1: Analyze the task
        print("🔍 Analyzing task with Pydantic AI...")
        task_result = await task_analysis_agent.run(
            f"Analyze this web crawling task and provide detailed recommendations: '{task_description}'",
            deps=self.dependencies
        )
        task_analysis = task_result.data
        
        # Step 2: Generate output schema
        print("📋 Generating output schema...")
        schema_prompt = f"""
        Based on this task analysis, create a comprehensive output schema:
        
        Task: {task_description}
        Task Type: {task_analysis.task_type}
        Keywords: {', '.join(task_analysis.keywords)}
        Priority Keywords: {', '.join(task_analysis.priority_keywords)}
        
        Create appropriate fields for extracting structured data from this type of content.
        Include proper field types, validation, and example values.
        """
        
        schema_result = await schema_generation_agent.run(schema_prompt, deps=self.dependencies)
        output_schema = schema_result.data
        
        # Step 3: Orchestrate complete configuration
        print("⚙️ Orchestrating complete configuration...")
        orchestrator_prompt = f"""
        Create a complete crawling configuration recommendation based on:
        
        Task Description: {task_description}
        Task Analysis: {task_analysis.model_dump_json()}
        Output Schema: {output_schema.model_dump_json()}
        
        Provide comprehensive configuration with instructions and next steps.
        """
        
        config_result = await config_orchestrator_agent.run(orchestrator_prompt, deps=self.dependencies)
        return config_result.data
    
    async def refine_configuration(
        self, 
        current_config: ConfigurationRecommendation, 
        feedback: str
    ) -> ConfigurationRecommendation:
        """Refine configuration based on user feedback"""
        
        refinement_prompt = f"""
        Refine this crawling configuration based on user feedback:
        
        Current Configuration: {current_config.model_dump_json()}
        User Feedback: {feedback}
        
        Update the configuration to address the feedback while maintaining quality and completeness.
        """
        
        refined_result = await config_orchestrator_agent.run(refinement_prompt, deps=self.dependencies)
        return refined_result.data
    
    async def handle_sample_task(self, sample_task_name: str) -> ConfigurationRecommendation:
        """Handle predefined sample tasks with optimized configurations"""
        
        if sample_task_name not in self.task_patterns:
            available_tasks = list(self.task_patterns.keys())
            raise ValueError(f"Unknown sample task: {sample_task_name}. Available: {available_tasks}")
        
        pattern = self.task_patterns[sample_task_name]
        task_description = f"{pattern['description']} - optimized sample configuration"
        
        return await self.generate_configuration(task_description)