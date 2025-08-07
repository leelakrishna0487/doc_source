"""
Event persistence and audit trail functionality.

This module provides event storage capabilities for audit trails,
compliance, and system monitoring.
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Dict, List, Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection
from pymongo import ASCENDING, DESCENDING

from app.models.pydantic.event_models import SystemEvent, EventType

logger = logging.getLogger(__name__)


class EventStoreError(Exception):
    """Base exception for event store operations."""
    pass


class EventStore(ABC):
    """Abstract base class for event persistence."""
    
    @abstractmethod
    async def store_event(self, event: SystemEvent) -> bool:
        """Store an event for audit trail."""
        pass
    
    @abstractmethod
    async def get_events(
        self,
        event_type: Optional[EventType] = None,
        source_service: Optional[str] = None,
        correlation_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[SystemEvent]:
        """Retrieve events based on filters."""
        pass
    
    @abstractmethod
    async def get_event_by_id(self, event_id: str) -> Optional[SystemEvent]:
        """Retrieve a specific event by ID."""
        pass
    
    @abstractmethod
    async def delete_old_events(self, older_than: datetime) -> int:
        """Delete events older than specified date."""
        pass
    
    @abstractmethod
    async def get_event_statistics(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, any]:
        """Get event statistics for monitoring."""
        pass


class MongoEventStore(EventStore):
    """
    MongoDB-based event store implementation.
    
    Provides persistent storage for events with indexing for efficient
    querying and audit trail capabilities.
    """
    
    def __init__(
        self,
        mongodb_client: AsyncIOMotorClient,
        database_name: str,
        collection_name: str = "system_events"
    ):
        """
        Initialize MongoDB event store.
        
        Args:
            mongodb_client: MongoDB client instance
            database_name: Name of the database
            collection_name: Name of the collection for events
        """
        self.client = mongodb_client
        self.database = self.client[database_name]
        self.collection: AsyncIOMotorCollection = self.database[collection_name]
        self._indexes_created = False
    
    async def _ensure_indexes(self) -> None:
        """Ensure required indexes exist for efficient querying."""
        if self._indexes_created:
            return
        
        try:
            # Create indexes for common query patterns
            await self.collection.create_index([("event_id", ASCENDING)], unique=True)
            await self.collection.create_index([("event_type", ASCENDING)])
            await self.collection.create_index([("source_service", ASCENDING)])
            await self.collection.create_index([("correlation_id", ASCENDING)])
            await self.collection.create_index([("timestamp", DESCENDING)])
            
            # Compound indexes for common queries
            await self.collection.create_index([
                ("event_type", ASCENDING),
                ("timestamp", DESCENDING)
            ])
            await self.collection.create_index([
                ("source_service", ASCENDING),
                ("timestamp", DESCENDING)
            ])
            await self.collection.create_index([
                ("correlation_id", ASCENDING),
                ("timestamp", ASCENDING)
            ])
            
            self._indexes_created = True
            logger.info("Event store indexes created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create event store indexes: {e}")
            raise EventStoreError(f"Index creation failed: {e}")
    
    async def store_event(self, event: SystemEvent) -> bool:
        """
        Store an event in MongoDB.
        
        Args:
            event: The event to store
            
        Returns:
            bool: True if event was stored successfully, False otherwise
        """
        try:
            await self._ensure_indexes()
            
            # Convert event to document
            event_doc = event.model_dump()
            event_doc["_id"] = event.event_id  # Use event_id as MongoDB _id
            
            # Insert event
            await self.collection.insert_one(event_doc)
            
            logger.debug(f"Event {event.event_id} stored successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store event {event.event_id}: {e}")
            return False
    
    async def get_events(
        self,
        event_type: Optional[EventType] = None,
        source_service: Optional[str] = None,
        correlation_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[SystemEvent]:
        """
        Retrieve events based on filters.
        
        Args:
            event_type: Filter by event type
            source_service: Filter by source service
            correlation_id: Filter by correlation ID
            start_time: Filter events after this time
            end_time: Filter events before this time
            limit: Maximum number of events to return
            
        Returns:
            List[SystemEvent]: List of matching events
        """
        try:
            await self._ensure_indexes()
            
            # Build query filter
            query_filter = {}
            
            if event_type:
                query_filter["event_type"] = event_type.value
            
            if source_service:
                query_filter["source_service"] = source_service
            
            if correlation_id:
                query_filter["correlation_id"] = correlation_id
            
            if start_time or end_time:
                timestamp_filter = {}
                if start_time:
                    timestamp_filter["$gte"] = start_time
                if end_time:
                    timestamp_filter["$lte"] = end_time
                query_filter["timestamp"] = timestamp_filter
            
            # Execute query
            cursor = self.collection.find(query_filter).sort("timestamp", DESCENDING)
            
            if limit:
                cursor = cursor.limit(limit)
            
            # Convert documents to events
            events = []
            async for doc in cursor:
                try:
                    # Remove MongoDB _id field
                    doc.pop("_id", None)
                    event = SystemEvent(**doc)
                    events.append(event)
                except Exception as e:
                    logger.warning(f"Failed to parse event document: {e}")
            
            return events
            
        except Exception as e:
            logger.error(f"Failed to retrieve events: {e}")
            return []
    
    async def get_event_by_id(self, event_id: str) -> Optional[SystemEvent]:
        """
        Retrieve a specific event by ID.
        
        Args:
            event_id: The event ID to search for
            
        Returns:
            Optional[SystemEvent]: The event if found, None otherwise
        """
        try:
            await self._ensure_indexes()
            
            doc = await self.collection.find_one({"event_id": event_id})
            
            if doc:
                doc.pop("_id", None)
                return SystemEvent(**doc)
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to retrieve event {event_id}: {e}")
            return None
    
    async def delete_old_events(self, older_than: datetime) -> int:
        """
        Delete events older than specified date.
        
        Args:
            older_than: Delete events older than this date
            
        Returns:
            int: Number of events deleted
        """
        try:
            result = await self.collection.delete_many({
                "timestamp": {"$lt": older_than}
            })
            
            deleted_count = result.deleted_count
            logger.info(f"Deleted {deleted_count} events older than {older_than}")
            
            return deleted_count
            
        except Exception as e:
            logger.error(f"Failed to delete old events: {e}")
            return 0
    
    async def get_event_statistics(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, any]:
        """
        Get event statistics for monitoring.
        
        Args:
            start_time: Start time for statistics
            end_time: End time for statistics
            
        Returns:
            Dict[str, any]: Event statistics
        """
        try:
            await self._ensure_indexes()
            
            # Build time filter
            time_filter = {}
            if start_time or end_time:
                timestamp_filter = {}
                if start_time:
                    timestamp_filter["$gte"] = start_time
                if end_time:
                    timestamp_filter["$lte"] = end_time
                time_filter["timestamp"] = timestamp_filter
            
            # Aggregation pipeline for statistics
            pipeline = []
            
            if time_filter:
                pipeline.append({"$match": time_filter})
            
            pipeline.extend([
                {
                    "$group": {
                        "_id": {
                            "event_type": "$event_type",
                            "source_service": "$source_service"
                        },
                        "count": {"$sum": 1},
                        "avg_retry_count": {"$avg": "$retry_count"}
                    }
                },
                {
                    "$group": {
                        "_id": None,
                        "total_events": {"$sum": "$count"},
                        "event_types": {
                            "$push": {
                                "event_type": "$_id.event_type",
                                "source_service": "$_id.source_service",
                                "count": "$count",
                                "avg_retry_count": "$avg_retry_count"
                            }
                        }
                    }
                }
            ])
            
            # Execute aggregation
            result = await self.collection.aggregate(pipeline).to_list(1)
            
            if result:
                stats = result[0]
                return {
                    "total_events": stats.get("total_events", 0),
                    "event_breakdown": stats.get("event_types", []),
                    "time_range": {
                        "start_time": start_time.isoformat() if start_time else None,
                        "end_time": end_time.isoformat() if end_time else None
                    }
                }
            else:
                return {
                    "total_events": 0,
                    "event_breakdown": [],
                    "time_range": {
                        "start_time": start_time.isoformat() if start_time else None,
                        "end_time": end_time.isoformat() if end_time else None
                    }
                }
                
        except Exception as e:
            logger.error(f"Failed to get event statistics: {e}")
            return {
                "total_events": 0,
                "event_breakdown": [],
                "error": str(e)
            }


class InMemoryEventStore(EventStore):
    """
    In-memory event store implementation for testing and development.
    
    This implementation stores events in memory and provides the same
    interface as the MongoDB store but without persistence.
    """
    
    def __init__(self):
        """Initialize in-memory event store."""
        self.events: List[SystemEvent] = []
    
    async def store_event(self, event: SystemEvent) -> bool:
        """Store an event in memory."""
        try:
            self.events.append(event)
            return True
        except Exception as e:
            logger.error(f"Failed to store event {event.event_id}: {e}")
            return False
    
    async def get_events(
        self,
        event_type: Optional[EventType] = None,
        source_service: Optional[str] = None,
        correlation_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[SystemEvent]:
        """Retrieve events based on filters."""
        filtered_events = self.events
        
        # Apply filters
        if event_type:
            filtered_events = [e for e in filtered_events if e.event_type == event_type]
        
        if source_service:
            filtered_events = [e for e in filtered_events if e.source_service == source_service]
        
        if correlation_id:
            filtered_events = [e for e in filtered_events if e.correlation_id == correlation_id]
        
        if start_time:
            filtered_events = [e for e in filtered_events if e.timestamp >= start_time]
        
        if end_time:
            filtered_events = [e for e in filtered_events if e.timestamp <= end_time]
        
        # Sort by timestamp (newest first)
        filtered_events.sort(key=lambda e: e.timestamp, reverse=True)
        
        # Apply limit
        if limit:
            filtered_events = filtered_events[:limit]
        
        return filtered_events
    
    async def get_event_by_id(self, event_id: str) -> Optional[SystemEvent]:
        """Retrieve a specific event by ID."""
        for event in self.events:
            if event.event_id == event_id:
                return event
        return None
    
    async def delete_old_events(self, older_than: datetime) -> int:
        """Delete events older than specified date."""
        original_count = len(self.events)
        self.events = [e for e in self.events if e.timestamp >= older_than]
        deleted_count = original_count - len(self.events)
        return deleted_count
    
    async def get_event_statistics(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, any]:
        """Get event statistics for monitoring."""
        filtered_events = await self.get_events(
            start_time=start_time,
            end_time=end_time
        )
        
        # Count events by type and source
        stats = {}
        for event in filtered_events:
            key = (event.event_type, event.source_service)
            if key not in stats:
                stats[key] = {"count": 0, "retry_counts": []}
            stats[key]["count"] += 1
            stats[key]["retry_counts"].append(event.retry_count)
        
        # Calculate averages
        event_breakdown = []
        for (event_type, source_service), data in stats.items():
            avg_retry_count = sum(data["retry_counts"]) / len(data["retry_counts"])
            event_breakdown.append({
                "event_type": event_type,
                "source_service": source_service,
                "count": data["count"],
                "avg_retry_count": avg_retry_count
            })
        
        return {
            "total_events": len(filtered_events),
            "event_breakdown": event_breakdown,
            "time_range": {
                "start_time": start_time.isoformat() if start_time else None,
                "end_time": end_time.isoformat() if end_time else None
            }
        }