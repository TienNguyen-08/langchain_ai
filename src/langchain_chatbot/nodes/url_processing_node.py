"""URLProcessingNode - Handles URL fetching, extraction, embedding, and indexing."""

import logging
from typing import Any, Dict
from typing_extensions import TypedDict
from pathlib import Path
from langchain_core.messages import BaseMessage

from ..tools.url_fetcher_tool import URLFetcherTool

logger = logging.getLogger(__name__)


class URLProcessingState(TypedDict):
    """State for URL Processing Node."""
    messages: list[BaseMessage]
    url: str
    url_metadata: Dict[str, Any]
    processing_status: str
    chunk_ids: list[str]
    metadata: Dict[str, Any]


class URLProcessingNode:
    """URLProcessingNode handles URL fetching and processing workflow.
    
    Responsibilities:
    - Fetch content from URL → save → extract → embed → index
    """
    
    def __init__(
        self,
        url_fetcher: URLFetcherTool = None,
        document_processor: Any = None,
        document_indexer: Any = None
    ):
        """Initialize URL Processing Node.
        
        Args:
            url_fetcher: Tool for fetching URLs
            document_processor: Tool for document processing
            document_indexer: Document indexer tool for indexing fetched content
        """
        self.url_fetcher = url_fetcher or URLFetcherTool()
        self.document_processor = document_processor
        self.document_indexer = document_indexer
    
    async def __call__(self, state: URLProcessingState) -> URLProcessingState:
        """Process URL fetching workflow.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with processing results
        """
        # Ensure metadata dict exists
        if "metadata" not in state:
            state["metadata"] = {}
        
        url = state.get("url", "")
        
        # Try to extract URL from messages if not provided
        if not url:
            url = self._extract_url_from_messages(state.get("messages", []))
            if url:
                logger.info(f"Extracted URL from messages: {url}")
                state["url"] = url
        
        if not url:
            messages = state.get("messages", [])
            logger.warning("No URL found. State keys: %s", list(state.keys()))
            logger.warning("Message count: %d", len(messages))
            
            state["processing_status"] = "error"
            state["metadata"]["error"] = (
                "No URL found. Please provide a URL in one of these ways:\n"
                "1. Include a URL in your message (e.g., 'Learn from https://example.com')\n"
                "2. Set 'url' field in the Input panel\n"
                "3. Supported formats: http://, https://, www.example.com"
            )
            return state
        
        try:
            # Step 1: Fetch content from URL
            state["processing_status"] = "fetching"
            fetch_result = await self._fetch_url(url)
            
            if not fetch_result.get("success"):
                error_msg = fetch_result.get("error", "Unknown error")
                logger.error(f"Failed to fetch URL: {error_msg}")
                state["processing_status"] = "error"
                state["metadata"]["error"] = error_msg
                return state
            
            logger.info(f"URL fetched successfully: {url}")
            
            # Step 2: Save content to file (optional but recommended for consistency)
            state["processing_status"] = "saving"
            saved_file = await self._save_content(fetch_result)
            logger.info(f"Content saved to: {saved_file}")
            
            # Step 3: Extract and process content
            state["processing_status"] = "extracting"
            extracted_content = await self._extract_content(fetch_result, saved_file)
            text_length = len(extracted_content.get('text', ''))
            logger.info(f"Content extracted: {text_length} characters")
            
            # Step 4: Process and index
            state["processing_status"] = "indexing"
            chunk_ids = await self._process_and_index(saved_file, extracted_content, fetch_result)
            
            state["processing_status"] = "completed"
            state["chunk_ids"] = chunk_ids
            state["url_metadata"] = fetch_result.get("metadata", {})
            # Store extracted content in metadata for answer node to generate summary
            state["metadata"]["extracted_content"] = extracted_content
            state["metadata"]["url_processing_completed"] = True
            state["metadata"]["url"] = url
            state["metadata"]["saved_file_path"] = saved_file
            
        except Exception as e:
            logger.error(f"Error processing URL {url}: {str(e)}", exc_info=True)
            state["processing_status"] = "error"
            state["metadata"]["error"] = str(e)
        
        return state
    
    async def _fetch_url(self, url: str) -> Dict[str, Any]:
        """Fetch content from URL.
        
        Args:
            url: URL to fetch
            
        Returns:
            Fetch result
        """
        try:
            result = await self.url_fetcher.fetch_url(
                url=url,
                save_to_file=False,  # We'll save it ourselves
                output_dir="./document"
            )
            return result
        except Exception as e:
            logger.error(f"Error fetching URL {url}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "url": url
            }
    
    async def _save_content(self, fetch_result: Dict[str, Any]) -> str:
        """Save fetched content to file.
        
        Args:
            fetch_result: Result from URL fetcher
            
        Returns:
            Path to saved file
        """
        import asyncio
        from datetime import datetime
        from urllib.parse import urlparse
        import re
        
        url = fetch_result.get("url", "")
        text_content = fetch_result.get("text", "")
        file_extension = fetch_result.get("file_extension", ".txt")
        
        # Create document folder if it doesn't exist
        document_folder = Path("./document")
        await asyncio.to_thread(document_folder.mkdir, parents=True, exist_ok=True)
        
        # Generate filename from URL
        parsed_url = urlparse(url)
        filename = parsed_url.path.split("/")[-1] or parsed_url.netloc.replace(".", "_")
        
        # Clean filename
        filename = re.sub(r'[^\w\-_\.]', '_', filename)
        if not filename.endswith(file_extension):
            filename += file_extension
        
        # Add timestamp if file exists
        dest_path = document_folder / filename
        if await asyncio.to_thread(dest_path.exists):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_parts = dest_path.stem, timestamp, dest_path.suffix
            filename = f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
            dest_path = document_folder / filename
        
        # Save content
        await asyncio.to_thread(dest_path.write_text, text_content, encoding="utf-8")
        logger.info(f"Content saved to: {dest_path}")
        
        return str(dest_path)
    
    async def _extract_content(
        self,
        fetch_result: Dict[str, Any],
        saved_file: str
    ) -> Dict[str, Any]:
        """Extract content from fetched result.
        
        Args:
            fetch_result: Result from URL fetcher
            saved_file: Path to saved file
            
        Returns:
            Extracted content
        """
        # For text-based content, we already have the text
        text_content = fetch_result.get("text", "")
        
        # If we have a saved file and document processor, we can use it
        # But for most URLs, the text is already extracted
        if self.document_processor and saved_file:
            file_path_obj = Path(saved_file)
            if file_path_obj.exists():
                try:
                    # Try to process with document processor for better extraction
                    parse_result = await self.document_processor._arun(
                        file_path=str(file_path_obj.resolve()),
                        operation="parse",
                        options=None
                    )
                    
                    if parse_result.get("success"):
                        return {
                            "text": parse_result.get("text", text_content),
                            "tables": parse_result.get("tables", []),
                            "metadata": {
                                **parse_result.get("metadata", {}),
                                "source": "url",
                                "url": fetch_result.get("url", ""),
                            },
                        }
                except Exception as e:
                    logger.warning(f"Document processor failed, using fetched text: {e}")
        
        # Return extracted text from URL fetcher
        return {
            "text": text_content,
            "tables": [],
            "metadata": {
                **fetch_result.get("metadata", {}),
                "source": "url",
                "url": fetch_result.get("url", ""),
            },
        }
    
    async def _process_and_index(
        self,
        file_path: str,
        extracted_content: Dict[str, Any],
        fetch_result: Dict[str, Any]
    ) -> list[str]:
        """Process document and index into VectorDB.
        
        Args:
            file_path: Path to the saved file
            extracted_content: Extracted content
            fetch_result: Original fetch result
            
        Returns:
            List of chunk IDs
        """
        chunk_ids = []
        
        # Index file using document_indexer if available
        if self.document_indexer:
            try:
                logger.info(f"Indexing URL content from file: {file_path}")
                index_result = await self.document_indexer._index_file(file_path)
                
                if index_result.get("success"):
                    logger.info(f"URL content indexed successfully: {file_path}")
                    # Store file path in metadata for retrieval
                    if "metadata" not in extracted_content:
                        extracted_content["metadata"] = {}
                    extracted_content["metadata"]["indexed"] = True
                    extracted_content["metadata"]["indexed_file_path"] = file_path
                    extracted_content["metadata"]["source_url"] = fetch_result.get("url", "")
                else:
                    error = index_result.get("error", "Unknown error")
                    logger.warning(f"Failed to index URL content {file_path}: {error}")
            except Exception as e:
                logger.error(f"Error indexing URL content {file_path}: {str(e)}", exc_info=True)
        
        return chunk_ids
    
    def _extract_url_from_messages(self, messages: list) -> str:
        """Extract URL from messages.
        
        Args:
            messages: List of messages
            
        Returns:
            URL if found, empty string otherwise
        """
        if not messages:
            return ""
        
        last_msg = messages[-1]
        
        # Handle dict messages (LangGraph Studio format)
        if isinstance(last_msg, dict):
            # Check for url in message (direct field)
            if "url" in last_msg and last_msg["url"]:
                url = str(last_msg["url"]).strip()
                if url:
                    logger.debug(f"Found URL in message: {url}")
                    return url
            
            # Check content for URL
            content = last_msg.get("content", "")
            if isinstance(content, list):
                # Check if content list contains URL
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "url":
                        url = item.get("url") or item.get("text", "")
                        if url:
                            url = str(url).strip()
                            logger.debug(f"Found URL in content list: {url}")
                            return url
                    elif isinstance(item, str):
                        # Try to extract URL from string
                        extracted = self.url_fetcher._extract_url_from_text(item)
                        if extracted:
                            return extracted
            
            # Extract URL from text content
            text = last_msg.get("text") or last_msg.get("content", "")
            if isinstance(text, str):
                extracted = self.url_fetcher._extract_url_from_text(text)
                if extracted:
                    return extracted
        
        # Handle LangChain message objects
        elif hasattr(last_msg, "content"):
            content = last_msg.content
            if isinstance(content, str):
                extracted = self.url_fetcher._extract_url_from_text(content)
                if extracted:
                    return extracted
            elif isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "url":
                        url = item.get("url") or item.get("text", "")
                        if url:
                            return str(url).strip()
                    elif isinstance(item, str):
                        extracted = self.url_fetcher._extract_url_from_text(item)
                        if extracted:
                            return extracted
        
        # Log for debugging
        logger.debug(f"Could not extract URL from message. Message type: {type(last_msg)}")
        return ""






