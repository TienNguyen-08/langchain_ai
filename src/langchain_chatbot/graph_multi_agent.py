"""Multi-Agent RAG Graph - Following the Multi-Agent RAG Architecture."""

import os
import logging
from typing import Annotated, Literal, List, Dict, Any, Optional
from typing_extensions import TypedDict, NotRequired
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.documents import Document
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

logger = logging.getLogger(__name__)


class MultiAgentRAGState(TypedDict):
    """State for Multi-Agent RAG workflow.
    
    Follows the Multi-Agent RAG architecture with:
    - Aggregator Agent with Memory & Planning
    - Multiple Sub-Agents (Local Data, Search, Cloud)
    - Feedback aggregation
    - Generative Model output
    """
    # Core conversation
    messages: Annotated[list[BaseMessage], add_messages]
    query: NotRequired[str]
    
    # Memory components
    short_term_memory: NotRequired[List[Dict[str, Any]]]  # Recent context
    long_term_memory: NotRequired[Dict[str, Any]]  # Persistent knowledge
    
    # Planning component
    planning_steps: NotRequired[List[str]]  # Chain of Thought steps
    execution_plan: NotRequired[Dict[str, Any]]  # Task decomposition
    
    # Sub-agent results
    agent1_results: NotRequired[List[Document]]  # Local Data Agent results
    agent2_results: NotRequired[List[Document]]  # Search Agent results
    agent3_results: NotRequired[List[Document]]  # Cloud Agent results
    
    # Aggregation
    aggregated_results: NotRequired[List[Document]]
    agent_feedback: NotRequired[Dict[str, Any]]  # Feedback from sub-agents
    
    # Final output
    answer: NotRequired[str]
    sources: NotRequired[List[Dict[str, Any]]]
    
    # Metadata
    metadata: NotRequired[Dict[str, Any]]
    processing_status: NotRequired[str]


def get_llm():
    """Get the default LLM for the graph."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        # Try to load from .env file if available
        try:
            from dotenv import load_dotenv
            load_dotenv()
            api_key = os.getenv("GOOGLE_API_KEY")
        except ImportError:
            pass
        
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY environment variable not set. "
                "Set it with: export GOOGLE_API_KEY='your-key' "
                "or create a .env file with GOOGLE_API_KEY=your-key"
            )
    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash-exp",
        temperature=0,
        google_api_key=api_key,
        max_output_tokens=4096,
    )


def normalize_messages(messages):
    """Normalize messages from LangGraph Studio format to LangChain format."""
    normalized = []
    for msg in messages:
        if isinstance(msg, BaseMessage):
            normalized.append(msg)
        elif isinstance(msg, dict):
            if "type" in msg and "text" in msg:
                content = msg.get("text", "")
                msg_type = msg.get("type", "human")
                if msg_type == "human" or msg_type == "text":
                    normalized.append(HumanMessage(content=content))
                elif msg_type == "ai" or msg_type == "assistant":
                    normalized.append(AIMessage(content=content))
                else:
                    normalized.append(HumanMessage(content=content))
            elif "role" in msg and "content" in msg:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role == "user" or role == "human":
                    normalized.append(HumanMessage(content=content))
                elif role == "assistant" or role == "ai":
                    normalized.append(AIMessage(content=content))
                else:
                    normalized.append(HumanMessage(content=content))
            elif "content" in msg:
                normalized.append(HumanMessage(content=msg.get("content", "")))
            else:
                normalized.append(HumanMessage(content=str(msg)))
        else:
            normalized.append(HumanMessage(content=str(msg)))
    return normalized


def create_multi_agent_rag_graph(checkpointer=None) -> StateGraph:
    """Create the Multi-Agent RAG workflow graph.
    
    Architecture:
    User → Aggregator Agent (Memory + Planning) → Sub-Agents (Parallel) → 
    Aggregation → Generative Model → Answer
    
    Returns:
        Compiled StateGraph for Multi-Agent RAG
    """
    llm = get_llm()
    
    # Initialize memory
    from .memory.memory_manager import MemoryManager
    memory_manager = MemoryManager()
    
    # Initialize planning agent
    from .agents.planning_agent import PlanningAgent
    planning_agent = PlanningAgent(llm)
    
    # Initialize retrieval agent and tools
    from .agents.retrieval_agent import RetrievalAgent
    from .tools.vectordb_tool import VectorDBTool
    from .tools.document_indexer_tool import DocumentIndexerTool
    from .tools.document_processing_tool import DocumentProcessingTool
    
    document_processor = DocumentProcessingTool()
    document_indexer = DocumentIndexerTool(document_processor=document_processor)
    
    # Initialize VectorDB
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./storage/vectordb")
    try:
        vectordb_tool = VectorDBTool(
            collection_name="documents",
            embedding_model="sentence-transformers/all-MiniLM-L6-v2",
            persist_directory=persist_dir,
            chunk_size=1000,
            chunk_overlap=200
        )
        vector_store = vectordb_tool.vector_store
    except Exception as e:
        logger.warning(f"Failed to initialize VectorDB: {e}. Using fallback.")
        vectordb_tool = None
        vector_store = None
    
    retrieval_agent = RetrievalAgent(
        llm=llm,
        vector_store=vector_store,
        document_indexer=document_indexer,
        vectordb_tool=vectordb_tool
    )
    
    # Initialize sub-agents
    from .agents.local_data_agent import LocalDataAgent
    from .agents.search_agent import SearchAgent
    from .agents.cloud_agent import CloudAgent
    from .tools.url_fetcher_tool import URLFetcherTool
    
    local_data_agent = LocalDataAgent(llm, retrieval_agent, document_indexer)
    search_agent = SearchAgent(llm, URLFetcherTool())
    cloud_agent = CloudAgent(llm)
    
    # Initialize aggregator agent
    from .agents.aggregator_agent import AggregatorAgent
    aggregator_agent = AggregatorAgent(
        llm=llm,
        memory_manager=memory_manager,
        planning_agent=planning_agent,
        local_data_agent=local_data_agent,
        search_agent=search_agent,
        cloud_agent=cloud_agent
    )
    
    # Create graph
    workflow = StateGraph(MultiAgentRAGState)
    
    # Add nodes
    async def aggregator_wrapper(state: dict) -> dict:
        """Wrapper for aggregator agent."""
        # Normalize messages
        messages = normalize_messages(state.get("messages", []))
        
        # Extract query
        query = state.get("query", "")
        if not query and messages:
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    query = msg.content if hasattr(msg, "content") else str(msg)
                    break
                elif isinstance(msg, dict):
                    msg_type = str(msg.get("type", "")).lower()
                    msg_role = str(msg.get("role", "")).lower()
                    if msg_type in ["human", "text", "user"] or msg_role in ["user", "human"]:
                        query = msg.get("text") or msg.get("content", "") or str(msg)
                        break
        
        if not query:
            state["answer"] = "No query provided."
            return state
        
        # Process through aggregator
        result = await aggregator_agent.process_query(query, state)
        
        # Update state
        state.update(result)
        state["messages"] = messages
        state["query"] = query
        
        return state
    
    async def generative_model_wrapper(state: dict) -> dict:
        """Generate final answer using aggregated results."""
        from .nodes.answer_node import AnswerNode
        
        aggregated_docs = state.get("aggregated_results", [])
        query = state.get("query", "")
        messages = normalize_messages(state.get("messages", []))
        
        # Use answer node to generate final answer
        answer_node = AnswerNode(llm, document_indexer=document_indexer)
        
        answer_state = {
            "messages": messages,
            "query": query,
            "retrieved_documents": aggregated_docs,
            "answer": "",
            "sources": [],
            "metadata": state.get("metadata", {})
        }
        
        result = await answer_node(answer_state)
        
        state["answer"] = result.get("answer", "")
        state["sources"] = result.get("sources", [])
        state["messages"] = messages
        
        # Add final answer to memory
        if state.get("answer"):
            memory_manager.add_interaction("assistant", state["answer"])
        
        return state
    
    workflow.add_node("aggregator", aggregator_wrapper)
    workflow.add_node("generative_model", generative_model_wrapper)
    
    # Set entry point
    workflow.set_entry_point("aggregator")
    
    # Add edges
    workflow.add_edge("aggregator", "generative_model")
    workflow.add_edge("generative_model", END)
    
    # Compile
    if checkpointer is not None:
        return workflow.compile(checkpointer=checkpointer)
    return workflow.compile()


# Export for LangGraph CLI
try:
    multi_agent_rag_graph = create_multi_agent_rag_graph()
except ValueError as e:
    import warnings
    warnings.warn(f"Multi-Agent RAG graph created with warnings: {e}")
    multi_agent_rag_graph = None
except Exception as e:
    logger.error(f"Error creating Multi-Agent RAG graph: {e}", exc_info=True)
    multi_agent_rag_graph = None



