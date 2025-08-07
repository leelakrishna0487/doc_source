# Tests for Configuration Generation Service
import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime

from app.services.config_generation_service import (
    ConfigGenerationService,
    ConfigGenerationRequest,
    ConfigGenerationResult
)
from app.models.pydantic.config_models import (
    TaskType,
    CrawlStrategy,
    FieldType,
    QualityLevel
)


class TestConfigGenerationService:
    """Test suite for ConfigGenerationService"""
    
    @pytest.fixture
    def service(self):
        """Create service instance for testing"""
        return ConfigGenerationService()
    
    @pytest.fixture
    def sample_request(self):
        """Sample configuration request"""
        return ConfigGenerationRequest(
            task_description="Extract financial reports from IBM's investor relations pages",
            user_feedback="Focus on quarterly earnings and annual reports",
            target_urls=["https://www.ibm.com/investor/"],
            max_urls=500
        )
    
    @pytest.mark.asyncio
    async def test_generate_configuration_success(self, service, sample_request):
        """Test successful configuration generation"""
        # Mock the agents to return predictable results
        with patch.object(service.agents, 'orchestrate_configuration') as mock_orchestrate:
            # Mock response
            mock_config = AsyncMock()
            mock_config.task_analysis.task_type = TaskType.FINANCIAL_REPORTS
            mock_config.task_analysis.confidence_score = 0.85
            mock_config.quality_assessment.quality_score = 8.5
            mock_config.quality_assessment.overall_assessment = "Good"
            mock_config.crawl_config = {
                "url_patterns": ["/investor*"],
                "max_urls": 500,
                "depth": 2
            }
            mock_config.generated_at = datetime.now()
            
            mock_orchestrate.return_value = mock_config
            
            # Test the service
            result = await service.generate_configuration(sample_request)
            
            # Assertions
            assert result.success is True
            assert result.configuration is not None
            assert result.error_message is None
            assert result.processing_time_seconds is not None
            assert result.processing_time_seconds > 0
            
            # Verify the mock was called correctly
            mock_orchestrate.assert_called_once()
            call_args = mock_orchestrate.call_args
            assert sample_request.task_description in call_args[1]['task_description']
    
    @pytest.mark.asyncio
    async def test_generate_configuration_with_target_urls(self, service, sample_request):
        """Test configuration generation with target URLs"""
        with patch.object(service.agents, 'orchestrate_configuration') as mock_orchestrate:
            mock_config = AsyncMock()
            mock_config.crawl_config = {"max_urls": 1000}
            mock_config.generated_at = datetime.now()
            
            mock_orchestrate.return_value = mock_config
            
            result = await service.generate_configuration(sample_request)
            
            assert result.success is True
            # Verify target URLs were added
            assert mock_config.crawl_config["target_urls"] == sample_request.target_urls
            # Verify max_urls was overridden
            assert mock_config.crawl_config["max_urls"] == sample_request.max_urls
    
    @pytest.mark.asyncio
    async def test_generate_configuration_error_handling(self, service, sample_request):
        """Test error handling in configuration generation"""
        with patch.object(service.agents, 'orchestrate_configuration') as mock_orchestrate:
            # Mock an exception
            mock_orchestrate.side_effect = Exception("Test error")
            
            result = await service.generate_configuration(sample_request)
            
            # Assertions
            assert result.success is False
            assert result.configuration is None
            assert "Test error" in result.error_message
            assert result.processing_time_seconds is not None
    
    @pytest.mark.asyncio
    async def test_analyze_task_only(self, service):
        """Test task analysis without full configuration"""
        task_description = "Extract executive contacts from Fortune 500 companies"
        
        with patch.object(service.agents, 'analyze_task') as mock_analyze:
            # Mock response
            mock_result = AsyncMock()
            mock_result.task_type = TaskType.EXECUTIVE_CONTACTS
            mock_result.confidence_score = 0.9
            mock_result.keywords = ["executive", "contact", "ceo"]
            
            mock_analyze.return_value = mock_result
            
            result = await service.analyze_task_only(task_description)
            
            # Assertions
            assert result == mock_result
            mock_analyze.assert_called_once_with(
                task_description=task_description,
                user_feedback=""
            )
    
    @pytest.mark.asyncio
    async def test_generate_schema_only(self, service):
        """Test schema generation without full configuration"""
        # Create mock task analysis
        mock_task_analysis = AsyncMock()
        mock_task_analysis.task_type = TaskType.FINANCIAL_REPORTS
        
        with patch.object(service.agents, 'generate_schema') as mock_generate:
            mock_schema = AsyncMock()
            mock_schema.format = "json"
            mock_schema.fields = []
            
            mock_generate.return_value = mock_schema
            
            result = await service.generate_schema_only(mock_task_analysis)
            
            assert result == mock_schema
            mock_generate.assert_called_once_with(
                task_analysis=mock_task_analysis,
                user_feedback=""
            )
    
    def test_get_available_task_patterns(self, service):
        """Test getting available task patterns"""
        patterns = service.get_available_task_patterns()
        
        assert isinstance(patterns, dict)
        assert "financial_reports" in patterns
        assert "executive_contacts" in patterns
        assert "product_information" in patterns
        
        # Check pattern structure
        financial_pattern = patterns["financial_reports"]
        assert "description" in financial_pattern
        assert "keywords" in financial_pattern
        assert "domains" in financial_pattern
    
    def test_add_task_pattern_success(self, service):
        """Test successfully adding a new task pattern"""
        new_pattern = {
            "description": "Test pattern",
            "keywords": ["test", "pattern"],
            "domains": ["test.com"],
            "url_patterns": ["/test*"],
            "content_types": ["text/html"]
        }
        
        result = service.add_task_pattern("test_pattern", new_pattern)
        
        assert result is True
        
        # Verify pattern was added
        patterns = service.get_available_task_patterns()
        assert "test_pattern" in patterns
        assert patterns["test_pattern"] == new_pattern
    
    def test_add_task_pattern_invalid(self, service):
        """Test adding invalid task pattern"""
        invalid_pattern = {
            "description": "Invalid pattern",
            # Missing required keys
        }
        
        result = service.add_task_pattern("invalid_pattern", invalid_pattern)
        
        assert result is False
        
        # Verify pattern was not added
        patterns = service.get_available_task_patterns()
        assert "invalid_pattern" not in patterns


class TestConfigGenerationRequest:
    """Test suite for ConfigGenerationRequest model"""
    
    def test_valid_request(self):
        """Test creating valid request"""
        request = ConfigGenerationRequest(
            task_description="Extract financial data from IBM",
            user_feedback="Focus on quarterly reports",
            target_urls=["https://ibm.com/investor"],
            max_urls=500
        )
        
        assert request.task_description == "Extract financial data from IBM"
        assert request.user_feedback == "Focus on quarterly reports"
        assert request.target_urls == ["https://ibm.com/investor"]
        assert request.max_urls == 500
    
    def test_minimal_request(self):
        """Test creating request with minimal required fields"""
        request = ConfigGenerationRequest(
            task_description="Extract product information"
        )
        
        assert request.task_description == "Extract product information"
        assert request.user_feedback is None
        assert request.target_urls is None
        assert request.max_urls == 1000  # Default value
    
    def test_invalid_task_description(self):
        """Test validation of task description"""
        with pytest.raises(ValueError):
            ConfigGenerationRequest(
                task_description="short"  # Too short (min_length=10)
            )
    
    def test_invalid_max_urls(self):
        """Test validation of max_urls"""
        with pytest.raises(ValueError):
            ConfigGenerationRequest(
                task_description="Extract financial data from companies",
                max_urls=0  # Below minimum (ge=1)
            )
        
        with pytest.raises(ValueError):
            ConfigGenerationRequest(
                task_description="Extract financial data from companies",
                max_urls=20000  # Above maximum (le=10000)
            )


class TestConfigGenerationResult:
    """Test suite for ConfigGenerationResult model"""
    
    def test_successful_result(self):
        """Test creating successful result"""
        mock_config = AsyncMock()
        
        result = ConfigGenerationResult(
            success=True,
            configuration=mock_config,
            processing_time_seconds=2.5
        )
        
        assert result.success is True
        assert result.configuration == mock_config
        assert result.error_message is None
        assert result.processing_time_seconds == 2.5
    
    def test_error_result(self):
        """Test creating error result"""
        result = ConfigGenerationResult(
            success=False,
            error_message="Configuration generation failed",
            processing_time_seconds=1.2
        )
        
        assert result.success is False
        assert result.configuration is None
        assert result.error_message == "Configuration generation failed"
        assert result.processing_time_seconds == 1.2