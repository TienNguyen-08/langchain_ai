"""Diagnostic script to check organization document retrieval.

This script verifies that the organization document (le_bruder_overview.md)
is properly indexed and can be retrieved by the chatbot.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from langchain_core.messages import HumanMessage
from src.langchain_chatbot.graph_multi_agent import create_multi_agent_rag_graph


async def check_document_indexing():
    """Check if documents are properly indexed."""
    print("=" * 80)
    print("🔍 Checking Document Indexing and Retrieval")
    print("=" * 80)
    
    # Check if document exists
    org_doc_path = Path("./document/QuanLyDuAn/AI_AGENT/AI_FACT/le_bruder_overview.md")
    print(f"\n1. Checking if organization document exists...")
    if org_doc_path.exists():
        print(f"   ✅ Found: {org_doc_path}")
        # Read and show first few lines
        with open(org_doc_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"   📄 Document size: {len(content)} characters")
            print(f"   📄 First 200 characters:")
            print(f"      {content[:200]}...")
    else:
        print(f"   ❌ Not found: {org_doc_path}")
        return
    
    # Check VectorDB
    print(f"\n2. Checking VectorDB...")
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./storage/vectordb")
    vectordb_path = Path(persist_dir)
    if vectordb_path.exists():
        print(f"   ✅ VectorDB directory exists: {vectordb_path}")
        # Check for ChromaDB files
        chroma_files = list(vectordb_path.glob("*.sqlite3"))
        if chroma_files:
            print(f"   ✅ Found ChromaDB database: {chroma_files[0]}")
        else:
            print(f"   ⚠️  No ChromaDB database file found")
    else:
        print(f"   ⚠️  VectorDB directory does not exist: {vectordb_path}")
    
    # Test retrieval
    print(f"\n3. Testing document retrieval...")
    try:
        graph = create_multi_agent_rag_graph()
        
        # Test query
        test_query = "Thông tin về công ty Le Bruder E&C"
        print(f"   Query: {test_query}")
        
        state = {
            "messages": [HumanMessage(content=test_query)],
            "query": test_query
        }
        
        print("   🔄 Running retrieval...")
        result = await graph.ainvoke(state)
        
        # Check results
        retrieved_docs = result.get("aggregated_results", [])
        answer = result.get("answer", "")
        
        print(f"\n   📊 Retrieval Results:")
        print(f"      Documents retrieved: {len(retrieved_docs)}")
        print(f"      Answer length: {len(answer)} characters")
        
        # Check if organization document is in results
        org_doc_found = False
        print(f"\n   📚 Retrieved Documents:")
        for i, doc in enumerate(retrieved_docs[:5], 1):
            source = doc.metadata.get("source", "Unknown")
            print(f"      {i}. {source}")
            
            # Check if this is the organization document
            if "le_bruder_overview" in str(source).lower():
                org_doc_found = True
                print(f"         ✅ This is the organization document!")
                print(f"         Content preview: {doc.page_content[:150]}...")
        
        if org_doc_found:
            print(f"\n   ✅ Organization document was retrieved successfully!")
        else:
            print(f"\n   ⚠️  Organization document was NOT found in retrieved results")
            print(f"      This might indicate indexing issues.")
        
        # Check answer quality
        print(f"\n   💬 Answer Preview:")
        answer_preview = answer[:300] + "..." if len(answer) > 300 else answer
        print(f"      {answer_preview}")
        
        # Check for key organization terms in answer
        key_terms = ["Le Bruder", "xây dựng", "Hà Nội", "Baumarkt", "Horiuchi"]
        found_terms = [term for term in key_terms if term.lower() in answer.lower()]
        print(f"\n   🔑 Key Terms Found in Answer:")
        print(f"      {', '.join(found_terms) if found_terms else 'None'}")
        if len(found_terms) < len(key_terms):
            missing = [t for t in key_terms if t not in found_terms]
            print(f"      Missing: {', '.join(missing)}")
        
    except Exception as e:
        print(f"   ❌ Error during retrieval test: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)
    print("✅ Diagnostic check completed")
    print("=" * 80)


async def test_specific_queries():
    """Test specific organization-related queries."""
    print("\n" + "=" * 80)
    print("🧪 Testing Specific Organization Queries")
    print("=" * 80)
    
    test_queries = [
        "Địa chỉ của Le Bruder E&C",
        "Số điện thoại liên hệ của Le Bruder E&C",
        "Email của Le Bruder E&C",
        "Lĩnh vực hoạt động của Le Bruder E&C",
        "Horiuchi và Le Bruder E&C",
    ]
    
    try:
        graph = create_multi_agent_rag_graph()
        
        for query in test_queries:
            print(f"\n📝 Query: {query}")
            print("-" * 80)
            
            state = {
                "messages": [HumanMessage(content=query)],
                "query": query
            }
            
            result = await graph.ainvoke(state)
            
            retrieved_docs = result.get("aggregated_results", [])
            answer = result.get("answer", "")
            
            # Check if organization doc is retrieved
            org_doc_in_results = any(
                "le_bruder_overview" in str(doc.metadata.get("source", "")).lower()
                for doc in retrieved_docs
            )
            
            print(f"   Documents: {len(retrieved_docs)}")
            print(f"   Org doc retrieved: {'✅ Yes' if org_doc_in_results else '❌ No'}")
            print(f"   Answer: {answer[:150]}...")
            
            await asyncio.sleep(1)  # Rate limiting
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


async def main():
    """Main entry point."""
    await check_document_indexing()
    await test_specific_queries()


if __name__ == "__main__":
    asyncio.run(main())

