"""Retrieval Agent - Semantic search and hybrid retrieval."""

import logging
from typing import Any, Dict, List, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from rank_bm25 import BM25Okapi
import re

logger = logging.getLogger(__name__)


class RetrievalAgent:
    """Retrieval Agent handles information retrieval.
    
    Responsibilities:
    - Semantic search
    - Keyword filtering
    - Hybrid retrieval from VectorDB
    """
    
    def __init__(
        self,
        llm: BaseChatModel,
        retriever: BaseRetriever = None,
        vector_store: Any = None,
        document_indexer: Any = None,
        vectordb_tool: Any = None
    ):
        """Initialize Retrieval Agent.
        
        Args:
            llm: Language model for query understanding
            retriever: Base retriever for document search
            vector_store: Vector database
            document_indexer: Document indexer tool for folder-based search
            vectordb_tool: VectorDB tool for operations
        """
        self.llm = llm
        self.retriever = retriever
        self.vector_store = vector_store
        self.document_indexer = document_indexer
        self.vectordb_tool = vectordb_tool
        
        # BM25 index for keyword search (built on-demand)
        self._bm25_index: Optional[BM25Okapi] = None
        self._bm25_documents: List[Document] = []
    
    async def semantic_search(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Perform semantic search on VectorDB.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filters: Optional metadata filters
            
        Returns:
            List of relevant documents
        """
        try:
            # Use vectordb_tool if available
            if self.vectordb_tool:
                search_result = await self.vectordb_tool._arun(
                    operation="search",
                    query=query,
                    top_k=top_k,
                    filters=filters
                )
                if search_result.get("success"):
                    return search_result.get("results", [])
                else:
                    logger.warning(f"Semantic search failed: {search_result.get('error')}")
                    return []
            
            # Use vector_store directly if available
            if self.vector_store:
                if hasattr(self.vector_store, "asimilarity_search"):
                    documents = await self.vector_store.asimilarity_search(
                        query,
                        k=top_k,
                        filter=filters
                    )
                else:
                    documents = self.vector_store.similarity_search(
                        query,
                        k=top_k,
                        filter=filters
                    )
                return documents
            
            # Use retriever if available
            if self.retriever:
                if hasattr(self.retriever, "aget_relevant_documents"):
                    documents = await self.retriever.aget_relevant_documents(query)
                else:
                    documents = self.retriever.get_relevant_documents(query)
                return documents[:top_k]
            
            logger.warning("No vector store or retriever available for semantic search")
            return []
        except Exception as e:
            logger.error(f"Error in semantic search: {e}", exc_info=True)
            return []
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text for BM25.
        
        Args:
            text: Text to tokenize
            
        Returns:
            List of tokens
        """
        # Simple tokenization: lowercase and split by non-alphanumeric
        tokens = re.findall(r'\b\w+\b', text.lower())
        return tokens
    
    def _build_bm25_index(self, documents: List[Document]):
        """Build BM25 index from documents.
        
        Args:
            documents: List of documents to index
        """
        if not documents:
            self._bm25_index = None
            self._bm25_documents = []
            return
        
        # Tokenize all documents
        tokenized_docs = [self._tokenize(doc.page_content) for doc in documents]
        
        # Build BM25 index
        self._bm25_index = BM25Okapi(tokenized_docs)
        self._bm25_documents = documents
    
    async def keyword_search(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Perform keyword-based search using BM25.
        
        Args:
            query: Search query with keywords
            top_k: Number of results to return
            filters: Optional metadata filters (applied after search)
            
        Returns:
            List of relevant documents
        """
        try:
            # Get documents from vector store for BM25 indexing
            # We need to get a larger set to build the index
            if self.vectordb_tool:
                # Get more documents for better BM25 indexing
                search_result = await self.vectordb_tool._arun(
                    operation="search",
                    query=query,
                    top_k=min(top_k * 10, 100),  # Get more for BM25
                    filters=filters
                )
                if search_result.get("success"):
                    candidate_docs = search_result.get("results", [])
                else:
                    candidate_docs = []
            elif self.vector_store:
                # Get documents from vector store
                if hasattr(self.vector_store, "asimilarity_search"):
                    candidate_docs = await self.vector_store.asimilarity_search(
                        query,
                        k=min(top_k * 10, 100)
                    )
                else:
                    candidate_docs = self.vector_store.similarity_search(
                        query,
                        k=min(top_k * 10, 100)
                    )
            else:
                # No vector store available
                logger.warning("No vector store available for keyword search")
                return []
            
            if not candidate_docs:
                return []
            
            # Build BM25 index
            self._build_bm25_index(candidate_docs)
            
            if not self._bm25_index:
                return []
            
            # Tokenize query
            query_tokens = self._tokenize(query)
            
            if not query_tokens:
                return []
            
            # Get BM25 scores
            scores = self._bm25_index.get_scores(query_tokens)
            
            # Create scored documents
            scored_docs = [
                (score, doc) for score, doc in zip(scores, self._bm25_documents)
            ]
            
            # Sort by score (descending)
            scored_docs.sort(key=lambda x: x[0], reverse=True)
            
            # Apply filters if provided
            if filters:
                filtered_docs = []
                for score, doc in scored_docs:
                    # Check if document metadata matches filters
                    matches = True
                    for key, value in filters.items():
                        if key not in doc.metadata or doc.metadata[key] != value:
                            matches = False
                            break
                    if matches:
                        filtered_docs.append((score, doc))
                scored_docs = filtered_docs
            
            # Return top_k documents
            results = [doc for _, doc in scored_docs[:top_k]]
            return results
            
        except Exception as e:
            logger.error(f"Error in keyword search: {e}", exc_info=True)
            return []
    
    async def hybrid_retrieval(
        self,
        query: str,
        top_k: int = 5,
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Perform hybrid retrieval combining semantic and keyword search.
        
        Args:
            query: Search query
            top_k: Number of results to return
            semantic_weight: Weight for semantic search results (default: 0.7)
            keyword_weight: Weight for keyword search results (default: 0.3)
            filters: Optional metadata filters
            
        Returns:
            List of relevant documents ranked by hybrid score
        """
        try:
            # Normalize weights
            total_weight = semantic_weight + keyword_weight
            if total_weight > 0:
                semantic_weight = semantic_weight / total_weight
                keyword_weight = keyword_weight / total_weight
            else:
                semantic_weight = 0.5
                keyword_weight = 0.5
            
            # Perform both searches (get more results for better combination)
            semantic_results = await self.semantic_search(query, top_k * 3, filters)
            keyword_results = await self.keyword_search(query, top_k * 3, filters)
            
            # Create document score map
            from typing import Tuple
            doc_scores: Dict[str, Tuple[Document, float]] = {}
            
            # Add semantic search results
            for i, doc in enumerate(semantic_results):
                # Use inverse rank as score (higher rank = higher score)
                # Normalize to 0-1 range
                semantic_score = (len(semantic_results) - i) / len(semantic_results) if semantic_results else 0
                semantic_score *= semantic_weight
                
                # Use chunk_id or content hash as key
                doc_key = doc.metadata.get("chunk_id", hash(doc.page_content))
                
                if doc_key in doc_scores:
                    # Combine scores
                    existing_doc, existing_score = doc_scores[doc_key]
                    doc_scores[doc_key] = (doc, existing_score + semantic_score)
                else:
                    doc_scores[doc_key] = (doc, semantic_score)
            
            # Add keyword search results
            for i, doc in enumerate(keyword_results):
                # Use inverse rank as score
                keyword_score = (len(keyword_results) - i) / len(keyword_results) if keyword_results else 0
                keyword_score *= keyword_weight
                
                doc_key = doc.metadata.get("chunk_id", hash(doc.page_content))
                
                if doc_key in doc_scores:
                    # Combine scores
                    existing_doc, existing_score = doc_scores[doc_key]
                    doc_scores[doc_key] = (doc, existing_score + keyword_score)
                else:
                    doc_scores[doc_key] = (doc, keyword_score)
            
            # Sort by combined score
            scored_docs = sorted(doc_scores.values(), key=lambda x: x[1], reverse=True)
            
            # Return top_k documents
            results = [doc for doc, _ in scored_docs[:top_k]]
            return results
            
        except Exception as e:
            logger.error(f"Error in hybrid retrieval: {e}", exc_info=True)
            # Fallback to semantic search
            return await self.semantic_search(query, top_k, filters)
    
    async def retrieve(
        self,
        query: str,
        retrieval_type: str = "hybrid",
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Retrieve documents based on query.
        
        Retrieval strategy (for document_query intent):
        1. Try VectorDB-based retrieval first (semantic / keyword / hybrid).
        2. If VectorDB returns no results or is unavailable, fall back to
           the in-memory folder/indexed documents via DocumentIndexerTool.
        
        Args:
            query: Search query
            retrieval_type: Type of retrieval (semantic, keyword, hybrid)
            top_k: Number of results to return
            filters: Optional metadata filters
            
        Returns:
            List of relevant documents
        """
        documents: List[Document] = []
        
        # 1) Try VectorDB-based retrieval first
        if self.vector_store or self.vectordb_tool or self.retriever:
            if retrieval_type == "semantic":
                documents = await self.semantic_search(query, top_k, filters)
            elif retrieval_type == "keyword":
                documents = await self.keyword_search(query, top_k, filters)
            else:
                documents = await self.hybrid_retrieval(query, top_k, filters=filters)
        
        # If VectorDB-based retrieval yielded results, return them
        if documents:
            return documents
        
        # 2) Fall back to document indexer (folder-based / ./document) if available
        if self.document_indexer:
            try:
                # Auto-index default ./document folder once if nothing indexed yet
                try:
                    indexed_files = self.document_indexer.get_indexed_files()
                except Exception:
                    indexed_files = []
                if not indexed_files:
                    logger.info("No indexed files found in DocumentIndexer; indexing ./document folder as fallback.")
                    try:
                        await self.document_indexer._arun(
                            operation="index_folder",
                            folder_path="./document"
                        )
                    except Exception as e:
                        logger.warning(f"Auto index of ./document folder failed: {e}")

                search_result = await self.document_indexer._arun(
                    operation="search",
                    query=query,
                    top_k=top_k
                )
                if search_result.get("success"):
                    return search_result.get("results", [])
            except Exception as e:
                logger.warning(f"Document indexer search failed, no fallback results: {e}")
        
        # No retrieval method available or no results
        return []

