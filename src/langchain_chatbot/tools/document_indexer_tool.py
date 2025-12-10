"""Document Indexer Tool - Index documents from a folder and enable search."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from langchain_core.tools import BaseTool
from langchain_core.documents import Document
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class DocumentIndexerInput(BaseModel):
    """Input schema for Document Indexer Tool."""
    operation: str = Field(description="Operation: 'index_folder' or 'search'")
    folder_path: Optional[str] = Field(default=None, description="Path to folder to index (for index_folder operation)")
    query: Optional[str] = Field(default=None, description="Search query (for search operation)")
    top_k: int = Field(default=5, description="Number of results to return")


class DocumentIndexerTool(BaseTool):
    """Tool for indexing documents from a folder and searching them.
    
    This is a simple in-memory implementation. For production, use VectorDB.
    """
    
    name: str = "document_indexer"
    description: str = "Index documents from a folder and search through them"
    args_schema: type[BaseModel] = DocumentIndexerInput
    
    def __init__(self, document_processor: Any = None, **kwargs):
        """Initialize Document Indexer Tool.
        
        Args:
            document_processor: Document processing tool for parsing files
            **kwargs: Additional arguments for BaseTool
        """
        super().__init__(**kwargs)
        # Store as private attribute to avoid Pydantic validation issues
        self._document_processor = document_processor
        # In-memory document store: {file_path: {content: str, metadata: dict, chunks: list}}
        self._documents: Dict[str, Dict[str, Any]] = {}
    
    @property
    def document_processor(self) -> Any:
        """Get the document processor."""
        return self._document_processor
    
    def _run(
        self,
        operation: str,
        folder_path: Optional[str] = None,
        query: Optional[str] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """Execute document indexer operation.
        
        Args:
            operation: Operation type ('index_folder' or 'search')
            folder_path: Path to folder to index
            query: Search query
            top_k: Number of results to return
            
        Returns:
            Operation result
        """
        if operation == "index_folder":
            return self._index_folder(folder_path or "")
        elif operation == "search":
            return self._search_documents(query or "", top_k)
        else:
            return {"error": f"Unknown operation: {operation}"}
    
    async def _arun(
        self,
        operation: str,
        folder_path: Optional[str] = None,
        query: Optional[str] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """Execute document indexer operation asynchronously."""
        if operation == "index_folder":
            return await self._index_folder_async(folder_path or "")
        elif operation == "search":
            return self._search_documents(query or "", top_k)
        else:
            return {"error": f"Unknown operation: {operation}"}
    
    def _index_folder(self, folder_path: str) -> Dict[str, Any]:
        """Index all documents in a folder (synchronous).
        
        Args:
            folder_path: Path to the folder
            
        Returns:
            Indexing result
        """
        # For async operations, use _index_folder_async
        import asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(self._index_folder_async(folder_path))
    
    async def _index_folder_async(self, folder_path: str) -> Dict[str, Any]:
        """Index all documents in a folder (asynchronous).
        
        Args:
            folder_path: Path to the folder
            
        Returns:
            Indexing result
        """
        import asyncio
        
        if not folder_path:
            return {"error": "Folder path not provided"}
        
        folder = Path(folder_path)
        
        # Check folder exists and is directory (non-blocking)
        folder_exists = await asyncio.to_thread(folder.exists)
        if not folder_exists:
            return {"error": f"Folder not found: {folder_path}"}
        
        is_dir = await asyncio.to_thread(folder.is_dir)
        if not is_dir:
            return {"error": f"Path is not a directory: {folder_path}"}
        
        # Supported file extensions
        supported_extensions = {".pdf", ".docx", ".doc", ".txt", ".md", ".xlsx", ".xls"}
        
        indexed_files = []
        failed_files = []
        
        # Get all files (non-blocking)
        all_files = await asyncio.to_thread(list, folder.rglob("*"))
        
        # Process all supported files in the folder
        for file_path in all_files:
            is_file = await asyncio.to_thread(file_path.is_file)
            if is_file and file_path.suffix.lower() in supported_extensions:
                try:
                    result = await self._index_file(str(file_path))
                    if result.get("success"):
                        indexed_files.append(str(file_path))
                    else:
                        failed_files.append({"file": str(file_path), "error": result.get("error", "Unknown error")})
                except Exception as e:
                    logger.error(f"Error indexing file {file_path}: {str(e)}", exc_info=True)
                    failed_files.append({"file": str(file_path), "error": str(e)})
        
        return {
            "success": True,
            "folder_path": folder_path,
            "indexed_count": len(indexed_files),
            "failed_count": len(failed_files),
            "indexed_files": indexed_files,
            "failed_files": failed_files,
        }
    
    async def _index_file(self, file_path: str) -> Dict[str, Any]:
        """Index a single file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Indexing result
        """
        if not self.document_processor:
            return {"error": "Document processor not initialized"}
        
        try:
            # Parse the document
            parse_result = await self.document_processor._arun(
                file_path=file_path,
                operation="parse",
                options=None
            )
            
            if not parse_result.get("success", False):
                return {"error": parse_result.get("error", "Failed to parse document")}
            
            # Store document in memory
            text = parse_result.get("text", "")
            metadata = {
                **parse_result.get("metadata", {}),
                "file_path": file_path,
                "file_type": parse_result.get("file_type", ""),
                "pages": parse_result.get("pages", 0),
            }
            
            # Simple chunking: split by paragraphs (for now)
            chunks = self._chunk_text(text, chunk_size=1000, chunk_overlap=200)
            
            self._documents[file_path] = {
                "content": text,
                "metadata": metadata,
                "chunks": chunks,
            }
            
            return {
                "success": True,
                "file_path": file_path,
                "chunks_count": len(chunks),
            }
        except Exception as e:
            logger.error(f"Error indexing file {file_path}: {str(e)}", exc_info=True)
            return {"error": str(e)}
    
    def _chunk_text(self, text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
        """Simple text chunking by splitting into chunks.
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk
            chunk_overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - chunk_overlap
        
        return chunks
    
    def _search_documents(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Search documents using simple keyword matching.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            Search results
        """
        if not query:
            return {"error": "Query not provided"}
        
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        results = []
        
        # Search through all documents
        for file_path, doc_data in self._documents.items():
            content = doc_data["content"]
            chunks = doc_data["chunks"]
            metadata = doc_data["metadata"]
            
            # Score based on keyword matches
            content_lower = content.lower()
            matches = sum(1 for word in query_words if word in content_lower)
            
            if matches > 0:
                # Find relevant chunks
                relevant_chunks = []
                for i, chunk in enumerate(chunks):
                    chunk_lower = chunk.lower()
                    chunk_matches = sum(1 for word in query_words if word in chunk_lower)
                    if chunk_matches > 0:
                        relevant_chunks.append({
                            "chunk_index": i,
                            "content": chunk,
                            "score": chunk_matches,
                        })
                
                # Sort chunks by relevance
                relevant_chunks.sort(key=lambda x: x["score"], reverse=True)
                
                # Create document result
                result = {
                    "file_path": file_path,
                    "metadata": metadata,
                    "relevance_score": matches,
                    "chunks": relevant_chunks[:3],  # Top 3 chunks per document
                    "content_preview": content[:500] + "..." if len(content) > 500 else content,
                }
                results.append(result)
        
        # Sort by relevance score
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # Convert to LangChain Document format
        documents = []
        for result in results[:top_k]:
            # Combine top chunks for the document
            combined_content = "\n\n".join([chunk["content"] for chunk in result["chunks"]])
            if not combined_content:
                combined_content = result["content_preview"]
            
            doc = Document(
                page_content=combined_content,
                metadata={
                    **result["metadata"],
                    "source": result["file_path"],
                    "relevance_score": result["relevance_score"],
                }
            )
            documents.append(doc)
        
        return {
            "success": True,
            "query": query,
            "results": documents,
            "count": len(documents),
        }
    
    def get_indexed_files(self) -> List[str]:
        """Get list of indexed file paths.
        
        Returns:
            List of file paths
        """
        return list(self._documents.keys())
    
    def clear_index(self):
        """Clear all indexed documents."""
        self._documents.clear()

