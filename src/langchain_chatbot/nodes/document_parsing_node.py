"""DocumentParsingNode - OCR and table extraction."""

import logging
from typing import Any, Dict
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage

logger = logging.getLogger(__name__)


class DocumentParsingState(TypedDict):
    """State for Document Parsing Node."""
    messages: list[BaseMessage]
    file_path: str
    parsed_content: Dict[str, Any]
    normalized_data: Dict[str, Any]
    metadata: Dict[str, Any]


class DocumentParsingNode:
    """DocumentParsingNode handles document parsing.
    
    Responsibilities:
    - OCR + extract tables
    - Normalize data
    """
    
    def __init__(
        self,
        document_processor: Any = None,
        ocr_tool: Any = None
    ):
        """Initialize Document Parsing Node.
        
        Args:
            document_processor: Tool for document processing
            ocr_tool: Tool for OCR operations
        """
        self.document_processor = document_processor
        self.ocr_tool = ocr_tool
    
    async def __call__(self, state: DocumentParsingState) -> DocumentParsingState:
        """Process document parsing workflow.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with parsed content
        """
        file_path = state.get("file_path", "")
        
        if not file_path:
            state.setdefault("metadata", {})["error"] = "No file path provided"
            return state
        
        # Ensure metadata dict exists
        if "metadata" not in state:
            state["metadata"] = {}
        
        try:
            # Step 1: Parse document using DocumentProcessingTool
            parsed_result = await self._parse_document(file_path)
            
            if not parsed_result.get("success", False):
                state["metadata"]["error"] = parsed_result.get("error", "Failed to parse document")
                return state
            
            # Step 2: Perform OCR if needed (for scanned documents/images)
            # This will be implemented in Phase 1, Part 2
            ocr_result = await self._perform_ocr(file_path)
            
            # Step 3: Extract tables
            # This will be implemented in Phase 1, Part 3
            tables = await self._extract_tables(file_path)
            
            # Step 4: Normalize data
            normalized_data = await self._normalize_data(
                parsed_result,
                ocr_result,
                tables
            )
            
            # Combine parsed text with OCR text if available
            parsed_text = parsed_result.get("text", "")
            ocr_text = ocr_result.get("text", "")
            combined_text = parsed_text if parsed_text else ocr_text
            
            state["parsed_content"] = {
                "text": combined_text,
                "parsed_text": parsed_text,
                "ocr_text": ocr_text,
                "tables": tables,
                "metadata": {
                    **parsed_result.get("metadata", {}),
                    **ocr_result.get("metadata", {}),
                },
                "file_type": parsed_result.get("file_type", ""),
                "pages": parsed_result.get("pages", 0),
            }
            state["normalized_data"] = normalized_data
            
        except Exception as e:
            logger.error(f"Error in document parsing node: {str(e)}", exc_info=True)
            state["metadata"]["error"] = str(e)
        
        return state
    
    async def _parse_document(self, file_path: str) -> Dict[str, Any]:
        """Parse document using DocumentProcessingTool.
        
        Args:
            file_path: Path to the document
            
        Returns:
            Parsing result
        """
        if not self.document_processor:
            return {
                "success": False,
                "error": "Document processor not initialized",
            }
        
        try:
            # Use the document processing tool to parse
            result = await self.document_processor._arun(
                file_path=file_path,
                operation="parse",
                options=None
            )
            return result
        except Exception as e:
            logger.error(f"Error parsing document: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Error parsing document: {str(e)}",
            }
    
    async def _perform_ocr(self, file_path: str) -> Dict[str, Any]:
        """Perform OCR on document.
        
        Args:
            file_path: Path to the document
            
        Returns:
            OCR result with extracted text
        """
        # TODO: Implement OCR
        # 1. Check if OCR is needed (images, scanned PDFs)
        # 2. Perform OCR using tool
        # 3. Return extracted text and metadata
        
        return {
            "text": "",
            "confidence": 0.0,
            "metadata": {},
        }
    
    async def _extract_tables(self, file_path: str) -> list[Dict[str, Any]]:
        """Extract tables from document.
        
        Args:
            file_path: Path to the document
            
        Returns:
            List of extracted tables
        """
        # TODO: Implement table extraction
        # 1. Detect tables in document
        # 2. Extract table structure
        # 3. Convert to structured format
        # 4. Return list of tables
        
        return []
    
    async def _normalize_data(
        self,
        parsed_result: Dict[str, Any],
        ocr_result: Dict[str, Any],
        tables: list[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Normalize extracted data.
        
        Args:
            parsed_result: Document parsing result
            ocr_result: OCR extraction result
            tables: Extracted tables
            
        Returns:
            Normalized data structure
        """
        # Combine text from parsing and OCR
        parsed_text = parsed_result.get("text", "")
        ocr_text = ocr_result.get("text", "")
        combined_text = parsed_text if parsed_text else ocr_text
        
        # Clean text (remove excessive whitespace)
        if combined_text:
            lines = [line.strip() for line in combined_text.split("\n") if line.strip()]
            cleaned_text = "\n".join(lines)
        else:
            cleaned_text = ""
        
        # Normalize table formats (will be enhanced when table extraction is implemented)
        normalized_tables = []
        for table in tables:
            if isinstance(table, dict):
                normalized_tables.append(table)
            else:
                normalized_tables.append({"data": table})
        
        return {
            "text": cleaned_text,
            "tables": normalized_tables,
            "entities": [],  # Will be implemented with NER in future
            "metadata": {
                **parsed_result.get("metadata", {}),
                **ocr_result.get("metadata", {}),
            },
            "file_type": parsed_result.get("file_type", ""),
            "pages": parsed_result.get("pages", 0),
        }

