"""Create a LangSmith dataset for testing the chatbot.

This script creates a comprehensive test dataset in LangSmith with various test cases
for the chatbot including file upload, URL processing, document queries, etc.
"""

import os
import sys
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
    ]


def create_dataset(client: Client, dataset_name: str, description: str) -> Dataset:
    """Create a new dataset in LangSmith.
    
    Args:
        client: LangSmith client
        dataset_name: Name of the dataset
        description: Description of the dataset
        
    Returns:
        Created dataset
    """
    try:
        # Check if dataset already exists
        existing_datasets = list(client.list_datasets(dataset_name=dataset_name))
        if existing_datasets:
            print(f"⚠️  Dataset '{dataset_name}' already exists.")
            response = input("Do you want to delete and recreate it? (y/n): ")
            if response.lower() == 'y':
                for dataset in existing_datasets:
                    client.delete_dataset(dataset_id=dataset.id)
                print(f"✓ Deleted existing dataset '{dataset_name}'")
            else:
                print(f"Using existing dataset '{dataset_name}'")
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
        example = Example(
            inputs=test_case["input"],
            outputs=test_case.get("expected_output", {}),
            metadata=test_case.get("metadata", {}),
            dataset_id=dataset_id
        )
        examples.append(example)
        
        # Print progress
        test_type = test_case.get("metadata", {}).get("test_type", "unknown")
        description = test_case.get("metadata", {}).get("description", "")
        print(f"  [{i}/{len(test_cases)}] {test_type}: {description}")
    
    # Create examples in batch
    try:
        client.create_examples(examples)
        print(f"\n✓ Added {len(examples)} examples to dataset")
    except Exception as e:
        print(f"❌ Error adding examples: {e}")
        raise


def main():
    """Main function to create LangSmith dataset."""
    print("=" * 60)
    print("Creating LangSmith Dataset for Chatbot Testing")
    print("=" * 60)
    
    # Check for API key
    api_key = os.getenv("LANGCHAIN_API_KEY") or os.getenv("LANGSMITH_API_KEY")
    if not api_key:
        print("\n❌ Error: LANGCHAIN_API_KEY or LANGSMITH_API_KEY not set")
        print("\nPlease set your LangSmith API key:")
        print("  export LANGCHAIN_API_KEY='your-api-key-here'")
        print("\nOr create a .env file with:")
        print("  LANGCHAIN_API_KEY=your-api-key-here")
        print("\nGet your API key from: https://smith.langchain.com/settings")
        sys.exit(1)
    
    # Initialize LangSmith client
    try:
        client = Client(api_key=api_key)
        print("✓ Connected to LangSmith")
    except Exception as e:
        print(f"❌ Error connecting to LangSmith: {e}")
        sys.exit(1)
    
    # Dataset configuration
    dataset_name = "chatbot-test-dataset"
    description = """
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
    dataset = create_dataset(client, dataset_name, description)
    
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




