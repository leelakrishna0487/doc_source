from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
import logging
import asyncio
from datetime import datetime
from enum import Enum

class AgentStatus(str, Enum):
    """Agent status enumeration"""
    INITIALIZED = "initialized"
    STARTING = "starting"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    STOPPED = "stopped"
    CANCELLED = "cancelled"

class BaseAgent(ABC):
    """
    Abstract base class for all agents in the system.
    Provides common functionality and interface for agent-based architecture.
    """
    
    def __init__(self, name: Optional[str] = None):
        self.name = name or self.__class__.__name__
        self.logger = logging.getLogger(self.name)
        self.created_at = datetime.now()
        self.status = AgentStatus.INITIALIZED
        self._job_id: Optional[str] = None
        self._events: List[Dict[str, Any]] = []
    
    @abstractmethod
    async def execute(self, *args, **kwargs) -> Dict[str, Any]:
        """
        Main execution method that each agent must implement.
        Returns a dictionary with execution results.
        """
        pass
    
    def get_status(self) -> AgentStatus:
        """Get current agent status"""
        return self.status
    
    def set_status(self, status: AgentStatus) -> None:
        """Set agent status"""
        self.status = status
        self.logger.info(f"Agent {self.name} status changed to: {status}")
        self._emit_event("status_changed", {"status": status})
    
    def set_job_id(self, job_id: str) -> None:
        """Set the job ID for this agent execution"""
        self._job_id = job_id
    
    def get_job_id(self) -> Optional[str]:
        """Get the current job ID"""
        return self._job_id
    
    async def start(self) -> None:
        """Initialize agent before execution"""
        self.set_status(AgentStatus.STARTING)
        self.logger.info(f"Agent {self.name} starting...")
        await self._on_start()
    
    async def stop(self) -> None:
        """Cleanup agent after execution"""
        await self._on_stop()
        self.set_status(AgentStatus.STOPPED)
        self.logger.info(f"Agent {self.name} stopped.")
    
    async def cancel(self) -> None:
        """Cancel agent execution"""
        await self._on_cancel()
        self.set_status(AgentStatus.CANCELLED)
        self.logger.info(f"Agent {self.name} cancelled.")
    
    async def _on_start(self) -> None:
        """Override this method for custom start logic"""
        pass
    
    async def _on_stop(self) -> None:
        """Override this method for custom stop logic"""
        pass
    
    async def _on_cancel(self) -> None:
        """Override this method for custom cancel logic"""
        pass
    
    def _emit_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Emit an event for other agents to subscribe to"""
        event = {
            "agent": self.name,
            "job_id": self._job_id,
            "event_type": event_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        self._events.append(event)
        self.logger.debug(f"Event emitted: {event_type}")
    
    def get_events(self) -> List[Dict[str, Any]]:
        """Get all events emitted by this agent"""
        return self._events.copy()
    
    def clear_events(self) -> None:
        """Clear all events"""
        self._events.clear()
    
    def log_info(self, message: str) -> None:
        """Log info message"""
        self.logger.info(f"[{self.name}] {message}")
    
    def log_error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Log error message"""
        if exception:
            self.logger.error(f"[{self.name}] {message}: {str(exception)}")
        else:
            self.logger.error(f"[{self.name}] {message}")
    
    def log_warning(self, message: str) -> None:
        """Log warning message"""
        self.logger.warning(f"[{self.name}] {message}")
    
    def log_debug(self, message: str) -> None:
        """Log debug message"""
        self.logger.debug(f"[{self.name}] {message}")
    
    def __str__(self) -> str:
        return f"{self.name} (status: {self.status})"
