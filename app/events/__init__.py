"""
Event-driven communication system for the DocIQ-Crawling integration.

This module provides the core event infrastructure for service-to-service
communication, enabling loose coupling between crawling and DocIQ services.
"""

from .event_bus import EventBus
from app.models.pydantic.event_models import (
    SystemEvent,
    EventHandler,
    EventType,
    EventPriority,
    CrawlJobCompletedEvent,
    FinancialDocumentDiscoveredEvent,
    DocIQProcessingCompletedEvent,
    DocIQProcessingRequestedEvent,
    ExtractionCompletedEvent,
    EmbeddingCompletedEvent,
    ChangeDetectionCompletedEvent,
    SystemHealthEvent,
    ErrorEvent,
)
from .handlers import (
    CrawlingServiceEventHandler,
    DocIQServiceEventHandler,
    BaseEventHandler,
)
from .persistence import EventStore, InMemoryEventStore, MongoEventStore

__all__ = [
    "EventBus",
    "SystemEvent",
    "EventHandler",
    "EventType",
    "EventPriority",
    "CrawlJobCompletedEvent",
    "FinancialDocumentDiscoveredEvent",
    "DocIQProcessingCompletedEvent",
    "DocIQProcessingRequestedEvent",
    "ExtractionCompletedEvent",
    "EmbeddingCompletedEvent",
    "ChangeDetectionCompletedEvent",
    "SystemHealthEvent",
    "ErrorEvent",
    "CrawlingServiceEventHandler",
    "DocIQServiceEventHandler",
    "BaseEventHandler",
    "EventStore",
    "InMemoryEventStore",
    "MongoEventStore",
]