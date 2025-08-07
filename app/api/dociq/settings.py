"""
DocIQ™ Settings API

FastAPI endpoints for managing DocIQ™ configuration and settings.
Provides CRUD operations for DocIQ™ settings with proper validation.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from datetime import datetime

from app.models.pydantic.dociq_settings_models import (
    DocIQSettingsModel,
    DocIQSettingsResponse,
    DocIQSettingsUpdateRequest,
    DocIQSystemStatus,
    DocIQHealthCheck
)
from app.services.database import get_database
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/dociq/settings", tags=["DocIQ Settings"])


@router.get("/", response_model=DocIQSettingsResponse)
async def get_dociq_settings(db=Depends(get_database)):
    """
    Get current DocIQ™ settings
    
    Returns the current DocIQ™ configuration settings from the database.
    If no settings exist, returns default settings.
    """
    try:
        # Try to get settings from database
        settings_doc = await db.dociq_settings.find_one({"active": True})
        
        if settings_doc:
            # Convert MongoDB document to Pydantic model
            settings_data = {k: v for k, v in settings_doc.items() if k != "_id"}
            settings = DocIQSettingsModel(**settings_data)
            
            return DocIQSettingsResponse(
                settings=settings,
                last_updated=settings_doc.get("updated_at"),
                updated_by=settings_doc.get("updated_by"),
                status="active"
            )
        else:
            # Return default settings if none exist
            default_settings = DocIQSettingsModel()
            logger.info("No DocIQ™ settings found, returning defaults")
            
            return DocIQSettingsResponse(
                settings=default_settings,
                status="default"
            )
            
    except Exception as e:
        logger.error(f"Error retrieving DocIQ™ settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve DocIQ™ settings: {str(e)}"
        )


@router.put("/", response_model=DocIQSettingsResponse)
async def update_dociq_settings(
    request: DocIQSettingsUpdateRequest,
    db=Depends(get_database)
):
    """
    Update DocIQ™ settings
    
    Updates the DocIQ™ configuration settings in the database.
    Validates the settings before saving.
    """
    try:
        # Prepare settings data for database
        settings_data = request.settings.dict()
        settings_data.update({
            "updated_at": datetime.utcnow(),
            "updated_by": request.updated_by,
            "active": True
        })
        
        # If this is the first time settings are being saved, set created_at
        existing_settings = await db.dociq_settings.find_one({"active": True})
        if not existing_settings:
            settings_data["created_at"] = datetime.utcnow()
        
        # Update or insert settings
        result = await db.dociq_settings.replace_one(
            {"active": True},
            settings_data,
            upsert=True
        )
        
        if result.acknowledged:
            logger.info(f"DocIQ™ settings updated by {request.updated_by}")
            
            return DocIQSettingsResponse(
                settings=request.settings,
                last_updated=settings_data["updated_at"],
                updated_by=request.updated_by,
                status="active"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save DocIQ™ settings"
            )
            
    except Exception as e:
        logger.error(f"Error updating DocIQ™ settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update DocIQ™ settings: {str(e)}"
        )


@router.post("/reset")
async def reset_dociq_settings(db=Depends(get_database)):
    """
    Reset DocIQ™ settings to defaults
    
    Resets all DocIQ™ settings to their default values.
    This action cannot be undone.
    """
    try:
        # Create default settings
        default_settings = DocIQSettingsModel()
        settings_data = default_settings.dict()
        settings_data.update({
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "updated_by": "system_reset",
            "active": True
        })
        
        # Replace current settings with defaults
        result = await db.dociq_settings.replace_one(
            {"active": True},
            settings_data,
            upsert=True
        )
        
        if result.acknowledged:
            logger.info("DocIQ™ settings reset to defaults")
            return {"message": "DocIQ™ settings reset to defaults successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to reset DocIQ™ settings"
            )
            
    except Exception as e:
        logger.error(f"Error resetting DocIQ™ settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset DocIQ™ settings: {str(e)}"
        )


@router.get("/health", response_model=DocIQSystemStatus)
async def get_dociq_health_status(db=Depends(get_database)):
    """
    Get DocIQ™ system health status
    
    Returns the health status of all DocIQ™ services and components.
    """
    try:
        health_checks = []
        overall_healthy = True
        
        # Check database connection
        try:
            await db.client.admin.command("ping")
            health_checks.append(DocIQHealthCheck(
                service="mongodb",
                status="healthy",
                message="Database connection successful",
                last_check=datetime.utcnow(),
                response_time_ms=10.0  # Placeholder
            ))
        except Exception as e:
            health_checks.append(DocIQHealthCheck(
                service="mongodb",
                status="unhealthy",
                message=f"Database connection failed: {str(e)}",
                last_check=datetime.utcnow()
            ))
            overall_healthy = False
        
        # Check if settings are loaded
        settings_loaded = False
        try:
            settings_doc = await db.dociq_settings.find_one({"active": True})
            settings_loaded = settings_doc is not None
            
            health_checks.append(DocIQHealthCheck(
                service="settings",
                status="healthy" if settings_loaded else "degraded",
                message="Settings loaded" if settings_loaded else "Using default settings",
                last_check=datetime.utcnow()
            ))
        except Exception as e:
            health_checks.append(DocIQHealthCheck(
                service="settings",
                status="unhealthy",
                message=f"Settings check failed: {str(e)}",
                last_check=datetime.utcnow()
            ))
            overall_healthy = False
        
        # TODO: Add ChromaDB health check when implemented
        chromadb_connected = False  # Placeholder
        
        return DocIQSystemStatus(
            overall_status="healthy" if overall_healthy else "degraded",
            services=health_checks,
            settings_loaded=settings_loaded,
            chromadb_connected=chromadb_connected,
            last_updated=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Error checking DocIQ™ health status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check DocIQ™ health status: {str(e)}"
        )


@router.get("/validate")
async def validate_dociq_settings(db=Depends(get_database)):
    """
    Validate current DocIQ™ settings
    
    Validates the current DocIQ™ settings configuration and returns
    any validation errors or warnings.
    """
    try:
        # Get current settings
        settings_doc = await db.dociq_settings.find_one({"active": True})
        
        if not settings_doc:
            return {
                "valid": False,
                "errors": ["No DocIQ™ settings found"],
                "warnings": ["Using default settings"]
            }
        
        # Validate settings using Pydantic model
        try:
            settings_data = {k: v for k, v in settings_doc.items() if k != "_id"}
            DocIQSettingsModel(**settings_data)
            
            return {
                "valid": True,
                "errors": [],
                "warnings": [],
                "message": "DocIQ™ settings are valid"
            }
            
        except Exception as validation_error:
            return {
                "valid": False,
                "errors": [str(validation_error)],
                "warnings": []
            }
            
    except Exception as e:
        logger.error(f"Error validating DocIQ™ settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate DocIQ™ settings: {str(e)}"
        )