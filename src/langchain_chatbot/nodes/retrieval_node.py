"""RetrievalNode - Semantic and keyword search."""

from typing import Any, Dict
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langchain_core.documents import Document


class RetrievalState(TypedDict):
    """State for Retrieval Node."""
    messages: list[BaseMessage]
    query: str
    retrieved_documents: list[Document]
    retrieval_type: str
    metadata: Dict[str, Any]


class RetrievalNode:
    """RetrievalNode handles document retrieval.
    
    Responsibilities:
    - Semantic + keyword search
    """
    
    def __init__(
        self,
        retrieval_agent: Any = None,
        vector_store: Any = None,
        document_indexer: Any = None
    ):
        """Initialize Retrieval Node.
        
        Args:
            retrieval_agent: Agent for retrieval operations
            vector_store: Vector database
            document_indexer: Document indexer tool for folder-based search
        """
        self.retrieval_agent = retrieval_agent
        self.vector_store = vector_store
        self.document_indexer = document_indexer
    
    async def __call__(self, state: RetrievalState) -> RetrievalState:
        """Process retrieval workflow.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with retrieved documents
        """
        # Extract query from messages
        query = state.get("query", "")
        if not query and state.get("messages"):
            last_message = state["messages"][-1]
            # Handle both message objects and dicts
            if isinstance(last_message, dict):
                # Handle LangGraph Studio format: {'type': 'text', 'text': '...'}
                query = last_message.get("text") or last_message.get("content", str(last_message))
            elif hasattr(last_message, "content"):
                query = last_message.content
            else:
                query = str(last_message)
        
        if not query:
            state["retrieved_documents"] = []
            state["metadata"]["error"] = "No query provided"
            return state
        
        try:
            # Determine retrieval type
            retrieval_type = state.get("retrieval_type", "hybrid")
            
            # Perform retrieval
            if self.retrieval_agent:
                documents = await self.retrieval_agent.retrieve(
                    query,
                    retrieval_type=retrieval_type,
                    top_k=5,
                    filters=state.get("metadata", {}).get("filters")
                )
            elif self.document_indexer:
                # Direct search using document indexer
                search_result = await self.document_indexer._arun(
                    operation="search",
                    query=query,
                    top_k=5
                )
                if search_result.get("success"):
                    documents = search_result.get("results", [])
                else:
                    documents = []
            else:
                documents = []
            
            state["retrieved_documents"] = documents
            state["query"] = query
            
        except Exception as e:
            state["retrieved_documents"] = []
            state["metadata"]["error"] = str(e)
        
        return state

