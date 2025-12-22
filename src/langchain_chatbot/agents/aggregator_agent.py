"""Aggregator Agent - Coordinates Multi-Agent RAG workflow."""

import asyncio
import logging
from typing import Dict, Any, List
from langchain_core.language_models import BaseChatModel
from langchain_core.documents import Document

logger = logging.getLogger(__name__)


class AggregatorAgent:
    """Aggregator Agent coordinates the Multi-Agent RAG workflow.
    
    Responsibilities:
    - Manages Memory (Short-term + Long-term)
    - Performs Planning (ReACT: CoT)
    - Coordinates Sub-Agents
    - Aggregates Results
    - Generates Final Answer
    """
    
    def __init__(
        self,
        llm: BaseChatModel,
        memory_manager: Any,
        planning_agent: Any,
        local_data_agent: Any,
        search_agent: Any,
        cloud_agent: Any
    ):
        """Initialize Aggregator Agent.
        
        Args:
            llm: Language model
            memory_manager: Memory manager instance
            planning_agent: Planning agent instance
            local_data_agent: Local data agent instance
            search_agent: Search agent instance
            cloud_agent: Cloud agent instance
        """
        self.llm = llm
        self.memory_manager = memory_manager
        self.planning_agent = planning_agent
        self.local_data_agent = local_data_agent
        self.search_agent = search_agent
        self.cloud_agent = cloud_agent
    
    async def process_query(self, query: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process a query through the Multi-Agent RAG workflow.
        
        Args:
            query: User query
            state: Current workflow state
            
        Returns:
            Updated state with results
        """
        logger.info(f"Aggregator Agent processing query: {query[:100]}...")
        
        # 1. Update short-term memory
        self.memory_manager.add_interaction("user", query)
        
        # 2. Get memory context
        context = self.memory_manager.get_context(query=query)
        state["short_term_memory"] = context["short_term"]
        if context.get("long_term_facts"):
            state["long_term_memory"] = {"facts": context["long_term_facts"]}
        
        # 3. Planning (ReACT: CoT)
        logger.info("Starting planning phase...")
        plan = await self.planning_agent.plan(query, context)
        state["planning_steps"] = plan.get("planning_steps", [])
        state["execution_plan"] = plan.get("execution_plan", {})
        
        logger.info(f"Planning completed: {len(state['planning_steps'])} steps")
        logger.info(f"Execution plan: {state['execution_plan']}")
        
        # 4. Execute sub-agents (parallel or sequential)
        execution_plan = state["execution_plan"]
        parallel = execution_plan.get("parallel_execution", False)
        
        logger.info(f"Executing agents in {'parallel' if parallel else 'sequential'} mode")
        
        if parallel:
            # Run agents in parallel
            tasks = []
            task_map = {}  # Track which task corresponds to which agent
            
            if execution_plan.get("agent1_tasks"):
                task = execution_plan["agent1_tasks"][0]
                tasks.append(self._run_agent1(task))
                task_map["agent1"] = len(tasks) - 1
            
            if execution_plan.get("agent2_tasks"):
                task = execution_plan["agent2_tasks"][0]
                tasks.append(self._run_agent2(task))
                task_map["agent2"] = len(tasks) - 1
            
            if execution_plan.get("agent3_tasks"):
                task = execution_plan["agent3_tasks"][0]
                tasks.append(self._run_agent3(task))
                task_map["agent3"] = len(tasks) - 1
            
            if tasks:
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Process results
                if "agent1" in task_map:
                    idx = task_map["agent1"]
                    state["agent1_results"] = results[idx] if not isinstance(results[idx], Exception) else []
                    if isinstance(results[idx], Exception):
                        logger.error(f"Agent 1 error: {results[idx]}")
                
                if "agent2" in task_map:
                    idx = task_map["agent2"]
                    state["agent2_results"] = results[idx] if not isinstance(results[idx], Exception) else []
                    if isinstance(results[idx], Exception):
                        logger.error(f"Agent 2 error: {results[idx]}")
                
                if "agent3" in task_map:
                    idx = task_map["agent3"]
                    state["agent3_results"] = results[idx] if not isinstance(results[idx], Exception) else []
                    if isinstance(results[idx], Exception):
                        logger.error(f"Agent 3 error: {results[idx]}")
        else:
            # Run agents sequentially based on priority
            priority = execution_plan.get("priority", "agent1,agent2,agent3").split(",")
            
            for agent_name in priority:
                agent_name = agent_name.strip()
                if agent_name == "agent1" and execution_plan.get("agent1_tasks"):
                    task = execution_plan["agent1_tasks"][0]
                    state["agent1_results"] = await self._run_agent1(task)
                    logger.info(f"Agent 1 completed: {len(state['agent1_results'])} documents")
                
                elif agent_name == "agent2" and execution_plan.get("agent2_tasks"):
                    task = execution_plan["agent2_tasks"][0]
                    state["agent2_results"] = await self._run_agent2(task)
                    logger.info(f"Agent 2 completed: {len(state['agent2_results'])} documents")
                
                elif agent_name == "agent3" and execution_plan.get("agent3_tasks"):
                    task = execution_plan["agent3_tasks"][0]
                    state["agent3_results"] = await self._run_agent3(task)
                    logger.info(f"Agent 3 completed: {len(state['agent3_results'])} documents")
        
        # 5. Aggregate results
        all_results: List[Document] = []
        if state.get("agent1_results"):
            all_results.extend(state["agent1_results"])
        if state.get("agent2_results"):
            all_results.extend(state["agent2_results"])
        if state.get("agent3_results"):
            all_results.extend(state["agent3_results"])
        
        state["aggregated_results"] = all_results
        
        # 6. Generate feedback
        state["agent_feedback"] = {
            "agent1_count": len(state.get("agent1_results", [])),
            "agent2_count": len(state.get("agent2_results", [])),
            "agent3_count": len(state.get("agent3_results", [])),
            "total_results": len(all_results),
            "execution_mode": "parallel" if parallel else "sequential"
        }
        
        logger.info(f"Aggregation completed: {len(all_results)} total documents")
        logger.info(f"Agent feedback: {state['agent_feedback']}")
        
        return state
    
    async def _run_agent1(self, task: str) -> List[Document]:
        """Run Local Data Agent.
        
        Args:
            task: Task description
            
        Returns:
            List of documents
        """
        return await self.local_data_agent.process(task)
    
    async def _run_agent2(self, task: str) -> List[Document]:
        """Run Search Agent.
        
        Args:
            task: Task description
            
        Returns:
            List of documents
        """
        return await self.search_agent.process(task)
    
    async def _run_agent3(self, task: str) -> List[Document]:
        """Run Cloud Agent.
        
        Args:
            task: Task description
            
        Returns:
            List of documents
        """
        return await self.cloud_agent.process(task)



