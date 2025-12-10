"""LangGraph graph definition for LangChain Studio."""

import os
from typing import Annotated, Literal
from typing_extensions import TypedDict, NotRequired

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from .nodes.router_node import RouterNode
from .nodes.file_upload_node import FileUploadNode
from .nodes.url_processing_node import URLProcessingNode
from .nodes.retrieval_node import RetrievalNode
from .nodes.progress_node import ProgressNode
from .nodes.answer_node import AnswerNode
from .nodes.react_agent_node import ReActAgentNode
from .tools.file_storage_tool import FileStorageTool
from .tools.document_processing_tool import DocumentProcessingTool
from .tools.document_indexer_tool import DocumentIndexerTool
from .tools.vectordb_tool import VectorDBTool
from .tools.url_fetcher_tool import URLFetcherTool
from .agents.retrieval_agent import RetrievalAgent
from .agents.document_intelligence_agent import DocumentIntelligenceAgent


class GraphState(TypedDict):
    """State for the main graph.

    The `messages` field uses the `add_messages` reducer so that when a new
    input containing messages is passed along with a checkpointer and
    thread_id, LangGraph will append the new messages to the existing
    conversation history for that thread instead of replacing it.
    """
    messages: Annotated[list[BaseMessage], add_messages]
    intent: NotRequired[str]
    next_node: NotRequired[str]
    file_path: NotRequired[str]
    file_metadata: NotRequired[dict]
    url: NotRequired[str]  # URL to process
    url_metadata: NotRequired[dict]  # Metadata from URL fetch
    folder_path: NotRequired[str]  # Path to folder for indexing
    processing_status: NotRequired[str]
    chunk_ids: NotRequired[list]
    query: NotRequired[str]
    retrieved_documents: NotRequired[list]
    retrieval_type: NotRequired[str]
    project_id: NotRequired[str]
    progress_data: NotRequired[dict]
    completion_percentage: NotRequired[float]
    answer: NotRequired[str]
    sources: NotRequired[list]
    metadata: NotRequired[dict]


def get_llm():
    """Get the default LLM for the graph.
    
    Uses model selector utility to choose the best model for the project.
    Project requirements: RAG QA, multi-language, complex reasoning, fast responses.
    """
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
    
    # Use model selector to get recommended model
    try:
        from .utils.model_selector import get_recommended_model
        model_name = os.getenv("GOOGLE_MODEL", get_recommended_model())
    except ImportError:
        # Fallback if model_selector not available
        # Default to gemini-2.5-flash (latest flash model: fast + good quality)
        model_name = os.getenv("GOOGLE_MODEL", "gemini-2.5-flash")
    
    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=0,
        google_api_key=api_key,
        max_output_tokens=4096,
    )


def normalize_messages(messages):
    """Normalize messages from LangGraph Studio format to LangChain format.
    
    LangGraph Studio sends messages like: {'type': 'text', 'text': 'content'}
    LangChain expects: HumanMessage(content='content') or AIMessage(content='content')
    """
    normalized = []
    for msg in messages:
        if isinstance(msg, BaseMessage):
            # Already a LangChain message
            normalized.append(msg)
        elif isinstance(msg, dict):
            # Convert dict to LangChain message
            if "type" in msg and "text" in msg:
                # LangGraph Studio format: {'type': 'text', 'text': 'content'}
                content = msg.get("text", "")
                msg_type = msg.get("type", "human")
                if msg_type == "human" or msg_type == "text":
                    normalized.append(HumanMessage(content=content))
                elif msg_type == "ai" or msg_type == "assistant":
                    normalized.append(AIMessage(content=content))
                else:
                    normalized.append(HumanMessage(content=content))
            elif "role" in msg and "content" in msg:
                # Standard format: {'role': 'user', 'content': '...'}
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role == "user" or role == "human":
                    normalized.append(HumanMessage(content=content))
                elif role == "assistant" or role == "ai":
                    normalized.append(AIMessage(content=content))
                else:
                    normalized.append(HumanMessage(content=content))
            elif "content" in msg:
                # Just has content
                normalized.append(HumanMessage(content=msg.get("content", "")))
            else:
                # Fallback: convert to string
                normalized.append(HumanMessage(content=str(msg)))
        else:
            # Fallback: convert to string
            normalized.append(HumanMessage(content=str(msg)))
    return normalized


def create_graph(checkpointer=None) -> StateGraph:
    """Create the main LangGraph workflow.
    
    Returns:
        Compiled StateGraph ready for LangChain Studio
    """
    llm = get_llm()
    
    # Initialize components
    router_node_instance = RouterNode(llm)
    file_storage_tool = FileStorageTool(storage_path="./storage")
    document_processor = DocumentProcessingTool()
    
    # Initialize VectorDB tool (ChromaDB)
    try:
        # Use persistent storage in ./storage/vectordb if available
        persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./storage/vectordb")
        vectordb_tool = VectorDBTool(
            collection_name="documents",
            embedding_model="sentence-transformers/all-MiniLM-L6-v2",
            persist_directory=persist_dir,
            chunk_size=1000,
            chunk_overlap=200
        )
        vector_store = vectordb_tool.vector_store
    except Exception as e:
        import warnings
        warnings.warn(f"Failed to initialize VectorDB: {e}. Using in-memory document indexer.")
        vectordb_tool = None
        vector_store = None
    
    # Initialize document indexer (can use vectordb_tool if available)
    document_indexer = DocumentIndexerTool(document_processor=document_processor)
    
    # Initialize retrieval agent with vector DB
    retrieval_agent = RetrievalAgent(
        llm=llm,
        vector_store=vector_store,
        document_indexer=document_indexer,
        vectordb_tool=vectordb_tool
    )
    
    # Initialize document intelligence agent
    document_intelligence_agent = DocumentIntelligenceAgent(
        llm=llm,
        document_processor=document_processor,
        vector_store=vector_store
    )
    
    file_upload_node_instance = FileUploadNode(
        file_storage_tool=file_storage_tool,
        document_processor=document_processor,
        document_indexer=document_indexer
    )
    
    # Initialize URL fetcher and processing node
    url_fetcher = URLFetcherTool()
    url_processing_node_instance = URLProcessingNode(
        url_fetcher=url_fetcher,
        document_processor=document_processor,
        document_indexer=document_indexer
    )
    
    retrieval_node_instance = RetrievalNode(
        retrieval_agent=retrieval_agent,
        vector_store=vector_store,
        document_indexer=document_indexer
    )
    
    # Initialize Project Manager Agent and Project Tool for progress analysis
    from .agents.project_manager_agent import ProjectManagerAgent
    from .tools.project_tool import ProjectTool
    
    project_tool = ProjectTool()
    project_manager_agent = ProjectManagerAgent(
        llm=llm,
        project_tool=project_tool,
        retrieval_agent=retrieval_agent
    )
    
    progress_node_instance = ProgressNode(
        project_manager_agent=project_manager_agent,
        llm=llm,
        retrieval_agent=retrieval_agent,
        document_processor=document_processor
    )
    answer_node_instance = AnswerNode(llm, document_indexer=document_indexer)
    
    # Initialize ReAct agent node for complex reasoning tasks
    react_agent_node_instance = ReActAgentNode(
        llm=llm,
        retrieval_agent=retrieval_agent,
        document_indexer=document_indexer,
        vectordb_tool=vectordb_tool
    )
    
    # Create wrapper functions that work with GraphState
    # LangGraph passes state as a dict, so we can use dict access
    async def router_wrapper(state: dict) -> dict:
        """Wrapper for router node."""
        # Normalize messages from LangGraph Studio format
        messages = normalize_messages(state.get("messages", []))
        router_state = {
            "messages": messages,
            "intent": state.get("intent", ""),
            "next_node": state.get("next_node", ""),
            "metadata": state.get("metadata", {})
        }
        result = await router_node_instance(router_state)
        # Update state with normalized messages
        state["messages"] = messages
        state.update(result)
        return state
    
    async def file_upload_wrapper(state: dict) -> dict:
        """Wrapper for file upload node."""
        # Normalize messages
        messages = normalize_messages(state.get("messages", []))
        
        # Extract file_path from state or messages
        file_path = state.get("file_path", "")
        if not file_path:
            # Use the FileUploadNode's method to extract file path from messages
            # This handles all the different formats LangGraph Studio might use
            file_path = file_upload_node_instance._extract_file_path_from_messages(messages)
        
        file_state = {
            "messages": messages,
            "file_path": file_path,
            "file_metadata": state.get("file_metadata", {}),
            "processing_status": state.get("processing_status", ""),
            "chunk_ids": state.get("chunk_ids", []),
            "metadata": state.get("metadata", {})
        }
        result = await file_upload_node_instance(file_state)
        state.update(result)
        return state
    
    async def url_processing_wrapper(state: dict) -> dict:
        """Wrapper for URL processing node."""
        # Normalize messages
        messages = normalize_messages(state.get("messages", []))
        
        # Extract URL from state or messages
        url = state.get("url", "")
        if not url:
            # Try to extract from metadata (set by router)
            url = state.get("metadata", {}).get("url", "")
        if not url:
            # Use the URLProcessingNode's method to extract URL from messages
            url = url_processing_node_instance._extract_url_from_messages(messages)
        
        url_state = {
            "messages": messages,
            "url": url,
            "url_metadata": state.get("url_metadata", {}),
            "processing_status": state.get("processing_status", ""),
            "chunk_ids": state.get("chunk_ids", []),
            "metadata": state.get("metadata", {})
        }
        result = await url_processing_node_instance(url_state)
        state.update(result)
        return state
    
    async def retrieval_wrapper(state: dict) -> dict:
        """Wrapper for retrieval node."""
        # Normalize messages and ALWAYS extract query from latest human message
        messages = normalize_messages(state.get("messages", []))
        query = ""
        if messages:
            # Extract query from last human/user-style message (walk backwards)
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    query = msg.content if hasattr(msg, "content") else str(msg)
                    break
                if isinstance(msg, dict):
                    msg_type = str(msg.get("type", "")).lower()
                    msg_role = str(msg.get("role", "")).lower()
                    if msg_type in ["human", "text", "user"] or msg_role in ["user", "human"]:
                        query = msg.get("text") or msg.get("content", "") or str(msg)
                        break
            # Fallback: use last message if no explicit human/user found
            if not query:
                last_msg = messages[-1]
                if isinstance(last_msg, dict):
                    query = last_msg.get("text") or last_msg.get("content", "") or str(last_msg)
                elif hasattr(last_msg, "content"):
                    query = last_msg.content
                else:
                    query = str(last_msg)
        
        retrieval_state = {
            "messages": messages,
            "query": query,
            "retrieved_documents": state.get("retrieved_documents", []),
            "retrieval_type": state.get("retrieval_type", "hybrid"),
            "metadata": state.get("metadata", {})
        }
        result = await retrieval_node_instance(retrieval_state)
        # Update state with normalized messages
        state["messages"] = messages
        # Always sync latest query so downstream nodes see the current question
        state["query"] = query
        state.update(result)
        return state
    
    async def progress_wrapper(state: dict) -> dict:
        """Wrapper for progress node."""
        # Normalize messages and extract query from latest human message
        messages = normalize_messages(state.get("messages", []))
        query = state.get("query", "")
        if not query and messages:
            # Extract query from last human/user-style message (walk backwards)
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    query = msg.content if hasattr(msg, "content") else str(msg)
                    break
                if isinstance(msg, dict):
                    msg_type = str(msg.get("type", "")).lower()
                    msg_role = str(msg.get("role", "")).lower()
                    if msg_type in ["human", "text", "user"] or msg_role in ["user", "human"]:
                        query = msg.get("text") or msg.get("content", "") or str(msg)
                        break
            # Fallback: use last message if no explicit human/user found
            if not query:
                last_msg = messages[-1]
                if isinstance(last_msg, dict):
                    query = last_msg.get("text") or last_msg.get("content", "") or str(last_msg)
                elif hasattr(last_msg, "content"):
                    query = last_msg.content
                else:
                    query = str(last_msg)
        
        progress_state = {
            "messages": messages,
            "query": query,
            "project_id": state.get("project_id", ""),
            "progress_data": state.get("progress_data", {}),
            "completion_percentage": state.get("completion_percentage", 0.0),
            "metadata": state.get("metadata", {})
        }
        result = await progress_node_instance(progress_state)
        # Update state with normalized messages and query
        state["messages"] = messages
        state["query"] = query
        state.update(result)
        return state
    
    async def react_agent_wrapper(state: dict) -> dict:
        """Wrapper for ReAct agent node."""
        # Normalize messages and ALWAYS extract query from latest human message
        messages = normalize_messages(state.get("messages", []))
        query = ""
        if messages:
            # Extract query from last human/user-style message (walk backwards)
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    query = msg.content if hasattr(msg, "content") else str(msg)
                    break
                if isinstance(msg, dict):
                    msg_type = str(msg.get("type", "")).lower()
                    msg_role = str(msg.get("role", "")).lower()
                    if msg_type in ["human", "text", "user"] or msg_role in ["user", "human"]:
                        query = msg.get("text") or msg.get("content", "") or str(msg)
                        break
            # Fallback: use last message if no explicit human/user found
            if not query:
                last_msg = messages[-1]
                if isinstance(last_msg, dict):
                    query = last_msg.get("text") or last_msg.get("content", "") or str(last_msg)
                elif hasattr(last_msg, "content"):
                    query = last_msg.content
                else:
                    query = str(last_msg)
        
        # Prepare metadata
        metadata = state.get("metadata", {})
        if "intent" not in metadata:
            metadata["intent"] = state.get("intent", "")
        
        react_state = {
            "messages": messages,
            "query": query,
            "retrieved_documents": state.get("retrieved_documents", []),
            "answer": state.get("answer", ""),
            "sources": state.get("sources", []),
            "metadata": metadata
        }
        result = await react_agent_node_instance(react_state)
        # Update state
        state["messages"] = messages
        # Always sync latest query so downstream nodes see the current question
        state["query"] = query
        state.update(result)
        return state
    
    async def answer_wrapper(state: dict) -> dict:
        """Wrapper for answer node."""
        # Normalize messages and ALWAYS extract query from latest human message
        messages = normalize_messages(state.get("messages", []))
        query = ""
        if messages:
            # Extract query from last human/user-style message (walk backwards)
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    query = msg.content if hasattr(msg, "content") else str(msg)
                    break
                if isinstance(msg, dict):
                    msg_type = str(msg.get("type", "")).lower()
                    msg_role = str(msg.get("role", "")).lower()
                    if msg_type in ["human", "text", "user"] or msg_role in ["user", "human"]:
                        query = msg.get("text") or msg.get("content", "") or str(msg)
                        break
            # Fallback: use last message if no explicit human/user found
            if not query:
                last_msg = messages[-1]
                if isinstance(last_msg, dict):
                    query = last_msg.get("text") or last_msg.get("content", "") or str(last_msg)
                elif hasattr(last_msg, "content"):
                    query = last_msg.content
                else:
                    query = str(last_msg)
        
        # Prepare metadata with intent information (always sync current intent)
        metadata = state.get("metadata", {})
        metadata["intent"] = state.get("intent", "")
        
        answer_state = {
            "messages": messages,
            "query": query,
            "retrieved_documents": state.get("retrieved_documents", []),
            "progress_data": state.get("progress_data", {}),
            "answer": state.get("answer", ""),
            "sources": state.get("sources", []),
            "metadata": metadata,
            "folder_path": state.get("folder_path", "")
        }
        result = await answer_node_instance(answer_state)
        # Update state with normalized messages
        state["messages"] = messages
        # Always sync latest query so future nodes use the most recent user question
        state["query"] = query
        state.update(result)
        return state
    
    # Create the graph
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("router", router_wrapper)
    workflow.add_node("file_upload", file_upload_wrapper)
    workflow.add_node("url_processing", url_processing_wrapper)
    workflow.add_node("retrieval", retrieval_wrapper)
    workflow.add_node("progress", progress_wrapper)
    workflow.add_node("react_agent", react_agent_wrapper)
    workflow.add_node("answer", answer_wrapper)
    
    # Set entry point
    workflow.set_entry_point("router")
    
    # Add conditional edges from router
    def route_after_router(state: GraphState) -> Literal["file_upload", "url_processing", "retrieval", "progress", "react_agent", "answer"]:
        """Route after router node."""
        next_node = state.get("next_node", "answer_node")
        intent = state.get("intent", "")
        
        # Check if we should use ReAct agent for complex queries
        # Use ReAct agent for complex document queries that might need multi-step reasoning
        use_react = (
            intent == "document_query" and
            state.get("metadata", {}).get("use_react_agent", False)
        )
        
        if use_react:
            return "react_agent"
        
        routing_map = {
            "file_upload": "file_upload",
            "file_upload_node": "file_upload",
            "url_processing": "url_processing",
            "url_processing_node": "url_processing",
            "retrieval": "retrieval",
            "retrieval_node": "retrieval",
            "progress": "progress",
            "progress_node": "progress",
            "react_agent": "react_agent",
            "react_agent_node": "react_agent",
            "answer": "answer",
            "answer_node": "answer",
        }
        
        return routing_map.get(next_node, "answer")
    
    workflow.add_conditional_edges(
        "router",
        route_after_router,
        {
            "file_upload": "file_upload",
            "url_processing": "url_processing",
            "retrieval": "retrieval",
            "progress": "progress",
            "react_agent": "react_agent",
            "answer": "answer",
        }
    )
    
    # All nodes eventually go to answer
    workflow.add_edge("file_upload", "answer")
    workflow.add_edge("url_processing", "answer")
    workflow.add_edge("retrieval", "answer")
    workflow.add_edge("progress", "answer")
    workflow.add_edge("react_agent", "answer")  # ReAct agent also goes to answer for final formatting
    workflow.add_edge("answer", END)
    
    # Compile with optional checkpointer for thread-based persistence
    if checkpointer is not None:
        return workflow.compile(checkpointer=checkpointer)
    return workflow.compile()


# Export the graph for LangGraph CLI
# Note: LangGraph CLI loads .env file automatically, so API key should be available
# If running directly, make sure GOOGLE_API_KEY is set or .env file exists
try:
    graph = create_graph()
except ValueError as e:
    # If API key is missing, create a placeholder that will fail with a helpful message
    # This allows the module to be imported for inspection
    import sys
    if "langgraph" in sys.modules or "langgraph_cli" in sys.modules:
        # If langgraph CLI is running, it should have loaded .env, so re-raise
        raise
    # Otherwise, create a dummy graph that will fail with a helpful error when used
    from langgraph.graph import StateGraph
    dummy_graph = StateGraph(GraphState).compile()
    graph = dummy_graph
    import warnings
    warnings.warn(
        f"Graph created without API key: {e}. "
        "Set GOOGLE_API_KEY environment variable or create a .env file.",
        UserWarning
    )

