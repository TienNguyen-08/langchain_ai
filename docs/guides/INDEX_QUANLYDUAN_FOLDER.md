# How to Manually Index QuanLyDuAn Folder

This guide shows you how to manually index the `QuanLyDuAn` folder so the chatbot can access and retrieve information from project management documents.

## Prerequisites

- The chatbot is running (via `langgraph dev` or `python -m langchain_chatbot.main`)
- The `QuanLyDuAn` folder exists at: `document/QuanLyDuAn/`
- You have access to the chatbot interface (LangGraph Studio or API)

---

## Method 1: Using LangGraph Studio (Recommended)

### Step 1: Start LangGraph Studio

```bash
cd /Users/tiennguyen/Documents/LangChain/langchain_project/langchain-chatbot
langgraph dev
```

### Step 2: Index the Folder via Input Panel

1. **Open LangGraph Studio** in your browser (usually `http://localhost:8123`)

2. **In the Input Panel**, set:
   - **Messages**: `"Index folder"` or `"Load documents from folder"`
   - **Folder Path**: `/Users/tiennguyen/Documents/LangChain/langchain_project/langchain-chatbot/document/QuanLyDuAn`
   - Click **Submit**

3. **Wait for indexing to complete** - You should see:
   ```
   ✅ Successfully indexed X document(s) from folder: /path/to/QuanLyDuAn
   You can now ask questions about the documents in this folder!
   ```

### Step 3: Verify Indexing

Ask a test question:
- **Messages**: `"What is Le Bruder E&C?"`
- **Expected**: Should retrieve information from `AI_AGENT/AI_FACT/le_bruder_overview.md`

---

## Method 2: Using Chat Message

### Step 1: Send Index Command

In the chat interface, send:
```
Index folder /Users/tiennguyen/Documents/LangChain/langchain_project/langchain-chatbot/document/QuanLyDuAn
```

Or with relative path:
```
Index folder ./document/QuanLyDuAn
```

### Step 2: Wait for Confirmation

The chatbot should respond with:
```
✅ Successfully indexed X document(s) from folder: ...
You can now ask questions about the documents in this folder!
```

---

## Method 3: Using Python Script

### Create and Run Test Script

Create a file `test_index_quanlyduan.py`:

```python
"""Test script to manually index QuanLyDuAn folder."""

import asyncio
from pathlib import Path
from langchain_core.messages import HumanMessage
from langchain_chatbot.graph import create_graph

# Path to QuanLyDuAn folder
QUANLYDUAN_PATH = Path(__file__).parent / "document" / "QuanLyDuAn"

async def test_index_quanlyduan():
    """Test indexing QuanLyDuAn folder."""
    print("=" * 60)
    print("Testing QuanLyDuAn Folder Indexing")
    print("=" * 60)
    
    # Verify folder exists
    if not QUANLYDUAN_PATH.exists():
        print(f"❌ Folder not found: {QUANLYDUAN_PATH}")
        print(f"   Please check the path and try again.")
        return False
    
    print(f"\n📁 Folder path: {QUANLYDUAN_PATH}")
    print(f"   Exists: ✅")
    
    # Count files
    md_files = list(QUANLYDUAN_PATH.rglob("*.md"))
    docx_files = list(QUANLYDUAN_PATH.rglob("*.docx"))
    txt_files = list(QUANLYDUAN_PATH.rglob("*.txt"))
    
    print(f"\n📊 Files found:")
    print(f"   - Markdown (.md): {len(md_files)}")
    print(f"   - Word (.docx): {len(docx_files)}")
    print(f"   - Text (.txt): {len(txt_files)}")
    print(f"   - Total: {len(md_files) + len(docx_files) + len(txt_files)}")
    
    # Create graph
    print("\n🔧 Creating graph...")
    graph = create_graph()
    print("   ✅ Graph created")
    
    # Index folder
    print(f"\n📚 Indexing folder: {QUANLYDUAN_PATH}")
    index_state = {
        "messages": [
            HumanMessage(content=f"Index folder {QUANLYDUAN_PATH}")
        ],
        "folder_path": str(QUANLYDUAN_PATH),
        "intent": "index_folder"
    }
    
    try:
        result = await graph.ainvoke(index_state)
        
        # Check result
        answer = result.get("answer", "")
        metadata = result.get("metadata", {})
        
        print(f"\n📝 Result:")
        print(f"   Answer: {answer[:200]}...")
        
        if "Successfully indexed" in answer or "successfully" in answer.lower():
            print("\n✅ Indexing successful!")
            
            # Test query
            print("\n🔍 Testing query...")
            query_state = {
                "messages": [
                    HumanMessage(content=f"Index folder {QUANLYDUAN_PATH}"),
                    result["messages"][-1],  # AI response
                    HumanMessage(content="What is Le Bruder E&C?")
                ]
            }
            
            query_result = await graph.ainvoke(query_state)
            query_answer = query_result.get("answer", "")
            retrieved_docs = query_result.get("retrieved_documents", [])
            
            print(f"   Query: What is Le Bruder E&C?")
            print(f"   Retrieved documents: {len(retrieved_docs)}")
            if retrieved_docs:
                print(f"   ✅ Documents retrieved successfully!")
                for i, doc in enumerate(retrieved_docs[:3], 1):
                    source = doc.metadata.get("source", doc.metadata.get("file_path", "Unknown"))
                    print(f"      {i}. {source}")
            else:
                print(f"   ⚠️  No documents retrieved")
            
            print(f"\n   Answer preview: {query_answer[:300]}...")
            
            return True
        else:
            print("\n❌ Indexing failed!")
            print(f"   Error: {answer}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_index_quanlyduan())
    exit(0 if success else 1)
```

### Run the Script

```bash
cd /Users/tiennguyen/Documents/LangChain/langchain_project/langchain-chatbot
python test_index_quanlyduan.py
```

---

## Method 4: Using Direct API Call

If you're using the chatbot programmatically:

```python
import asyncio
from langchain_core.messages import HumanMessage
from langchain_chatbot.graph import create_graph

async def index_folder():
    graph = create_graph()
    
    # Index folder
    result = await graph.ainvoke({
        "messages": [
            HumanMessage(content="Index folder ./document/QuanLyDuAn")
        ],
        "folder_path": "./document/QuanLyDuAn"
    })
    
    print(result.get("answer", ""))

asyncio.run(index_folder())
```

---

## Supported File Types

The following file types will be indexed:

- ✅ **Markdown** (`.md`) - All your process documentation
- ✅ **Word Documents** (`.docx`) - BAUMARKT.docx
- ✅ **Text Files** (`.txt`) - Any text files
- ✅ **PDF** (`.pdf`) - If you have PDFs
- ✅ **Excel** (`.xlsx`, `.xls`) - Spreadsheets

**Note**: Diagram files (`.mmd`, `.png`, `.svg`, `.xml`) are **NOT** indexed as they are not text-based.

---

## What Gets Indexed

The indexing process will:

1. **Scan the folder recursively** - All subfolders are searched
2. **Parse each supported file** - Extract text content
3. **Chunk the content** - Split into searchable chunks (1000 chars with 200 overlap)
4. **Store in memory** - Available for immediate querying

### Folder Structure Indexed

```
QuanLyDuAn/
├── AI_AGENT/
│   ├── AI_FACT/          ✅ Indexed
│   └── AI_GUIDANCE/      ✅ Indexed
├── Diagram/              ⚠️  Only .md files indexed (not .png, .svg, .xml)
├── TaiLieu/              ✅ All subfolders indexed
│   ├── [1-1] .../        ✅ Indexed
│   ├── [1-2] .../        ✅ Indexed
│   └── ...               ✅ All 29 steps indexed
└── BAUMARKT.docx         ✅ Indexed
```

---

## Testing After Indexing

After indexing, test with these queries:

### Company Information
- `"What is Le Bruder E&C?"`
- `"What are the competitive advantages of Le Bruder?"`
- `"Where is Le Bruder located?"`

### Process Questions
- `"How many phases are in the PMP process?"`
- `"What is step [1-1] about?"`
- `"What templates are available for risk assessment?"`

### Specific Documents
- `"Tell me about the project charter template"`
- `"What is in the checklist for step [2-1]?"`
- `"Show me the WBS breakdown process"`

---

## Troubleshooting

### Issue: "Folder not found"

**Solution**: Use absolute path:
```python
"/Users/tiennguyen/Documents/LangChain/langchain_project/langchain-chatbot/document/QuanLyDuAn"
```

### Issue: "No documents indexed"

**Possible causes**:
1. Folder path is incorrect
2. No supported file types in folder
3. Files are corrupted

**Solution**: Check folder contents:
```bash
find document/QuanLyDuAn -type f \( -name "*.md" -o -name "*.docx" -o -name "*.txt" \) | head -20
```

### Issue: "Indexing works but queries return no results"

**Possible causes**:
1. Documents indexed but search query doesn't match
2. Try more specific queries
3. Check if documents were actually indexed (check logs)

**Solution**: Verify indexing:
```python
# Check indexed files
from langchain_chatbot.tools.document_indexer_tool import DocumentIndexerTool
from langchain_chatbot.tools.document_processing_tool import DocumentProcessingTool

processor = DocumentProcessingTool()
indexer = DocumentIndexerTool(document_processor=processor)

# This will show indexed files (if method exists)
# Note: This is in-memory, so only works in same session
```

### Issue: "Markdown files not indexed"

**Solution**: Ensure you're using the updated version with `.md` support. Check:
```python
# In document_indexer_tool.py, line ~133
supported_extensions = {".pdf", ".docx", ".doc", ".txt", ".md", ".xlsx", ".xls"}
```

---

## Expected Results

After successful indexing, you should see:

```
✅ Successfully indexed 150+ document(s) from folder: /path/to/QuanLyDuAn

You can now ask questions about the documents in this folder!
```

**Note**: The exact count depends on how many `.md`, `.docx`, and `.txt` files are in the folder.

---

## Next Steps

1. ✅ Index the folder using one of the methods above
2. ✅ Test with sample queries
3. ✅ Verify retrieved documents are relevant
4. ✅ Use in your chatbot workflow

---

## Important Notes

- **In-Memory Storage**: Indexed documents are stored in memory and will be lost when the chatbot restarts. You'll need to re-index after restarting.

- **Not in VectorDB**: Documents indexed via `DocumentIndexerTool` are NOT stored in VectorDB. They use simple keyword matching, not semantic search.

- **Auto-Index Fallback**: If VectorDB has no results, the system will automatically try to index `./document` folder as a fallback (but this only happens if VectorDB search returns empty).

- **For Production**: Consider implementing persistent indexing that stores documents in VectorDB for better search quality and persistence.

---

**Last Updated**: 2025-01-XX

