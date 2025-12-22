"""Planning Agent - Chain of Thought Planning for Multi-Agent RAG."""

import json
import re
import logging
from typing import Dict, Any, List
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate

logger = logging.getLogger(__name__)


class PlanningAgent:
    """Planning Agent with Chain of Thought (CoT) reasoning.
    
    Responsibilities:
    - Analyze query complexity
    - Decompose into sub-tasks
    - Create execution plan
    - Coordinate with sub-agents
    """
    
    PLANNING_PROMPT = """You are a planning agent for a Multi-Agent RAG system.

Your task is to analyze the user query and create an execution plan.

Available Sub-Agents:
1. **Local Data Agent (Agent 1)**: Searches local documents, VectorDB, and file system
   - Use for: Internal documents, uploaded files, local knowledge base
2. **Search Agent (Agent 2)**: Searches external sources (web, search engines)
   - Use for: Real-time information, external knowledge, current events
3. **Cloud Agent (Agent 3)**: Accesses cloud storage (AWS, Azure, Google Drive)
   - Use for: Cloud-stored documents, remote files

Analyze the query and determine:
1. What information is needed?
2. Which agents should be involved?
3. What tasks should each agent perform?
4. Should agents run in parallel or sequentially?

User Query: {query}

Conversation Context: {context}

Provide your planning steps (Chain of Thought) and execution plan in JSON format:
{{
    "planning_steps": [
        "Step 1: Analyze the query to understand what information is needed",
        "Step 2: Determine which agents can provide this information",
        "Step 3: Create specific tasks for each agent"
    ],
    "execution_plan": {{
        "agent1_tasks": ["task description for local data agent"],
        "agent2_tasks": ["task description for search agent"],
        "agent3_tasks": ["task description for cloud agent"],
        "parallel_execution": true,
        "priority": "agent1,agent2"
    }}
}}

If an agent is not needed, use an empty list [] for its tasks.
"""
    
    def __init__(self, llm: BaseChatModel):
        """Initialize Planning Agent.
        
        Args:
            llm: Language model for planning
        """
        self.llm = llm
        self.prompt = ChatPromptTemplate.from_template(self.PLANNING_PROMPT)
    
    async def plan(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create execution plan for the query.
        
        Args:
            query: User query
            context: Conversation context from memory
            
        Returns:
            Planning result with steps and execution plan
        """
        context_str = ""
        if context:
            short_term = context.get("short_term", [])
            if short_term:
                context_str = "\n".join([
                    f"{entry.get('role', 'user')}: {entry.get('content', '')}"
                    for entry in short_term[-5:]  # Last 5 turns
                ])
        
        # Get planning from LLM
        try:
            chain = self.prompt | self.llm
            response = await chain.ainvoke({
                "query": query,
                "context": context_str or "No previous context"
            })
            
            # Parse response
            content = response.content if hasattr(response, "content") else str(response)
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                try:
                    plan = json.loads(json_match.group())
                    # Validate plan structure
                    if "planning_steps" in plan and "execution_plan" in plan:
                        logger.info(f"Planning completed: {len(plan.get('planning_steps', []))} steps")
                        return plan
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse JSON from planning response: {e}")
        except Exception as e:
            logger.error(f"Error in planning: {e}", exc_info=True)
        
        # Fallback: create default plan
        logger.info("Using fallback planning")
        return {
            "planning_steps": [
                f"Step 1: Analyze query: {query}",
                "Step 2: Determine which agents are needed",
                "Step 3: Create task assignments"
            ],
            "execution_plan": {
                "agent1_tasks": [query],  # Default: use query as task
                "agent2_tasks": [],
                "agent3_tasks": [],
                "parallel_execution": False,
                "priority": "agent1"
            }
        }



