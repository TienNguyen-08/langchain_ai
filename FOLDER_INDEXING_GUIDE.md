# Folder Indexing and Document Query Guide

## Overview

The chatbot can now index documents from a folder and answer questions about them. This feature allows you to:

1. **Index a folder** - Process all documents in a folder (PDF, DOCX, TXT, Excel)
2. **Ask questions** - Query information from the indexed documents
3. **Get answers** - Receive answers based on the document content

## How to Use

### Step 1: Index a Folder

**Method 1: Using Input Panel in LangGraph Studio**

1. In the **Input Panel**, set:
   - **Messages**: "Index folder" or "Load documents from folder"
   - **Folder Path**: `/absolute/path/to/your/documents/folder`
   - Click **Submit**

**Method 2: Using Chat Message**

Send a message like:
- "Index folder /Users/username/documents"
- "Load documents from /path/to/folder"
- "Index folder: /path/to/documents"

### Step 2: Ask Questions

After indexing, you can ask questions about the documents:

- "What information is in the documents?"
- "Tell me about the project details"
- "What are the key points in the contracts?"
- "Find information about [topic]"

The chatbot will:
1. Search through the indexed documents
2. Find relevant information
3. Generate an answer based on the document content

## Example Workflow

```
User: Index folder /Users/tiennguyen/Documents/project_docs

Bot: ✅ Successfully indexed 5 document(s) from folder: /Users/tiennguyen/Documents/project_docs
     You can now ask questions about the documents in this folder!

User: What is the project timeline?

Bot: [Answer based on information found in the indexed documents]
```

## Supported File Types

- PDF (`.pdf`)
- Word Documents (`.docx`, `.doc`)
- Text Files (`.txt`)
- Excel Files (`.xlsx`, `.xls`)

## How It Works

1. **Indexing Process**:
   - Scans the folder for supported file types
   - Parses each document (extracts text, metadata)
   - Chunks the content for efficient search
   - Stores in memory for fast retrieval

2. **Query Process**:
   - User asks a question
   - System searches through indexed documents
   - Finds relevant chunks based on keywords
   - Generates answer using LLM with document context

## Notes

- Documents are stored in memory (will be lost when server restarts)
- For production use, implement VectorDB (Phase 2) for persistent storage
- Large folders may take time to index
- The system uses simple keyword matching for now (semantic search coming in Phase 2)

## Troubleshooting

**No documents found?**
- Check that the folder path is correct and accessible
- Ensure files have supported extensions
- Check the error message in the response

**No answers found?**
- Make sure you've indexed the folder first
- Try rephrasing your question
- Check that the documents contain relevant information




