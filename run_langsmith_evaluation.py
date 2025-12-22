"""Run LangSmith evaluation on the chatbot using the test dataset.

This script runs evaluations on the chatbot using the dataset created by
create_langsmith_dataset.py.
"""

import os
import sys
import asyncio
from typing import Dict, Any

try:
    from langsmith import Client
    from langsmith.evaluation import aevaluate
    from langsmith.schemas import Example, Run
except ImportError:
    print("❌ langsmith package not found. Installing...")
    print("Please install langsmith: pip install langsmith")
    sys.exit(1)

import argparse
from langchain_chatbot.graph_multi_agent import create_multi_agent_rag_graph


async def chatbot_predict(example: Example) -> Dict[str, Any]:
    """Run chatbot prediction on an example.
    
    Args:
        example: Example from LangSmith dataset
        
    Returns:
        Prediction result
    """
    try:
        # Create multi-agent RAG graph
        graph = create_multi_agent_rag_graph()
        
        # Get input from example
        inputs = example.inputs
        messages = inputs.get("messages", [])
        
        # Prepare state for multi-agent RAG graph
        from langchain_core.messages import HumanMessage
        # Normalize messages
        normalized_messages = []
        for msg in messages:
            if isinstance(msg, dict):
                content = msg.get("text") or msg.get("content", "")
                normalized_messages.append(HumanMessage(content=content))
            else:
                normalized_messages.append(msg)
        
        initial_state = {
            "messages": normalized_messages,
            "query": normalized_messages[-1].content if normalized_messages else "",
            **{k: v for k, v in inputs.items() if k != "messages"}
        }
        
        # Run graph
        result = await graph.ainvoke(initial_state)
        
        # Return result (multi-agent RAG format)
        return {
            "answer": result.get("answer", ""),
            "processing_status": result.get("processing_status", "completed"),
            "retrieved_documents": result.get("aggregated_results", []),
            "sources": result.get("sources", []),
            "metadata": result.get("metadata", {}),
        }
        
    except Exception as e:
        return {
            "error": str(e),
            "answer": "",
            "processing_status": "error"
        }


def check_answer_quality(run: Run, example: Example) -> Dict[str, Any]:
    """Check the quality of the chatbot answer.
    
    Args:
        run: Run result from chatbot
        example: Example from dataset
        
    Returns:
        Evaluation results
    """
    outputs = run.outputs or {}
    expected = example.outputs or {}
    
    results = {}
    
    # Check processing status
    if "processing_status" in expected:
        expected_status = expected["processing_status"]
        actual_status = outputs.get("processing_status", "")
        results["status_match"] = expected_status == actual_status
        results["status_correct"] = actual_status == "completed"
    
    # Check if answer exists
    answer = outputs.get("answer", "")
    results["has_answer"] = bool(answer and len(answer.strip()) > 0)
    results["answer_length"] = len(answer) if answer else 0
    
    # Check metadata flags
    metadata = outputs.get("metadata", {})
    if "file_upload_completed" in expected.get("metadata", {}):
        results["file_upload_completed"] = metadata.get("file_upload_completed", False)
    
    if "url_processing_completed" in expected.get("metadata", {}):
        results["url_processing_completed"] = metadata.get("url_processing_completed", False)
    
    # Check if retrieved documents exist (for retrieval queries)
    # Support both regular graph and multi-agent RAG formats
    retrieved = outputs.get("retrieved_documents", []) or outputs.get("aggregated_results", [])
    if "retrieved_documents" in expected or "aggregated_results" in expected:
        results["has_retrieved_documents"] = len(retrieved) > 0
        results["retrieved_count"] = len(retrieved)
    
    # Check sources
    sources = outputs.get("sources", [])
    results["has_sources"] = len(sources) > 0
    results["sources_count"] = len(sources)
    
    # Overall score (simple heuristic)
    score = 0.0
    if results.get("status_correct", False):
        score += 0.3
    if results.get("has_answer", False):
        score += 0.4
    if results.get("has_retrieved_documents", False) or not expected.get("retrieved_documents"):
        score += 0.3
    
    results["score"] = score
    
    return results


async def main():
    """Main function to run evaluation."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="Run LangSmith evaluation on the chatbot"
    )
    parser.add_argument(
        "--dataset-name",
        type=str,
        default=os.getenv("LANGSMITH_DATASET_NAME", "test_case"),
        help="Name of the dataset to evaluate (default: 'test_case')"
    )
    parser.add_argument(
        "--experiment-prefix",
        type=str,
        default="chatbot-eval",
        help="Prefix for experiment name (default: 'chatbot-eval')"
    )
    parser.add_argument(
        "--max-concurrency",
        type=int,
        default=1,
        help="Maximum concurrent evaluations (default: 1)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Running LangSmith Evaluation on Chatbot")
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
        print("\n❌ Error: LANGSMITH_API_KEY or LANGCHAIN_API_KEY not set")
        print("\nPlease set your LangSmith API key:")
        print("  1. Export in shell: export LANGSMITH_API_KEY='your-key'")
        print("  2. Create .env file: echo 'LANGSMITH_API_KEY=your-key' > .env")
        print("  3. Get your API key from: https://smith.langchain.com/settings")
        sys.exit(1)
    
    # Initialize LangSmith client
    try:
        client = Client(api_key=api_key)
        print("✓ Connected to LangSmith")
    except Exception as e:
        print(f"❌ Error connecting to LangSmith: {e}")
        sys.exit(1)
    
    # Get dataset name
    dataset_name = args.dataset_name
    
    # Find dataset
    try:
        datasets = list(client.list_datasets(dataset_name=dataset_name))
        if not datasets:
            print(f"\n❌ Dataset '{dataset_name}' not found")
            print("Please run create_langsmith_dataset.py first to create the dataset")
            sys.exit(1)
        
        dataset = datasets[0]
        print(f"✓ Found dataset '{dataset_name}' (ID: {dataset.id})")
        
        # Get examples
        examples = list(client.list_examples(dataset_id=dataset.id))
        print(f"✓ Found {len(examples)} examples in dataset")
        
    except Exception as e:
        print(f"❌ Error accessing dataset: {e}")
        sys.exit(1)
    
    # Run evaluation
    print(f"\n🚀 Running evaluation on {len(examples)} examples...")
    print("This may take a while...\n")
    
    try:
        # Run evaluation using aevaluate for async functions
        results = await aevaluate(
            chatbot_predict,
            data=dataset_name,
            evaluators=[check_answer_quality],
            max_concurrency=args.max_concurrency,
            experiment_prefix=args.experiment_prefix,
            description=f"Evaluation of chatbot performance using {dataset_name} dataset"
        )
        
        print("\n" + "=" * 60)
        print("✓ Evaluation completed!")
        print("=" * 60)
        print(f"\nView results at: https://smith.langchain.com/experiments")
        print(f"\nDataset: {dataset_name}")
        print(f"Total examples evaluated: {len(examples)}")
        
    except Exception as e:
        print(f"\n❌ Error running evaluation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

