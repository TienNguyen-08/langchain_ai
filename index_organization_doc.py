"""Script to index the organization document into VectorDB.

This ensures the organization document (le_bruder_overview.md) is properly
indexed and can be retrieved by the chatbot.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from langchain_core.documents import Document
from src.langchain_chatbot.tools.vectordb_tool import VectorDBTool
from src.langchain_chatbot.tools.document_processing_tool import DocumentProcessingTool


async def index_organization_document():
    """Index the organization document into VectorDB."""
    print("=" * 80)
    print("📚 Indexing Organization Document")
    print("=" * 80)
    
    # Path to organization document
    org_doc_path = Path("./document/QuanLyDuAn/AI_AGENT/AI_FACT/le_bruder_overview.md")
    
    if not org_doc_path.exists():
        print(f"❌ Organization document not found: {org_doc_path}")
        return False
    
    print(f"\n📄 Document: {org_doc_path}")
    
    try:
        # Initialize document processor
        print("\n1. Initializing document processor...")
        doc_processor = DocumentProcessingTool()
        print("   ✅ Document processor initialized")
        
        # Parse the document
        print("\n2. Parsing document...")
        parse_result = await doc_processor._arun(
            file_path=str(org_doc_path),
            operation="parse",
            options=None
        )
        
        if not parse_result.get("success", False):
            print(f"   ❌ Failed to parse document: {parse_result.get('error')}")
            return False
        
        text = parse_result.get("text", "")
        metadata = parse_result.get("metadata", {})
        
        print(f"   ✅ Document parsed successfully")
        print(f"      Text length: {len(text)} characters")
        print(f"      Metadata: {metadata}")
        
        # Initialize VectorDB tool
        print("\n3. Initializing VectorDB...")
        persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./storage/vectordb")
        vectordb_tool = VectorDBTool(
            collection_name="documents",
            embedding_model="sentence-transformers/all-MiniLM-L6-v2",
            persist_directory=persist_dir,
            chunk_size=1000,
            chunk_overlap=200
        )
        print("   ✅ VectorDB initialized")
        
        # Prepare document for indexing
        print("\n4. Preparing document for indexing...")
        doc_metadata = {
            **metadata,
            "source": str(org_doc_path),
            "file_path": str(org_doc_path),
            "file_type": "markdown",
            "document_type": "organization_overview"
        }
        
        # Add to VectorDB
        print("\n5. Adding document to VectorDB...")
        add_result = await vectordb_tool._arun(
            operation="add",
            documents=[{
                "content": text,
                "metadata": doc_metadata
            }]
        )
        
        if add_result.get("success"):
            doc_ids = add_result.get("document_ids", [])
            print(f"   ✅ Document indexed successfully")
            print(f"      Chunk IDs: {len(doc_ids)} chunks")
            return True
        else:
            print(f"   ❌ Failed to index document: {add_result.get('error')}")
            return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def verify_indexing():
    """Verify that the document is retrievable."""
    print("\n" + "=" * 80)
    print("🔍 Verifying Document Retrieval")
    print("=" * 80)
    
    try:
        # Initialize VectorDB tool
        persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./storage/vectordb")
        vectordb_tool = VectorDBTool(
            collection_name="documents",
            embedding_model="sentence-transformers/all-MiniLM-L6-v2",
            persist_directory=persist_dir,
            chunk_size=1000,
            chunk_overlap=200
        )
        
        # Test queries
        test_queries = [
            "Le Bruder E&C",
            "địa chỉ công ty",
            "Horiuchi Nhật Bản",
            "Baumarkt hệ sinh thái"
        ]
        
        for query in test_queries:
            print(f"\n📝 Query: {query}")
            search_result = await vectordb_tool._arun(
                operation="search",
                query=query,
                top_k=5
            )
            
            if search_result.get("success"):
                results = search_result.get("results", [])
                print(f"   Found {len(results)} results")
                
                # Check if organization doc is in results
                org_doc_found = False
                for doc in results:
                    source = doc.metadata.get("source", "")
                    if "le_bruder_overview" in str(source).lower():
                        org_doc_found = True
                        print(f"   ✅ Organization document found!")
                        print(f"      Source: {source}")
                        print(f"      Content preview: {doc.page_content[:100]}...")
                        break
                
                if not org_doc_found:
                    print(f"   ⚠️  Organization document not in top results")
                    if results:
                        print(f"   Top result: {results[0].metadata.get('source', 'Unknown')}")
            else:
                print(f"   ❌ Search failed: {search_result.get('error')}")
        
    except Exception as e:
        print(f"❌ Error during verification: {e}")
        import traceback
        traceback.print_exc()


async def main():
    """Main entry point."""
    success = await index_organization_document()
    
    if success:
        await verify_indexing()
        print("\n" + "=" * 80)
        print("✅ Organization document indexing completed!")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print("❌ Failed to index organization document")
        print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

