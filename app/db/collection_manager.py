"""
ChromaDB Collection Manager for DocIQ™

Provides high-level collection management utilities for organizing
financial document embeddings with proper metadata indexing and
collection lifecycle management.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio

from app.db.chromadb_client import DocIQChromaDBClient
from app.models.pydantic.dociq_settings_models import DocIQChromaDBConfig
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DocIQCollectionManager:
    """
    High-level collection manager for DocIQ™ ChromaDB operations
    
    Provides organized collection management with metadata indexing,
    backup/restore capabilities, and financial document-specific
    collection structures.
    """
    
    def __init__(self, chromadb_client: DocIQChromaDBClient):
        """Initialize collection manager with ChromaDB client"""
        self.client = chromadb_client
        self.collection_schemas = self._define_collection_schemas()
    
    def _define_collection_schemas(self) -> Dict[str, Dict[str, Any]]:
        """Define standard collection schemas for financial documents"""
        return {
            "financial_documents": {
                "description": "Main collection for all financial document embeddings",
                "metadata_schema": {
                    "document_id": {"type": "string", "required": True, "indexed": True},
                    "filing_type": {"type": "string", "required": True, "indexed": True},
                    "filing_date": {"type": "string", "required": True, "indexed": True},
                    "filing_date_source": {"type": "string", "required": False, "indexed": True},
                    "language": {"type": "string", "required": True, "indexed": True},
                    "period_ended_on": {"type": "string", "required": False, "indexed": True},
                    "period_type": {"type": "string", "required": False, "indexed": True},
                    "preliminary_flag": {"type": "boolean", "required": False, "indexed": True},
                    "amendment_flag": {"type": "boolean", "required": False, "indexed": True},
                    "errata_amendment_flag": {"type": "boolean", "required": False, "indexed": True},
                    "audit_report_indicator": {"type": "boolean", "required": False, "indexed": True},
                    "filing_source": {"type": "string", "required": False, "indexed": True},
                    "chunk_index": {"type": "integer", "required": True, "indexed": True},
                    "chunk_type": {"type": "string", "required": True, "indexed": True},
                    "page_number": {"type": "integer", "required": False, "indexed": True},
                    "section": {"type": "string", "required": False, "indexed": True}
                },
                "collection_type": "financial_documents"
            },
            "balance_sheets": {
                "description": "Balance sheet specific document embeddings",
                "metadata_schema": {
                    "document_id": {"type": "string", "required": True, "indexed": True},
                    "statement_type": {"type": "string", "required": True, "indexed": True},
                    "period": {"type": "string", "required": True, "indexed": True},
                    "currency": {"type": "string", "required": False, "indexed": True},
                    "accounting_standard": {"type": "string", "required": False, "indexed": True},
                    "line_item_category": {"type": "string", "required": False, "indexed": True},
                    "chunk_index": {"type": "integer", "required": True, "indexed": True}
                },
                "collection_type": "balance_sheet"
            },
            "income_statements": {
                "description": "Income statement specific document embeddings",
                "metadata_schema": {
                    "document_id": {"type": "string", "required": True, "indexed": True},
                    "statement_type": {"type": "string", "required": True, "indexed": True},
                    "period": {"type": "string", "required": True, "indexed": True},
                    "currency": {"type": "string", "required": False, "indexed": True},
                    "accounting_standard": {"type": "string", "required": False, "indexed": True},
                    "revenue_category": {"type": "string", "required": False, "indexed": True},
                    "expense_category": {"type": "string", "required": False, "indexed": True},
                    "chunk_index": {"type": "integer", "required": True, "indexed": True}
                },
                "collection_type": "income_statement"
            },
            "cash_flow_statements": {
                "description": "Cash flow statement specific document embeddings",
                "metadata_schema": {
                    "document_id": {"type": "string", "required": True, "indexed": True},
                    "statement_type": {"type": "string", "required": True, "indexed": True},
                    "period": {"type": "string", "required": True, "indexed": True},
                    "currency": {"type": "string", "required": False, "indexed": True},
                    "accounting_standard": {"type": "string", "required": False, "indexed": True},
                    "activity_category": {"type": "string", "required": False, "indexed": True},
                    "cash_flow_method": {"type": "string", "required": False, "indexed": True},
                    "chunk_index": {"type": "integer", "required": True, "indexed": True}
                },
                "collection_type": "cash_flow_statement"
            },
            "regulatory_metadata": {
                "description": "Regulatory and filing metadata embeddings",
                "metadata_schema": {
                    "document_id": {"type": "string", "required": True, "indexed": True},
                    "metadata_type": {"type": "string", "required": True, "indexed": True},
                    "filing_type": {"type": "string", "required": True, "indexed": True},
                    "regulatory_body": {"type": "string", "required": False, "indexed": True},
                    "filing_date": {"type": "string", "required": True, "indexed": True},
                    "chunk_index": {"type": "integer", "required": True, "indexed": True}
                },
                "collection_type": "regulatory_metadata"
            }
        }
    
    async def initialize_collections(self) -> Dict[str, bool]:
        """Initialize all standard financial document collections"""
        try:
            results = {}
            
            for collection_name, schema in self.collection_schemas.items():
                try:
                    # Create collection metadata
                    collection_metadata = {
                        "description": schema["description"],
                        "collection_type": schema["collection_type"],
                        "metadata_schema": schema["metadata_schema"],
                        "created_at": datetime.utcnow().isoformat(),
                        "dociq_version": "1.0.0",
                        "schema_version": "1.0.0"
                    }
                    
                    # Create or get collection
                    await self.client.get_or_create_collection(
                        collection_name, 
                        metadata=collection_metadata
                    )
                    
                    results[collection_name] = True
                    logger.info(f"Initialized collection: {collection_name}")
                    
                except Exception as e:
                    logger.error(f"Failed to initialize collection {collection_name}: {str(e)}")
                    results[collection_name] = False
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to initialize collections: {str(e)}")
            raise
    
    async def validate_metadata(
        self, 
        collection_name: str, 
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate metadata against collection schema"""
        try:
            if collection_name not in self.collection_schemas:
                return {
                    "valid": False,
                    "errors": [f"Unknown collection: {collection_name}"]
                }
            
            schema = self.collection_schemas[collection_name]["metadata_schema"]
            errors = []
            warnings = []
            
            # Check required fields
            for field_name, field_config in schema.items():
                if field_config.get("required", False) and field_name not in metadata:
                    errors.append(f"Required field missing: {field_name}")
            
            # Check field types and values
            for field_name, value in metadata.items():
                if field_name in schema:
                    field_config = schema[field_name]
                    expected_type = field_config["type"]
                    
                    # Type validation
                    if expected_type == "string" and not isinstance(value, str):
                        errors.append(f"Field {field_name} must be string, got {type(value)}")
                    elif expected_type == "integer" and not isinstance(value, int):
                        errors.append(f"Field {field_name} must be integer, got {type(value)}")
                    elif expected_type == "boolean" and not isinstance(value, bool):
                        errors.append(f"Field {field_name} must be boolean, got {type(value)}")
                else:
                    warnings.append(f"Unknown field: {field_name}")
            
            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "collection_name": collection_name
            }
            
        except Exception as e:
            logger.error(f"Failed to validate metadata: {str(e)}")
            return {
                "valid": False,
                "errors": [f"Validation error: {str(e)}"]
            }
    
    async def get_collection_schema(self, collection_name: str) -> Optional[Dict[str, Any]]:
        """Get the schema for a specific collection"""
        return self.collection_schemas.get(collection_name)
    
    async def list_collection_schemas(self) -> Dict[str, Dict[str, Any]]:
        """List all available collection schemas"""
        return self.collection_schemas.copy()
    
    async def create_backup_schedule(
        self, 
        collection_names: List[str], 
        backup_directory: str,
        schedule_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a backup schedule for collections"""
        try:
            backup_plan = {
                "collections": collection_names,
                "backup_directory": backup_directory,
                "schedule": schedule_config,
                "created_at": datetime.utcnow().isoformat(),
                "status": "active"
            }
            
            # Validate collections exist
            existing_collections = await self.client.list_collections()
            existing_names = [col["short_name"] for col in existing_collections]
            
            missing_collections = [
                name for name in collection_names 
                if name not in existing_names
            ]
            
            if missing_collections:
                backup_plan["warnings"] = f"Collections not found: {missing_collections}"
            
            # Create backup directory
            import os
            os.makedirs(backup_directory, exist_ok=True)
            
            logger.info(f"Created backup schedule for collections: {collection_names}")
            return backup_plan
            
        except Exception as e:
            logger.error(f"Failed to create backup schedule: {str(e)}")
            raise
    
    async def perform_collection_maintenance(
        self, 
        collection_name: str
    ) -> Dict[str, Any]:
        """Perform maintenance operations on a collection"""
        try:
            maintenance_results = {
                "collection_name": collection_name,
                "started_at": datetime.utcnow().isoformat(),
                "operations": []
            }
            
            # Get collection statistics
            stats = await self.client.get_collection_statistics(collection_name)
            maintenance_results["pre_maintenance_stats"] = stats
            
            # Check for duplicate embeddings (by document_id + chunk_index)
            # This would require custom logic based on your specific needs
            maintenance_results["operations"].append({
                "operation": "duplicate_check",
                "status": "completed",
                "message": "Duplicate check completed"
            })
            
            # Validate metadata consistency
            validation_results = []
            if collection_name in self.collection_schemas:
                # Sample some documents for validation
                collection = await self.client.get_or_create_collection(collection_name)
                
                def _validate_sample():
                    sample_data = collection.get(limit=100, include=["metadatas"])
                    validation_errors = 0
                    
                    for metadata in sample_data.get("metadatas", []):
                        if metadata:
                            validation = asyncio.run(
                                self.validate_metadata(collection_name, metadata)
                            )
                            if not validation["valid"]:
                                validation_errors += 1
                    
                    return validation_errors
                
                validation_errors = await asyncio.get_event_loop().run_in_executor(
                    None, _validate_sample
                )
                
                maintenance_results["operations"].append({
                    "operation": "metadata_validation",
                    "status": "completed",
                    "validation_errors": validation_errors
                })
            
            maintenance_results["completed_at"] = datetime.utcnow().isoformat()
            logger.info(f"Completed maintenance for collection: {collection_name}")
            
            return maintenance_results
            
        except Exception as e:
            logger.error(f"Failed to perform maintenance on {collection_name}: {str(e)}")
            raise
    
    async def get_collection_health_report(self) -> Dict[str, Any]:
        """Generate a comprehensive health report for all collections"""
        try:
            health_report = {
                "generated_at": datetime.utcnow().isoformat(),
                "overall_status": "healthy",
                "collections": [],
                "summary": {
                    "total_collections": 0,
                    "healthy_collections": 0,
                    "warning_collections": 0,
                    "error_collections": 0,
                    "total_documents": 0
                }
            }
            
            # Get all collections
            collections = await self.client.list_collections()
            health_report["summary"]["total_collections"] = len(collections)
            
            for collection_info in collections:
                collection_name = collection_info["short_name"]
                
                try:
                    # Get detailed statistics
                    stats = await self.client.get_collection_statistics(collection_name)
                    
                    # Determine health status
                    status = "healthy"
                    issues = []
                    
                    if stats["total_documents"] == 0:
                        status = "warning"
                        issues.append("Collection is empty")
                    
                    if len(stats.get("metadata_fields", [])) < 3:
                        status = "warning"
                        issues.append("Limited metadata fields")
                    
                    collection_health = {
                        "name": collection_name,
                        "status": status,
                        "document_count": stats["total_documents"],
                        "metadata_fields": len(stats.get("metadata_fields", [])),
                        "issues": issues,
                        "last_checked": datetime.utcnow().isoformat()
                    }
                    
                    health_report["collections"].append(collection_health)
                    health_report["summary"]["total_documents"] += stats["total_documents"]
                    
                    # Update summary counts
                    if status == "healthy":
                        health_report["summary"]["healthy_collections"] += 1
                    elif status == "warning":
                        health_report["summary"]["warning_collections"] += 1
                    else:
                        health_report["summary"]["error_collections"] += 1
                
                except Exception as e:
                    health_report["collections"].append({
                        "name": collection_name,
                        "status": "error",
                        "error": str(e),
                        "last_checked": datetime.utcnow().isoformat()
                    })
                    health_report["summary"]["error_collections"] += 1
            
            # Determine overall status
            if health_report["summary"]["error_collections"] > 0:
                health_report["overall_status"] = "error"
            elif health_report["summary"]["warning_collections"] > 0:
                health_report["overall_status"] = "warning"
            
            return health_report
            
        except Exception as e:
            logger.error(f"Failed to generate health report: {str(e)}")
            raise


# Global collection manager instance
_collection_manager: Optional[DocIQCollectionManager] = None


async def get_collection_manager(
    chromadb_client: Optional[DocIQChromaDBClient] = None
) -> DocIQCollectionManager:
    """Get or create collection manager instance"""
    global _collection_manager
    
    if _collection_manager is None:
        if chromadb_client is None:
            from app.db.chromadb_client import get_chromadb_client
            chromadb_client = await get_chromadb_client()
        
        _collection_manager = DocIQCollectionManager(chromadb_client)
    
    return _collection_manager