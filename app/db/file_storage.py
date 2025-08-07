# File system and cloud storage management
import os
import shutil
import hashlib
import json
from typing import Optional, Dict, Any, List
from pathlib import Path
from datetime import datetime
import mimetypes
import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)

class FileStorageManager:
    """
    File storage manager for handling file operations across different storage locations.
    Manages raw files, processed files, failed downloads, and metadata.
    """
    
    def __init__(self):
        try:
            self.raw_path = Path(settings.raw_files_path)
            self.processed_path = Path(settings.processed_files_path)
            self.failed_path = Path(settings.failed_files_path)
            self.metadata_path = Path(settings.metadata_path)
            
            # Ensure all directories exist
            self._ensure_directories()
        except Exception as e:
            logger.error(f"Failed to initialize FileStorageManager: {e}")
            raise
    
    def _ensure_directories(self):
        """Ensure all storage directories exist"""
        for path in [self.raw_path, self.processed_path, self.failed_path, self.metadata_path]:
            path.mkdir(parents=True, exist_ok=True)  
  
    def _generate_file_id(self, url: str, content: bytes = None) -> str:
        """Generate a unique file ID based on URL and optionally content"""
        hasher = hashlib.sha256()
        hasher.update(url.encode('utf-8'))
        if content:
            hasher.update(content)
        return hasher.hexdigest()[:16]
    
    def _get_file_extension(self, url: str, content_type: str = None) -> str:
        """Determine file extension from URL or content type"""
        # Try to get extension from URL
        parsed_url = Path(url)
        if parsed_url.suffix:
            return parsed_url.suffix.lower()
        
        # Try to get extension from content type
        if content_type:
            extension = mimetypes.guess_extension(content_type)
            if extension:
                return extension.lower()
        
        # Default to .bin for unknown types
        return '.bin'    

    async def store_raw_file(self, url: str, content: bytes, content_type: str = None, 
                           metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Store a raw downloaded file.
        
        Args:
            url: Source URL of the file
            content: File content as bytes
            content_type: MIME type of the content
            metadata: Additional metadata
            
        Returns:
            Dictionary with file information
        """
        try:
            file_id = self._generate_file_id(url, content)
            extension = self._get_file_extension(url, content_type)
            filename = f"{file_id}{extension}"
            file_path = self.raw_path / filename
            
            # Write file content
            with open(file_path, 'wb') as f:
                f.write(content)
            
            # Create metadata
            file_metadata = {
                'file_id': file_id,
                'filename': filename,
                'file_path': str(file_path),
                'source_url': url,
                'content_type': content_type,
                'file_size': len(content),
                'created_at': datetime.utcnow().isoformat(),
                'storage_type': 'raw',
                'metadata': metadata or {}
            }
            
            # Store metadata
            await self._store_metadata(file_id, file_metadata)
            
            logger.info(f"Stored raw file: {filename} ({len(content)} bytes)")
            return file_metadata
            
        except Exception as e:
            logger.error(f"Failed to store raw file from {url}: {e}")
            raise
    
    async def _store_metadata(self, file_id: str, metadata: Dict[str, Any]):
        """Store file metadata"""
        metadata_filename = f"{file_id}_metadata.json"
        metadata_path = self.metadata_path / metadata_filename
        
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, default=str)
    
    async def get_file_metadata(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get file metadata by file ID"""
        metadata_filename = f"{file_id}_metadata.json"
        metadata_path = self.metadata_path / metadata_filename
        
        if metadata_path.exists():
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None