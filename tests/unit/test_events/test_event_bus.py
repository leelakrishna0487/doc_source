"""
Unit tests for EventBus class.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

from app.events.event_bus import EventBus, EventBusError, EventDeliveryError
from app.models.pydantic.event_models import (
    SystemEvent,
    EventType,
    EventHandler,
    EventPriority,
)
from app.events.persistence import InMemoryEventStore


class MockEventHandler(EventHandler):
    """Mock event handler for testing."""
    
    def __init__(self, supported_types=None, should_fail=False):
        self.supported_types = supported_types or [EventType.CRAWL_JOB_COMPLETED]
        self.should_fail = should_fail
        self.handled_events = []
        self.call_count = 0
    
    async def handle_event(self, event: SystemEvent) -> bool:
        self.call_count += 1
        self.handled_events.append(event)
        
        if self.should_fail:
            raise Exception("Mock handler failure")
        
        return True
    
    def get_supported_event_types(self):
        return self.supported_types


class TestEventBus:
    """Test cases for EventBus class."""
    
    @pytest.fixture
    def event_bus(self):
        """Create EventBus instance for testing."""
        return EventBus()
    
    @pytest.fixture
    def event_bus_with_store(self):
        """Create EventBus with in-memory event store."""
        store = InMemoryEventStore()
        return EventBus(event_store=store)
    
    @pytest.fixture
    def sample_event(self):
        """Create sample event for testing."""
        return SystemEvent(
            event_type=EventType.CRAWL_JOB_COMPLETED,
            source_service="test_service",
            data={"job_id": "test123"}
        )
    
    def test_event_bus_initialization(self, event_bus):
        """Test EventBus initialization."""
        assert not event_bus.is_running
        assert event_bus._processor_task is None
        assert len(event_bus.subscribers) == 0
        assert len(event_bus.event_history) == 0
        assert len(event_bus.failed_events) == 0
    
    @pytest.mark.asyncio
    async def test_start_stop_event_bus(self, event_bus):
        """Test starting and stopping the event bus."""
        # Start event bus
        await event_bus.start()
        assert event_bus.is_running
        assert event_bus._processor_task is not None
        
        # Stop event bus
        await event_bus.stop()
        assert not event_bus.is_running
    
    @pytest.mark.asyncio
    async def test_subscribe_handler(self, event_bus):
        """Test subscribing event handlers."""
        handler = MockEventHandler()
        
        # Subscribe handler
        success = await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler)
        assert success
        
        # Check handler is registered
        assert len(event_bus.subscribers[EventType.CRAWL_JOB_COMPLETED]) == 1
        assert handler in event_bus.subscribers[EventType.CRAWL_JOB_COMPLETED]
    
    @pytest.mark.asyncio
    async def test_subscribe_unsupported_event_type(self, event_bus):
        """Test subscribing handler to unsupported event type."""
        handler = MockEventHandler(supported_types=[EventType.CRAWL_JOB_COMPLETED])
        
        # Try to subscribe to unsupported event type
        success = await event_bus.subscribe(EventType.DOCIQ_PROCESSING_COMPLETED, handler)
        assert not success
        
        # Check handler is not registered
        assert len(event_bus.subscribers[EventType.DOCIQ_PROCESSING_COMPLETED]) == 0
    
    @pytest.mark.asyncio
    async def test_unsubscribe_handler(self, event_bus):
        """Test unsubscribing event handlers."""
        handler = MockEventHandler()
        
        # Subscribe and then unsubscribe
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler)
        success = await event_bus.unsubscribe(EventType.CRAWL_JOB_COMPLETED, handler)
        
        assert success
        assert len(event_bus.subscribers[EventType.CRAWL_JOB_COMPLETED]) == 0
    
    @pytest.mark.asyncio
    async def test_publish_event(self, event_bus, sample_event):
        """Test publishing events."""
        success = await event_bus.publish_event(sample_event)
        
        assert success
        assert len(event_bus.event_history) == 1
        assert event_bus.event_history[0] == sample_event
        assert event_bus.get_metrics()["events_published"] == 1
    
    @pytest.mark.asyncio
    async def test_publish_event_with_store(self, event_bus_with_store, sample_event):
        """Test publishing events with event store."""
        success = await event_bus_with_store.publish_event(sample_event)
        
        assert success
        assert len(event_bus_with_store.event_history) == 1
        
        # Check event was stored
        stored_events = await event_bus_with_store.event_store.get_events()
        assert len(stored_events) == 1
        assert stored_events[0].event_id == sample_event.event_id
    
    @pytest.mark.asyncio
    async def test_event_delivery(self, event_bus, sample_event):
        """Test event delivery to handlers."""
        handler = MockEventHandler()
        
        # Subscribe handler and start event bus
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler)
        await event_bus.start()
        
        # Publish event
        await event_bus.publish_event(sample_event)
        
        # Wait for event processing
        await asyncio.sleep(0.1)
        
        # Check handler received event
        assert handler.call_count == 1
        assert len(handler.handled_events) == 1
        assert handler.handled_events[0].event_id == sample_event.event_id
        
        await event_bus.stop()
    
    @pytest.mark.asyncio
    async def test_multiple_handlers(self, event_bus, sample_event):
        """Test event delivery to multiple handlers."""
        handler1 = MockEventHandler()
        handler2 = MockEventHandler()
        
        # Subscribe both handlers
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler1)
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler2)
        await event_bus.start()
        
        # Publish event
        await event_bus.publish_event(sample_event)
        
        # Wait for event processing
        await asyncio.sleep(0.1)
        
        # Check both handlers received event
        assert handler1.call_count == 1
        assert handler2.call_count == 1
        
        await event_bus.stop()
    
    @pytest.mark.asyncio
    async def test_handler_failure(self, event_bus, sample_event):
        """Test handling of handler failures."""
        failing_handler = MockEventHandler(should_fail=True)
        working_handler = MockEventHandler()
        
        # Subscribe both handlers
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, failing_handler)
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, working_handler)
        await event_bus.start()
        
        # Publish event
        await event_bus.publish_event(sample_event)
        
        # Wait for event processing (including retries)
        # The retry logic uses exponential backoff: 2^0 + 2^1 + 2^2 = 1 + 2 + 4 = 7 seconds max
        await asyncio.sleep(8.0)
        
        # Check working handler still received event
        assert working_handler.call_count == 1
        
        # Check failed events are tracked
        assert len(event_bus.failed_events) > 0
        
        await event_bus.stop()
    
    @pytest.mark.asyncio
    async def test_event_retry_logic(self, event_bus):
        """Test event retry logic for failed handlers."""
        # Create event with custom retry settings
        event = SystemEvent(
            event_type=EventType.CRAWL_JOB_COMPLETED,
            source_service="test_service",
            max_retries=2
        )
        
        failing_handler = MockEventHandler(should_fail=True)
        
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, failing_handler)
        await event_bus.start()
        
        # Publish event
        await event_bus.publish_event(event)
        
        # Wait for retries to complete (2^0 + 2^1 = 3 seconds for 2 retries)
        await asyncio.sleep(4.0)
        
        # Check handler was called multiple times (original + retries)
        assert failing_handler.call_count == 3  # 1 original + 2 retries
        
        # Check event is in failed events
        assert len(event_bus.failed_events) == 1
        assert event_bus.failed_events[0].retry_count == 2
        
        await event_bus.stop()
    
    @pytest.mark.asyncio
    async def test_no_handlers_for_event_type(self, event_bus):
        """Test publishing event with no registered handlers."""
        event = SystemEvent(
            event_type=EventType.DOCIQ_PROCESSING_COMPLETED,
            source_service="test_service"
        )
        
        await event_bus.start()
        
        # Publish event with no handlers
        success = await event_bus.publish_event(event)
        
        assert success
        assert len(event_bus.event_history) == 1
        
        await event_bus.stop()
    
    def test_get_metrics(self, event_bus):
        """Test getting event bus metrics."""
        metrics = event_bus.get_metrics()
        
        expected_keys = [
            "events_published",
            "events_delivered",
            "events_failed",
            "handlers_registered"
        ]
        
        for key in expected_keys:
            assert key in metrics
            assert isinstance(metrics[key], int)
    
    def test_get_event_history(self, event_bus, sample_event):
        """Test getting event history."""
        # Add event to history
        event_bus.event_history.append(sample_event)
        
        # Get all history
        history = event_bus.get_event_history()
        assert len(history) == 1
        assert history[0] == sample_event
        
        # Get history with limit
        limited_history = event_bus.get_event_history(limit=1)
        assert len(limited_history) == 1
        
        # Get history by event type
        filtered_history = event_bus.get_event_history(
            event_type=EventType.CRAWL_JOB_COMPLETED
        )
        assert len(filtered_history) == 1
        
        # Get history by different event type
        empty_history = event_bus.get_event_history(
            event_type=EventType.DOCIQ_PROCESSING_COMPLETED
        )
        assert len(empty_history) == 0
    
    def test_get_failed_events(self, event_bus, sample_event):
        """Test getting failed events."""
        # Add event to failed events
        event_bus.failed_events.append(sample_event)
        
        failed_events = event_bus.get_failed_events()
        assert len(failed_events) == 1
        assert failed_events[0] == sample_event
    
    @pytest.mark.asyncio
    async def test_get_subscriber_count(self, event_bus):
        """Test getting subscriber count."""
        handler = MockEventHandler()
        
        # Initially no subscribers
        count = event_bus.get_subscriber_count(EventType.CRAWL_JOB_COMPLETED)
        assert count == 0
        
        # Subscribe handler
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler)
        count = event_bus.get_subscriber_count(EventType.CRAWL_JOB_COMPLETED)
        assert count == 1
    
    @pytest.mark.asyncio
    async def test_get_all_event_types(self, event_bus):
        """Test getting all event types with subscribers."""
        handler1 = MockEventHandler(supported_types=[EventType.CRAWL_JOB_COMPLETED])
        handler2 = MockEventHandler(supported_types=[EventType.DOCIQ_PROCESSING_COMPLETED])
        
        # Initially no event types
        event_types = event_bus.get_all_event_types()
        assert len(event_types) == 0
        
        # Subscribe handlers
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler1)
        await event_bus.subscribe(EventType.DOCIQ_PROCESSING_COMPLETED, handler2)
        
        event_types = event_bus.get_all_event_types()
        assert len(event_types) == 2
        assert EventType.CRAWL_JOB_COMPLETED in event_types
        assert EventType.DOCIQ_PROCESSING_COMPLETED in event_types
    
    @pytest.mark.asyncio
    async def test_clear_history(self, event_bus, sample_event):
        """Test clearing event history."""
        # Add events to history
        event_bus.event_history.append(sample_event)
        event_bus.failed_events.append(sample_event)
        
        # Clear history
        await event_bus.clear_history()
        
        assert len(event_bus.event_history) == 0
        assert len(event_bus.failed_events) == 0
    
    @pytest.mark.asyncio
    async def test_health_check(self, event_bus):
        """Test event bus health check."""
        handler = MockEventHandler()
        await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, handler)
        
        # Health check when stopped
        health = await event_bus.health_check()
        assert health["status"] == "stopped"
        assert not health["is_running"]
        assert health["total_subscribers"] == 1
        
        # Health check when running
        await event_bus.start()
        health = await event_bus.health_check()
        assert health["status"] == "healthy"
        assert health["is_running"]
        
        await event_bus.stop()
    
    @pytest.mark.asyncio
    async def test_invalid_event_type(self, event_bus):
        """Test publishing invalid event type."""
        # Try to publish non-SystemEvent object
        success = await event_bus.publish_event("not an event")
        assert not success
    
    @pytest.mark.asyncio
    async def test_invalid_handler_type(self, event_bus):
        """Test subscribing invalid handler type."""
        # Try to subscribe non-EventHandler object
        success = await event_bus.subscribe(EventType.CRAWL_JOB_COMPLETED, "not a handler")
        assert not success