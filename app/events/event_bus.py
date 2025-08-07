"""
Event Bus for Service Coordination

This module provides event-driven communication system for service coordination.
Enables loose coupling between crawling and DocIQ services through publish-subscribe
patterns with proper error handling and event persistence.
"""

import asyncio
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Callable
from collections import defaultdict
import logging

from app.models.pydantic.event_models import SystemEvent, EventHandler, EventType
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EventBusError(Exception):
    """Base exception for event bus errors"""
    pass


class EventDeliveryError(EventBusError):
    """Exception raised when event delivery fails"""
    pass


class EventBus:
    """
    Event-driven communication system for service coordination.
    Enables loose coupling between crawling and DocIQ services.
    """
    
    def __init__(self):
        """Initialize the event bus"""
        self.subscribers: Dict[str, List[EventHandler]] = defaultdict(list)
        self.event_store: List[SystemEvent] = []
        self.is_running = False
        self.max_event_store_size = 10000
        
    async def publish_event(self, event: SystemEvent) -> bool:
        """
        Publish event to all interested subscribers.
        
        Args:
            event: System event to publish
            
        Returns:
            bool: True if event was published successfully
        """
        try:
            # Store event for audit trail
            self._store_event(event)
            
            # Get subscribers for this event type
            event_subscribers = self.subscribers.get(event.event_type, [])
            
            if not event_subscribers:
                logger.debug(f"No subscribers for event type: {event.event_type}")
                return True
            
            # Notify all subscribers
            tasks = []
            for subscriber in event_subscribers:
                task = asyncio.create_task(self._notify_subscriber(subscriber, event))
                tasks.append(task)
            
            # Wait for all notifications to complete
            if tasks:
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Log any exceptions
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        logger.error(
                            f"Event handling failed for subscriber {event_subscribers[i]}: {result}"
                        )
            
            logger.debug(f"Published event {event.event_type} to {len(event_subscribers)} subscribers")
            return True
            
        except Exception as e:
            logger.error(f"Failed to publish event {event.event_type}: {e}")
            return False
    
    async def subscribe(self, event_type: str, handler: EventHandler) -> bool:
        """
        Subscribe to specific event types.
        
        Args:
            event_type: Type of events to subscribe to
            handler: Event handler to register
            
        Returns:
            bool: True if subscription was successful
        """
        try:
            self.subscribers[event_type].append(handler)
            logger.info(f"Subscribed handler {handler} to event type: {event_type}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to subscribe to event type {event_type}: {e}")
            return False
    
    async def unsubscribe(self, event_type: str, handler: EventHandler) -> bool:
        """
        Unsubscribe from specific event types.
        
        Args:
            event_type: Type of events to unsubscribe from
            handler: Event handler to remove
            
        Returns:
            bool: True if unsubscription was successful
        """
        try:
            if event_type in self.subscribers:
                if handler in self.subscribers[event_type]:
                    self.subscribers[event_type].remove(handler)
                    logger.info(f"Unsubscribed handler {handler} from event type: {event_type}")
                    return True
            
            logger.warning(f"Handler {handler} not found for event type: {event_type}")
            return False
            
        except Exception as e:
            logger.error(f"Failed to unsubscribe from event type {event_type}: {e}")
            return False
    
    def get_event_history(self, event_type: Optional[str] = None, limit: int = 100) -> List[SystemEvent]:
        """
        Get event history with optional filtering.
        
        Args:
            event_type: Optional event type filter
            limit: Maximum number of events to return
            
        Returns:
            List[SystemEvent]: List of historical events
        """
        events = self.event_store
        
        if event_type:
            events = [event for event in events if event.event_type == event_type]
        
        # Return most recent events first
        return list(reversed(events))[-limit:]
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the event bus.
        
        Returns:
            Dict[str, Any]: Health check results
        """
        return {
            "is_running": self.is_running,
            "subscriber_count": sum(len(handlers) for handlers in self.subscribers.values()),
            "event_types": list(self.subscribers.keys()),
            "event_store_size": len(self.event_store),
            "max_event_store_size": self.max_event_store_size,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    async def start(self) -> None:
        """Start the event bus"""
        self.is_running = True
        logger.info("Event bus started")
    
    async def stop(self) -> None:
        """Stop the event bus"""
        self.is_running = False
        logger.info("Event bus stopped")
    
    def _store_event(self, event: SystemEvent) -> None:
        """Store event in the event store"""
        self.event_store.append(event)
        
        # Trim event store if it gets too large
        if len(self.event_store) > self.max_event_store_size:
            # Remove oldest events
            self.event_store = self.event_store[-self.max_event_store_size:]
    
    async def _notify_subscriber(self, subscriber: EventHandler, event: SystemEvent) -> None:
        """Notify a single subscriber about an event"""
        try:
            await subscriber.handle_event(event)
        except Exception as e:
            logger.error(f"Subscriber {subscriber} failed to handle event {event.event_type}: {e}")
            raise


# Global event bus instance
_event_bus: Optional[EventBus] = None


async def get_event_bus() -> EventBus:
    """
    Get the global event bus instance.
    
    Returns:
        EventBus: Global event bus instance
    """
    global _event_bus
    
    if _event_bus is None:
        _event_bus = EventBus()
        await _event_bus.start()
    
    return _event_bus


async def shutdown_event_bus() -> None:
    """Shutdown the global event bus"""
    global _event_bus
    
    if _event_bus:
        await _event_bus.stop()
        _event_bus = None