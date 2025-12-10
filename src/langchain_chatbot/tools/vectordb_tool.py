"""VectorDB Tool - Add and search documents."""

import os
import logging
import uuid
from typing import Any, Dict, List, Optional
from langchain_core.tools import BaseTool
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, Field

# Optional imports for ChromaDB
try:
    from langchain_chroma import Chroma
    import chromadb
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    Chroma = None
    chromadb = None

# Optional imports for embeddings
try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    try:
        from langchain_huggingface import HuggingFaceEmbeddings
        EMBEDDINGS_AVAILABLE = True
    except ImportError:
        EMBEDDINGS_AVAILABLE = False
        HuggingFaceEmbeddings = None

logger = logging.getLogger(__name__)


class VectorDBInput(BaseModel):
    """Input schema for VectorDB Tool."""
    operation: str = Field(description="Operation: 'add' or 'search'")
    documents: Optional[List[Dict[str, Any]]] = Field(default=None, description="Documents to add (for add operation)")
    query: Optional[str] = Field(default=None, description="Search query (for search operation)")
    top_k: int = Field(default=5, description="Number of results to return")
    filters: Optional[Dict[str, Any]] = Field(default=None, description="Metadata filters")


class VectorDBTool(BaseTool):
    """Tool for VectorDB operations.
    
    Responsibilities:
    - Add documents to VectorDB
    - Search documents in VectorDB
    """
    
    name: str = "vectordb"
    description: str = "Add and search documents in VectorDB"
    args_schema: type[BaseModel] = VectorDBInput
    
    def __init__(
        self,
        vector_store: Any = None,
        collection_name: str = "documents",
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        persist_directory: Optional[str] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        **kwargs
    ):
        """Initialize VectorDB Tool.
        
        Args:
            vector_store: Vector database instance (optional, will create if not provided)
            collection_name: Name of the ChromaDB collection
            embedding_model: Name of the embedding model to use
            persist_directory: Directory to persist ChromaDB data (None for in-memory)
            chunk_size: Size of text chunks for splitting
            chunk_overlap: Overlap between chunks
            **kwargs: Additional arguments for BaseTool
        """
        super().__init__(**kwargs)
        # Use object.__setattr__ to bypass Pydantic validation for non-field attributes
        object.__setattr__(self, "collection_name", collection_name)
        object.__setattr__(self, "chunk_size", chunk_size)
        object.__setattr__(self, "chunk_overlap", chunk_overlap)
        
        # Initialize embeddings
        if not EMBEDDINGS_AVAILABLE or HuggingFaceEmbeddings is None:
            raise ImportError(
                "HuggingFaceEmbeddings not available. "
                "Install with: pip install sentence-transformers langchain-community"
            )
        
        try:
            embeddings = HuggingFaceEmbeddings(
                model_name=embedding_model,
                model_kwargs={"device": "cpu"}
            )
            object.__setattr__(self, "embeddings", embeddings)
            logger.info(f"Initialized embeddings with model: {embedding_model}")
        except Exception as e:
            logger.error(f"Failed to initialize embeddings: {e}")
            raise
        
            # Initialize or use provided vector store
        if vector_store:
            object.__setattr__(self, "vector_store", vector_store)
        else:
            # Initialize ChromaDB if available
            if CHROMA_AVAILABLE and Chroma:
                try:
                    # Use persist_directory if provided, otherwise in-memory
                    persist_dir = persist_directory or os.getenv("CHROMA_PERSIST_DIR")
                    
                    # Create ChromaDB vector store
                    vector_store = Chroma(
                        collection_name=collection_name,
                        embedding_function=self.embeddings,
                        persist_directory=persist_dir
                    )
                    object.__setattr__(self, "vector_store", vector_store)
                    
                    logger.info(
                        f"Initialized ChromaDB vector store, collection: {collection_name}, "
                        f"persist_directory: {persist_dir or 'in-memory'}"
                    )
                except Exception as e:
                    logger.error(f"Failed to initialize ChromaDB: {e}")
                    # Fallback to in-memory if ChromaDB fails
                    logger.warning("Falling back to in-memory storage (not persistent)")
                    object.__setattr__(self, "vector_store", None)
                    object.__setattr__(self, "_in_memory_store", {})
            else:
                logger.warning("ChromaDB not available. Using in-memory storage (not persistent)")
                object.__setattr__(self, "vector_store", None)
                object.__setattr__(self, "_in_memory_store", {})
        
        # Initialize text splitter
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        object.__setattr__(self, "text_splitter", text_splitter)
    
    
    def _normalize_query(self, query: Any) -> str:
        """Normalize query to string.
        
        Args:
            query: Query value (can be any type)
            
        Returns:
            Normalized string query
        """
        if query is None:
            return ""
        if isinstance(query, str):
            return query.strip()
        # Convert other types to string
        try:
            return str(query).strip()
        except Exception:
            return ""
    
    def _run(
        self,
        operation: str,
        documents: Optional[List[Dict[str, Any]]] = None,
        query: Optional[str] = None,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute VectorDB operation.
        
        Args:
            operation: Operation type ('add' or 'search')
            documents: Documents to add (for add operation)
            query: Search query (for search operation)
            top_k: Number of results to return
            filters: Metadata filters
            
        Returns:
            Operation result
        """
        if operation == "add":
            return self._add_documents(documents or [])
        elif operation == "search":
            normalized_query = self._normalize_query(query)
            return self._search_documents(normalized_query, top_k, filters)
        else:
            return {"error": f"Unknown operation: {operation}"}
    
    async def _arun(
        self,
        operation: str,
        documents: Optional[List[Dict[str, Any]]] = None,
        query: Optional[str] = None,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute VectorDB operation asynchronously.
        
        Args:
            operation: Operation type
            documents: Documents to add
            query: Search query
            top_k: Number of results
            filters: Metadata filters
            
        Returns:
            Operation result
        """
        if operation == "add":
            return await self._add_documents_async(documents or [])
        elif operation == "search":
            normalized_query = self._normalize_query(query)
            return await self._search_documents_async(normalized_query, top_k, filters)
        else:
            return {"error": f"Unknown operation: {operation}"}
    
    def _add_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Add documents to VectorDB.
        
        Args:
            documents: List of documents with content and metadata
            
        Returns:
            Add result with document IDs
        """
        if not documents:
            return {"error": "No documents provided"}
        
        try:
            # Convert to Document objects
            doc_objects = []
            for doc in documents:
                content = doc.get("content", "")
                metadata = doc.get("metadata", {})
                
                if not content:
                    continue
                
                # Chunk the document
                chunks = self.text_splitter.split_text(content)
                
                # Create Document objects for each chunk
                for i, chunk in enumerate(chunks):
                    chunk_metadata = {
                        **metadata,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "chunk_id": str(uuid.uuid4())
                    }
                    doc_objects.append(Document(
                        page_content=chunk,
                        metadata=chunk_metadata
                    ))
            
            if not doc_objects:
                return {"error": "No valid documents to add"}
            
            # Add to vector store
            if self.vector_store:
                # Use async method if available, otherwise sync
                if hasattr(self.vector_store, "aadd_documents"):
                    import asyncio
                    try:
                        loop = asyncio.get_event_loop()
                        doc_ids = loop.run_until_complete(
                            self.vector_store.aadd_documents(doc_objects)
                        )
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        doc_ids = loop.run_until_complete(
                            self.vector_store.aadd_documents(doc_objects)
                        )
                else:
                    doc_ids = self.vector_store.add_documents(doc_objects)
                
                chunk_ids = [doc.metadata.get("chunk_id", "") for doc in doc_objects]
                
                return {
                    "success": True,
                    "documents_added": len(documents),
                    "chunks_added": len(doc_objects),
                    "chunk_ids": chunk_ids,
                }
            else:
                # Fallback to in-memory storage
                chunk_ids = []
                for doc in doc_objects:
                    chunk_id = doc.metadata.get("chunk_id", str(uuid.uuid4()))
                    chunk_ids.append(chunk_id)
                    if chunk_id not in self._in_memory_store:
                        self._in_memory_store[chunk_id] = []
                    self._in_memory_store[chunk_id].append({
                        "content": doc.page_content,
                        "metadata": doc.metadata
                    })
                
                return {
                    "success": True,
                    "documents_added": len(documents),
                    "chunks_added": len(doc_objects),
                    "chunk_ids": chunk_ids,
                    "warning": "Using in-memory storage (not persistent)"
                }
        except Exception as e:
            logger.error(f"Error adding documents: {e}", exc_info=True)
            return {"error": str(e)}
    
    async def _add_documents_async(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Add documents to VectorDB asynchronously.
        
        Args:
            documents: List of documents with content and metadata
            
        Returns:
            Add result with document IDs
        """
        if not documents:
            return {"error": "No documents provided"}
        
        try:
            # Convert to Document objects
            doc_objects = []
            for doc in documents:
                content = doc.get("content", "")
                metadata = doc.get("metadata", {})
                
                if not content:
                    continue
                
                # Chunk the document
                chunks = self.text_splitter.split_text(content)
                
                # Create Document objects for each chunk
                for i, chunk in enumerate(chunks):
                    chunk_metadata = {
                        **metadata,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "chunk_id": str(uuid.uuid4())
                    }
                    doc_objects.append(Document(
                        page_content=chunk,
                        metadata=chunk_metadata
                    ))
            
            if not doc_objects:
                return {"error": "No valid documents to add"}
            
            # Add to vector store
            if self.vector_store:
                if hasattr(self.vector_store, "aadd_documents"):
                    doc_ids = await self.vector_store.aadd_documents(doc_objects)
                else:
                    doc_ids = self.vector_store.add_documents(doc_objects)
                
                chunk_ids = [doc.metadata.get("chunk_id", "") for doc in doc_objects]
                
                return {
                    "success": True,
                    "documents_added": len(documents),
                    "chunks_added": len(doc_objects),
                    "chunk_ids": chunk_ids,
                }
            else:
                # Fallback to in-memory storage
                chunk_ids = []
                for doc in doc_objects:
                    chunk_id = doc.metadata.get("chunk_id", str(uuid.uuid4()))
                    chunk_ids.append(chunk_id)
                    if chunk_id not in self._in_memory_store:
                        self._in_memory_store[chunk_id] = []
                    self._in_memory_store[chunk_id].append({
                        "content": doc.page_content,
                        "metadata": doc.metadata
                    })
                
                return {
                    "success": True,
                    "documents_added": len(documents),
                    "chunks_added": len(doc_objects),
                    "chunk_ids": chunk_ids,
                    "warning": "Using in-memory storage (not persistent)"
                }
        except Exception as e:
            logger.error(f"Error adding documents: {e}", exc_info=True)
            return {"error": str(e)}
    
    def _search_documents(
        self,
        query: str,
        top_k: int,
        filters: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Search documents in VectorDB.
        
        Args:
            query: Search query
            top_k: Number of results
            filters: Metadata filters
            
        Returns:
            Search results
        """
        # Ensure query is a string
        if not isinstance(query, str):
            query = self._normalize_query(query)
        
        if not query:
            return {"error": "Query not provided"}
        
        try:
            if self.vector_store:
                # Perform similarity search
                if hasattr(self.vector_store, "asimilarity_search"):
                    import asyncio
                    try:
                        loop = asyncio.get_event_loop()
                        results = loop.run_until_complete(
                            self.vector_store.asimilarity_search(
                                query,
                                k=top_k,
                                filter=filters
                            )
                        )
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        results = loop.run_until_complete(
                            self.vector_store.asimilarity_search(
                                query,
                                k=top_k,
                                filter=filters
                            )
                        )
                else:
                    results = self.vector_store.similarity_search(
                        query,
                        k=top_k,
                        filter=filters
                    )
                
                return {
                    "success": True,
                    "query": query,
                    "results": results,
                    "count": len(results),
                }
            else:
                # Fallback to in-memory search (simple keyword matching)
                query_lower = query.lower()
                query_words = set(query_lower.split())
                
                scored_results = []
                for chunk_id, chunks in self._in_memory_store.items():
                    for chunk_data in chunks:
                        content = chunk_data["content"].lower()
                        matches = sum(1 for word in query_words if word in content)
                        if matches > 0:
                            scored_results.append({
                                "score": matches,
                                "document": Document(
                                    page_content=chunk_data["content"],
                                    metadata=chunk_data["metadata"]
                                )
                            })
                
                # Sort by score and take top_k
                scored_results.sort(key=lambda x: x["score"], reverse=True)
                results = [item["document"] for item in scored_results[:top_k]]
                
                return {
                    "success": True,
                    "query": query,
                    "results": results,
                    "count": len(results),
                    "warning": "Using in-memory search (not semantic)"
                }
        except Exception as e:
            logger.error(f"Error searching documents: {e}", exc_info=True)
            return {"error": str(e)}
    
    async def _search_documents_async(
        self,
        query: str,
        top_k: int,
        filters: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Search documents in VectorDB asynchronously.
        
        Args:
            query: Search query
            top_k: Number of results
            filters: Metadata filters
            
        Returns:
            Search results
        """
        # Ensure query is a string
        if not isinstance(query, str):
            query = self._normalize_query(query)
        
        if not query:
            return {"error": "Query not provided"}
        
        try:
            if self.vector_store:
                if hasattr(self.vector_store, "asimilarity_search"):
                    results = await self.vector_store.asimilarity_search(
                        query,
                        k=top_k,
                        filter=filters
                    )
                else:
                    results = self.vector_store.similarity_search(
                        query,
                        k=top_k,
                        filter=filters
                    )
                
                return {
                    "success": True,
                    "query": query,
                    "results": results,
                    "count": len(results),
                }
            else:
                # Fallback to in-memory search
                query_lower = query.lower()
                query_words = set(query_lower.split())
                
                scored_results = []
                for chunk_id, chunks in self._in_memory_store.items():
                    for chunk_data in chunks:
                        content = chunk_data["content"].lower()
                        matches = sum(1 for word in query_words if word in content)
                        if matches > 0:
                            scored_results.append({
                                "score": matches,
                                "document": Document(
                                    page_content=chunk_data["content"],
                                    metadata=chunk_data["metadata"]
                                )
                            })
                
                scored_results.sort(key=lambda x: x["score"], reverse=True)
                results = [item["document"] for item in scored_results[:top_k]]
                
                return {
                    "success": True,
                    "query": query,
                    "results": results,
                    "count": len(results),
                    "warning": "Using in-memory search (not semantic)"
                }
        except Exception as e:
            logger.error(f"Error searching documents: {e}", exc_info=True)
            return {"error": str(e)}

