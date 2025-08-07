# Configuration Generation Agents using Pydantic AI
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from datetime import datetime

from app.tools.task_analysis_tool import TaskAnalysisTool, TaskComplexityAnalysis
from app.tools.domain_validation_tool import DomainValidationTool, DomainValidationResult
from app.tools.schema_generation_tool import SchemaGenerationTool, FieldValidationResult
from app.tools.config_assessment_tool import ConfigAssessmentTool, QualityAssessment


# Response Models
class TaskAnalysisResponse(BaseModel):
    """Response from task analysis agent"""
    task_type: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    keywords: List[str]
    priority_keywords: List[str]
    target_domains: List[str]
    url_patterns: List[str]
    content_types: List[str]
    crawl_strategy: str
    crawl_depth: int
    complexity_analysis: TaskComplexityAnalysis
    reasoning: str


class SchemaGenerationResponse(BaseModel):
    """Response from schema generation agent"""
    format: str = "json"
    fields: List[Dict[str, Any]]
    validation_results: List[FieldValidationResult]
    examples: Dict[str, List[str]]
    reasoning: str


class ConfigurationResponse(BaseModel):
    """Final configuration response"""
    task_analysis: TaskAnalysisResponse
    output_schema: SchemaGenerationResponse
    quality_assessment: QualityAssessment
    crawl_config: Dict[str, Any]
    user_instructions: str
    generated_at: datetime = Field(default_factory=datetime.now)


# Agent Context
class ConfigGenerationContext(BaseModel):
    """Context for configuration generation agents"""
    task_patterns: Dict[str, Dict[str, Any]]
    domain_blocklist: List[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True


# Task Analysis Agent
task_analysis_agent = Agent(
    'openai:gpt-4o-mini',
    result_type=TaskAnalysisResponse,
    system_prompt="""You are a task analysis specialist for web crawling configurations.

Your role is to analyze user task descriptions and determine:
1. The type of task (financial_reports, executive_contacts, product_information, etc.)
2. Confidence level in your analysis
3. Relevant keywords and priority keywords
4. Target domains and URL patterns
5. Appropriate crawling strategy and depth

Be specific and actionable in your analysis. Focus on extracting concrete, crawlable information."""
)


@task_analysis_agent.tool
async def analyze_task_complexity(ctx: RunContext[ConfigGenerationContext], task_description: str) -> TaskComplexityAnalysis:
    """Analyze the complexity of the crawling task"""
    tool = TaskAnalysisTool(ctx.deps.task_patterns)
    return tool.analyze_task_complexity(task_description)


@task_analysis_agent.tool
async def validate_domains(ctx: RunContext[ConfigGenerationContext], domains: List[str]) -> List[DomainValidationResult]:
    """Validate domains for crawling suitability"""
    tool = DomainValidationTool(ctx.deps.domain_blocklist)
    results = []
    for domain in domains:
        result = await tool.check_domain_accessibility(domain)
        results.append(result)
    return results


# Schema Generation Agent
schema_generation_agent = Agent(
    'openai:gpt-4o-mini',
    result_type=SchemaGenerationResponse,
    system_prompt="""You are a schema generation specialist for data extraction.

Your role is to create output schemas based on task analysis that define:
1. Field names (snake_case, descriptive)
2. Field types (string, number, boolean, array)
3. Field descriptions
4. Required vs optional fields
5. Example values for each field

Focus on creating schemas that will extract meaningful, structured data from web content."""
)


@schema_generation_agent.tool
async def validate_field_names(ctx: RunContext[ConfigGenerationContext], field_names: List[str]) -> List[FieldValidationResult]:
    """Validate field names for schema generation"""
    tool = SchemaGenerationTool()
    results = []
    for field_name in field_names:
        result = tool.validate_field_name(field_name)
        results.append(result)
    return results


@schema_generation_agent.tool
async def get_field_examples(
    ctx: RunContext[ConfigGenerationContext], 
    field_name: str, 
    field_type: str, 
    task_type: str
) -> List[str]:
    """Get contextually appropriate examples for a field"""
    tool = SchemaGenerationTool()
    return tool.get_field_examples_by_type(field_name, field_type, task_type)


# Configuration Orchestrator Agent
config_orchestrator_agent = Agent(
    'openai:gpt-4o-mini',
    result_type=ConfigurationResponse,
    system_prompt="""You are a configuration orchestrator that combines task analysis and schema generation into complete crawling configurations.

Your role is to:
1. Coordinate between task analysis and schema generation
2. Assess overall configuration quality
3. Generate technical crawling configurations
4. Provide comprehensive user instructions
5. Ensure all components work together effectively

Focus on creating production-ready configurations that users can immediately deploy."""
)


@config_orchestrator_agent.tool
async def assess_configuration_quality(
    ctx: RunContext[ConfigGenerationContext],
    task_analysis: Dict[str, Any],
    output_schema: Dict[str, Any]
) -> QualityAssessment:
    """Assess the quality of the generated configuration"""
    tool = ConfigAssessmentTool()
    return tool.assess_configuration_quality(task_analysis, output_schema)


@config_orchestrator_agent.tool
async def generate_crawl_config(
    ctx: RunContext[ConfigGenerationContext],
    task_analysis: Dict[str, Any],
    output_schema: Dict[str, Any]
) -> Dict[str, Any]:
    """Generate technical crawling configuration"""
    tool = ConfigAssessmentTool()
    return tool.generate_crawl_config(task_analysis, output_schema)


@config_orchestrator_agent.tool
async def generate_user_instructions(
    ctx: RunContext[ConfigGenerationContext],
    task_analysis: Dict[str, Any],
    output_schema: Dict[str, Any],
    quality_assessment: QualityAssessment
) -> str:
    """Generate comprehensive user instructions"""
    tool = ConfigAssessmentTool()
    return tool.generate_user_instructions(task_analysis, output_schema, quality_assessment)


# Agent Factory
class ConfigGenerationAgents:
    """Factory for configuration generation agents"""
    
    def __init__(self, task_patterns: Dict[str, Dict[str, Any]], domain_blocklist: List[str] = None):
        self.context = ConfigGenerationContext(
            task_patterns=task_patterns,
            domain_blocklist=domain_blocklist or []
        )
    
    async def analyze_task(self, task_description: str, user_feedback: str = "") -> TaskAnalysisResponse:
        """Run task analysis"""
        prompt = f"""Analyze this crawling task:

Task Description: {task_description}

{f"Additional Context: {user_feedback}" if user_feedback else ""}

Provide a comprehensive analysis including task type, keywords, domains, and crawling strategy."""
        
        result = await task_analysis_agent.run(prompt, deps=self.context)
        return result.data
    
    async def generate_schema(self, task_analysis: TaskAnalysisResponse, user_feedback: str = "") -> SchemaGenerationResponse:
        """Generate output schema based on task analysis"""
        prompt = f"""Generate an output schema for this task:

Task Type: {task_analysis.task_type}
Keywords: {', '.join(task_analysis.keywords)}
Priority Keywords: {', '.join(task_analysis.priority_keywords)}

{f"User Requirements: {user_feedback}" if user_feedback else ""}

Create a comprehensive schema with appropriate fields, types, and examples."""
        
        result = await schema_generation_agent.run(prompt, deps=self.context)
        return result.data
    
    async def orchestrate_configuration(
        self, 
        task_description: str, 
        user_feedback: str = ""
    ) -> ConfigurationResponse:
        """Orchestrate complete configuration generation"""
        prompt = f"""Generate a complete crawling configuration:

Task Description: {task_description}

{f"User Feedback: {user_feedback}" if user_feedback else ""}

Coordinate task analysis, schema generation, quality assessment, and final configuration."""
        
        result = await config_orchestrator_agent.run(prompt, deps=self.context)
        return result.data