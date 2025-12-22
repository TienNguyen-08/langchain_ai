"""Create a LangSmith dataset for testing the chatbot.

This script creates a comprehensive test dataset in LangSmith with various test cases
for the chatbot including file upload, URL processing, document queries, etc.
"""

import os
import sys
import argparse
from typing import List, Dict, Any

try:
    from langsmith import Client
    from langsmith.schemas import Example, Dataset
except ImportError:
    print("❌ langsmith package not found. Installing...")
    print("Please install langsmith: pip install langsmith")
    sys.exit(1)


def get_test_cases() -> List[Dict[str, Any]]:
    """Get test cases for the chatbot.
    
    Returns:
        List of test case dictionaries with inputs and expected outputs
    """
    return [
        # File Upload Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Upload file này và tổng hợp thông tin"
                    }
                ],
                "file_path": "./document/test_document.txt"
            },
            "expected_output": {
                "processing_status": "completed",
                "metadata": {
                    "file_upload_completed": True
                }
            },
            "metadata": {
                "test_type": "file_upload",
                "description": "Test file upload and summary generation",
                "category": "file_processing"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Hãy đọc và phân tích file này"
                    }
                ],
                "file_path": "./document/HR_Manager_Example.xlsx"
            },
            "expected_output": {
                "processing_status": "completed"
            },
            "metadata": {
                "test_type": "file_upload",
                "description": "Test Excel file upload and parsing",
                "category": "file_processing",
                "file_type": "excel"
            }
        },
        
        # URL Processing Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Learn from this URL: https://www.python.org/about/"
                    }
                ]
            },
            "expected_output": {
                "processing_status": "completed",
                "metadata": {
                    "url_processing_completed": True
                }
            },
            "metadata": {
                "test_type": "url_processing",
                "description": "Test URL fetching and learning",
                "category": "url_processing"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "https://docs.python.org/3/tutorial/"
                    }
                ]
            },
            "expected_output": {
                "processing_status": "completed",
                "metadata": {
                    "url_processing_completed": True
                }
            },
            "metadata": {
                "test_type": "url_processing",
                "description": "Test direct URL input",
                "category": "url_processing"
            }
        },
        
        # Document Query Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Ngân sách dự án là bao nhiêu?"
                    }
                ]
            },
            "expected_output": {
                "retrieved_documents": [],
                "answer": ""
            },
            "metadata": {
                "test_type": "document_query",
                "description": "Test document retrieval query",
                "category": "retrieval"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Tìm kiếm thông tin về quản lý dự án"
                    }
                ]
            },
            "expected_output": {
                "retrieved_documents": [],
                "answer": ""
            },
            "metadata": {
                "test_type": "document_query",
                "description": "Test search query",
                "category": "retrieval"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Hãy tóm tắt nội dung tài liệu về quản lý dự án"
                    }
                ]
            },
            "expected_output": {
                "answer": ""
            },
            "metadata": {
                "test_type": "document_query",
                "description": "Test document summarization",
                "category": "retrieval"
            }
        },
        
        # Progress Query Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Tiến độ dự án hiện tại như thế nào?"
                    }
                ]
            },
            "expected_output": {
                "progress_data": {},
                "answer": ""
            },
            "metadata": {
                "test_type": "progress_query",
                "description": "Test project progress query",
                "category": "progress"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Phần trăm hoàn thành của dự án là bao nhiêu?"
                    }
                ]
            },
            "expected_output": {
                "completion_percentage": 0.0,
                "answer": ""
            },
            "metadata": {
                "test_type": "progress_query",
                "description": "Test completion percentage query",
                "category": "progress"
            }
        },
        
        # General Q&A Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Bạn có thể làm gì?"
                    }
                ]
            },
            "expected_output": {
                "answer": ""
            },
            "metadata": {
                "test_type": "general_query",
                "description": "Test general capabilities query",
                "category": "general"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Xin chào, bạn là ai?"
                    }
                ]
            },
            "expected_output": {
                "answer": ""
            },
            "metadata": {
                "test_type": "general_query",
                "description": "Test greeting and introduction",
                "category": "general"
            }
        },
        
        # Complex Query Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "So sánh ngân sách của 2 dự án"
                    }
                ]
            },
            "expected_output": {
                "retrieved_documents": [],
                "answer": ""
            },
            "metadata": {
                "test_type": "complex_query",
                "description": "Test complex multi-document query",
                "category": "retrieval"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Hãy phân tích rủi ro của dự án"
                    }
                ]
            },
            "expected_output": {
                "answer": ""
            },
            "metadata": {
                "test_type": "complex_query",
                "description": "Test risk analysis query",
                "category": "retrieval"
            }
        },
        
        # Organization Questions Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Công ty Le Bruder E&C là gì?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "organization_query",
                "description": "Test organization basic information query",
                "category": "organization"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Địa chỉ của công ty Le Bruder E&C ở đâu?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "organization_query",
                "description": "Test organization contact information query",
                "category": "organization"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Le Bruder E&C hoạt động trong lĩnh vực nào?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "organization_query",
                "description": "Test organization business areas query",
                "category": "organization"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Hệ sinh thái liên kết của Le Bruder E&C gồm những gì?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "organization_query",
                "description": "Test organization ecosystem query",
                "category": "organization"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Le Bruder E&C hợp tác với công ty nào từ Nhật Bản?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "organization_query",
                "description": "Test organization partnerships query",
                "category": "organization"
            }
        },
        
        # PMP Process Query Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Quy trình PMP có bao nhiêu pha?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "pmp_query",
                "description": "Test PMP process phases query",
                "category": "pmp_process"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Bước đầu tiên trong quy trình quản lý dự án là gì?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "pmp_query",
                "description": "Test PMP first step query",
                "category": "pmp_process"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Hãy giải thích về quy trình Thu thập Lead và Yêu cầu CDT"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "pmp_query",
                "description": "Test specific PMP step explanation query",
                "category": "pmp_process"
            }
        },
        
        # Folder Indexing Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Index folder ./document/QuanLyDuAn"
                    }
                ]
            },
            "expected_output": {
                "processing_status": "completed",
                "metadata": {}
            },
            "metadata": {
                "test_type": "folder_indexing",
                "description": "Test folder indexing functionality",
                "category": "indexing"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Load documents from folder ./document"
                    }
                ]
            },
            "expected_output": {
                "processing_status": "completed",
                "metadata": {}
            },
            "metadata": {
                "test_type": "folder_indexing",
                "description": "Test document folder loading",
                "category": "indexing"
            }
        },
        
        # Multi-Agent RAG Test Cases
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Tóm tắt về quy trình quản lý dự án của Le Bruder E&C"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "aggregated_results": []
            },
            "metadata": {
                "test_type": "multi_agent_rag",
                "description": "Test multi-agent RAG aggregation",
                "category": "multi_agent"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "So sánh các bước trong pha khởi tạo và pha lập kế hoạch"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "aggregated_results": []
            },
            "metadata": {
                "test_type": "multi_agent_rag",
                "description": "Test multi-agent comparison query",
                "category": "multi_agent"
            }
        },
        
        # Project Management Specific Queries
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Các biểu mẫu hỗ trợ quy trình quản lý dự án gồm những gì?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "project_management",
                "description": "Test project management templates query",
                "category": "project_management"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Làm thế nào để tạo cấu trúc folder cho một bước trong quy trình?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "project_management",
                "description": "Test project folder structure creation query",
                "category": "project_management"
            }
        },
        {
            "input": {
                "messages": [
                    {
                        "type": "text",
                        "text": "Mapping số thứ tự các bước trong quy trình như thế nào?"
                    }
                ]
            },
            "expected_output": {
                "answer": "",
                "retrieved_documents": []
            },
            "metadata": {
                "test_type": "project_management",
                "description": "Test step mapping query",
                "category": "project_management"
            }
        },
    ]


def create_dataset(client: Client, dataset_name: str, description: str, overwrite: bool = False) -> Dataset:
    """Create a new dataset in LangSmith.
    
    Args:
        client: LangSmith client
        dataset_name: Name of the dataset
        description: Description of the dataset
        overwrite: If True, delete existing dataset without prompting
        
    Returns:
        Created dataset
    """
    try:
        # Check if dataset already exists
        existing_datasets = list(client.list_datasets(dataset_name=dataset_name))
        if existing_datasets:
            print(f"⚠️  Dataset '{dataset_name}' already exists.")
            
            if overwrite:
                # Delete without prompting
                for dataset in existing_datasets:
                    client.delete_dataset(dataset_id=dataset.id)
                print(f"✓ Deleted existing dataset '{dataset_name}' (overwrite mode)")
            else:
                # Try to prompt user, but handle non-interactive environments
                try:
                    response = input("Do you want to delete and recreate it? (y/n): ")
                    if response.lower() == 'y':
                        for dataset in existing_datasets:
                            client.delete_dataset(dataset_id=dataset.id)
                        print(f"✓ Deleted existing dataset '{dataset_name}'")
                    else:
                        print(f"Using existing dataset '{dataset_name}'")
                        return existing_datasets[0]
                except (EOFError, KeyboardInterrupt):
                    # Non-interactive environment or user cancelled
                    print(f"⚠️  Non-interactive mode detected. Using existing dataset '{dataset_name}'")
                    print(f"   To overwrite, use --overwrite flag")
                    return existing_datasets[0]
        
        # Create new dataset
        dataset = client.create_dataset(
            dataset_name=dataset_name,
            description=description
        )
        print(f"✓ Created dataset '{dataset_name}' (ID: {dataset.id})")
        return dataset
        
    except Exception as e:
        print(f"❌ Error creating dataset: {e}")
        raise


def add_examples_to_dataset(client: Client, dataset_id: str, test_cases: List[Dict[str, Any]]):
    """Add test cases as examples to the dataset.
    
    Args:
        client: LangSmith client
        dataset_id: ID of the dataset
        test_cases: List of test cases
    """
    examples = []
    
    for i, test_case in enumerate(test_cases, 1):
        # Create example as dictionary with dataset_id
        example_dict = {
            "inputs": test_case["input"],
            "outputs": test_case.get("expected_output", {}),
            "metadata": test_case.get("metadata", {}),
            "dataset_id": dataset_id
        }
        examples.append(example_dict)
        
        # Print progress
        test_type = test_case.get("metadata", {}).get("test_type", "unknown")
        description = test_case.get("metadata", {}).get("description", "")
        print(f"  [{i}/{len(test_cases)}] {test_type}: {description}")
    
    # Create examples in batch
    try:
        # Use create_examples with list of dicts, each dict should have dataset_id
        for example in examples:
            client.create_example(**example)
        print(f"\n✓ Added {len(examples)} examples to dataset")
    except Exception as e:
        print(f"❌ Error adding examples: {e}")
        raise


def main():
    """Main function to create LangSmith dataset."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="Create a LangSmith dataset for chatbot testing"
    )
    parser.add_argument(
        "--dataset-name",
        type=str,
        default=os.getenv("LANGSMITH_DATASET_NAME", "test_case"),
        help="Name of the dataset to create (default: 'test_case' or from LANGSMITH_DATASET_NAME env var)"
    )
    parser.add_argument(
        "--description",
        type=str,
        default=None,
        help="Description for the dataset (optional)"
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing dataset if it exists (non-interactive mode)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Creating LangSmith Dataset for Chatbot Testing")
    print("=" * 60)
    
    # Try to load from .env file if available
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass  # dotenv not available, continue without it
    
    # Check for API key
    api_key = os.getenv("LANGSMITH_API_KEY") or os.getenv("LANGCHAIN_API_KEY")
    if not api_key:
        print("❌ Error: LANGSMITH_API_KEY or LANGCHAIN_API_KEY environment variable not set")
        print("   Set it with one of these methods:")
        print("   1. Export in shell: export LANGSMITH_API_KEY='your-key'")
        print("   2. Create .env file: echo 'LANGSMITH_API_KEY=your-key' > .env")
        print("   3. Get your API key from: https://smith.langchain.com/settings")
        sys.exit(1)
    
    # Initialize LangSmith client
    try:
        client = Client(api_key=api_key)
        print("✓ Connected to LangSmith")
    except Exception as e:
        print(f"❌ Error connecting to LangSmith: {e}")
        sys.exit(1)
    
    # Dataset configuration
    dataset_name = args.dataset_name
    description = args.description or """
    Comprehensive test dataset for LangChain Chatbot - AI Project Management Assistant.
    
    This dataset includes test cases for:
    - File upload and processing
    - URL fetching and learning
    - Document retrieval queries
    - Project progress queries
    - General Q&A
    - Complex multi-document queries
    
    Use this dataset to evaluate chatbot performance across different scenarios.
    """
    
    # Get test cases
    print("\n📋 Preparing test cases...")
    test_cases = get_test_cases()
    print(f"✓ Prepared {len(test_cases)} test cases")
    
    # Create dataset
    print(f"\n📦 Creating dataset '{dataset_name}'...")
    dataset = create_dataset(client, dataset_name, description, overwrite=args.overwrite)
    
    # Add examples
    print(f"\n➕ Adding examples to dataset...")
    add_examples_to_dataset(client, dataset.id, test_cases)
    
    # Summary
    print("\n" + "=" * 60)
    print("✓ Dataset creation completed!")
    print("=" * 60)
    print(f"\nDataset Name: {dataset_name}")
    print(f"Dataset ID: {dataset.id}")
    print(f"Total Examples: {len(test_cases)}")
    print(f"\nView dataset at: https://smith.langchain.com/datasets/{dataset.id}")
    print("\nYou can now use this dataset to:")
    print("  1. Run evaluations in LangSmith")
    print("  2. Test your chatbot with: python -m langsmith.evaluate")
    print("  3. View results in LangSmith dashboard")


if __name__ == "__main__":
    main()






