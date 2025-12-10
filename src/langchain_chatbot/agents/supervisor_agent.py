"""Supervisor Agent - Coordinates the entire LangGraph workflow."""

from typing import Any, Dict
from typing_extensions import TypedDict
from langchain_core.language_models import BaseChatModel
from langgraph.graph import StateGraph, END


class SupervisorState(TypedDict):
    """State for Supervisor Agent."""
    messages: list
    intent: str
    next_agent: str
    metadata: Dict[str, Any]


class SupervisorAgent:
    """Supervisor Agent coordinates the entire LangGraph workflow.
    
    Responsibilities:
    - Classifies user intent
    - Routes to appropriate child agents/nodes
    - Manages workflow state
    """
    
    def __init__(self, llm: BaseChatModel):
        """Initialize Supervisor Agent.
        
        Args:
            llm: Language model for intent classification
        """
        self.llm = llm
        self.graph = self._build_graph()
    
    def _classify_intent(self, state: SupervisorState) -> SupervisorState:
        """Classify user intent and determine next agent.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with intent and next_agent
        """
        # TODO: Implement intent classification logic
        # Intent types: document_query, progress_query, file_upload, etc.
        last_message = state["messages"][-1] if state["messages"] else None
        
        # Placeholder intent classification
        state["intent"] = "document_query"  # Default
        state["next_agent"] = "retrieval_agent"  # Default
        
        return state
    
    def _route_to_agent(self, state: SupervisorState) -> str:
        """Route to appropriate agent based on intent.
        
        Args:
            state: Current workflow state
            
        Returns:
            Next node name
        """
        intent = state.get("intent", "document_query")
        
        routing_map = {
            "document_query": "retrieval_agent",
            "progress_query": "project_manager_agent",
            "file_upload": "file_manager_agent",
            "document_processing": "document_intelligence_agent",
        }
        
        return routing_map.get(intent, "retrieval_agent")
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow.
        
        Returns:
            Configured StateGraph
        """
        workflow = StateGraph(SupervisorState)
        
        # Add nodes
        workflow.add_node("classify_intent", self._classify_intent)
        
        # Add edges
        workflow.set_entry_point("classify_intent")
        workflow.add_conditional_edges(
            "classify_intent",
            self._route_to_agent,
            {
                "retrieval_agent": "retrieval_agent",
                "project_manager_agent": "project_manager_agent",
                "file_manager_agent": "file_manager_agent",
                "document_intelligence_agent": "document_intelligence_agent",
            }
        )
        
        return workflow.compile()
    
    async def process(self, messages: list, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process user input through the workflow.
        
        Args:
            messages: List of messages
            metadata: Additional metadata
            
        Returns:
            Processing result
        """
        initial_state = SupervisorState(
            messages=messages,
            intent="",
            next_agent="",
            metadata=metadata or {}
        )
        
        result = await self.graph.ainvoke(initial_state)
        return result

