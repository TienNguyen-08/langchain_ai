"""FileUploadNode - Handles file upload, extraction, embedding, and indexing."""

import logging
from typing import Any, Dict
from typing_extensions import TypedDict
from pathlib import Path
from langchain_core.messages import BaseMessage

logger = logging.getLogger(__name__)


class FileUploadState(TypedDict):
    """State for File Upload Node."""
    messages: list[BaseMessage]
    file_path: str
    file_metadata: Dict[str, Any]
    processing_status: str
    chunk_ids: list[str]
    metadata: Dict[str, Any]


class FileUploadNode:
    """FileUploadNode handles file upload workflow.
    
    Responsibilities:
    - Receive file → save → extract → embed → index
    """
    
    def __init__(
        self,
        file_storage_tool: Any = None,
        document_processor: Any = None,
        document_intelligence_agent: Any = None,
        document_indexer: Any = None
    ):
        """Initialize File Upload Node.
        
        Args:
            file_storage_tool: Tool for file storage operations
            document_processor: Tool for document processing
            document_intelligence_agent: Agent for document intelligence
            document_indexer: Document indexer tool for indexing uploaded files
        """
        self.file_storage_tool = file_storage_tool
        self.document_processor = document_processor
        self.document_intelligence_agent = document_intelligence_agent
        self.document_indexer = document_indexer
    
    async def __call__(self, state: FileUploadState) -> FileUploadState:
        """Process file upload workflow.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with processing results
        """
        # Ensure metadata dict exists
        if "metadata" not in state:
            state["metadata"] = {}
        
        file_path = state.get("file_path", "")
        
        # Try to extract file path from messages if not provided
        if not file_path:
            file_path = self._extract_file_path_from_messages(state.get("messages", []))
            if file_path:
                logger.info(f"Extracted file path from messages: {file_path}")
        
        if not file_path:
            # Log debug information
            messages = state.get("messages", [])
            logger.warning("No file path found. State keys: %s", list(state.keys()))
            logger.warning("Message count: %d", len(messages))
            
            # Log detailed message info for debugging
            if messages:
                last_msg = messages[-1]
                logger.warning("Last message type: %s", type(last_msg).__name__)
                if isinstance(last_msg, dict):
                    logger.warning("Last message keys: %s", list(last_msg.keys()))
                    if "attachments" in last_msg:
                        logger.warning("Attachments: %s", last_msg["attachments"])
                    if "content" in last_msg:
                        content = last_msg["content"]
                        logger.warning("Content type: %s", type(content).__name__)
                        if isinstance(content, list):
                            logger.warning("Content items: %d", len(content))
                            for i, item in enumerate(content[:3]):  # Log first 3 items
                                logger.warning("Content item %d: %s", i, type(item).__name__)
                                if isinstance(item, dict):
                                    logger.warning("Content item %d keys: %s", i, list(item.keys())[:10])
            
            state["processing_status"] = "error"
            state["metadata"]["error"] = (
                "No file path found. Please ensure:\n"
                "1. You have attached a file in the Messages input (using the paperclip icon)\n"
                "2. OR provide file_path in the Input panel\n"
                "3. Supported file types: .pdf, .docx, .doc, .xlsx, .xls, .txt"
            )
            state["metadata"]["debug_info"] = {
                "state_keys": list(state.keys()),
                "has_messages": bool(messages),
                "message_count": len(messages),
                "last_message_type": type(messages[-1]).__name__ if messages else None,
                "last_message_keys": list(messages[-1].keys()) if messages and isinstance(messages[-1], dict) else None,
            }
            return state
        
        try:
            # Step 1: Save file to document folder
            state["processing_status"] = "saving"
            saved_file = await self._save_file(file_path, state.get("file_metadata", {}))
            logger.info(f"File saved successfully to: {saved_file}")
            
            # Step 2: Read file from document folder
            state["processing_status"] = "reading"
            file_content = await self._read_file(saved_file)
            logger.info(f"File read successfully from document folder: {saved_file}")
            
            # Step 3: Extract content from the saved file
            state["processing_status"] = "extracting"
            extracted_content = await self._extract_content(saved_file)
            text_length = len(extracted_content.get('text', ''))
            logger.info(f"Content extracted: {text_length} characters")
            
            # Check if extraction was successful
            if text_length == 0 and not extracted_content.get("tables"):
                error_msg = extracted_content.get("metadata", {}).get("error", "Unknown error")
                logger.warning(f"Content extraction may have failed: {error_msg}")
                state["metadata"]["extraction_warning"] = error_msg
            
            # Step 4: Process and index
            state["processing_status"] = "indexing"
            chunk_ids = await self._process_and_index(saved_file, extracted_content)
            
            state["processing_status"] = "completed"
            state["chunk_ids"] = chunk_ids
            state["file_path"] = saved_file
            # Store extracted content in metadata for answer node to generate summary
            state["metadata"]["extracted_content"] = extracted_content
            state["metadata"]["file_upload_completed"] = True
            state["metadata"]["file_content_preview"] = file_content.get("preview", "") if isinstance(file_content, dict) else ""
            
        except Exception as e:
            state["processing_status"] = "error"
            state["metadata"]["error"] = str(e)
        
        return state
    
    async def _save_file(self, file_path: str, metadata: Dict[str, Any]) -> str:
        """Save uploaded file to document folder.
        
        Args:
            file_path: Path to the uploaded file
            metadata: File metadata
            
        Returns:
            Path to saved file in document folder
        """
        import shutil
        import asyncio
        from datetime import datetime
        
        # Validate file exists (non-blocking)
        source_path = Path(file_path)
        file_exists = await asyncio.to_thread(source_path.exists)
        if not file_exists:
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Create document folder if it doesn't exist (non-blocking)
        document_folder = Path("./document")
        await asyncio.to_thread(document_folder.mkdir, parents=True, exist_ok=True)
        
        # Generate destination filename (preserve original name or use timestamp)
        filename = source_path.name
        # If file already exists, add timestamp (non-blocking check)
        dest_path = document_folder / filename
        dest_exists = await asyncio.to_thread(dest_path.exists)
        if dest_exists:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_parts = source_path.stem, timestamp, source_path.suffix
            filename = f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
            dest_path = document_folder / filename
        
        # Copy file to document folder (non-blocking)
        await asyncio.to_thread(shutil.copy2, source_path, dest_path)
        logger.info(f"File saved to document folder: {dest_path}")
        
        # Store metadata if file_storage_tool is available
        if self.file_storage_tool:
            try:
                await self.file_storage_tool._arun(
                    operation="save",
                    file_path=f"document/{filename}",
                    metadata=metadata
                )
            except Exception as e:
                logger.warning(f"Failed to save metadata: {e}")
        
        return str(dest_path)
    
    async def _read_file(self, file_path: str) -> Dict[str, Any]:
        """Read file from document folder.
        
        Args:
            file_path: Path to the file in document folder
            
        Returns:
            File content information
        """
        import asyncio
        
        file_path_obj = Path(file_path)
        
        # Check if file exists (non-blocking)
        file_exists = await asyncio.to_thread(file_path_obj.exists)
        if not file_exists:
            logger.warning(f"File not found when trying to read: {file_path}")
            return {"error": f"File not found: {file_path}", "preview": ""}
        
        # Get file info (non-blocking)
        file_size = await asyncio.to_thread(lambda: file_path_obj.stat().st_size)
        file_extension = file_path_obj.suffix.lower()
        
        # For text files, read a preview (non-blocking)
        preview = ""
        if file_extension in [".txt", ".md"]:
            try:
                content = await asyncio.to_thread(file_path_obj.read_text, encoding="utf-8")
                preview = content[:500] + "..." if len(content) > 500 else content
            except Exception as e:
                logger.warning(f"Could not read text preview: {e}")
        
        logger.info(f"File read: {file_path_obj.name} ({file_size} bytes, {file_extension})")
        
        return {
            "file_path": str(file_path),
            "file_name": file_path_obj.name,
            "file_size": file_size,
            "file_extension": file_extension,
            "preview": preview,
        }
    
    async def _extract_content(self, file_path: str) -> Dict[str, Any]:
        """Extract content from file using DocumentProcessingTool.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted content
        """
        if not self.document_processor:
            logger.warning("Document processor not initialized, returning empty content")
            return {
                "text": "",
                "tables": [],
                "metadata": {},
            }
        
        # Resolve file path to absolute path (non-blocking)
        import asyncio
        file_path_obj = Path(file_path)
        
        # Check if absolute (non-blocking)
        is_absolute = await asyncio.to_thread(file_path_obj.is_absolute)
        if not is_absolute:
            # If relative path, resolve it (non-blocking - resolve() may call os.getcwd())
            file_path_obj = await asyncio.to_thread(file_path_obj.resolve)
        file_path_abs = str(file_path_obj)
        
        # Verify file exists before parsing
        file_exists = await asyncio.to_thread(file_path_obj.exists)
        if not file_exists:
            error_msg = f"File not found for extraction: {file_path_abs}"
            logger.error(error_msg)
            return {
                "text": "",
                "tables": [],
                "metadata": {"error": error_msg},
            }
        
        logger.info(f"Extracting content from file: {file_path_abs} (exists: {file_exists})")
        
        try:
            # Use DocumentProcessingTool to parse the document
            parse_result = await self.document_processor._arun(
                file_path=file_path_abs,
                operation="parse",
                options=None
            )
            
            logger.info(f"Parse result success: {parse_result.get('success', False)}")
            if not parse_result.get("success", False):
                error_msg = parse_result.get('error', 'Unknown error')
                logger.error(f"Failed to parse document: {error_msg}")
                logger.error(f"Parse result keys: {list(parse_result.keys())}")
                return {
                    "text": "",
                    "tables": [],
                    "metadata": {"error": error_msg, "parse_result": parse_result},
                }
            
            # Extract text content
            extracted_text = parse_result.get("text", "")
            logger.info(f"Extracted text length: {len(extracted_text)} characters")
            
            # Extract tables if available (for Excel files)
            tables = []
            if "sheets_data" in parse_result:
                # Excel file - convert sheets_data to table format
                for sheet_name, sheet_data in parse_result["sheets_data"].items():
                    tables.append({
                        "sheet_name": sheet_name,
                        "data": sheet_data,
                        "rows": len(sheet_data) if isinstance(sheet_data, list) else 0,
                    })
                logger.info(f"Extracted {len(tables)} sheet(s) from Excel file")
            elif "tables" in parse_result:
                tables = parse_result["tables"]
                logger.info(f"Extracted {len(tables)} table(s)")
            
            result = {
                "text": extracted_text,
                "tables": tables,
                "metadata": {
                    **parse_result.get("metadata", {}),
                    "file_type": parse_result.get("file_type", ""),
                    "pages": parse_result.get("pages", 0),
                },
            }
            
            logger.info(f"Content extraction completed. Text: {len(result['text'])} chars, Tables: {len(result['tables'])}")
            return result
            
        except Exception as e:
            logger.error(f"Error extracting content from {file_path_abs}: {str(e)}", exc_info=True)
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                "text": "",
                "tables": [],
                "metadata": {"error": str(e), "traceback": traceback.format_exc()},
            }
    
    async def _process_and_index(
        self,
        file_path: str,
        extracted_content: Dict[str, Any]
    ) -> list[str]:
        """Process document and index into VectorDB.
        
        Args:
            file_path: Path to the file
            extracted_content: Extracted content
            
        Returns:
            List of chunk IDs
        """
        chunk_ids = []
        
        # Index file using document_indexer if available
        if self.document_indexer:
            try:
                logger.info(f"Indexing file: {file_path}")
                index_result = await self.document_indexer._index_file(file_path)
                
                if index_result.get("success"):
                    logger.info(f"File indexed successfully: {file_path}")
                    # Store file path in metadata for retrieval
                    if "metadata" not in extracted_content:
                        extracted_content["metadata"] = {}
                    extracted_content["metadata"]["indexed"] = True
                    extracted_content["metadata"]["indexed_file_path"] = file_path
                else:
                    error = index_result.get("error", "Unknown error")
                    logger.warning(f"Failed to index file {file_path}: {error}")
            except Exception as e:
                logger.error(f"Error indexing file {file_path}: {str(e)}", exc_info=True)
        
        # Also try document_intelligence_agent if available
        if self.document_intelligence_agent:
            try:
                result = await self.document_intelligence_agent.process_document(
                    file_path,
                    metadata=extracted_content.get("metadata", {})
                )
                chunk_ids = result.get("chunk_ids", [])
            except Exception as e:
                logger.warning(f"Document intelligence agent error: {str(e)}")
        
        return chunk_ids
    
    def _extract_file_path_from_messages(self, messages: list) -> str:
        """Extract file path from messages (e.g., from file attachments).
        
        Args:
            messages: List of messages
            
        Returns:
            File path if found, empty string otherwise
        """
        # Check last message for file attachments
        if not messages:
            return ""
        
        last_msg = messages[-1]
        
        # Handle dict messages (LangGraph Studio format)
        if isinstance(last_msg, dict):
            # Check for file_path in message (direct field)
            if "file_path" in last_msg and last_msg["file_path"]:
                file_path = str(last_msg["file_path"]).strip()
                if file_path:
                    logger.debug(f"Found file_path in message: {file_path}")
                    return file_path
            
            # Check for file attachments (LangGraph Studio format)
            if "attachments" in last_msg:
                attachments = last_msg["attachments"]
                if attachments and len(attachments) > 0:
                    # Get first attachment
                    attachment = attachments[0]
                    if isinstance(attachment, dict):
                        # Check various possible file path fields
                        file_path = (
                            attachment.get("path") or 
                            attachment.get("file_path") or 
                            attachment.get("file") or
                            attachment.get("url") or 
                            attachment.get("name") or
                            attachment.get("filename") or
                            ""
                        )
                        if file_path:
                            file_path = str(file_path).strip()
                            logger.debug(f"Found file_path in attachment: {file_path}")
                            return file_path
            
            # Check for file in content (list format)
            content = last_msg.get("content", "")
            if isinstance(content, list):
                # Content might be a list with file info
                for item in content:
                    if isinstance(item, dict):
                        # Check for file type indicator
                        if item.get("type") in ["file", "file_attachment", "attachment"]:
                            file_path = (
                                item.get("path") or 
                                item.get("file_path") or 
                                item.get("file") or
                                item.get("url") or 
                                item.get("name") or
                                item.get("filename") or
                                ""
                            )
                            if file_path:
                                file_path = str(file_path).strip()
                                logger.debug(f"Found file_path in content list: {file_path}")
                                return file_path
                        # Also check without type indicator
                        file_path = (
                            item.get("path") or 
                            item.get("file_path") or 
                            item.get("file") or
                            item.get("url") or ""
                        )
                        if file_path:
                            file_path = str(file_path).strip()
                            # Validate it looks like a file path
                            if "/" in file_path or "\\" in file_path or file_path.endswith((".pdf", ".docx", ".doc", ".xlsx", ".xls", ".txt")):
                                logger.debug(f"Found file_path in content item: {file_path}")
                                return file_path
            
            # Check for file_path in nested structures
            if "data" in last_msg and isinstance(last_msg["data"], dict):
                data = last_msg["data"]
                file_path = (
                    data.get("file_path") or 
                    data.get("path") or 
                    data.get("file") or ""
                )
                if file_path:
                    file_path = str(file_path).strip()
                    logger.debug(f"Found file_path in data: {file_path}")
                    return file_path
        
        # Handle LangChain message objects
        elif hasattr(last_msg, "content"):
            content = last_msg.content
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict):
                        # Check for file type
                        if item.get("type") in ["file", "file_attachment", "attachment"]:
                            file_path = (
                                item.get("path") or 
                                item.get("file_path") or 
                                item.get("file") or
                                item.get("url") or ""
                            )
                            if file_path:
                                file_path = str(file_path).strip()
                                logger.debug(f"Found file_path in LangChain message content: {file_path}")
                                return file_path
                        # Also check without type
                        file_path = (
                            item.get("path") or 
                            item.get("file_path") or 
                            item.get("file") or
                            item.get("url") or ""
                        )
                        if file_path:
                            file_path = str(file_path).strip()
                            if "/" in file_path or "\\" in file_path or file_path.endswith((".pdf", ".docx", ".doc", ".xlsx", ".xls", ".txt")):
                                logger.debug(f"Found file_path in LangChain message: {file_path}")
                                return file_path
            elif isinstance(content, dict):
                file_path = (
                    content.get("path") or 
                    content.get("file_path") or 
                    content.get("file") or
                    content.get("url") or ""
                )
                if file_path:
                    file_path = str(file_path).strip()
                    logger.debug(f"Found file_path in LangChain message dict content: {file_path}")
                    return file_path
        
        # Log for debugging
        logger.debug(f"Could not extract file path from message. Message type: {type(last_msg)}, Keys: {list(last_msg.keys()) if isinstance(last_msg, dict) else 'N/A'}")
        return ""

