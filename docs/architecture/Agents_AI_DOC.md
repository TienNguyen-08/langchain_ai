# AI Project Management Assistant - Agents Architecture Documentation

## 1. System Overview

The AI assistant system is designed to support construction project management, including:
- Upload & store documents
- Query information from storage (Drive/Teams)
- Track project progress
- Extract & analyze documents
- Answer user questions based on internal knowledge

## 2. Architecture Components

### 2.1 Agents

#### 1. Supervisor Agent
- Coordinates the entire LangGraph workflow
- Classifies user intent
- Routes to appropriate child agents/nodes

**Location**: `src/langchain_chatbot/agents/supervisor_agent.py`

#### 2. Document Intelligence Agent
- OCR, parsing, text extraction
- Chunk + embed + index into VectorDB
- Recognizes document types (contracts, procedures, drawings, etc.)

**Location**: `src/langchain_chatbot/agents/document_intelligence_agent.py`

#### 3. Retrieval Agent
- Semantic search
- Keyword filtering
- Hybrid retrieval from VectorDB

**Location**: `src/langchain_chatbot/agents/retrieval_agent.py`

#### 4. Project Manager Agent
- Analyze progress
- Read timeline/Gantt charts
- Compare baseline vs actual
- Generate progress reports

**Location**: `src/langchain_chatbot/agents/project_manager_agent.py`

#### 5. File Manager Agent
- Upload/download files
- Connect to Google Drive / MS Teams
- Store metadata

**Location**: `src/langchain_chatbot/agents/file_manager_agent.py`

### 2.2 Nodes

#### RouterNode
- Determines user intent: document query, progress query, file upload, etc.

**Location**: `src/langchain_chatbot/nodes/router_node.py`

#### FileUploadNode
- Receives file → saves → extracts → embeds → indexes

**Location**: `src/langchain_chatbot/nodes/file_upload_node.py`

#### DocumentParsingNode
- OCR + extract tables
- Normalize data

**Location**: `src/langchain_chatbot/nodes/document_parsing_node.py`

#### RetrievalNode
- Semantic + keyword search

**Location**: `src/langchain_chatbot/nodes/retrieval_node.py`

#### ProgressNode
- Calculate completion percentage
- Analyze data from Excel/PDF files

**Location**: `src/langchain_chatbot/nodes/progress_node.py`

#### AnswerNode
- Synthesize answers
- Format output
- Cite sources

**Location**: `src/langchain_chatbot/nodes/answer_node.py`

### 2.3 Tools

#### FileStorage Tool
- Save/read files

**Location**: `src/langchain_chatbot/tools/file_storage_tool.py`

#### DocumentProcessing Tool
- OCR / PDF / DOCX parsing

**Location**: `src/langchain_chatbot/tools/document_processing_tool.py`

#### VectorDB Tool
- Add/search documents

**Location**: `src/langchain_chatbot/tools/vectordb_tool.py`

#### ProjectTool
- Analyze progress

**Location**: `src/langchain_chatbot/tools/project_tool.py`

#### PythonTool
- Process data (tables, Gantt charts)

**Location**: `src/langchain_chatbot/tools/python_tool.py`

#### Drive/Teams Connector Tool
- Sync documents

**Location**: `src/langchain_chatbot/tools/drive_teams_connector_tool.py`

## 3. Recommended MCP Servers

- `filesystem` - Backend file management
- `google-drive-mcp` - Access Drive
- `sharepoint-mcp` - Access Teams / SharePoint
- `pdf-tools-mcp` - Advanced OCR & PDF processing
- `excel-tools-mcp` - Read Gantt/Excel files
- `qdrant-mcp` - Fast & lightweight VectorDB
- `python-mcp` - Execute code for data analysis

## 4. System Flow Diagram

```
User → Supervisor Agent → RouterNode
    ├─ FileUploadNode → DocumentParsingNode → VectorDB
    ├─ RetrievalNode → VectorDB → AnswerNode
    ├─ ProgressNode → PythonTool → AnswerNode
    └─ DirectLLM → AnswerNode
```

## 5. Architecture Benefits

- **Easy to extend**: Modular design allows adding new components
- **Optimized async workflow**: Efficient performance
- **Non-breaking additions**: Can attach new tools/agents without breaking architecture
- **Easy tracking**: LangSmith integration for monitoring

## 6. Implementation Notes

### Code Structure
```
src/langchain_chatbot/
├── agents/
│   ├── __init__.py
│   ├── supervisor_agent.py
│   ├── document_intelligence_agent.py
│   ├── retrieval_agent.py
│   ├── project_manager_agent.py
│   └── file_manager_agent.py
├── nodes/
│   ├── __init__.py
│   ├── router_node.py
│   ├── file_upload_node.py
│   ├── document_parsing_node.py
│   ├── retrieval_node.py
│   ├── progress_node.py
│   └── answer_node.py
└── tools/
    ├── __init__.py
    ├── file_storage_tool.py
    ├── document_processing_tool.py
    ├── vectordb_tool.py
    ├── project_tool.py
    ├── python_tool.py
    └── drive_teams_connector_tool.py
```

### Dependencies
- LangGraph for workflow orchestration
- LangChain for agent framework
- VectorDB (Qdrant) for document storage
- MCP adapters for external integrations

