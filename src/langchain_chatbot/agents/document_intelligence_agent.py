"""Document Intelligence Agent - OCR, parsing, and text extraction."""

from typing import Any, Dict, List
from langchain_core.language_models import BaseChatModel
from langchain_core.documents import Document


class DocumentIntelligenceAgent:
    """Document Intelligence Agent handles document processing.
    
    Responsibilities:
    - OCR, parsing, text extraction
    - Chunk + embed + index into VectorDB
    - Recognize document types (contracts, procedures, drawings, etc.)
    """
    
    def __init__(
        self,
        llm: BaseChatModel,
        document_processor: Any = None,
        vector_store: Any = None
    ):
        """Initialize Document Intelligence Agent.
        
        Args:
            llm: Language model for document analysis
            document_processor: Document processing tool
            vector_store: Vector database for indexing
        """
        self.llm = llm
        self.document_processor = document_processor
        self.vector_store = vector_store
    
    async def process_document(self, file_path: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a document: OCR, parse, extract, and index.
        
        Args:
            file_path: Path to the document file
            metadata: Additional metadata about the document
            
        Returns:
            Processing result with extracted content and document type
        """
        import logging
        from pathlib import Path
        from langchain_core.documents import Document
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        
        logger = logging.getLogger(__name__)
        
        if not self.document_processor:
            return {
                "success": False,
                "error": "Document processor not initialized",
                "file_path": file_path,
            }
        
        try:
            # 1. Parse document
            parse_result = await self.document_processor._arun(
                file_path=file_path,
                operation="parse",
                options=None
            )
            
            if not parse_result.get("success"):
                return {
                    "success": False,
                    "error": parse_result.get("error", "Failed to parse document"),
                    "file_path": file_path,
                }
            
            text = parse_result.get("text", "")
            
            # 2. Check if OCR is needed (if text is very short or empty, might be scanned)
            if len(text.strip()) < 100:
                # Try OCR
                ocr_result = await self.document_processor._arun(
                    file_path=file_path,
                    operation="ocr",
                    options=None
                )
                if ocr_result.get("success") and ocr_result.get("text"):
                    text = ocr_result.get("text", "")
                    parse_result["text"] = text
                    parse_result["ocr_used"] = True
            
            # 3. Extract tables
            table_result = await self.document_processor._arun(
                file_path=file_path,
                operation="extract_tables",
                options=None
            )
            tables = table_result.get("tables", []) if table_result.get("success") else []
            
            # 4. Identify document type
            document_type = await self.identify_document_type(text, parse_result.get("metadata", {}))
            
            # 5. Prepare metadata
            file_metadata = {
                **parse_result.get("metadata", {}),
                **(metadata or {}),
                "file_path": file_path,
                "file_type": parse_result.get("file_type", ""),
                "pages": parse_result.get("pages", 0),
                "document_type": document_type,
                "table_count": len(tables),
            }
            
            # 6. Chunk content
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len,
                separators=["\n\n", "\n", " ", ""]
            )
            
            # Create document for chunking
            doc = Document(page_content=text, metadata=file_metadata)
            chunks = text_splitter.split_documents([doc])
            
            # 7. Index into VectorDB
            chunk_ids = await self.chunk_and_index(chunks, file_metadata)
            
            return {
                "success": True,
                "file_path": file_path,
                "document_type": document_type,
                "chunks": [{"chunk_id": cid, "content": chunk.page_content[:100]} for cid, chunk in zip(chunk_ids, chunks)],
                "chunk_ids": chunk_ids,
                "chunk_count": len(chunks),
                "text_length": len(text),
                "tables": tables,
                "metadata": file_metadata,
            }
        
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path,
            }
    
    async def identify_document_type(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """Identify the type of document using LLM.
        
        Args:
            content: Extracted document content
            metadata: Document metadata
            
        Returns:
            Document type (contract, procedure, drawing, etc.)
        """
        document_types = ["contract", "procedure", "report", "specification", "drawing", "manual", "policy", "other"]
        
        # Use first 2000 characters for classification (to avoid token limits)
        content_preview = content[:2000] if len(content) > 2000 else content
        
        # Create classification prompt
        prompt = f"""Analyze the following document content and classify it into one of these types: {', '.join(document_types)}.

Document preview:
{content_preview}

Metadata: {metadata or {}}

Based on the content and metadata, classify this document. Return only the document type name from the list above.

Document type:"""
        
        try:
            from langchain_core.messages import HumanMessage
            response = await self.llm.ainvoke([HumanMessage(content=prompt)])
            
            # Extract document type from response
            response_text = response.content if hasattr(response, "content") else str(response)
            response_text = response_text.strip().lower()
            
            # Find matching document type
            for doc_type in document_types:
                if doc_type in response_text:
                    return doc_type
            
            # Default to "other" if no match
            return "other"
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error identifying document type: {e}", exc_info=True)
            return "other"
    
    async def chunk_and_index(
        self,
        documents: List[Document],
        metadata: Dict[str, Any] = None
    ) -> List[str]:
        """Chunk documents, embed, and index into VectorDB.
        
        Args:
            documents: List of Document objects
            metadata: Additional metadata
            
        Returns:
            List of chunk IDs
        """
        if not documents:
            return []
        
        try:
            # Prepare documents for indexing
            docs_to_index = []
            for doc in documents:
                # Merge document metadata with additional metadata
                doc_metadata = {
                    **(doc.metadata or {}),
                    **(metadata or {})
                }
                
                docs_to_index.append({
                    "content": doc.page_content,
                    "metadata": doc_metadata
                })
            
            # Use vector_store if available
            if self.vector_store:
                # Use vectordb_tool if available (better integration)
                if hasattr(self.vector_store, "aadd_documents"):
                    # Direct vector store usage
                    chunk_ids = await self.vector_store.aadd_documents(documents)
                    return chunk_ids if isinstance(chunk_ids, list) else []
                else:
                    # Fallback to add_documents
                    chunk_ids = self.vector_store.add_documents(documents)
                    return chunk_ids if isinstance(chunk_ids, list) else []
            
            # No vector store available
            return []
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error chunking and indexing documents: {e}", exc_info=True)
            return []

