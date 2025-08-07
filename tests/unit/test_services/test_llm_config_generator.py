# Tests for LLM Configuration Generator Service - Clean Architecture
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import json
from datetime import datetime

from app.services.llm_config_generator import (
    LLMConfigGenerator,
    TaskAnalysisResult,
    OutputFieldDefinition,
    GeneratedOutputSchema,
    GeneratedConfig
)
from app.services.config_generation_service import ConfigGenerationResult
from app.config.llm_config import LLMConfig, LLMProvider
from app.models.pydantic.config_models import (
    TaskType,
    CrawlStrategy,
    FieldType,
    CompleteConfiguration
)


class TestLLMConfigGenerator:
    """Test suite for LLMConfigGenerator with clean architecture"""
    
    @pytest.fixture
    def generator(self):
        """Create a test generator instance"""
        return LLMConfigGenerator()
    
    @pytest.fixture
    def sample_complete_config(self):
        """Create a sample complete configuration for testing"""
        mock_config = MagicMock()
        
        # Mock task analysis
        mock_config.task_analysis.task_type = TaskType.FINANCIAL_REPORTS
        mock_config.task_analysis.confidence_score = 0.85
        mock_config.task_analysis.keywords = ["financial", "earnings", "quarterly"]
        mock_config.task_analysis.priority_keywords = ["financial", "earnings"]
        mock_config.task_analysis.target_domains = ["sec.gov", "investor.ibm.com"]
        mock_config.task_analysis.url_patterns = ["/investor*", "/earnings*"]
        mock_config.task_analysis.content_types = ["text/html", "application/pdf"]
        mock_config.task_analysis.crawl_strategy = CrawlStrategy.BREADTH_FIRST
        mock_config.task_analysis.crawl_depth = 2
        mock_config.task_analysis.reasoning = "Financial task analysis"
        mock_config.task_analysis.complexity_score = 3
        mock_config.task_analysis.estimated_time_minutes = 30
        
        # Mock output schema
        mock_field = MagicMock()
        mock_field.name = "company_name"
        mock_field.field_type = FieldType.STRING
        mock_field.description = "Company name"
        mock_field.required = True
        mock_field.examples = ["IBM Corporation", "Apple Inc."]
        
        mock_config.output_schema.format = "json"
        mock_config.output_schema.fields = [mock_field]
        mock_config.output_schema.reasoning = "Schema for financial data"
        
        # Mock crawl config
        mock_config.crawl_config.url_patterns = ["/investor*"]
        mock_config.crawl_config.depth = 2
        mock_config.crawl_config.max_urls = 1000
        mock_config.crawl_config.crawl_strategy = CrawlStrategy.BREADTH_FIRST
        mock_config.crawl_config.content_filters.url_include_patterns = ["/investor*"]
        mock_config.crawl_config.content_filters.url_exclude_patterns = []
        mock_config.crawl_config.content_filters.content_types = ["text/html"]
        mock_config.crawl_config.content_filters.keywords = ["financial"]
        mock_config.crawl_config.content_filters.priority_keywords = ["earnings"]
        mock_config.crawl_config.content_filters.max_file_size_mb = 10.0
        mock_config.crawl_config.extraction_config.extract_text = True
        mock_config.crawl_config.extraction_config.extract_metadata = True
        mock_config.crawl_config.extraction_config.extract_links = True
        mock_config.crawl_config.extraction_config.output_format = "json"
        mock_config.crawl_config.timeout_seconds = 3600
        mock_config.crawl_config.target_domains = ["sec.gov"]
        mock_config.crawl_config.target_urls = None
        
        # Mock quality assessment
        mock_config.quality_assessment.quality_score = 8.5
        mock_config.quality_assessment.quality_percentage = 85.0
        mock_config.quality_assessment.quality_level.value = "Good"
        mock_config.quality_assessment.issues = []
        mock_config.quality_assessment.strengths = ["High confidence analysis"]
        mock_config.quality_assessment.overall_assessment = "Good configuration"
        
        # Mock other fields
        mock_config.user_instructions = "Configuration instructions"
        mock_config.generated_at = datetime.now()
        mock_config.version = "1.0"
        
        return mock_config
    
    @pytest.mark.asyncio
    async def test_generate_from_description_success(self, generator, sample_complete_config):
        """Test successful configuration generation from description"""
        task_description = "Extract financial reports from IBM's investor relations pages"
        
        # Mock the config service
        with patch.object(generator.config_service, 'generate_configuration') as mock_generate:
            mock_result = ConfigGenerationResult(
                success=True,
                configuration=sample_complete_config,
                processing_time_seconds=2.5
            )
            mock_generate.return_value = mock_result
            
            result = await generator.generate_from_description(task_description)
            
            # Assertions
            assert isinstance(result, dict)
            assert "task_analysis" in result
            assert "output_schema" in result
            assert "crawl_config" in result
            assert "quality_assessment" in result
            assert "user_instructions" in result
            assert "config_file_content" in result
            
            # Check task analysis conversion
            task_analysis = result["task_analysis"]
            assert task_analysis["task_type"] == "financial_reports"
            assert task_analysis["confidence_score"] == 0.85
            assert "financial" in task_analysis["keywords"]
            
            # Check crawl config conversion
            crawl_config = result["crawl_config"]
            assert crawl_config["depth"] == 2
            assert crawl_config["max_urls"] == 1000
            assert "/investor*" in crawl_config["url_patterns"]
    
    @pytest.mark.asyncio
    async def test_generate_from_description_with_params(self, generator, sample_complete_config):
        """Test configuration generation with additional parameters"""
        task_description = "Extract financial data"
        user_feedback = "Focus on quarterly reports"
        target_urls = ["https://ibm.com/investor"]
        max_urls = 500
        
        with patch.object(generator.config_service, 'generate_configuration') as mock_generate:
            mock_result = ConfigGenerationResult(
                success=True,
                configuration=sample_complete_config,
                processing_time_seconds=1.8
            )
            mock_generate.return_value = mock_result
            
            result = await generator.generate_from_description(
                task_description=task_description,
                user_feedback=user_feedback,
                target_urls=target_urls,
                max_urls=max_urls
            )
            
            # Verify the service was called with correct parameters
            call_args = mock_generate.call_args[0][0]  # First positional argument (request)
            assert call_args.task_description == task_description
            assert call_args.user_feedback == user_feedback
            assert call_args.target_urls == target_urls
            assert call_args.max_urls == max_urls
            
            assert isinstance(result, dict)
    
    @pytest.mark.asyncio
    async def test_generate_from_description_error(self, generator):
        """Test error handling in configuration generation"""
        task_description = "Invalid task description"
        
        with patch.object(generator.config_service, 'generate_configuration') as mock_generate:
            mock_result = ConfigGenerationResult(
                success=False,
                error_message="Configuration generation failed",
                processing_time_seconds=0.5
            )
            mock_generate.return_value = mock_result
            
            with pytest.raises(Exception) as exc_info:
                await generator.generate_from_description(task_description)
            
            assert "Configuration generation failed" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_analyze_task_only(self, generator):
        """Test task analysis without full configuration"""
        task_description = "Extract executive contacts from Fortune 500 companies"
        
        # Mock task analysis result
        mock_analysis = MagicMock()
        mock_analysis.task_type = TaskType.EXECUTIVE_CONTACTS
        mock_analysis.confidence_score = 0.9
        mock_analysis.keywords = ["executive", "contact", "ceo"]
        mock_analysis.priority_keywords = ["executive", "ceo"]
        mock_analysis.target_domains = ["fortune500.com"]
        mock_analysis.url_patterns = ["/executives*"]
        mock_analysis.content_types = ["text/html"]
        mock_analysis.crawl_strategy = CrawlStrategy.BEST_FIRST
        mock_analysis.crawl_depth = 3
        mock_analysis.reasoning = "Executive contact analysis"
        mock_analysis.complexity_score = 2
        mock_analysis.estimated_time_minutes = 20
        
        with patch.object(generator.config_service, 'analyze_task_only') as mock_analyze:
            mock_analyze.return_value = mock_analysis
            
            result = await generator.analyze_task_only(task_description)
            
            # Assertions
            assert isinstance(result, dict)
            assert result["task_type"] == "executive_contacts"
            assert result["confidence_score"] == 0.9
            assert "executive" in result["keywords"]
            assert result["crawl_strategy"] == "best_first"
            
            # Verify service was called correctly
            mock_analyze.assert_called_once_with(task_description, "")
    
    def test_get_available_patterns(self, generator):
        """Test getting available task patterns"""
        with patch.object(generator.config_service, 'get_available_task_patterns') as mock_get:
            mock_patterns = {
                "financial_reports": {
                    "description": "Financial reports extraction",
                    "keywords": ["financial", "earnings"]
                }
            }
            mock_get.return_value = mock_patterns
            
            result = generator.get_available_patterns()
            
            assert result == mock_patterns
            mock_get.assert_called_once()
    
    def test_add_custom_pattern(self, generator):
        """Test adding custom task pattern"""
        pattern_name = "custom_pattern"
        pattern_data = {
            "description": "Custom pattern",
            "keywords": ["custom", "test"]
        }
        
        with patch.object(generator.config_service, 'add_task_pattern') as mock_add:
            mock_add.return_value = True
            
            result = generator.add_custom_pattern(pattern_name, pattern_data)
            
            assert result is True
            mock_add.assert_called_once_with(pattern_name, pattern_data)
    
    def test_convert_to_legacy_format(self, generator, sample_complete_config):
        """Test conversion to legacy format"""
        result = generator._convert_to_legacy_format(sample_complete_config)
        
        # Check structure
        assert "task_analysis" in result
        assert "output_schema" in result
        assert "crawl_config" in result
        assert "quality_assessment" in result
        assert "user_instructions" in result
        assert "config_file_content" in result
        assert "instructions" in result
        
        # Check task analysis conversion
        task_analysis = result["task_analysis"]
        assert task_analysis["task_type"] == "financial_reports"
        assert task_analysis["confidence_score"] == 0.85
        
        # Check output schema conversion
        output_schema = result["output_schema"]
        assert output_schema["format"] == "json"
        assert len(output_schema["fields"]) == 1
        assert output_schema["fields"][0]["name"] == "company_name"
        
        # Check crawl config conversion
        crawl_config = result["crawl_config"]
        assert crawl_config["depth"] == 2
        assert crawl_config["max_urls"] == 1000
        assert "content_filters" in crawl_config
        assert "extraction_config" in crawl_config
    
    def test_generate_config_file_content(self, generator):
        """Test configuration file content generation"""
        crawl_config = {
            "depth": 2,
            "max_urls": 1000,
            "url_patterns": ["/test*"]
        }
        
        output_schema = {
            "format": "json",
            "fields": [
                {
                    "name": "title",
                    "field_type": "string",
                    "description": "Page title"
                }
            ]
        }
        
        result = generator._generate_config_file_content(crawl_config, output_schema)
        
        # Should be valid JSON
        parsed = json.loads(result)
        assert "crawl_config" in parsed
        assert "output_schema" in parsed
        assert "metadata" in parsed
        
        # Check content
        assert parsed["crawl_config"]["depth"] == 2
        assert parsed["output_schema"]["format"] == "json"
        assert "generated_at" in parsed["metadata"]


class TestBackwardCompatibilityModels:
    """Test backward compatibility model classes"""
    
    def test_task_analysis_result_model(self):
        """Test TaskAnalysisResult model"""
        result = TaskAnalysisResult(
            task_type="financial_reports",
            confidence_score=0.8,
            reasoning="Test analysis"
        )
        
        assert result.task_type == "financial_reports"
        assert result.confidence_score == 0.8
        assert result.crawl_depth == 2  # Default value
        assert result.crawl_strategy == "best_first"  # Default value
    
    def test_output_field_definition_model(self):
        """Test OutputFieldDefinition model"""
        field = OutputFieldDefinition(
            name="company_name",
            field_type="string",
            description="Company name",
            required=True,
            example_values=["IBM", "Apple"]
        )
        
        assert field.name == "company_name"
        assert field.field_type == "string"
        assert field.required is True
        assert "IBM" in field.example_values
    
    def test_generated_output_schema_model(self):
        """Test GeneratedOutputSchema model"""
        field = OutputFieldDefinition(
            name="title",
            field_type="string",
            description="Page title"
        )
        
        schema = GeneratedOutputSchema(
            schema_name="test_schema",
            fields=[field],
            description="Test schema"
        )
        
        assert schema.schema_name == "test_schema"
        assert len(schema.fields) == 1
        assert schema.format == "json"  # Default value
        assert schema.fields[0].name == "title"
    
    def test_generated_config_model(self):
        """Test GeneratedConfig model"""
        task_analysis = TaskAnalysisResult(
            task_type="test_task",
            reasoning="Test"
        )
        
        config = GeneratedConfig(
            task_analysis=task_analysis,
            crawl_config={"depth": 2},
            config_file_content="{}",
            instructions="Test instructions"
        )
        
        assert config.task_analysis.task_type == "test_task"
        assert config.crawl_config["depth"] == 2
        assert config.instructions == "Test instructions"