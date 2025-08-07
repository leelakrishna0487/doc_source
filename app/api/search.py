"""
Unified Search API for Cross-System Document and Data Search

This module provides unified search capabilities across both crawled documents
and extracted financial data, supporting both metadata-based queries against
MongoDB and semantic search against ChromaDB embeddings.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime
import logging

from app.services.vector_search_service import VectorSearchService
from app.db.mongodb import get_database
from app.db.chromadb_client import get_chromadb_client
from app.models.pydantic.api_models import SearchResult, SearchResults
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/search", tags=["search"])


class SearchQuery(BaseModel):
    """Search query model for unified search"""
    
    # Query text
    query: str = Field(
        description="Search query text"
    )
    
    # Search options
    search_type: str = Field(
        default="hybrid",
        description="Type of search: 'semantic', 'metadata', or 'hybrid'"
    )
    
    # Filters
    document_types: Optional[List[str]] = Field(
        default=None,
        description="Filter by document types"
    )
    companies: Optional[List[str]] = Field(
        default=None,
        description="Filter by company names"
    )
    date_from: Optional[datetime] = Field(
        default=None,
        description="Filter documents from this date"
    )
    date_to: Optional[datetime] = Field(
        default=None,
        description="Filter documents to this date"
    )
    
    # Financial data filters
    financial_metrics: Optional[List[str]] = Field(
        default=None,
        description="Filter by financial metrics (revenue, assets, etc.)"
    )
    min_confidence: Optional[float] = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Minimum confidence score for results"
    )
    
    # Pagination
    limit: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Maximum number of results to return"
    )
    offset: int = Field(
        default=0,
        ge=0,
        description="Number of results to skip"
    )
    
    # Semantic search options
    similarity_threshold: Optional[float] = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Minimum similarity threshold for semantic search"
    )


# Dependency functions

async def get_vector_search_service() -> VectorSearchService:
    """Get vector search service instance"""
    try:
        from app.services.vector_search_service import get_vector_search_service
        return await get_vector_search_service()
    except Exception as e:
        logger.error(f"Failed to get vector search service: {e}")
        raise HTTPException(
            status_code=500,
            detail="Search service unavailable"
        )


# Search endpoints

@router.post("/", response_model=SearchResults)
async def search_documents_and_data(
    query: SearchQuery,
    vector_service: VectorSearchService = Depends(get_vector_search_service)
):
    """
    Unified search across crawled documents and extracted financial data.
    Searches both MongoDB metadata and ChromaDB embeddings.
    
    Args:
        query: Search query with filters and options
        vector_service: Vector search service
        
    Returns:
        SearchResults: Unified search results
    """
    start_time = datetime.utcnow()
    
    try:
        logger.info(f"Executing unified search: '{query.query}' (type: {query.search_type})")
        
        # Execute search based on type
        if query.search_type == "semantic":
            results = await _semantic_search(query, vector_service)
        elif query.search_type == "metadata":
            results = await _metadata_search(query)
        else:  # hybrid
            results = await _hybrid_search(query, vector_service)
        
        # Calculate search time
        end_time = datetime.utcnow()
        search_time_ms = (end_time - start_time).total_seconds() * 1000
        
        # Build aggregations
        document_type_counts = {}
        company_counts = {}
        
        for result in results:
            # Count document types
            doc_type = result.document_type
            document_type_counts[doc_type] = document_type_counts.get(doc_type, 0) + 1
            
            # Count companies
            if result.company:
                company_counts[result.company] = company_counts.get(result.company, 0) + 1
        
        # Apply pagination
        total_count = len(results)
        paginated_results = results[query.offset:query.offset + query.limit]
        has_more = query.offset + query.limit < total_count
        
        logger.info(f"Search completed: {total_count} results in {search_time_ms:.2f}ms")
        
        return SearchResults(
            results=paginated_results,
            total_count=total_count,
            query=query.query,
            search_type=query.search_type,
            search_time_ms=search_time_ms,
            document_type_counts=document_type_counts,
            company_counts=company_counts,
            limit=query.limit,
            offset=query.offset,
            has_more=has_more
        )
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/suggestions")
async def get_search_suggestions(
    q: str = Query(..., description="Partial query for suggestions"),
    limit: int = Query(10, ge=1, le=20, description="Maximum number of suggestions")
):
    """
    Get search suggestions based on partial query.
    
    Args:
        q: Partial query string
        limit: Maximum number of suggestions
        
    Returns:
        Dict[str, Any]: Search suggestions
    """
    try:
        db = await get_database()
        
        # Get suggestions from document titles and companies
        suggestions = []
        
        # Search document titles
        title_cursor = db.crawl_jobs.aggregate([
            {"$unwind": "$documents"},
            {"$match": {"documents.title": {"$regex": q, "$options": "i"}}},
            {"$group": {"_id": "$documents.title"}},
            {"$limit": limit // 2}
        ])
        
        async for doc in title_cursor:
            if doc["_id"]:
                suggestions.append({
                    "text": doc["_id"],
                    "type": "document_title"
                })
        
        # Search company names
        company_cursor = db.dociq_extractions.aggregate([
            {"$match": {"extraction_results.company": {"$regex": q, "$options": "i"}}},
            {"$group": {"_id": "$extraction_results.company"}},
            {"$limit": limit // 2}
        ])
        
        async for doc in company_cursor:
            if doc["_id"]:
                suggestions.append({
                    "text": doc["_id"],
                    "type": "company"
                })
        
        return {
            "query": q,
            "suggestions": suggestions[:limit]
        }
        
    except Exception as e:
        logger.error(f"Failed to get search suggestions: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get search suggestions: {str(e)}"
        )


@router.get("/filters")
async def get_search_filters():
    """
    Get available search filters and their values.
    
    Returns:
        Dict[str, Any]: Available search filters
    """
    try:
        db = await get_database()
        
        # Get document types
        doc_types_cursor = db.crawl_jobs.aggregate([
            {"$unwind": "$financial_documents"},
            {"$group": {"_id": "$financial_documents.document_type", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ])
        
        document_types = []
        async for doc in doc_types_cursor:
            if doc["_id"]:
                document_types.append({
                    "value": doc["_id"],
                    "count": doc["count"]
                })
        
        # Get companies
        companies_cursor = db.dociq_extractions.aggregate([
            {"$group": {"_id": "$extraction_results.company", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 50}
        ])
        
        companies = []
        async for doc in companies_cursor:
            if doc["_id"]:
                companies.append({
                    "value": doc["_id"],
                    "count": doc["count"]
                })
        
        # Get financial metrics
        financial_metrics = [
            "revenue", "total_assets", "total_liabilities", "shareholders_equity",
            "net_income", "operating_income", "cash_flow_from_operations",
            "current_assets", "current_liabilities", "long_term_debt"
        ]
        
        return {
            "document_types": document_types,
            "companies": companies,
            "financial_metrics": financial_metrics,
            "date_range": {
                "min_date": "2020-01-01",
                "max_date": datetime.utcnow().strftime("%Y-%m-%d")
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get search filters: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get search filters: {str(e)}"
        )


# Search implementation functions

async def _semantic_search(
    query: SearchQuery,
    vector_service: VectorSearchService
) -> List[SearchResult]:
    """Perform semantic search using ChromaDB embeddings"""
    try:
        # Execute semantic search
        search_results = await vector_service.search(
            query_text=query.query,
            limit=query.limit + query.offset,  # Get more for filtering
            similarity_threshold=query.similarity_threshold or 0.7
        )
        
        results = []
        for result in search_results:
            # Apply filters
            if not _passes_filters(result, query):
                continue
            
            # Convert to SearchResult
            search_result = SearchResult(
                document_id=result.get("document_id", ""),
                document_type=result.get("document_type", "unknown"),
                title=result.get("title"),
                source_url=result.get("source_url"),
                content_snippet=result.get("content_snippet"),
                extracted_data=result.get("extracted_data"),
                company=result.get("company"),
                filing_date=result.get("filing_date"),
                document_date=result.get("document_date"),
                relevance_score=result.get("similarity_score", 0.0),
                confidence_score=result.get("confidence_score"),
                source_type=result.get("source_type", "unknown"),
                crawl_job_id=result.get("crawl_job_id")
            )
            
            results.append(search_result)
        
        # Sort by relevance score
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return results
        
    except Exception as e:
        logger.error(f"Semantic search failed: {e}")
        return []


async def _metadata_search(query: SearchQuery) -> List[SearchResult]:
    """Perform metadata-based search using MongoDB"""
    try:
        db = await get_database()
        
        # Build MongoDB query
        mongo_query = {"$text": {"$search": query.query}}
        
        # Add filters
        if query.document_types:
            mongo_query["document_type"] = {"$in": query.document_types}
        
        if query.companies:
            mongo_query["company"] = {"$in": query.companies}
        
        if query.date_from or query.date_to:
            date_filter = {}
            if query.date_from:
                date_filter["$gte"] = query.date_from
            if query.date_to:
                date_filter["$lte"] = query.date_to
            mongo_query["document_date"] = date_filter
        
        if query.min_confidence:
            mongo_query["confidence_score"] = {"$gte": query.min_confidence}
        
        # Search in crawl jobs
        crawl_cursor = db.crawl_jobs.find(mongo_query).limit(query.limit + query.offset)
        
        results = []
        async for doc in crawl_cursor:
            # Convert to SearchResult
            search_result = SearchResult(
                document_id=doc.get("job_id", ""),
                document_type=doc.get("document_type", "crawl_job"),
                title=doc.get("job_name"),
                source_url=doc.get("source_url"),
                content_snippet=doc.get("description", "")[:200],
                company=doc.get("company"),
                filing_date=doc.get("created_at"),
                document_date=doc.get("created_at"),
                relevance_score=1.0,  # MongoDB doesn't provide relevance scores
                confidence_score=doc.get("confidence_score"),
                source_type="crawl_job",
                crawl_job_id=doc.get("job_id")
            )
            
            results.append(search_result)
        
        return results
        
    except Exception as e:
        logger.error(f"Metadata search failed: {e}")
        return []


async def _hybrid_search(
    query: SearchQuery,
    vector_service: VectorSearchService
) -> List[SearchResult]:
    """Perform hybrid search combining semantic and metadata search"""
    try:
        # Execute both searches in parallel
        import asyncio
        
        semantic_task = asyncio.create_task(_semantic_search(query, vector_service))
        metadata_task = asyncio.create_task(_metadata_search(query))
        
        semantic_results, metadata_results = await asyncio.gather(
            semantic_task, metadata_task, return_exceptions=True
        )
        
        # Handle exceptions
        if isinstance(semantic_results, Exception):
            logger.error(f"Semantic search failed in hybrid: {semantic_results}")
            semantic_results = []
        
        if isinstance(metadata_results, Exception):
            logger.error(f"Metadata search failed in hybrid: {metadata_results}")
            metadata_results = []
        
        # Combine and deduplicate results
        combined_results = {}
        
        # Add semantic results with higher weight
        for result in semantic_results:
            result.relevance_score *= 1.2  # Boost semantic results
            combined_results[result.document_id] = result
        
        # Add metadata results
        for result in metadata_results:
            if result.document_id in combined_results:
                # Combine scores
                existing = combined_results[result.document_id]
                existing.relevance_score = (existing.relevance_score + result.relevance_score) / 2
            else:
                combined_results[result.document_id] = result
        
        # Convert to list and sort
        results = list(combined_results.values())
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return results
        
    except Exception as e:
        logger.error(f"Hybrid search failed: {e}")
        return []


def _passes_filters(result: Dict[str, Any], query: SearchQuery) -> bool:
    """Check if a result passes the query filters"""
    
    # Document type filter
    if query.document_types:
        doc_type = result.get("document_type", "unknown")
        if doc_type not in query.document_types:
            return False
    
    # Company filter
    if query.companies:
        company = result.get("company")
        if not company or company not in query.companies:
            return False
    
    # Date filters
    doc_date = result.get("document_date")
    if doc_date:
        if isinstance(doc_date, str):
            try:
                doc_date = datetime.fromisoformat(doc_date.replace('Z', '+00:00'))
            except:
                doc_date = None
        
        if doc_date:
            if query.date_from and doc_date < query.date_from:
                return False
            if query.date_to and doc_date > query.date_to:
                return False
    
    # Confidence filter
    if query.min_confidence:
        confidence = result.get("confidence_score", 0.0)
        if confidence < query.min_confidence:
            return False
    
    return True


@router.get("/health")
async def get_search_health():
    """
    Get health status of search services.
    
    Returns:
        Dict[str, Any]: Health status information
    """
    try:
        health_status = {
            "service": "search",
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "components": {}
        }
        
        # Check MongoDB
        try:
            db = await get_database()
            await db.command("ping")
            health_status["components"]["mongodb"] = {
                "status": "healthy",
                "details": "Connection successful"
            }
        except Exception as e:
            health_status["components"]["mongodb"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        
        # Check ChromaDB
        try:
            chromadb_client = await get_chromadb_client()
            collections = chromadb_client.list_collections()
            health_status["components"]["chromadb"] = {
                "status": "healthy",
                "details": f"{len(collections)} collections available"
            }
        except Exception as e:
            health_status["components"]["chromadb"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        
        # Check vector search service
        try:
            vector_service = await get_vector_search_service()
            health_status["components"]["vector_search"] = {
                "status": "healthy",
                "details": "Service available"
            }
        except Exception as e:
            health_status["components"]["vector_search"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        
        return health_status
        
    except Exception as e:
        logger.error(f"Search health check failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Health check failed: {str(e)}"
        )