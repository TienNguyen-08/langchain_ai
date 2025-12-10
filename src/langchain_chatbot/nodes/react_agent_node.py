"""ReAct Agent Node - Reasoning and Acting agent for complex queries.

This node implements a ReAct (Reasoning + Acting) agent that can:
- Reason about the problem
- Use tools to gather information
- Observe results
- Continue reasoning and acting until the task is complete
"""

import logging
from typing import Any, Dict, List, Optional

from typing_extensions import TypedDict, NotRequired
from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from .node_prompts import REACT_AGENT_SYSTEM_PROMPT

try:
    from langgraph.prebuilt import create_react_agent
except ImportError:
    create_react_agent = None
    logging.warning("langgraph.prebuilt.create_react_agent not available. Install langgraph>=0.6.4")

logger = logging.getLogger(__name__)


class ReActAgentState(TypedDict):
    """State for ReAct Agent Node."""
    messages: list[BaseMessage]
    query: str
    retrieved_documents: list[Document]
    answer: str
    sources: list[Dict[str, Any]]
    metadata: Dict[str, Any]
    tool_results: NotRequired[List[Dict[str, Any]]]


class ReActAgentNode:
    """ReAct Agent Node for complex reasoning and tool use.
    
    This node uses the ReAct (Reasoning + Acting) pattern to:
    1. Reason about the problem
    2. Decide which tools to use
    3. Execute tools
    4. Observe results
    5. Continue reasoning until task is complete
    
    Following the deep agents architecture pattern.
    """
    
    def __init__(
        self,
        llm: BaseChatModel,
        tools: List[Any] = None,
        retrieval_agent: Any = None,
        document_indexer: Any = None,
        vectordb_tool: Any = None,
        thinking_tool: Any = None
    ):
        """Initialize ReAct Agent Node.
        
        Args:
            llm: Language model for reasoning
            tools: List of tools available to the agent
            retrieval_agent: Retrieval agent for document search
            document_indexer: Document indexer tool
            vectordb_tool: VectorDB tool for search
            thinking_tool: Thinking tool for reflection
        """
        self.llm = llm
        self.retrieval_agent = retrieval_agent
        self.document_indexer = document_indexer
        self.vectordb_tool = vectordb_tool
        self.thinking_tool = thinking_tool
        
        # Build tools list
        self.tools = tools or []
        self._build_tools()
        
        # Create ReAct agent
        self.agent = self._create_react_agent()
    
    def _build_tools(self):
        """Build list of tools for the ReAct agent."""
        from ..tools.thinking_tool import ThinkingTool
        from ..tools.vectordb_tool import VectorDBTool
        
        # Add thinking tool if available
        if self.thinking_tool:
            self.tools.append(self.thinking_tool)
        elif ThinkingTool:
            thinking = ThinkingTool()
            self.tools.append(thinking)
        
        # Add retrieval tools if available
        if self.vectordb_tool:
            # Create a wrapper tool for vector search
            search_tool = self._create_search_tool()
            self.tools.append(search_tool)
        
        logger.info(f"ReAct Agent initialized with {len(self.tools)} tools")
    
    def _create_search_tool(self):
        """Create a search tool wrapper for the ReAct agent."""
        from langchain_core.tools import StructuredTool
        from pydantic import BaseModel, Field
        
        class SearchInput(BaseModel):
            query: str = Field(description="Search query to find relevant documents")
            top_k: int = Field(default=5, description="Number of results to return")
        
        # Store references for closure
        retrieval_agent_ref = self.retrieval_agent
        vectordb_tool_ref = self.vectordb_tool
        
        async def search_documents_func(query: str, top_k: int = 5) -> str:
            """Search for relevant documents in the knowledge base.
            
            Use this tool when you need to find information from uploaded documents.
            The tool will search through all indexed documents and return the most relevant ones.
            
            Args:
                query: Search query
                top_k: Number of results to return
                
            Returns:
                Formatted string with search results
            """
            try:
                # Prefer direct VectorDBTool usage when available so that
                # semantic search over the vector database is always used
                # for the ReAct agent's search tool.
                if vectordb_tool_ref:
                    result = await vectordb_tool_ref._arun(
                        operation="search",
                        query=query,
                        top_k=top_k,
                    )
                    if result.get("success"):
                        docs = result.get("results", [])
                    else:
                        return f"Search failed: {result.get('error', 'Unknown error')}"
                elif retrieval_agent_ref:
                    # Fallback: use retrieval agent, which may combine
                    # multiple retrieval strategies (vector store, indexer, etc.)
                    docs = await retrieval_agent_ref.semantic_search(
                        query=query,
                        top_k=top_k,
                        filters=None,
                    )
                else:
                    return "No search capability available"
                
                if not docs:
                    return "No relevant documents found for this query."
                
                # Format results
                results = []
                for i, doc in enumerate(docs[:top_k], 1):
                    source = doc.metadata.get("source", doc.metadata.get("file_path", "Unknown"))
                    content = doc.page_content[:500] + "..." if len(doc.page_content) > 500 else doc.page_content
                    results.append(f"[Result {i} from {source}]\n{content}")
                
                return "\n\n---\n\n".join(results)
            except Exception as e:
                logger.error(f"Error in search_documents tool: {e}", exc_info=True)
                return f"Error searching documents: {str(e)}"
        
        return StructuredTool(
            name="search_documents",
            description="Search for relevant documents in the knowledge base. Use this tool when you need to find information from uploaded documents.",
            args_schema=SearchInput,
            func=search_documents_func,
            coroutine=search_documents_func
        )
    
    def _create_react_agent(self):
        """Create ReAct agent with tools.
        
        Returns:
            Compiled ReAct agent graph
        """
        if not create_react_agent:
            logger.error("create_react_agent not available. Cannot create ReAct agent.")
            return None
        
        try:
            # Create ReAct agent with prompt parameter
            agent = create_react_agent(
                self.llm,
                self.tools,
                prompt=REACT_AGENT_SYSTEM_PROMPT
            )
            
            # Set recursion limit
            agent = agent.with_config({"recursion_limit": 10})
            
            logger.info("ReAct agent created successfully")
            return agent
        except Exception as e:
            logger.error(f"Error creating ReAct agent: {e}", exc_info=True)
            return None
    
    async def __call__(self, state: ReActAgentState) -> ReActAgentState:
        """Process state using ReAct agent.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with agent's response
        """
        if not self.agent:
            state["answer"] = "ReAct agent is not available. Please check configuration."
            state["metadata"]["error"] = "ReAct agent not initialized"
            return state
        
        # Extract query
        query = state.get("query", "")
        messages = state.get("messages", [])
        
        if not query and messages:
            last_msg = messages[-1]
            if isinstance(last_msg, HumanMessage):
                query = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
            elif isinstance(last_msg, dict):
                query = last_msg.get("text") or last_msg.get("content", "")
            else:
                query = str(last_msg)
        
        if not query:
            state["answer"] = "No query provided."
            return state
        
        try:
            # Prepare messages for ReAct agent
            agent_messages = []
            if messages:
                # Use existing messages
                agent_messages = messages
            else:
                # Create new message
                agent_messages = [HumanMessage(content=query)]
            
            # Run ReAct agent
            logger.info(f"Running ReAct agent with query: {query[:100]}...")
            result = await self.agent.ainvoke({"messages": agent_messages})
            
            # Extract answer from agent's response
            agent_messages_result = result.get("messages", [])
            
            # Find the final answer (last AI message without tool calls)
            answer = ""
            sources = []
            
            for msg in reversed(agent_messages_result):
                if isinstance(msg, AIMessage):
                    # Check if this message has tool calls
                    if hasattr(msg, "tool_calls") and msg.tool_calls:
                        # This is an intermediate step, continue
                        continue
                    else:
                        # This is the final answer
                        answer = msg.content if hasattr(msg, "content") else str(msg)
                        break
            
            # If no answer found, use the last message
            if not answer and agent_messages_result:
                last_msg = agent_messages_result[-1]
                if isinstance(last_msg, AIMessage):
                    answer = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
                else:
                    answer = str(last_msg)
            
            # Extract sources from tool results
            for msg in agent_messages_result:
                if hasattr(msg, "name") and msg.name == "search_documents":
                    # Extract source information from search results
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    # Parse sources from content (basic parsing)
                    if "[Result" in content:
                        sources.append({"source": "search_results", "content": content[:200]})
            
            # Update state
            state["answer"] = answer if answer else "I processed your request but couldn't generate a response."
            state["messages"] = agent_messages_result
            state["sources"] = sources
            state["metadata"]["react_agent_used"] = True
            state["metadata"]["agent_messages_count"] = len(agent_messages_result)
            
            logger.info(f"ReAct agent completed. Answer length: {len(answer)}")
            
        except Exception as e:
            logger.error(f"Error in ReAct agent: {e}", exc_info=True)
            state["answer"] = f"Error processing request with ReAct agent: {str(e)}"
            state["metadata"]["error"] = str(e)
        
        return state

