# Technical Specifications - Automated Q&A System

## Document Overview

This document provides detailed technical specifications for implementing the Automated Q&A System for Internal Corporate Documents. Each phase includes architecture decisions, API specifications, data models, and implementation details.

**Version**: 1.0  
**Last Updated**: [Current Date]  
**Status**: Planning Phase

---

## Phase 1: Core Document Processing

### 1.1 Document Parsing Architecture

#### Technology Stack
- **PDF Parsing**: `pypdf` (primary) + `pdfplumber` (for complex layouts)
- **DOCX Parsing**: `python-docx`
- **Excel Parsing**: `openpyxl`
- **File Type Detection**: `python-magic` + file extension

#### Data Model

```python
class ParsedDocument:
    """Structure for parsed document content."""
    file_path: str
    file_type: str  # 'pdf', 'docx', 'txt', 'xlsx'
    text: str
    pages: int
    metadata: Dict[str, Any]  # title, author, creation_date, etc.
    tables: List[Dict[str, Any]]  # Extracted tables
    structure: Dict[str, Any]  # Headings, sections, etc.
```

#### API Specification

**DocumentProcessingTool._parse_document()**

```python
def _parse_document(
    self,
    file_path: str,
    options: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Parse document and extract content.
    
    Args:
        file_path: Path to document file
        options: {
            'extract_images': bool,
            'extract_metadata': bool,
            'page_range': Tuple[int, int] | None
        }
    
    Returns:
        {
            'success': bool,
            'file_path': str,
            'file_type': str,
            'text': str,
            'pages': int,
            'metadata': Dict,
            'tables': List[Dict],
            'structure': Dict
        }
    """
```

#### Implementation Details

**PDF Parsing Strategy**:
1. Use `pypdf` for basic text extraction
2. Use `pdfplumber` for complex layouts and tables
3. Extract metadata from PDF info dictionary
4. Handle encrypted PDFs with error handling
5. Preserve page numbers in extracted text

**DOCX Parsing Strategy**:
1. Extract paragraphs and runs
2. Preserve formatting information (bold, italic, headings)
3. Extract tables from document
4. Extract images and embedded objects
5. Build document structure (headings hierarchy)

**Error Handling**:
- Invalid file format → Return error with suggested format
- Corrupted file → Return error with file validation status
- Large files (>100MB) → Stream processing or chunked reading
- Permission errors → Return access denied error

#### File Structure

```
src/langchain_chatbot/tools/document_processing_tool.py
├── DocumentProcessingTool
│   ├── _parse_document() - Main parsing logic
│   ├── _parse_pdf() - PDF-specific parsing
│   ├── _parse_docx() - DOCX-specific parsing
│   ├── _parse_txt() - Plain text parsing
│   └── _parse_excel() - Excel parsing
```

---

### 1.2 OCR Implementation

#### Technology Stack
- **OCR Engine**: Tesseract OCR (`pytesseract`)
- **Image Processing**: `Pillow` (PIL)
- **PDF to Image**: `pdf2image`

#### Data Model

```python
class OCRResult:
    """Structure for OCR processing results."""
    text: str
    confidence: float  # Average confidence score (0-1)
    page_results: List[Dict[str, Any]]  # Per-page results
    metadata: Dict[str, Any]  # Language, DPI, etc.
```

#### API Specification

**DocumentProcessingTool._perform_ocr()**

```python
def _perform_ocr(
    self,
    file_path: str,
    options: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Perform OCR on document.
    
    Args:
        file_path: Path to document (PDF or image)
        options: {
            'language': str,  # 'eng', 'vie', etc.
            'dpi': int,  # Default 300
            'psm': int,  # Page segmentation mode
            'oem': int   # OCR engine mode
        }
    
    Returns:
        {
            'success': bool,
            'text': str,
            'confidence': float,
            'page_results': List[Dict],
            'metadata': Dict
        }
    """
```

#### Implementation Details

**OCR Detection Strategy**:
1. Check if PDF has text layer (searchable PDF)
2. If no text layer → OCR needed
3. For images → Always perform OCR
4. Use confidence threshold (default: 0.7) to flag low-quality scans

**OCR Processing Flow**:
1. Convert PDF pages to images (300 DPI)
2. Preprocess images (grayscale, denoise, deskew)
3. Run Tesseract OCR per page
4. Combine page results
5. Calculate average confidence
6. Return structured result

**Performance Optimization**:
- Process pages in parallel (multiprocessing)
- Cache OCR results for same documents
- Use appropriate DPI (300 for text, 600 for small text)

---

### 1.3 Table Extraction

#### Technology Stack
- **PDF Tables**: `tabula-py` (primary) + `camelot-py` (for complex tables)
- **DOCX Tables**: `python-docx` (built-in)
- **Table Processing**: `pandas`

#### Data Model

```python
class ExtractedTable:
    """Structure for extracted table."""
    table_id: str
    page_number: int
    position: Tuple[float, float]  # x, y coordinates
    rows: int
    columns: int
    data: List[List[str]]  # Table cells
    headers: List[str]  # Column headers
    metadata: Dict[str, Any]  # Table type, formatting, etc.
```

#### API Specification

**DocumentProcessingTool._extract_tables()**

```python
def _extract_tables(
    self,
    file_path: str,
    options: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Extract tables from document.
    
    Args:
        file_path: Path to document
        options: {
            'method': str,  # 'lattice', 'stream', 'auto'
            'pages': str,   # 'all', '1', '1-3', etc.
            'output_format': str  # 'json', 'csv', 'dataframe'
        }
    
    Returns:
        {
            'success': bool,
            'tables': List[ExtractedTable],
            'table_count': int,
            'metadata': Dict
        }
    """
```

#### Implementation Details

**Table Extraction Strategy**:
1. **PDF Tables**:
   - Use `tabula-py` for simple tables (lattice method)
   - Use `camelot-py` for complex tables with borders
   - Fallback to OCR + manual parsing if needed

2. **DOCX Tables**:
   - Use `python-docx` built-in table extraction
   - Preserve cell formatting and merging
   - Extract table headers

3. **Table Normalization**:
   - Convert to consistent format (List[List[str]])
   - Handle merged cells
   - Preserve data types (numbers, dates)
   - Extract headers if present

---

## Phase 2: Vector Database Integration

### 2.1 Vector Database Selection

#### Recommended: Qdrant

**Rationale**:
- Fast and efficient for large-scale deployments
- Good Python client support
- Supports metadata filtering
- Can run locally or cloud-hosted
- Good performance benchmarks

#### Alternative Options

**Chroma**:
- Easy to set up (embedded)
- Good for development/testing
- Limited scalability

**FAISS**:
- Very fast (Facebook AI)
- Local only (no server)
- Limited metadata support

#### Configuration

```python
# Qdrant Configuration
QDRANT_CONFIG = {
    'host': os.getenv('QDRANT_HOST', 'localhost'),
    'port': int(os.getenv('QDRANT_PORT', 6333)),
    'collection_name': 'corporate_documents',
    'vector_size': 384,  # Depends on embedding model
    'distance': 'Cosine'  # or 'Euclidean', 'Dot'
}
```

### 2.2 Embedding Model Selection

#### Options

**Option 1: OpenAI Embeddings** (Recommended for accuracy)
- Model: `text-embedding-3-small` or `text-embedding-3-large`
- Dimensions: 1536 (small) or 3072 (large)
- Cost: Pay per token
- Requires: API key

**Option 2: Google Embeddings**
- Model: `text-embedding-004`
- Dimensions: 768
- Cost: Pay per token
- Requires: API key

**Option 3: Local Embeddings** (Recommended for privacy/cost)
- Model: `sentence-transformers/all-MiniLM-L6-v2`
- Dimensions: 384
- Cost: Free (local)
- No API required

#### Data Model

```python
class DocumentChunk:
    """Structure for document chunk in vector DB."""
    chunk_id: str
    document_id: str
    content: str
    embedding: List[float]
    metadata: Dict[str, Any]  # {
        #   'source': str,
        #   'page': int,
        #   'document_type': str,
        #   'chunk_index': int,
        #   'created_at': datetime
        # }
```

### 2.3 Chunking Strategy

#### Text Splitter Configuration

```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,        # Characters per chunk
    chunk_overlap=200,      # Overlap between chunks
    length_function=len,
    separators=["\n\n", "\n", ". ", " ", ""]  # Split priority
)
```

#### Chunking Rules by Document Type

**Contracts**:
- Preserve clause boundaries
- Chunk size: 800-1200 chars
- Overlap: 200 chars
- Priority: Split on section headers

**Procedures**:
- Preserve step boundaries
- Chunk size: 600-1000 chars
- Overlap: 150 chars
- Priority: Split on numbered steps

**Reports**:
- Preserve paragraph boundaries
- Chunk size: 1000-1500 chars
- Overlap: 250 chars
- Priority: Split on headings

### 2.4 Search Implementation

#### Semantic Search

```python
async def semantic_search(
    self,
    query: str,
    top_k: int = 5,
    filters: Optional[Dict[str, Any]] = None
) -> List[Document]:
    """
    Perform semantic similarity search.
    
    Algorithm:
    1. Generate query embedding
    2. Search vector DB with cosine similarity
    3. Apply metadata filters
    4. Return top_k results sorted by score
    """
```

#### Hybrid Search

```python
async def hybrid_retrieval(
    self,
    query: str,
    top_k: int = 5,
    semantic_weight: float = 0.7,
    keyword_weight: float = 0.3
) -> List[Document]:
    """
    Combine semantic and keyword search.
    
    Algorithm:
    1. Perform semantic search → get scores
    2. Perform keyword search (BM25) → get scores
    3. Normalize scores (0-1 range)
    4. Weighted combination: 
       final_score = semantic_weight * semantic_score + 
                     keyword_weight * keyword_score
    5. Sort by final_score, return top_k
    """
```

#### Metadata Filtering

```python
# Example filters
filters = {
    'document_type': 'contract',
    'date_range': {
        'start': '2024-01-01',
        'end': '2024-12-31'
    },
    'source': 'legal_department'
}
```

---

## Phase 3: Document Intelligence

### 3.1 Document Type Classification

#### Classification Prompt Template

```python
DOCUMENT_TYPE_PROMPT = """
Analyze the following document and classify it into one of these categories:
- contract: Legal agreements, contracts, SLAs
- procedure: SOPs, work instructions, processes
- report: Project reports, status reports, analysis
- specification: Technical specifications, requirements
- drawing: Technical drawings, blueprints
- other: Other document types

Document content (first 2000 characters):
{content}

Respond in JSON format:
{{
    "document_type": "contract|procedure|report|specification|drawing|other",
    "confidence": 0.0-1.0,
    "metadata": {{
        "title": "extracted title",
        "date": "extracted date",
        "author": "extracted author",
        "key_entities": ["entity1", "entity2"]
    }}
}}
"""
```

#### Classification Implementation

```python
async def identify_document_type(
    self,
    content: str,
    metadata: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Identify document type using LLM.
    
    Returns:
        {
            'document_type': str,
            'confidence': float,
            'metadata': Dict
        }
    """
```

### 3.2 Document Processing Pipeline

#### Pipeline Flow

```
1. File Upload
   ↓
2. File Type Detection
   ↓
3. Document Parsing (PDF/DOCX/TXT)
   ↓
4. OCR (if needed)
   ↓
5. Table Extraction
   ↓
6. Document Type Classification
   ↓
7. Text Chunking
   ↓
8. Embedding Generation
   ↓
9. Vector DB Indexing
   ↓
10. Metadata Storage
```

#### Error Handling

- **Parsing Failure**: Log error, return partial results
- **OCR Failure**: Flag document, allow manual review
- **Classification Failure**: Default to 'other', allow manual override
- **Indexing Failure**: Queue for retry, log error

---

## Phase 4: RAG Pipeline

### 4.1 RAG Chain Architecture

#### Components

1. **Retriever**: Hybrid search from vector DB
2. **Context Builder**: Format retrieved documents
3. **LLM**: Generate answer from context
4. **Citation Extractor**: Extract source information

#### Prompt Template

```python
RAG_PROMPT_TEMPLATE = """
You are an AI assistant that answers questions based on internal corporate documents.

Context from documents:
{context}

Question: {question}

Instructions:
1. Answer based ONLY on the provided context
2. If the answer is not in the context, say "I don't have that information in the available documents"
3. Cite sources using [Source: document_name, page X]
4. Be concise and accurate

Answer:
"""
```

### 4.2 Answer Generation

#### Implementation

```python
async def _generate_answer_from_documents(
    self,
    query: str,
    documents: List[Document]
) -> str:
    """
    Generate answer using RAG.
    
    Steps:
    1. Format documents as context (limit to 5 most relevant)
    2. Build prompt with context and query
    3. Call LLM with prompt
    4. Extract answer from response
    5. Validate answer quality
    """
```

#### Answer Quality Checks

- Check if answer references context
- Verify answer is not hallucinated
- Ensure sources are cited
- Validate answer completeness

### 4.3 Source Citation

#### Citation Format

```python
def _extract_sources(self, documents: List[Document]) -> List[Dict]:
    """
    Extract source information for citation.
    
    Returns:
        [
            {
                'document_name': str,
                'page': int,
                'section': str,
                'snippet': str,
                'relevance_score': float
            }
        ]
    """
```

#### Citation Display

```
Answer: [Generated answer]

Sources:
1. Contract_ABC_2024.pdf, Page 5, Section 3.2
2. Procedure_Invoice_Processing.docx, Page 2, Step 4
```

---

## Phase 5: Intent Classification

### 5.1 Intent Types

```python
INTENT_TYPES = {
    'document_query': 'Questions about documents',
    'progress_query': 'Questions about project progress',
    'file_upload': 'User wants to upload a file',
    'document_processing': 'Process/analyze a document',
    'general_chat': 'General conversation'
}
```

### 5.2 Classification Prompt

```python
INTENT_CLASSIFICATION_PROMPT = """
Classify the user's intent from their message.

User message: {message}

Intent categories:
- document_query: Questions about documents, contracts, procedures
- progress_query: Questions about project status, timelines
- file_upload: User wants to upload a file
- document_processing: Process or analyze a document
- general_chat: General conversation

Respond with JSON:
{{
    "intent": "intent_type",
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation"
}}
"""
```

---

## Phase 6: File Storage

### 6.1 Storage Structure

```
storage/
├── documents/
│   ├── contracts/
│   │   ├── 2024/
│   │   │   ├── contract_001.pdf
│   │   │   └── contract_001_metadata.json
│   ├── procedures/
│   ├── reports/
│   └── other/
├── metadata/
│   └── document_index.json
└── temp/
    └── uploads/
```

### 6.2 Metadata Schema

```python
class DocumentMetadata:
    """Document metadata structure."""
    document_id: str
    file_name: str
    file_path: str
    file_type: str
    document_type: str  # contract, procedure, etc.
    file_size: int
    upload_date: datetime
    uploader: str
    processing_status: str
    chunk_count: int
    vector_db_ids: List[str]
    extracted_metadata: Dict[str, Any]  # title, author, date, etc.
```

---

## Phase 7: Cloud Storage Integration

### 7.1 Google Drive Integration

#### Authentication

```python
# OAuth2 Flow
SCOPES = [
    'https://www.googleapis.com/auth/drive.readonly',
    'https://www.googleapis.com/auth/drive.metadata.readonly'
]
```

#### Sync Strategy

1. **Initial Sync**: Full document list and download
2. **Incremental Sync**: Check for new/modified files
3. **Sync Frequency**: Configurable (default: hourly)
4. **Conflict Resolution**: Local files take precedence

### 7.2 SharePoint/Teams Integration

#### Authentication

```python
# Microsoft Graph API
SCOPES = [
    'Files.Read.All',
    'Sites.Read.All'
]
```

#### Sync Strategy

Similar to Google Drive with Microsoft Graph API endpoints.

---

## Phase 8: Testing & Optimization

### 8.1 Performance Targets

- **Query Response Time**: < 5 seconds (p95)
- **Document Processing**: < 30 seconds per document (average)
- **OCR Processing**: < 10 seconds per page
- **Concurrent Users**: Support 10+ simultaneous queries

### 8.2 Optimization Strategies

#### Caching

- Cache query embeddings
- Cache frequent queries and answers
- Cache document metadata

#### Parallel Processing

- Parallel OCR for multiple pages
- Parallel embedding generation
- Parallel document processing

#### Database Optimization

- Index metadata fields
- Optimize vector search queries
- Implement connection pooling

---

## Data Flow Diagrams

### Document Upload Flow

```
User Upload → FileStorageTool → DocumentProcessingTool 
    → DocumentIntelligenceAgent → Chunking → Embedding 
    → VectorDBTool → Metadata Storage → Complete
```

### Query Flow

```
User Query → RouterNode → RetrievalNode → RetrievalAgent 
    → VectorDBTool → AnswerNode → RAG Chain → Response
```

---

## Error Handling Strategy

### Error Types

1. **File Errors**: Invalid format, corrupted, too large
2. **Processing Errors**: OCR failure, parsing failure
3. **Database Errors**: Connection failure, query timeout
4. **API Errors**: LLM API failure, rate limits

### Error Handling

- Log all errors with context
- Return user-friendly error messages
- Implement retry logic for transient errors
- Queue failed operations for manual review

---

## Security Considerations

### Data Security

- Encrypt documents at rest
- Secure API keys (environment variables)
- Implement access control
- Audit log all operations

### Privacy

- No data sent to external services without consent
- Option for local-only embeddings
- Data retention policies
- User data deletion capabilities

---

**End of Technical Specifications**

