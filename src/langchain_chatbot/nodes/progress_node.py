"""ProgressNode - Calculate completion percentage and analyze data."""

import re
import logging
from typing import Any, Dict, Optional
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.language_models import BaseChatModel

logger = logging.getLogger(__name__)


class ProgressState(TypedDict):
    """State for Progress Node."""
    messages: list[BaseMessage]
    query: str
    project_id: str
    progress_data: Dict[str, Any]
    completion_percentage: float
    metadata: Dict[str, Any]


class ProgressNode:
    """ProgressNode handles progress analysis.
    
    Responsibilities:
    - Extract project ID from queries
    - Calculate completion percentage
    - Analyze data from Excel/PDF files
    """
    
    def __init__(
        self,
        project_manager_agent: Any = None,
        llm: Optional[BaseChatModel] = None,
        retrieval_agent: Any = None,
        document_processor: Any = None,
        python_tool: Any = None
    ):
        """Initialize Progress Node.
        
        Args:
            project_manager_agent: Agent for project management
            llm: Language model for project ID extraction
            retrieval_agent: Agent for document retrieval
            document_processor: Tool for document processing
            python_tool: Tool for data processing
        """
        self.project_manager_agent = project_manager_agent
        self.llm = llm
        self.retrieval_agent = retrieval_agent
        self.document_processor = document_processor
        self.python_tool = python_tool
    
    async def __call__(self, state: ProgressState) -> ProgressState:
        """Process progress analysis workflow.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with progress analysis
        """
        # Ensure metadata exists
        if "metadata" not in state:
            state["metadata"] = {}
        
        query = state.get("query", "")
        project_id = state.get("project_id", "")
        
        # Extract query from messages if not in state
        if not query:
            messages = state.get("messages", [])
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
        
        if not project_id and not query:
            state["metadata"]["error"] = "No project ID or query provided"
            state["completion_percentage"] = 0.0
            return state
        
        try:
            # Extract project ID from query if not provided
            if not project_id and query:
                project_id = await self._extract_project_id(query)
            
            # Analyze progress
            if self.project_manager_agent and project_id:
                progress_analysis = await self.project_manager_agent.analyze_progress(project_id)
                
                state["project_id"] = project_id
                state["progress_data"] = progress_analysis
                state["completion_percentage"] = progress_analysis.get("overall_completion", 0.0)
            elif query:
                # Fallback: calculate completion from query and retrieved documents
                completion = await self._calculate_completion(query)
                state["completion_percentage"] = completion
                state["progress_data"] = {
                    "query": query,
                    "completion_percentage": completion,
                    "method": "query_analysis"
                }
            else:
                state["completion_percentage"] = 0.0
                state["progress_data"] = {}
            
        except Exception as e:
            logger.error(f"Error in progress node: {e}", exc_info=True)
            state["metadata"]["error"] = str(e)
            state["completion_percentage"] = 0.0
        
        return state
    
    async def _extract_project_id(self, query: str) -> str:
        """Extract project ID from query.
        
        Args:
            query: User query
            
        Returns:
            Extracted project ID
        """
        if not query:
            return ""
        
        # First, try regex patterns for common project ID formats
        # Pattern 1: Project-XXX, PROJ-XXX, P-XXX
        pattern1 = r'\b(?:project|proj|p)[\s_-]?([A-Z0-9]{3,})\b'
        match = re.search(pattern1, query, re.IGNORECASE)
        if match:
            return match.group(1).upper()
        
        # Pattern 2: PRJ-XXX-XXX format
        pattern2 = r'\bPRJ[\s_-]?([A-Z0-9-]{3,})\b'
        match = re.search(pattern2, query, re.IGNORECASE)
        if match:
            return f"PRJ-{match.group(1)}"
        
        # Pattern 3: Numbers that might be project IDs (4+ digits)
        pattern3 = r'\b([0-9]{4,})\b'
        match = re.search(pattern3, query)
        if match:
            return match.group(1)
        
        # Pattern 4: Alphanumeric codes (e.g., ABC123, XYZ-456)
        pattern4 = r'\b([A-Z]{2,}[0-9]{2,}|[A-Z]{2,}[\s_-]?[0-9]{2,})\b'
        match = re.search(pattern4, query)
        if match:
            return match.group(1).replace(" ", "-").replace("_", "-")
        
        # If LLM is available, use it for extraction
        if self.llm:
            try:
                extraction_prompt = f"""Extract the project ID or project identifier from the following query.
If no clear project ID is mentioned, return "NONE".

Query: {query}

Extract only the project ID/identifier. Return just the identifier, nothing else.
Examples:
- "What is the progress of Project ABC123?" -> ABC123
- "How is PRJ-456 doing?" -> PRJ-456
- "Status of project 7890" -> 7890
- "What's the completion rate?" -> NONE

Project ID:"""
                
                response = await self.llm.ainvoke(extraction_prompt)
                project_id = response.content.strip() if hasattr(response, "content") else str(response).strip()
                
                if project_id.upper() != "NONE" and project_id:
                    return project_id
            except Exception as e:
                logger.warning(f"LLM extraction failed: {e}, falling back to empty string")
        
        return ""
    
    async def _calculate_completion(self, query: str) -> float:
        """Calculate completion percentage from query/data.
        
        This method uses document retrieval to find relevant project documents
        and analyzes them to calculate completion percentage.
        
        Args:
            query: User query or data source
            
        Returns:
            Completion percentage (0.0 to 1.0, where 1.0 = 100%)
        """
        if not query:
            return 0.0
        
        try:
            # Use retrieval agent to find relevant documents
            if self.retrieval_agent:
                # Search for project-related documents
                search_query = f"{query} progress completion percentage status"
                retrieved_docs = await self.retrieval_agent.retrieve(
                    query=search_query,
                    top_k=5,
                    retrieval_type="hybrid"
                )
                
                if retrieved_docs:
                    # Analyze retrieved documents for completion information
                    completion = await self._extract_completion_from_docs(retrieved_docs, query)
                    if completion > 0:
                        return completion
            
            # Fallback: Use LLM to analyze query for completion hints
            if self.llm:
                analysis_prompt = f"""Analyze the following query about project progress and estimate the completion percentage.
If the query mentions specific completion percentages, extract them.
If the query describes progress in words (e.g., "almost done", "halfway", "just started"), estimate a percentage.

Query: {query}

Respond with ONLY a number between 0 and 100 representing the completion percentage.
If you cannot determine a percentage, return 0.

Completion percentage:"""
                
                response = await self.llm.ainvoke(analysis_prompt)
                completion_text = response.content.strip() if hasattr(response, "content") else str(response).strip()
                
                # Extract number from response
                numbers = re.findall(r'\d+\.?\d*', completion_text)
                if numbers:
                    completion = float(numbers[0])
                    # Normalize to 0-1 range if it's 0-100
                    if completion > 1.0:
                        completion = completion / 100.0
                    return max(0.0, min(1.0, completion))
        
        except Exception as e:
            logger.warning(f"Error calculating completion: {e}")
        
        return 0.0
    
    async def _extract_completion_from_docs(self, documents: list, query: str) -> float:
        """Extract completion percentage from retrieved documents.
        
        Args:
            documents: List of retrieved documents
            query: Original query for context
            
        Returns:
            Completion percentage (0.0 to 1.0)
        """
        if not documents:
            return 0.0
        
        # Combine document content
        combined_content = "\n\n".join([
            doc.get("page_content", "") if isinstance(doc, dict) 
            else (doc.page_content if hasattr(doc, "page_content") else str(doc))
            for doc in documents[:3]  # Use top 3 documents
        ])
        
        if not combined_content:
            return 0.0
        
        # Use LLM to extract completion percentage from documents
        if self.llm:
            try:
                extraction_prompt = f"""Analyze the following project documents and extract the completion percentage.

Documents:
{combined_content}

Query: {query}

Look for:
- Percentage values (e.g., "75%", "0.75", "75 percent")
- Progress indicators (e.g., "3 out of 4 tasks completed")
- Status descriptions that imply completion

Respond with ONLY a number between 0 and 100 representing the completion percentage.
If you cannot find a completion percentage, return 0.

Completion percentage:"""
                
                response = await self.llm.ainvoke(extraction_prompt)
                completion_text = response.content.strip() if hasattr(response, "content") else str(response).strip()
                
                # Extract number from response
                numbers = re.findall(r'\d+\.?\d*', completion_text)
                if numbers:
                    completion = float(numbers[0])
                    # Normalize to 0-1 range if it's 0-100
                    if completion > 1.0:
                        completion = completion / 100.0
                    return max(0.0, min(1.0, completion))
            except Exception as e:
                logger.warning(f"Error extracting completion from docs: {e}")
        
        # Fallback: Simple regex search for percentages
        percentage_pattern = r'(\d+\.?\d*)\s*%'
        matches = re.findall(percentage_pattern, combined_content)
        if matches:
            # Use the first percentage found
            completion = float(matches[0]) / 100.0
            return max(0.0, min(1.0, completion))
        
        return 0.0

