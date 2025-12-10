"""DocumentProcessing Tool - OCR, PDF, and DOCX parsing."""

import logging
from typing import Any, Dict, List, Optional
from pathlib import Path
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class DocumentProcessingInput(BaseModel):
    """Input schema for Document Processing Tool."""
    file_path: str = Field(description="Path to the document file")
    operation: str = Field(description="Operation: 'parse', 'ocr', 'extract_tables'")
    options: Optional[Dict[str, Any]] = Field(default=None, description="Processing options")


class DocumentProcessingTool(BaseTool):
    """Tool for document processing operations.
    
    Responsibilities:
    - OCR processing
    - PDF parsing
    - DOCX parsing
    """
    
    name: str = "document_processing"
    description: str = "Process documents: OCR, PDF, and DOCX parsing"
    args_schema: type[BaseModel] = DocumentProcessingInput
    
    def __init__(self, **kwargs):
        """Initialize Document Processing Tool.
        
        Args:
            **kwargs: Additional arguments for BaseTool
        """
        super().__init__(**kwargs)
    
    def _run(
        self,
        file_path: str,
        operation: str,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute document processing operation.
        
        Args:
            file_path: Path to the document
            operation: Operation type ('parse', 'ocr', 'extract_tables')
            options: Processing options
            
        Returns:
            Processing result
        """
        if operation == "parse":
            return self._parse_document(file_path, options)
        elif operation == "ocr":
            return self._perform_ocr(file_path, options)
        elif operation == "extract_tables":
            return self._extract_tables(file_path, options)
        else:
            return {"error": f"Unknown operation: {operation}"}
    
    async def _arun(
        self,
        file_path: str,
        operation: str,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute document processing operation asynchronously.
        
        Args:
            file_path: Path to the document
            operation: Operation type
            options: Processing options
            
        Returns:
            Processing result
        """
        import asyncio
        return await asyncio.to_thread(self._run, file_path, operation, options)
    
    def _parse_document(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse document (PDF, DOCX, etc.).
        
        Args:
            file_path: Path to the document
            options: Parsing options
            
        Returns:
            Parsed content
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}",
                "file_path": file_path,
            }
        
        # Detect file type
        file_ext = file_path_obj.suffix.lower()
        mime_type = self._detect_file_type(file_path)
        
        try:
            if file_ext == ".pdf":
                return self._parse_pdf(file_path, options)
            elif file_ext == ".docx":
                return self._parse_docx(file_path, options)
            elif file_ext == ".doc":
                # .doc is old format, python-docx doesn't support it
                # Try to convert or provide helpful error
                return self._parse_doc_legacy(file_path, options)
            elif file_ext == ".txt":
                return self._parse_txt(file_path, options)
            elif file_ext == ".md":
                return self._parse_markdown(file_path, options)
            elif file_ext in [".xlsx", ".xls"]:
                return self._parse_excel(file_path, options)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported file type: {file_ext}",
                    "file_path": file_path,
                    "file_type": file_ext,
                }
        except Exception as e:
            logger.error(f"Error parsing document {file_path}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Error parsing document: {str(e)}",
                "file_path": file_path,
                "file_type": file_ext,
            }
    
    def _detect_file_type(self, file_path: str) -> Optional[str]:
        """Detect file type using python-magic if available.
        
        Args:
            file_path: Path to the file
            
        Returns:
            MIME type or None
        """
        try:
            import magic
            mime = magic.Magic(mime=True)
            return mime.from_file(file_path)
        except ImportError:
            # python-magic not available, fall back to extension
            return None
        except Exception as e:
            logger.warning(f"Error detecting file type: {str(e)}")
            return None
    
    def _parse_pdf(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse PDF file.
        
        Args:
            file_path: Path to PDF file
            options: Parsing options
            
        Returns:
            Parsed content with text and metadata
        """
        try:
            import pypdf
            import pdfplumber
        except ImportError as e:
            return {
                "success": False,
                "error": f"PDF parsing libraries not available: {str(e)}",
                "file_path": file_path,
            }
        
        text_parts = []
        metadata = {}
        
        # Use pdfplumber for better text extraction
        try:
            with pdfplumber.open(file_path) as pdf:
                pages = len(pdf.pages)
                
                # Extract text from each page
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                
                # Extract metadata
                metadata_info = pdf.metadata or {}
                metadata = {
                    "title": metadata_info.get("Title", ""),
                    "author": metadata_info.get("Author", ""),
                    "subject": metadata_info.get("Subject", ""),
                    "creator": metadata_info.get("Creator", ""),
                    "producer": metadata_info.get("Producer", ""),
                    "creation_date": str(metadata_info.get("CreationDate", "")),
                    "modification_date": str(metadata_info.get("ModDate", "")),
                }
        except Exception as e:
            logger.warning(f"pdfplumber failed, trying pypdf: {str(e)}")
            # Fallback to pypdf
            try:
                with open(file_path, "rb") as f:
                    pdf_reader = pypdf.PdfReader(f)
                    pages = len(pdf_reader.pages)
                    
                    # Extract text from each page
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_parts.append(page_text)
                    
                    # Extract metadata
                    metadata_info = pdf_reader.metadata or {}
                    metadata = {
                        "title": metadata_info.get("/Title", ""),
                        "author": metadata_info.get("/Author", ""),
                        "subject": metadata_info.get("/Subject", ""),
                        "creator": metadata_info.get("/Creator", ""),
                        "producer": metadata_info.get("/Producer", ""),
                        "creation_date": str(metadata_info.get("/CreationDate", "")),
                        "modification_date": str(metadata_info.get("/ModDate", "")),
                    }
            except Exception as e2:
                return {
                    "success": False,
                    "error": f"Failed to parse PDF: {str(e2)}",
                    "file_path": file_path,
                }
        
        full_text = "\n\n".join(text_parts)
        
        return {
            "success": True,
            "file_path": file_path,
            "file_type": ".pdf",
            "text": full_text,
            "pages": pages,
            "metadata": metadata,
        }
    
    def _parse_docx(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse DOCX file.
        
        Args:
            file_path: Path to DOCX file
            options: Parsing options
            
        Returns:
            Parsed content with text and metadata
        """
        try:
            from docx import Document
        except ImportError as e:
            return {
                "success": False,
                "error": f"DOCX parsing library not available: {str(e)}",
                "file_path": file_path,
            }
        
        try:
            doc = Document(file_path)
            
            # Extract text preserving paragraph structure
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            full_text = "\n\n".join(paragraphs)
            
            # Extract document properties
            core_props = doc.core_properties
            metadata = {
                "title": core_props.title or "",
                "author": core_props.author or "",
                "subject": core_props.subject or "",
                "keywords": core_props.keywords or "",
                "comments": core_props.comments or "",
                "created": str(core_props.created) if core_props.created else "",
                "modified": str(core_props.modified) if core_props.modified else "",
                "revision": str(core_props.revision) if core_props.revision else "",
            }
            
            return {
                "success": True,
                "file_path": file_path,
                "file_type": ".docx",
                "text": full_text,
                "pages": 1,  # DOCX doesn't have explicit page count
                "paragraphs": len(paragraphs),
                "metadata": metadata,
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse DOCX: {str(e)}",
                "file_path": file_path,
            }
    
    def _parse_doc_legacy(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse legacy .doc file (old Word format).
        
        Note: python-docx only supports .docx format. For .doc files,
        you may need to convert them to .docx first or use a different library.
        
        Args:
            file_path: Path to .doc file
            options: Parsing options
            
        Returns:
            Parsed content or error message
        """
        # Try using python-docx first (might work for some files)
        try:
            from docx import Document
            doc = Document(file_path)
            
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            full_text = "\n\n".join(paragraphs)
            
            return {
                "success": True,
                "file_path": file_path,
                "file_type": ".doc",
                "text": full_text,
                "pages": 1,
                "paragraphs": len(paragraphs),
                "metadata": {
                    "note": "Legacy .doc format - consider converting to .docx for better support"
                },
            }
        except Exception as e:
            logger.warning(f"Failed to parse .doc file with python-docx: {str(e)}")
            return {
                "success": False,
                "error": (
                    f"Legacy .doc format is not fully supported. "
                    f"Please convert the file to .docx format or use a tool like LibreOffice/Word to convert it. "
                    f"Error: {str(e)}"
                ),
                "file_path": file_path,
                "file_type": ".doc",
                "suggestion": "Convert .doc to .docx format for better compatibility",
            }
    
    def _parse_txt(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse TXT file with encoding detection.
        
        Args:
            file_path: Path to TXT file
            options: Parsing options
            
        Returns:
            Parsed content with text
        """
        encodings = ["utf-8", "utf-16", "latin-1", "cp1252", "iso-8859-1"]
        
        for encoding in encodings:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    text = f.read()
                
                return {
                    "success": True,
                    "file_path": file_path,
                    "file_type": ".txt",
                    "text": text,
                    "pages": 1,
                    "encoding": encoding,
            "metadata": {},
                }
            except UnicodeDecodeError:
                continue
            except Exception as e:
                return {
                    "success": False,
                    "error": f"Failed to parse TXT: {str(e)}",
                    "file_path": file_path,
                }
        
        return {
            "success": False,
            "error": "Failed to decode TXT file with any supported encoding",
            "file_path": file_path,
        }
    
    def _parse_markdown(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse Markdown (.md) file.
        
        Args:
            file_path: Path to Markdown file
            options: Parsing options
            
        Returns:
            Parsed content with text
        """
        # Markdown files are text files, use same parsing as TXT
        result = self._parse_txt(file_path, options)
        if result.get("success"):
            # Update file type to .md
            result["file_type"] = ".md"
            # Try to extract metadata from frontmatter if present
            text = result.get("text", "")
            if text.startswith("---"):
                # Try to parse YAML frontmatter
                try:
                    import re
                    frontmatter_match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
                    if frontmatter_match:
                        frontmatter = frontmatter_match.group(1)
                        content = frontmatter_match.group(2)
                        result["text"] = content
                        # Try to parse YAML (optional, don't fail if not available)
                        try:
                            import yaml
                            metadata = yaml.safe_load(frontmatter)
                            if metadata:
                                result["metadata"] = {**result.get("metadata", {}), **metadata}
                        except (ImportError, yaml.YAMLError):
                            pass
                except Exception:
                    pass
        
        return result
    
    def _parse_excel(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse Excel file.
        
        Args:
            file_path: Path to Excel file
            options: Parsing options
            
        Returns:
            Parsed content with structured data
        """
        try:
            import openpyxl
        except ImportError as e:
            return {
                "success": False,
                "error": f"Excel parsing library not available: {str(e)}",
                "file_path": file_path,
            }
        
        try:
            workbook = openpyxl.load_workbook(file_path, data_only=True)
            sheets_data = {}
            all_text = []
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                sheet_data = []
                
                # Extract data from each row
                for row in sheet.iter_rows(values_only=True):
                    # Filter out completely empty rows
                    if any(cell is not None and str(cell).strip() for cell in row):
                        row_data = [str(cell) if cell is not None else "" for cell in row]
                        sheet_data.append(row_data)
                        all_text.append(" | ".join(row_data))
                
                sheets_data[sheet_name] = sheet_data
            
            # Combine all sheets into readable text
            full_text = "\n\n".join(all_text)
            
            return {
                "success": True,
                "file_path": file_path,
                "file_type": ".xlsx",
                "text": full_text,
                "pages": len(workbook.sheetnames),
                "sheets": list(workbook.sheetnames),
                "sheets_data": sheets_data,
                "metadata": {},
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse Excel: {str(e)}",
                "file_path": file_path,
        }
    
    def _perform_ocr(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Perform OCR on document.
        
        Args:
            file_path: Path to the document
            options: OCR options
            
        Returns:
            OCR result
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}",
                "file_path": file_path,
            }
        
        try:
            import pytesseract
            from PIL import Image
        except ImportError as e:
            return {
                "success": False,
                "error": f"OCR libraries not available: {str(e)}. Install with: pip install pytesseract Pillow",
                "file_path": file_path,
            }
        
        file_ext = file_path_obj.suffix.lower()
        all_text = []
        confidence_scores = []
        
        try:
            if file_ext == ".pdf":
                # Convert PDF pages to images and perform OCR
                try:
                    from pdf2image import convert_from_path
                    images = convert_from_path(file_path, dpi=300)
                    
                    for page_num, image in enumerate(images, 1):
                        # Perform OCR on each page
                        page_text = pytesseract.image_to_string(image, lang='eng')
                        page_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
                        
                        # Calculate average confidence
                        confidences = [int(conf) for conf in page_data.get('conf', []) if int(conf) > 0]
                        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
                        
                        all_text.append(page_text)
                        confidence_scores.append(avg_confidence)
                    
                    full_text = "\n\n".join(all_text)
                    avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
                    
                    return {
                        "success": True,
                        "file_path": file_path,
                        "text": full_text,
                        "confidence": avg_confidence / 100.0,  # Normalize to 0-1
                        "pages": len(images),
                        "metadata": {
                            "method": "tesseract",
                            "dpi": 300,
                        },
                    }
                except ImportError:
                    return {
                        "success": False,
                        "error": "pdf2image not available. Install with: pip install pdf2image",
                        "file_path": file_path,
                    }
            elif file_ext in [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff"]:
                # Direct image OCR
                image = Image.open(file_path)
                text = pytesseract.image_to_string(image, lang='eng')
                image_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
                
                # Calculate average confidence
                confidences = [int(conf) for conf in image_data.get('conf', []) if int(conf) > 0]
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
                
                return {
                    "success": True,
                    "file_path": file_path,
                    "text": text,
                    "confidence": avg_confidence / 100.0,  # Normalize to 0-1
                    "metadata": {
                        "method": "tesseract",
                        "image_size": image.size,
                    },
                }
            else:
                return {
                    "success": False,
                    "error": f"OCR not supported for file type: {file_ext}. Supported: PDF, PNG, JPG, JPEG, GIF, BMP, TIFF",
                    "file_path": file_path,
                }
        except Exception as e:
            logger.error(f"Error performing OCR on {file_path}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"OCR failed: {str(e)}",
                "file_path": file_path,
            }
    
    def _extract_tables(
        self,
        file_path: str,
        options: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Extract tables from document.
        
        Args:
            file_path: Path to the document
            options: Extraction options
            
        Returns:
            Extracted tables
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}",
                "file_path": file_path,
            }
        
        file_ext = file_path_obj.suffix.lower()
        tables = []
        
        try:
            if file_ext == ".pdf":
                # Extract tables from PDF using pdfplumber and tabula-py
                try:
                    import pdfplumber
                    import pandas as pd
                    
                    # Try pdfplumber first (better for simple tables)
                    with pdfplumber.open(file_path) as pdf:
                        for page_num, page in enumerate(pdf.pages, 1):
                            page_tables = page.extract_tables()
                            
                            for table_num, table in enumerate(page_tables, 1):
                                if table:
                                    # Convert to DataFrame for easier handling
                                    try:
                                        df = pd.DataFrame(table[1:], columns=table[0] if table else None)
                                        table_data = {
                                            "page": page_num,
                                            "table_number": table_num,
                                            "rows": len(df),
                                            "columns": len(df.columns) if not df.empty else 0,
                                            "data": df.to_dict(orient="records"),
                                            "csv": df.to_csv(index=False),
                                        }
                                        tables.append(table_data)
                                    except Exception as e:
                                        logger.warning(f"Error processing table on page {page_num}: {str(e)}")
                                        # Fallback: return raw table data
                                        table_data = {
                                            "page": page_num,
                                            "table_number": table_num,
                                            "rows": len(table),
                                            "columns": len(table[0]) if table else 0,
                                            "data": table,
                                        }
                                        tables.append(table_data)
                    
                    # If no tables found with pdfplumber, try tabula-py
                    if not tables:
                        try:
                            import tabula
                            dfs = tabula.read_pdf(file_path, pages='all', multiple_tables=True)
                            
                            for page_num, df in enumerate(dfs, 1):
                                if not df.empty:
                                    table_data = {
                                        "page": page_num,
                                        "table_number": len(tables) + 1,
                                        "rows": len(df),
                                        "columns": len(df.columns),
                                        "data": df.to_dict(orient="records"),
                                        "csv": df.to_csv(index=False),
                                    }
                                    tables.append(table_data)
                        except ImportError:
                            logger.debug("tabula-py not available, skipping")
                        except Exception as e:
                            logger.warning(f"tabula-py extraction failed: {str(e)}")
                    
                except ImportError as e:
                    return {
                        "success": False,
                        "error": f"Table extraction libraries not available: {str(e)}",
                        "file_path": file_path,
                    }
            
            elif file_ext == ".docx":
                # Extract tables from DOCX
                try:
                    from docx import Document
                    import pandas as pd
                    
                    doc = Document(file_path)
                    
                    for table_num, table in enumerate(doc.tables, 1):
                        table_data_list = []
                        
                        # Extract headers
                        headers = [cell.text.strip() for cell in table.rows[0].cells]
                        
                        # Extract rows
                        for row in table.rows[1:]:
                            row_data = [cell.text.strip() for cell in row.cells]
                            table_data_list.append(row_data)
                        
                        # Create DataFrame
                        if headers:
                            df = pd.DataFrame(table_data_list, columns=headers[:len(table_data_list[0])] if table_data_list else headers)
                        else:
                            df = pd.DataFrame(table_data_list)
                        
                        table_data = {
                            "table_number": table_num,
                            "rows": len(df),
                            "columns": len(df.columns) if not df.empty else 0,
                            "data": df.to_dict(orient="records"),
                            "csv": df.to_csv(index=False),
                        }
                        tables.append(table_data)
                
                except ImportError as e:
                    return {
                        "success": False,
                        "error": f"DOCX table extraction library not available: {str(e)}",
                        "file_path": file_path,
                    }
            
            elif file_ext in [".xlsx", ".xls"]:
                # Excel files are already tables, extract all sheets
                try:
                    import openpyxl
                    import pandas as pd
                    
                    workbook = openpyxl.load_workbook(file_path, data_only=True)
                    
                    for sheet_name in workbook.sheetnames:
                        sheet = workbook[sheet_name]
                        
                        # Convert to DataFrame
                        data = []
                        for row in sheet.iter_rows(values_only=True):
                            data.append(list(row))
                        
                        if data:
                            # First row as headers
                            headers = data[0] if data else []
                            rows = data[1:] if len(data) > 1 else []
                            
                            df = pd.DataFrame(rows, columns=headers[:len(rows[0])] if rows and headers else None)
                            
                            table_data = {
                                "sheet_name": sheet_name,
                                "table_number": len(tables) + 1,
                                "rows": len(df),
                                "columns": len(df.columns) if not df.empty else 0,
                                "data": df.to_dict(orient="records"),
                                "csv": df.to_csv(index=False),
                            }
                            tables.append(table_data)
                
                except ImportError as e:
                    return {
                        "success": False,
                        "error": f"Excel table extraction library not available: {str(e)}",
                        "file_path": file_path,
                    }
            else:
                return {
                    "success": False,
                    "error": f"Table extraction not supported for file type: {file_ext}",
                    "file_path": file_path,
                }
            
            return {
                "success": True,
                "file_path": file_path,
                "tables": tables,
                "table_count": len(tables),
            }
        
        except Exception as e:
            logger.error(f"Error extracting tables from {file_path}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Table extraction failed: {str(e)}",
                "file_path": file_path,
            }

