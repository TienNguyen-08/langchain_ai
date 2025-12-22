# Flow Hiện Tại Của Chatbot

## Sơ Đồ Tổng Quan

```mermaid
flowchart TD
    Start([User Input]) --> Router[Router Node]
    
    Router -->|Phân tích Intent| IntentCheck{Intent Classification}
    
    IntentCheck -->|file_upload| FileUpload[File Upload Node]
    IntentCheck -->|url_processing| URLProcessing[URL Processing Node]
    IntentCheck -->|document_query| Retrieval[Retrieval Node]
    IntentCheck -->|progress_query| Progress[Progress Node]
    IntentCheck -->|complex_query| ReActAgent[ReAct Agent Node]
    IntentCheck -->|general_query| Answer[Answer Node]
    
    FileUpload --> FileSave[Save File to Document Folder]
    FileSave --> FileRead[Read File from Document Folder]
    FileRead --> FileExtract[Extract Content<br/>PDF/DOCX/Excel]
    FileExtract --> FileIndex[Index to VectorDB]
    FileIndex --> Answer
    
    URLProcessing --> URLFetch[Fetch URL Content]
    URLFetch --> URLExtract[Extract & Parse Content]
    URLExtract --> URLIndex[Index to VectorDB]
    URLIndex --> Answer
    
    Retrieval --> RetrievalSearch[Semantic + Keyword Search]
    RetrievalSearch --> VectorDB[(VectorDB<br/>ChromaDB)]
    VectorDB --> RetrievedDocs[Retrieved Documents]
    RetrievedDocs --> Answer
    
    Progress --> ProgressAnalysis[Project Manager Agent]
    ProgressAnalysis --> ProgressData[Analyze Progress Data]
    ProgressData --> Answer
    
    ReActAgent --> ReActReasoning[Multi-step Reasoning]
    ReActReasoning --> ReActTools[Use Tools:<br/>- Retrieval<br/>- Python<br/>- Document Indexer]
    ReActTools --> ReActResult[Reasoning Result]
    ReActResult --> Answer
    
    Answer --> Thinking{Apply Thinking?}
    Thinking -->|Yes| ThinkingProcess[Deep Thinking Process]
    Thinking -->|No| AnswerGen[Generate Answer]
    ThinkingProcess --> AnswerGen
    
    AnswerGen --> AnswerFormat[Format Answer<br/>+ Sources]
    AnswerFormat --> End([Response to User])
    
    style Router fill:#e1f5ff
    style FileUpload fill:#fff4e1
    style URLProcessing fill:#fff4e1
    style Retrieval fill:#e8f5e9
    style Progress fill:#f3e5f5
    style ReActAgent fill:#fce4ec
    style Answer fill:#e0f2f1
    style VectorDB fill:#fff9c4
    style End fill:#c8e6c9
```

## Chi Tiết Các Node

### 1. Router Node
**Chức năng:**
- Nhận input từ user
- Phân loại intent bằng LLM hoặc keyword matching
- Route đến node phù hợp

**Intent Types:**
- `file_upload`: Upload file
- `url_processing`: Xử lý URL
- `document_query`: Câu hỏi về tài liệu
- `progress_query`: Câu hỏi về tiến độ
- `complex_query`: Câu hỏi phức tạp cần reasoning
- `index_folder`: Index thư mục
- `general_query`: Câu hỏi chung

**Output:**
- `intent`: Loại intent
- `next_node`: Node tiếp theo

### 2. File Upload Node
**Flow:**
1. **Save File** → Lưu file vào `./storage/document/`
2. **Read File** → Đọc file từ document folder
3. **Extract Content** → Trích xuất text/tables từ PDF/DOCX/Excel
4. **Index** → Chunk + Embed + Index vào VectorDB

**Tools sử dụng:**
- `FileStorageTool`: Lưu file
- `DocumentProcessingTool`: Parse file
- `DocumentIndexerTool`: Index vào VectorDB

**Output:**
- `file_path`: Đường dẫn file đã lưu
- `extracted_content`: Nội dung đã trích xuất
- `chunk_ids`: IDs của các chunks đã index

### 3. URL Processing Node
**Flow:**
1. **Fetch URL** → Lấy nội dung từ URL
2. **Extract & Parse** → Trích xuất text từ HTML
3. **Index** → Chunk + Embed + Index vào VectorDB

**Tools sử dụng:**
- `URLFetcherTool`: Fetch URL
- `DocumentProcessingTool`: Parse content
- `DocumentIndexerTool`: Index vào VectorDB

**Output:**
- `url_metadata`: Metadata từ URL
- `chunk_ids`: IDs của các chunks đã index

### 4. Retrieval Node
**Flow:**
1. **Extract Query** → Lấy query từ message
2. **Search** → Semantic + Keyword search trong VectorDB
3. **Return Documents** → Trả về top-k documents

**Agents/Tools:**
- `RetrievalAgent`: Hybrid retrieval (semantic + keyword)
- `VectorDBTool`: ChromaDB vector store

**Output:**
- `retrieved_documents`: Danh sách documents liên quan
- `query`: Query đã được normalize

### 5. Progress Node
**Flow:**
1. **Extract Query** → Lấy query về tiến độ
2. **Project Manager Agent** → Phân tích tiến độ dự án
3. **Analyze Data** → Đọc và phân tích Excel/PDF (Gantt, timeline)
4. **Calculate Progress** → Tính % hoàn thành

**Agents/Tools:**
- `ProjectManagerAgent`: Phân tích tiến độ
- `ProjectTool`: Đọc dữ liệu tiến độ
- `RetrievalAgent`: Tìm documents liên quan

**Output:**
- `progress_data`: Dữ liệu tiến độ
- `completion_percentage`: % hoàn thành

### 6. ReAct Agent Node
**Flow:**
1. **Multi-step Reasoning** → Suy luận nhiều bước
2. **Use Tools** → Sử dụng các tools:
   - Retrieval Agent
   - Python Tool
   - Document Indexer
   - VectorDB Tool
3. **Generate Result** → Tạo kết quả reasoning

**Use Cases:**
- Câu hỏi phức tạp cần nhiều bước
- So sánh nhiều documents
- Phân tích sâu

**Output:**
- `answer`: Kết quả reasoning
- `sources`: Nguồn tham khảo

### 7. Answer Node
**Flow:**
1. **Extract Query** → Lấy query từ message
2. **Apply Thinking** → (Optional) Deep thinking process
3. **Generate Answer** → Tạo câu trả lời dựa trên:
   - Retrieved documents (RAG)
   - Progress data
   - File upload summary
   - General helpful response
4. **Format Answer** → Format + cite sources

**Answer Types:**
- **From Documents**: RAG answer với retrieved documents
- **From Progress**: Answer từ progress data
- **File Summary**: Tổng hợp file vừa upload
- **Helpful Response**: Response khi không có context

**Output:**
- `answer`: Câu trả lời đã format
- `sources`: Danh sách sources
- `messages`: Thêm AIMessage vào conversation

## State Management

### GraphState Structure
```python
{
    "messages": list[BaseMessage],      # Conversation history
    "intent": str,                      # Classified intent
    "next_node": str,                   # Next node to route
    "file_path": str,                   # File path (for upload)
    "file_metadata": dict,              # File metadata
    "url": str,                         # URL to process
    "url_metadata": dict,               # URL metadata
    "query": str,                       # User query
    "retrieved_documents": list,        # Retrieved docs
    "retrieval_type": str,              # "hybrid", "semantic", "keyword"
    "progress_data": dict,              # Progress analysis data
    "completion_percentage": float,     # Progress percentage
    "answer": str,                      # Generated answer
    "sources": list,                    # Source citations
    "metadata": dict                    # Additional metadata
}
```

## Tools & Agents

### Tools
1. **FileStorageTool**: Lưu/đọc file
2. **DocumentProcessingTool**: Parse PDF/DOCX/Excel
3. **DocumentIndexerTool**: Index documents vào VectorDB
4. **VectorDBTool**: ChromaDB operations
5. **URLFetcherTool**: Fetch URL content
6. **ProjectTool**: Phân tích tiến độ
7. **PythonTool**: Execute Python code
8. **ThinkingTool**: Deep thinking process

### Agents
1. **RetrievalAgent**: Hybrid retrieval
2. **DocumentIntelligenceAgent**: Document analysis
3. **ProjectManagerAgent**: Progress analysis
4. **ReActAgent**: Multi-step reasoning

## VectorDB Architecture

**Storage:**
- ChromaDB với persistent storage tại `./storage/vectordb/`
- Collection: `documents`
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Chunk size: 1000, Overlap: 200

**Operations:**
- Add documents: Chunk → Embed → Store
- Search: Semantic + Keyword hybrid search
- Filter: By metadata (file_type, source, etc.)

## Flow Examples

### Example 1: Upload File
```
User: [Upload file.pdf]
  ↓
Router → file_upload
  ↓
FileUpload Node:
  1. Save to ./storage/document/
  2. Read file
  3. Extract text/tables
  4. Index to VectorDB
  ↓
Answer Node:
  - Generate file summary
  - Format response
  ↓
Response: "File đã được upload và index thành công..."
```

### Example 2: Document Query
```
User: "What is the project timeline?"
  ↓
Router → document_query
  ↓
Retrieval Node:
  1. Extract query
  2. Search VectorDB (semantic + keyword)
  3. Return top-5 documents
  ↓
Answer Node:
  1. Apply thinking (optional)
  2. Generate RAG answer
  3. Format + cite sources
  ↓
Response: "Based on the documents, the project timeline is..."
```

### Example 3: Progress Query
```
User: "What is the project completion percentage?"
  ↓
Router → progress_query
  ↓
Progress Node:
  1. Project Manager Agent analyzes
  2. Read progress data (Excel/PDF)
  3. Calculate completion %
  ↓
Answer Node:
  1. Generate answer from progress data
  2. Format response
  ↓
Response: "The project is 75% complete..."
```

### Example 4: Complex Query
```
User: "Compare the timelines in document A and document B"
  ↓
Router → complex_query → ReAct Agent
  ↓
ReAct Agent:
  1. Plan reasoning steps
  2. Retrieve document A
  3. Retrieve document B
  4. Compare timelines
  5. Generate comparison
  ↓
Answer Node:
  1. Format ReAct result
  2. Add sources
  ↓
Response: "Comparison of timelines..."
```

## Thread-based Conversation

**Memory Management:**
- Sử dụng `MemorySaver` checkpointer
- Mỗi thread_id có conversation history riêng
- Messages được append vào history tự động

**Thread Flow:**
```
Thread 1:
  Message 1 → Router → ... → Answer
  Message 2 → Router → ... → Answer (có context từ Message 1)
  Message 3 → Router → ... → Answer (có context từ Message 1, 2)
```

## Error Handling

**Error Points:**
1. **Router**: Fallback to keyword-based classification
2. **File Upload**: Validate file exists, handle extraction errors
3. **Retrieval**: Return empty list if no documents found
4. **Answer**: Generate helpful response if no context available

**Error States:**
- `processing_status`: "error", "saving", "reading", "extracting", "indexing", "completed"
- `metadata["error"]`: Error message
- `metadata["debug_info"]`: Debug information



