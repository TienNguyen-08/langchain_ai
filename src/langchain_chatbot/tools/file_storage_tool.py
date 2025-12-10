"""FileStorage Tool - Save and read files."""

import json
import uuid
import shutil
import logging
from datetime import datetime
from typing import Any, Dict, Optional
from pathlib import Path
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class FileStorageInput(BaseModel):
    """Input schema for FileStorage Tool."""
    operation: str = Field(description="Operation: 'save' or 'read'")
    file_path: str = Field(description="Path to the file")
    content: Optional[str] = Field(default=None, description="Content to save (for save operation)")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="File metadata")


class FileStorageTool(BaseTool):
    """Tool for file storage operations.
    
    Responsibilities:
    - Save files
    - Read files
    """
    
    name: str = "file_storage"
    description: str = "Save and read files from storage"
    args_schema: type[BaseModel] = FileStorageInput
    
    def __init__(self, storage_path: str = "./storage", **kwargs):
        """Initialize File Storage Tool.
        
        Args:
            storage_path: Base path for file storage
            **kwargs: Additional arguments for BaseTool
        """
        super().__init__(**kwargs)
        # Store as private attribute to avoid Pydantic validation issues
        self._storage_path = Path(storage_path)
        self._storage_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (self._storage_path / "document").mkdir(exist_ok=True)
        (self._storage_path / "metadata").mkdir(exist_ok=True)
    
    @property
    def storage_path(self) -> Path:
        """Get the storage path."""
        return self._storage_path
    
    def _run(
        self,
        operation: str,
        file_path: str,
        content: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute file storage operation.
        
        Args:
            operation: Operation type ('save' or 'read')
            file_path: Path to the file
            content: Content to save (for save operation)
            metadata: File metadata
            
        Returns:
            Operation result
        """
        if operation == "save":
            return self._save_file(file_path, content, metadata)
        elif operation == "read":
            return self._read_file(file_path)
        else:
            return {"error": f"Unknown operation: {operation}"}
    
    async def _arun(
        self,
        operation: str,
        file_path: str,
        content: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute file storage operation asynchronously.
        
        Args:
            operation: Operation type ('save' or 'read')
            file_path: Path to the file
            content: Content to save (for save operation)
            metadata: File metadata
            
        Returns:
            Operation result
        """
        import asyncio
        return await asyncio.to_thread(self._run, operation, file_path, content, metadata)
    
    def _save_file(
        self,
        file_path: str,
        content: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        source_file: Optional[str] = None
    ) -> Dict[str, Any]:
        """Save file to storage with enhanced features.
        
        Args:
            file_path: Path to save the file (or original filename)
            content: Text content to save (for text files)
            metadata: File metadata
            source_file: Path to source file to copy (for binary files)
            
        Returns:
            Save result with file ID and metadata
        """
        try:
            # Generate unique file ID
            file_id = str(uuid.uuid4())
            
            # Determine file type and extension
            if source_file:
                source_path = Path(source_file)
                file_ext = source_path.suffix.lower()
                original_filename = source_path.name
            elif file_path:
                file_path_obj = Path(file_path)
                file_ext = file_path_obj.suffix.lower()
                original_filename = file_path_obj.name
            else:
                file_ext = ".txt"
                original_filename = f"file_{file_id}{file_ext}"
            
            # Validate file type
            allowed_extensions = {".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".png", ".jpg", ".jpeg", ".gif", ".bmp"}
            if file_ext not in allowed_extensions and file_ext:
                logger.warning(f"File extension {file_ext} not in allowed list, but proceeding")
            
            # Organize by file type and date
            now = datetime.now()
            date_folder = now.strftime("%Y-%m")
            type_folder = file_ext[1:] if file_ext else "other"
            
            # Create organized directory structure
            organized_path = self._storage_path / "document" / type_folder / date_folder
            organized_path.mkdir(parents=True, exist_ok=True)
            
            # Save file
            if source_file:
                # Copy binary file
                dest_path = organized_path / f"{file_id}{file_ext}"
                shutil.copy2(source_file, dest_path)
                file_size = dest_path.stat().st_size
            elif content:
                # Save text content
                dest_path = organized_path / f"{file_id}{file_ext}"
                dest_path.write_text(content, encoding="utf-8")
                file_size = len(content.encode("utf-8"))
            else:
                return {
                    "success": False,
                    "error": "No content or source_file provided",
                }
            
            # Prepare metadata
            file_metadata = {
                "file_id": file_id,
                "original_filename": original_filename,
                "file_path": str(dest_path),
                "file_type": file_ext,
                "file_size": file_size,
                "upload_date": now.isoformat(),
                "organized_path": str(organized_path),
                **(metadata or {}),
            }
            
            # Save metadata to JSON
            metadata_path = self._storage_path / "metadata" / f"{file_id}.json"
            with open(metadata_path, "w", encoding="utf-8") as f:
                json.dump(file_metadata, f, indent=2, ensure_ascii=False)
            
            return {
                "success": True,
                "file_id": file_id,
                "file_path": str(dest_path),
                "metadata": file_metadata,
            }
        
        except Exception as e:
            logger.error(f"Error saving file: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
            }
    
    def _read_file(self, file_path: str, file_id: Optional[str] = None) -> Dict[str, Any]:
        """Read file from storage with metadata.
        
        Args:
            file_path: Path to the file (or file_id)
            file_id: Optional file ID to look up
            
        Returns:
            File content and metadata
        """
        try:
            # Try to find by file_id first
            if file_id:
                metadata_path = self._storage_path / "metadata" / f"{file_id}.json"
                if metadata_path.exists():
                    with open(metadata_path, "r", encoding="utf-8") as f:
                        metadata = json.load(f)
                    file_path = metadata.get("file_path", file_path)
            
            # Resolve file path
            full_path = Path(file_path)
            if not full_path.is_absolute():
                full_path = self._storage_path / file_path
            
            if not full_path.exists():
                return {"success": False, "error": f"File not found: {file_path}"}
            
            # Load metadata if available
            metadata = {}
            if file_id:
                metadata_path = self._storage_path / "metadata" / f"{file_id}.json"
            else:
                # Try to find metadata by searching
                metadata_dir = self._storage_path / "metadata"
                for meta_file in metadata_dir.glob("*.json"):
                    with open(meta_file, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                        if meta.get("file_path") == str(full_path):
                            metadata = meta
                            break
            
            # Read file content (text files only)
            file_ext = full_path.suffix.lower()
            if file_ext in {".txt", ".json", ".csv", ".md"}:
                try:
                    content = full_path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    content = None
            else:
                # Binary file - return path only
                content = None
            
            return {
                "success": True,
                "file_path": str(full_path),
                "content": content,
                "metadata": metadata,
                "is_binary": content is None,
            }
        
        except Exception as e:
            logger.error(f"Error reading file: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
            }
    
    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        """Get file metadata by file ID.
        
        Args:
            file_id: File ID
            
        Returns:
            File metadata
        """
        metadata_path = self._storage_path / "metadata" / f"{file_id}.json"
        if metadata_path.exists():
            with open(metadata_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"error": f"Metadata not found for file_id: {file_id}"}

