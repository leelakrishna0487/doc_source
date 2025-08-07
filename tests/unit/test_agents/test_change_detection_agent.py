"""
Unit tests for ChangeDetectionAgent

Tests the PydanticAI-powered change detection functionality for financial documents.
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from decimal import Decimal
from datetime import datetime, date

from app.agents.change_detection_agent import ChangeDetectionAgent
from app.models.pydantic.change_detection_models import (
    ChangeDetectionRequest,
    ChangeDetectionConfig,
    ChangeType,
    SignificanceLevel,
    ChangeCategory
)


class TestChangeDetectionAgent:
    """Test cases for ChangeDetectionAgent"""
    
    @pytest.fixture
    def agent(self):
        """Create a ChangeDetectionAgent instance for testing"""
        config = ChangeDetectionConfig(
            critical_change_threshold=0.20,
            high_change_threshold=0.10,
            medium_change_threshold=0.05,
            low_change_threshold=0.01
        )
        return ChangeDetectionAgent(config=config)
    
    @pytest.fixture
    def sample_old_document(self):
        """Sample older financial document data"""
        return {
            'document_id': 'doc_old_123',
            'metadata': {
                'company_name': 'Test Company Inc.',
                'period_ended_on': '2023-12-31',
                'filing_type': '10-K',
                'currency_presentation': 'USD'
            },
            'balance_sheet': {
                'cash_and_cash_equivalents': {
                    'current_period': {'value': Decimal('100000'), 'currency': 'USD'}
                },
                'total_assets': {
                    'current_period': {'value': Decimal('1000000'), 'currency': 'USD'}
                },
                'total_liabilities': {
                    'current_period': {'value': Decimal('600000'), 'currency': 'USD'}
                }
            },
            'income_statement': {
                'total_revenue': {
                    'current_period': {'value': Decimal('500000'), 'currency': 'USD'}
                },
                'net_income': {
                    'current_period': {'value': Decimal('50000'), 'currency': 'USD'}
                }
            }
        }
    
    @pytest.fixture
    def sample_new_document(self):
        """Sample newer financial document data"""
        return {
            'document_id': 'doc_new_456',
            'metadata': {
                'company_name': 'Test Company Inc.',
                'period_ended_on': '2024-12-31',
                'filing_type': '10-K',
                'currency_presentation': 'USD'
            },
            'balance_sheet': {
                'cash_and_cash_equivalents': {
                    'current_period': {'value': Decimal('150000'), 'currency': 'USD'}  # 50% increase
                },
                'total_assets': {
                    'current_period': {'value': Decimal('1200000'), 'currency': 'USD'}  # 20% increase
                },
                'total_liabilities': {
                    'current_period': {'value': Decimal('650000'), 'currency': 'USD'}  # 8.3% increase
                }
            },
            'income_statement': {
                'total_revenue': {
                    'current_period': {'value': Decimal('600000'), 'currency': 'USD'}  # 20% increase
                },
                'net_income': {
                    'current_period': {'value': Decimal('40000'), 'currency': 'USD'}  # 20% decrease
                }
            }
        }
    
    def test_agent_initialization(self, agent):
        """Test that the agent initializes correctly"""
        assert agent is not None
        assert agent.config is not None
        assert agent.pydantic_agent is not None
        assert agent.config.critical_change_threshold == 0.20
        assert agent.config.high_change_threshold == 0.10
    
    def test_extract_current_value(self, agent):
        """Test extracting current period values from line items"""
        # Test with valid line item
        line_item = {
            'current_period': {'value': Decimal('100000'), 'currency': 'USD'}
        }
        value = agent._extract_current_value(line_item)
        assert value == 100000.0
        
        # Test with None item
        value = agent._extract_current_value(None)
        assert value is None
        
        # Test with missing current_period
        line_item = {'prior_period': {'value': Decimal('50000')}}
        value = agent._extract_current_value(line_item)
        assert value is None
        
        # Test with None value
        line_item = {'current_period': {'value': None}}
        value = agent._extract_current_value(line_item)
        assert value is None
    
    def test_compare_line_item_modification(self, agent):
        """Test comparing line items with modifications"""
        old_item = {
            'current_period': {'value': Decimal('100000'), 'currency': 'USD'}
        }
        new_item = {
            'current_period': {'value': Decimal('120000'), 'currency': 'USD'}
        }
        
        change = agent._compare_line_item(
            'cash_and_cash_equivalents',
            old_item,
            new_item,
            ChangeCategory.BALANCE_SHEET
        )
        
        assert change is not None
        assert change['change_type'] == ChangeType.MODIFICATION
        assert change['old_value'] == 100000.0
        assert change['new_value'] == 120000.0
        assert change['absolute_change'] == 20000.0
        assert change['percentage_change'] == 20.0
        assert 'increased' in change['description']
    
    def test_compare_line_item_addition(self, agent):
        """Test comparing line items with additions"""
        old_item = None
        new_item = {
            'current_period': {'value': Decimal('50000'), 'currency': 'USD'}
        }
        
        change = agent._compare_line_item(
            'new_asset',
            old_item,
            new_item,
            ChangeCategory.BALANCE_SHEET
        )
        
        assert change is not None
        assert change['change_type'] == ChangeType.ADDITION
        assert change['old_value'] is None
        assert change['new_value'] == 50000.0
        assert change['absolute_change'] == 50000.0
        assert change['percentage_change'] is None
        assert 'was added' in change['description']
    
    def test_compare_line_item_deletion(self, agent):
        """Test comparing line items with deletions"""
        old_item = {
            'current_period': {'value': Decimal('75000'), 'currency': 'USD'}
        }
        new_item = None
        
        change = agent._compare_line_item(
            'removed_asset',
            old_item,
            new_item,
            ChangeCategory.BALANCE_SHEET
        )
        
        assert change is not None
        assert change['change_type'] == ChangeType.DELETION
        assert change['old_value'] == 75000.0
        assert change['new_value'] is None
        assert change['absolute_change'] == -75000.0
        assert change['percentage_change'] is None
        assert 'was removed' in change['description']
    
    def test_compare_line_item_no_change(self, agent):
        """Test comparing identical line items"""
        old_item = {
            'current_period': {'value': Decimal('100000'), 'currency': 'USD'}
        }
        new_item = {
            'current_period': {'value': Decimal('100000'), 'currency': 'USD'}
        }
        
        change = agent._compare_line_item(
            'unchanged_item',
            old_item,
            new_item,
            ChangeCategory.BALANCE_SHEET
        )
        
        assert change is None
    
    def test_get_significance_reasoning(self, agent):
        """Test significance level reasoning"""
        # Critical change
        reasoning = agent._get_significance_reasoning(25.0, SignificanceLevel.CRITICAL)
        assert 'critical threshold' in reasoning.lower()
        assert '25.0%' in reasoning
        
        # High significance change
        reasoning = agent._get_significance_reasoning(15.0, SignificanceLevel.HIGH)
        assert 'high significance threshold' in reasoning.lower()
        assert '15.0%' in reasoning
        
        # Medium significance change
        reasoning = agent._get_significance_reasoning(7.0, SignificanceLevel.MEDIUM)
        assert 'medium significance threshold' in reasoning.lower()
        assert '7.0%' in reasoning
    
    def test_get_metadata_significance(self, agent):
        """Test metadata field significance determination"""
        # High significance fields
        assert agent._get_metadata_significance('audit_opinion') == SignificanceLevel.HIGH
        assert agent._get_metadata_significance('restatement_flag') == SignificanceLevel.HIGH
        
        # Medium significance fields
        assert agent._get_metadata_significance('filing_type') == SignificanceLevel.MEDIUM
        assert agent._get_metadata_significance('accounting_standard') == SignificanceLevel.MEDIUM
        
        # Low significance fields
        assert agent._get_metadata_significance('language') == SignificanceLevel.LOW
        assert agent._get_metadata_significance('unknown_field') == SignificanceLevel.LOW
    
    def test_create_change_description(self, agent):
        """Test change description generation"""
        # Modification with increase
        desc = agent._create_change_description(
            'total_revenue',
            100000.0,
            120000.0,
            ChangeType.MODIFICATION,
            20.0
        )
        assert 'Total Revenue' in desc
        assert 'increased' in desc
        assert '100,000' in desc
        assert '120,000' in desc
        assert '+20.0%' in desc
        
        # Modification with decrease
        desc = agent._create_change_description(
            'net_income',
            50000.0,
            40000.0,
            ChangeType.MODIFICATION,
            -20.0
        )
        assert 'Net Income' in desc
        assert 'decreased' in desc
        assert '-20.0%' in desc
        
        # Addition
        desc = agent._create_change_description(
            'new_asset',
            None,
            75000.0,
            ChangeType.ADDITION,
            None
        )
        assert 'New Asset' in desc
        assert 'was added' in desc
        assert '75,000' in desc
        
        # Deletion
        desc = agent._create_change_description(
            'old_liability',
            25000.0,
            None,
            ChangeType.DELETION,
            None
        )
        assert 'Old Liability' in desc
        assert 'was removed' in desc
        assert '25,000' in desc
    
    @pytest.mark.asyncio
    async def test_compare_balance_sheet(self, agent):
        """Test balance sheet comparison"""
        old_balance_sheet = {
            'cash_and_cash_equivalents': {
                'current_period': {'value': Decimal('100000')}
            },
            'total_assets': {
                'current_period': {'value': Decimal('1000000')}
            }
        }
        
        new_balance_sheet = {
            'cash_and_cash_equivalents': {
                'current_period': {'value': Decimal('150000')}  # 50% increase
            },
            'total_assets': {
                'current_period': {'value': Decimal('1100000')}  # 10% increase
            }
        }
        
        changes = await agent._compare_balance_sheet(old_balance_sheet, new_balance_sheet)
        
        assert len(changes) == 2
        
        # Check cash change
        cash_change = next(c for c in changes if 'cash' in c['line_item_name'].lower())
        assert cash_change['change_type'] == ChangeType.MODIFICATION
        assert cash_change['percentage_change'] == 50.0
        assert cash_change['category'] == ChangeCategory.BALANCE_SHEET
        
        # Check assets change
        assets_change = next(c for c in changes if 'assets' in c['line_item_name'].lower())
        assert assets_change['change_type'] == ChangeType.MODIFICATION
        assert assets_change['percentage_change'] == 10.0
    
    @pytest.mark.asyncio
    async def test_compare_income_statement(self, agent):
        """Test income statement comparison"""
        old_income = {
            'total_revenue': {
                'current_period': {'value': Decimal('500000')}
            },
            'net_income': {
                'current_period': {'value': Decimal('50000')}
            }
        }
        
        new_income = {
            'total_revenue': {
                'current_period': {'value': Decimal('600000')}  # 20% increase
            },
            'net_income': {
                'current_period': {'value': Decimal('40000')}  # 20% decrease
            }
        }
        
        changes = await agent._compare_income_statement(old_income, new_income)
        
        assert len(changes) == 2
        
        # Check revenue change
        revenue_change = next(c for c in changes if 'revenue' in c['line_item_name'].lower())
        assert revenue_change['change_type'] == ChangeType.MODIFICATION
        assert revenue_change['percentage_change'] == 20.0
        assert revenue_change['category'] == ChangeCategory.INCOME_STATEMENT
        
        # Check net income change
        income_change = next(c for c in changes if 'income' in c['line_item_name'].lower())
        assert income_change['change_type'] == ChangeType.MODIFICATION
        assert income_change['percentage_change'] == -20.0
    
    def test_extract_metric_trend(self, agent):
        """Test metric trend extraction"""
        historical_data = [
            {
                'period': '2022',
                'income_statement': {
                    'total_revenue': {
                        'current_period': {'value': Decimal('400000')}
                    }
                }
            },
            {
                'period': '2023',
                'income_statement': {
                    'total_revenue': {
                        'current_period': {'value': Decimal('500000')}
                    }
                }
            },
            {
                'period': '2024',
                'income_statement': {
                    'total_revenue': {
                        'current_period': {'value': Decimal('600000')}
                    }
                }
            }
        ]
        
        trend_data = agent._extract_metric_trend(historical_data, 'total_revenue')
        
        assert trend_data is not None
        assert len(trend_data) == 3
        assert trend_data[0] == ('2022', 400000.0)
        assert trend_data[1] == ('2023', 500000.0)
        assert trend_data[2] == ('2024', 600000.0)
    
    def test_analyze_metric_trend(self, agent):
        """Test metric trend analysis"""
        trend_data = [
            ('2022', 400000.0),
            ('2023', 500000.0),
            ('2024', 600000.0)
        ]
        
        analysis = agent._analyze_metric_trend('total_revenue', trend_data)
        
        assert analysis['metric_name'] == 'total_revenue'
        assert analysis['trend_direction'] == 'increasing'
        assert analysis['average_change_rate'] == 100000.0  # Average increase of 100k per period
        assert analysis['volatility_score'] >= 0
        assert 'increasing trend' in analysis['trend_description'].lower()
    
    def test_generate_change_assessment(self, agent):
        """Test change assessment generation"""
        # No changes
        significance_counts = {
            SignificanceLevel.CRITICAL: 0,
            SignificanceLevel.HIGH: 0,
            SignificanceLevel.MEDIUM: 0,
            SignificanceLevel.LOW: 0,
            SignificanceLevel.NEGLIGIBLE: 0
        }
        assessment = agent._generate_change_assessment(significance_counts, 0)
        assert 'No significant changes' in assessment
        
        # Critical changes
        significance_counts[SignificanceLevel.CRITICAL] = 2
        significance_counts[SignificanceLevel.HIGH] = 1
        assessment = agent._generate_change_assessment(significance_counts, 3)
        assert 'Critical changes detected' in assessment
        assert 'immediate analyst attention' in assessment
        
        # High significance changes
        significance_counts[SignificanceLevel.CRITICAL] = 0
        significance_counts[SignificanceLevel.HIGH] = 3
        assessment = agent._generate_change_assessment(significance_counts, 3)
        assert 'Significant changes detected' in assessment
        assert 'should be reviewed' in assessment
        
        # Medium significance changes
        significance_counts[SignificanceLevel.HIGH] = 0
        significance_counts[SignificanceLevel.MEDIUM] = 5
        assessment = agent._generate_change_assessment(significance_counts, 5)
        assert 'Moderate changes detected' in assessment
        
        # Low significance changes
        significance_counts[SignificanceLevel.MEDIUM] = 0
        significance_counts[SignificanceLevel.LOW] = 10
        assessment = agent._generate_change_assessment(significance_counts, 10)
        assert 'Minor changes detected' in assessment
    
    @pytest.mark.asyncio
    @patch('app.agents.change_detection_agent.ChangeDetectionAgent.pydantic_agent')
    async def test_compare_documents_success(self, mock_agent, agent, sample_old_document, sample_new_document):
        """Test successful document comparison"""
        # Mock the PydanticAI agent response
        mock_result = Mock()
        mock_result.data = Mock()
        mock_result.data.processing_time_seconds = None
        mock_result.data.line_item_changes = []
        mock_agent.run = AsyncMock(return_value=mock_result)
        
        request = ChangeDetectionRequest(
            old_document_id='doc_old_123',
            new_document_id='doc_new_456'
        )
        
        result = await agent.compare_documents(
            sample_old_document,
            sample_new_document,
            request
        )
        
        assert result is not None
        assert hasattr(result, 'processing_time_seconds')
        assert result.processing_time_seconds is not None
        mock_agent.run.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_compare_documents_error_handling(self, agent, sample_old_document, sample_new_document):
        """Test error handling in document comparison"""
        # Mock the PydanticAI agent to raise an exception
        with patch.object(agent.pydantic_agent, 'run', side_effect=Exception("Test error")):
            with pytest.raises(Exception, match="Test error"):
                await agent.compare_documents(
                    sample_old_document,
                    sample_new_document
                )
    
    def test_create_comparison_prompt(self, agent, sample_old_document, sample_new_document):
        """Test comparison prompt creation"""
        request = ChangeDetectionRequest(
            old_document_id='doc_old_123',
            new_document_id='doc_new_456',
            significance_threshold=SignificanceLevel.MEDIUM,
            change_threshold_percentage=0.05
        )
        
        prompt = agent._create_comparison_prompt(
            sample_old_document,
            sample_new_document,
            request
        )
        
        assert 'Test Company Inc.' in prompt
        assert '2023-12-31' in prompt
        assert '2024-12-31' in prompt
        assert 'doc_old_123' in prompt
        assert 'doc_new_456' in prompt
        assert 'Significance threshold: medium' in prompt
        assert 'Change threshold: 5.0%' in prompt
        assert 'ANALYSIS TASKS:' in prompt
    
    def test_generate_trend_description(self, agent):
        """Test trend description generation"""
        # Increasing trend with low volatility
        desc = agent._generate_trend_description('total_revenue', 'increasing', 50000, 0.05)
        assert 'Total Revenue shows an increasing trend' in desc
        assert 'low volatility' in desc
        
        # Decreasing trend with high volatility
        desc = agent._generate_trend_description('net_income', 'decreasing', -10000, 0.4)
        assert 'Net Income shows a decreasing trend' in desc
        assert 'high volatility' in desc
        
        # Stable trend with moderate volatility
        desc = agent._generate_trend_description('total_assets', 'stable', 1000, 0.15)
        assert 'Total Assets remains relatively stable' in desc
        assert 'moderate volatility' in desc