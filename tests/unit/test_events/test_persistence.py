"""
Unit tests for event persistence functionality.
"""

import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import Mock, AsyncMock

from app.events.persistence import (
    EventStore,
    MongoEventStore,
    InMemoryEventStore,
    EventStoreError,
)
from app.models.pydantic.event_models import SystemEvent, EventType


class TestInMemoryEventStore:
    """Test cases for InMemoryEventStore."""
    
    @pytest.fixture
    def event_store(self):
        """Create InMemoryEventStore instance for testing."""
        return InMemoryEventStore()
    
    @pytest.fixture
    def sample_events(self):
        """Create sample events for testing."""
        now = datetime.now(timezone.utc)
        return [
            SystemEvent(
                event_type=EventType.CRAWL_JOB_COMPLETED,
                source_service="crawling_service",
                data={"job_id": "job1"},
                timestamp=now - timedelta(hours=2)
            ),
            SystemEvent(
                event_type=EventType.DOCIQ_PROCESSING_COMPLETED,
                source_service="dociq_service",
                data={"workflow_id": "workflow1"},
                timestamp=now - timedelta(hours=1),
                correlation_id="corr123"
            ),
            SystemEvent(
                event_type=EventType.CRAWL_JOB_COMPLETED,
                source_service="crawling_service",
                data={"job_id": "job2"},
                timestamp=now
            ),
        ]
    
    @pytest.mark.asyncio
    async def test_store_event(self, event_store, sample_events):
        """Test storing events."""
        event = sample_events[0]
        
        success = await event_store.store_event(event)
        assert success
        
        # Check event was stored
        stored_events = await event_store.get_events()
        assert len(stored_events) == 1
        assert stored_events[0].event_id == event.event_id
    
    @pytest.mark.asyncio
    async def test_get_all_events(self, event_store, sample_events):
        """Test getting all events."""
        # Store multiple events
        for event in sample_events:
            await event_store.store_event(event)
        
        # Get all events
        events = await event_store.get_events()
        assert len(events) == 3
        
        # Events should be sorted by timestamp (newest first)
        assert events[0].timestamp >= events[1].timestamp
        assert events[1].timestamp >= events[2].timestamp
    
    @pytest.mark.asyncio
    async def test_get_events_by_type(self, event_store, sample_events):
        """Test filtering events by type."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        # Filter by event type
        crawl_events = await event_store.get_events(
            event_type=EventType.CRAWL_JOB_COMPLETED
        )
        assert len(crawl_events) == 2
        
        dociq_events = await event_store.get_events(
            event_type=EventType.DOCIQ_PROCESSING_COMPLETED
        )
        assert len(dociq_events) == 1
    
    @pytest.mark.asyncio
    async def test_get_events_by_source_service(self, event_store, sample_events):
        """Test filtering events by source service."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        # Filter by source service
        crawling_events = await event_store.get_events(
            source_service="crawling_service"
        )
        assert len(crawling_events) == 2
        
        dociq_events = await event_store.get_events(
            source_service="dociq_service"
        )
        assert len(dociq_events) == 1
    
    @pytest.mark.asyncio
    async def test_get_events_by_correlation_id(self, event_store, sample_events):
        """Test filtering events by correlation ID."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        # Filter by correlation ID
        correlated_events = await event_store.get_events(
            correlation_id="corr123"
        )
        assert len(correlated_events) == 1
        assert correlated_events[0].correlation_id == "corr123"
    
    @pytest.mark.asyncio
    async def test_get_events_by_time_range(self, event_store, sample_events):
        """Test filtering events by time range."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        now = datetime.now(timezone.utc)
        
        # Filter by start time
        recent_events = await event_store.get_events(
            start_time=now - timedelta(hours=1, minutes=30)
        )
        assert len(recent_events) == 2
        
        # Filter by end time
        old_events = await event_store.get_events(
            end_time=now - timedelta(hours=1, minutes=30)
        )
        assert len(old_events) == 1
        
        # Filter by time range
        middle_events = await event_store.get_events(
            start_time=now - timedelta(hours=1, minutes=30),
            end_time=now - timedelta(minutes=30)
        )
        assert len(middle_events) == 1
    
    @pytest.mark.asyncio
    async def test_get_events_with_limit(self, event_store, sample_events):
        """Test limiting number of returned events."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        # Get limited events
        limited_events = await event_store.get_events(limit=2)
        assert len(limited_events) == 2
        
        # Should return newest events first
        assert limited_events[0].timestamp >= limited_events[1].timestamp
    
    @pytest.mark.asyncio
    async def test_get_event_by_id(self, event_store, sample_events):
        """Test getting event by ID."""
        event = sample_events[0]
        await event_store.store_event(event)
        
        # Get event by ID
        retrieved_event = await event_store.get_event_by_id(event.event_id)
        assert retrieved_event is not None
        assert retrieved_event.event_id == event.event_id
        
        # Try to get non-existent event
        non_existent = await event_store.get_event_by_id("non-existent-id")
        assert non_existent is None
    
    @pytest.mark.asyncio
    async def test_delete_old_events(self, event_store, sample_events):
        """Test deleting old events."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        # Delete events older than 1.5 hours
        cutoff_time = datetime.now(timezone.utc) - timedelta(hours=1, minutes=30)
        deleted_count = await event_store.delete_old_events(cutoff_time)
        
        assert deleted_count == 1
        
        # Check remaining events
        remaining_events = await event_store.get_events()
        assert len(remaining_events) == 2
    
    @pytest.mark.asyncio
    async def test_get_event_statistics(self, event_store, sample_events):
        """Test getting event statistics."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        # Get statistics
        stats = await event_store.get_event_statistics()
        
        assert stats["total_events"] == 3
        assert len(stats["event_breakdown"]) == 2  # 2 unique event types
        
        # Check breakdown contains expected data
        breakdown = stats["event_breakdown"]
        crawl_stats = next(
            (item for item in breakdown 
             if item["event_type"] == EventType.CRAWL_JOB_COMPLETED),
            None
        )
        assert crawl_stats is not None
        assert crawl_stats["count"] == 2
    
    @pytest.mark.asyncio
    async def test_get_event_statistics_with_time_range(self, event_store, sample_events):
        """Test getting event statistics with time range."""
        # Store events
        for event in sample_events:
            await event_store.store_event(event)
        
        now = datetime.now(timezone.utc)
        
        # Get statistics for recent events only
        stats = await event_store.get_event_statistics(
            start_time=now - timedelta(hours=1, minutes=30)
        )
        
        assert stats["total_events"] == 2
        assert stats["time_range"]["start_time"] is not None


class TestMongoEventStore:
    """Test cases for MongoEventStore."""
    
    @pytest.fixture
    def mock_mongodb_client(self):
        """Create mock MongoDB client."""
        mock_client = Mock()
        mock_database = Mock()
        mock_collection = Mock()
        
        # Configure mock client to return database when accessed like dict
        mock_client.__getitem__ = Mock(return_value=mock_database)
        mock_database.__getitem__ = Mock(return_value=mock_collection)
        
        # Mock collection methods
        mock_collection.create_index = AsyncMock()
        mock_collection.insert_one = AsyncMock()
        mock_collection.find_one = AsyncMock()
        mock_collection.find = Mock()
        mock_collection.delete_many = AsyncMock()
        mock_collection.aggregate = Mock()
        
        return mock_client, mock_collection
    
    @pytest.fixture
    def mongo_event_store(self, mock_mongodb_client):
        """Create MongoEventStore instance for testing."""
        client, _ = mock_mongodb_client
        return MongoEventStore(client, "test_db", "test_events")
    
    @pytest.fixture
    def sample_event(self):
        """Create sample event for testing."""
        return SystemEvent(
            event_type=EventType.CRAWL_JOB_COMPLETED,
            source_service="test_service",
            data={"job_id": "test123"}
        )
    
    @pytest.mark.asyncio
    async def test_ensure_indexes(self, mongo_event_store, mock_mongodb_client):
        """Test index creation."""
        _, mock_collection = mock_mongodb_client
        
        # Call ensure indexes
        await mongo_event_store._ensure_indexes()
        
        # Check that create_index was called multiple times
        assert mock_collection.create_index.call_count >= 6
        
        # Should not create indexes again
        mock_collection.create_index.reset_mock()
        await mongo_event_store._ensure_indexes()
        assert mock_collection.create_index.call_count == 0
    
    @pytest.mark.asyncio
    async def test_store_event(self, mongo_event_store, mock_mongodb_client, sample_event):
        """Test storing event in MongoDB."""
        _, mock_collection = mock_mongodb_client
        
        success = await mongo_event_store.store_event(sample_event)
        
        assert success
        mock_collection.insert_one.assert_called_once()
        
        # Check document structure
        call_args = mock_collection.insert_one.call_args[0][0]
        assert call_args["_id"] == sample_event.event_id
        assert call_args["event_type"] == sample_event.event_type
    
    @pytest.mark.asyncio
    async def test_store_event_failure(self, mongo_event_store, mock_mongodb_client, sample_event):
        """Test handling store event failure."""
        _, mock_collection = mock_mongodb_client
        mock_collection.insert_one.side_effect = Exception("Database error")
        
        success = await mongo_event_store.store_event(sample_event)
        
        assert not success
    
    @pytest.mark.asyncio
    async def test_get_event_by_id(self, mongo_event_store, mock_mongodb_client, sample_event):
        """Test getting event by ID."""
        _, mock_collection = mock_mongodb_client
        
        # Mock successful find
        event_doc = sample_event.model_dump()
        event_doc["_id"] = sample_event.event_id
        mock_collection.find_one.return_value = event_doc
        
        retrieved_event = await mongo_event_store.get_event_by_id(sample_event.event_id)
        
        assert retrieved_event is not None
        assert retrieved_event.event_id == sample_event.event_id
        mock_collection.find_one.assert_called_once_with({"event_id": sample_event.event_id})
    
    @pytest.mark.asyncio
    async def test_get_event_by_id_not_found(self, mongo_event_store, mock_mongodb_client):
        """Test getting non-existent event by ID."""
        _, mock_collection = mock_mongodb_client
        mock_collection.find_one.return_value = None
        
        retrieved_event = await mongo_event_store.get_event_by_id("non-existent")
        
        assert retrieved_event is None
    
    @pytest.mark.asyncio
    async def test_delete_old_events(self, mongo_event_store, mock_mongodb_client):
        """Test deleting old events."""
        _, mock_collection = mock_mongodb_client
        
        # Mock delete result
        mock_result = Mock()
        mock_result.deleted_count = 5
        mock_collection.delete_many.return_value = mock_result
        
        cutoff_time = datetime.now(timezone.utc) - timedelta(days=7)
        deleted_count = await mongo_event_store.delete_old_events(cutoff_time)
        
        assert deleted_count == 5
        mock_collection.delete_many.assert_called_once_with({
            "timestamp": {"$lt": cutoff_time}
        })
    
    @pytest.mark.asyncio
    async def test_get_event_statistics(self, mongo_event_store, mock_mongodb_client):
        """Test getting event statistics."""
        _, mock_collection = mock_mongodb_client
        
        # Mock aggregation result
        mock_cursor = Mock()
        mock_cursor.to_list = AsyncMock(return_value=[{
            "total_events": 10,
            "event_types": [
                {
                    "event_type": "crawl_job_completed",
                    "source_service": "crawling_service",
                    "count": 5,
                    "avg_retry_count": 0.2
                },
                {
                    "event_type": "dociq_processing_completed",
                    "source_service": "dociq_service",
                    "count": 5,
                    "avg_retry_count": 0.0
                }
            ]
        }])
        mock_collection.aggregate.return_value = mock_cursor
        
        stats = await mongo_event_store.get_event_statistics()
        
        assert stats["total_events"] == 10
        assert len(stats["event_breakdown"]) == 2
        mock_collection.aggregate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_event_statistics_no_results(self, mongo_event_store, mock_mongodb_client):
        """Test getting event statistics with no results."""
        _, mock_collection = mock_mongodb_client
        
        # Mock empty aggregation result
        mock_cursor = Mock()
        mock_cursor.to_list = AsyncMock(return_value=[])
        mock_collection.aggregate.return_value = mock_cursor
        
        stats = await mongo_event_store.get_event_statistics()
        
        assert stats["total_events"] == 0
        assert stats["event_breakdown"] == []


class TestEventStoreInterface:
    """Test cases for EventStore abstract interface."""
    
    def test_event_store_is_abstract(self):
        """Test that EventStore cannot be instantiated directly."""
        with pytest.raises(TypeError):
            EventStore()