"""Debug script to test file reading and content extraction."""

import asyncio
import sys
from pathlib import Path
from langchain_chatbot.tools.document_processing_tool import DocumentProcessingTool
from langchain_chatbot.nodes.file_upload_node import FileUploadNode


async def debug_file_reading(file_path: str):
    """Debug file reading and extraction."""
    print("=" * 60)
    print(f"Debug: Reading file - {file_path}")
    print("=" * 60)
    
    file_path_obj = Path(file_path)
    
    # Check if file exists
    print(f"\n1. Checking file existence...")
    if not file_path_obj.exists():
        print(f"   ❌ File not found: {file_path}")
        print(f"   Current working directory: {Path.cwd()}")
        print(f"   Absolute path would be: {file_path_obj.resolve()}")
        return
    
    print(f"   ✓ File exists")
    print(f"   Absolute path: {file_path_obj.resolve()}")
    print(f"   File size: {file_path_obj.stat().st_size} bytes")
    print(f"   File extension: {file_path_obj.suffix}")
    
    # Test DocumentProcessingTool
    print(f"\n2. Testing DocumentProcessingTool...")
    processor = DocumentProcessingTool()
    
    try:
        result = await processor._arun(
            file_path=str(file_path_obj.resolve()),
            operation="parse",
            options=None
        )
        
        print(f"   Parse success: {result.get('success', False)}")
        
        if not result.get("success", False):
            print(f"   ❌ Parse failed: {result.get('error', 'Unknown error')}")
            print(f"   Result keys: {list(result.keys())}")
            return
        
        text = result.get("text", "")
        print(f"   ✓ Text extracted: {len(text)} characters")
        
        if text:
            preview = text[:200] + "..." if len(text) > 200 else text
            print(f"   Preview: {preview}")
        else:
            print(f"   ⚠️  No text extracted!")
        
        tables = result.get("tables", [])
        sheets_data = result.get("sheets_data", {})
        if tables:
            print(f"   ✓ Found {len(tables)} table(s)")
        if sheets_data:
            print(f"   ✓ Found {len(sheets_data)} sheet(s)")
        
        metadata = result.get("metadata", {})
        print(f"   Metadata: {metadata}")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return
    
    # Test FileUploadNode extraction
    print(f"\n3. Testing FileUploadNode._extract_content...")
    file_upload_node = FileUploadNode(document_processor=processor)
    
    try:
        extracted = await file_upload_node._extract_content(str(file_path_obj.resolve()))
        
        text_length = len(extracted.get("text", ""))
        print(f"   ✓ Extracted text: {text_length} characters")
        
        if text_length == 0:
            error = extracted.get("metadata", {}).get("error")
            if error:
                print(f"   ❌ Error: {error}")
            else:
                print(f"   ⚠️  No text extracted (but no error reported)")
        
        tables = extracted.get("tables", [])
        if tables:
            print(f"   ✓ Found {len(tables)} table(s)")
        
        print(f"   Extracted content keys: {list(extracted.keys())}")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("Debug completed")
    print("=" * 60)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 debug_file_reading.py <file_path>")
        print("\nExample:")
        print("  python3 debug_file_reading.py document/HDSD-QLTL-GXD_20251129_165910.docx")
        sys.exit(1)
    
    file_path = sys.argv[1]
    asyncio.run(debug_file_reading(file_path))






