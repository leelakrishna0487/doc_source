"""
Unit tests for the BaseAgent class.
"""
import pytest
from unittest.mock import Mock, AsyncMock
from app.agents.base import BaseAgent


class TestBaseAgent:
    """Test cases for BaseAgent."""

    def test_base_agent_is_abstract(self):
        """Test that BaseAgent cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseAgent()

    def test_base_agent_interface(self):
        """Test that BaseAgent defines the expected interface."""
        # Check that abstract methods are defined
        assert hasattr(BaseAgent, 'execute')
        
        # Check that these are abstract methods
        assert BaseAgent.execute.__isabstractmethod__

    def test_concrete_agent_implementation(self):
        """Test that concrete agents can be implemented."""
        
        class ConcreteAgent(BaseAgent):
            async def execute(self, *args, **kwargs):
                return {"status": "success"}
        
        agent = ConcreteAgent()
        assert agent is not None
        assert agent.name == "ConcreteAgent"

    @pytest.mark.asyncio
    async def test_concrete_agent_execute(self):
        """Test that concrete agent execute method works."""
        
        class ConcreteAgent(BaseAgent):
            async def execute(self, *args, **kwargs):
                return {"status": "success", "data": kwargs}
        
        agent = ConcreteAgent()
        result = await agent.execute(test="data")
        assert result["status"] == "success"
        assert result["data"]["test"] == "data"