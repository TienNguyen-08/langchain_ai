"""Project Manager Agent - Progress analysis and reporting."""

import re
import logging
from typing import Any, Dict, List, Optional
from langchain_core.language_models import BaseChatModel
from datetime import datetime

logger = logging.getLogger(__name__)


class ProjectManagerAgent:
    """Project Manager Agent handles project progress analysis.
    
    Responsibilities:
    - Analyze progress
    - Read timeline/Gantt charts
    - Compare baseline vs actual
    - Generate progress reports
    """
    
    def __init__(
        self,
        llm: BaseChatModel,
        project_tool: Any = None,
        retrieval_agent: Any = None,
        python_tool: Any = None
    ):
        """Initialize Project Manager Agent.
        
        Args:
            llm: Language model for analysis
            project_tool: Tool for project data access
            retrieval_agent: Agent for document retrieval
            python_tool: Tool for data processing
        """
        self.llm = llm
        self.project_tool = project_tool
        self.retrieval_agent = retrieval_agent
        self.python_tool = python_tool
    
    async def analyze_progress(
        self,
        project_id: str,
        date_range: Optional[Dict[str, datetime]] = None
    ) -> Dict[str, Any]:
        """Analyze project progress.
        
        Args:
            project_id: Project identifier
            date_range: Optional date range for analysis
            
        Returns:
            Progress analysis results
        """
        result = {
            "project_id": project_id,
            "overall_completion": 0.0,
            "tasks_completed": 0,
            "tasks_total": 0,
            "delays": [],
            "baseline_vs_actual": {},
            "status": "unknown",
            "last_updated": datetime.now().isoformat()
        }
        
        try:
            # Use project tool if available
            if self.project_tool:
                tool_result = await self.project_tool._arun(
                    operation="analyze",
                    project_id=project_id,
                    options={"date_range": date_range} if date_range else None
                )
                if tool_result.get("success"):
                    result.update({
                        "overall_completion": tool_result.get("overall_completion", 0.0),
                        "tasks_completed": tool_result.get("tasks_completed", 0),
                        "tasks_total": tool_result.get("tasks_total", 0),
                        "delays": tool_result.get("delays", []),
                        "metrics": tool_result.get("metrics", {})
                    })
                    return result
            
            # Use retrieval agent to find project documents
            if self.retrieval_agent:
                search_query = f"project {project_id} progress status completion tasks"
                documents = await self.retrieval_agent.retrieve(
                    query=search_query,
                    top_k=10,
                    retrieval_type="hybrid"
                )
                
                if documents:
                    # Analyze documents for progress information
                    analysis = await self._analyze_documents_for_progress(
                        documents, project_id
                    )
                    result.update(analysis)
                    return result
            
            # Fallback: Use LLM to estimate progress based on project ID
            if self.llm:
                estimation = await self._estimate_progress_with_llm(project_id)
                result.update(estimation)
        
        except Exception as e:
            logger.error(f"Error analyzing progress for project {project_id}: {e}", exc_info=True)
            result["error"] = str(e)
        
        return result
    
    async def _analyze_documents_for_progress(
        self,
        documents: List[Any],
        project_id: str
    ) -> Dict[str, Any]:
        """Analyze retrieved documents to extract progress information.
        
        Args:
            documents: List of retrieved documents
            project_id: Project identifier
            
        Returns:
            Progress analysis from documents
        """
        # Combine document content
        combined_content = "\n\n".join([
            doc.get("page_content", "") if isinstance(doc, dict) 
            else (doc.page_content if hasattr(doc, "page_content") else str(doc))
            for doc in documents[:5]  # Use top 5 documents
        ])
        
        if not combined_content:
            return {
                "overall_completion": 0.0,
                "tasks_completed": 0,
                "tasks_total": 0,
                "delays": []
            }
        
        # Use LLM to extract progress information
        if self.llm:
            try:
                analysis_prompt = f"""Analyze the following project documents for project {project_id} and extract progress information.

Documents:
{combined_content}

Extract the following information:
1. Overall completion percentage (0-100)
2. Number of tasks completed
3. Total number of tasks
4. Any delays or issues mentioned
5. Project status (e.g., "on track", "delayed", "at risk")

Respond in JSON format:
{{
    "overall_completion": <number 0-100>,
    "tasks_completed": <number>,
    "tasks_total": <number>,
    "delays": [<list of delay descriptions>],
    "status": "<status string>",
    "notes": "<any additional notes>"
}}"""
                
                response = await self.llm.ainvoke(analysis_prompt)
                response_text = response.content.strip() if hasattr(response, "content") else str(response).strip()
                
                # Try to parse JSON from response
                import json
                # Extract JSON from response (might be wrapped in markdown code blocks)
                json_match = re.search(r'\{[^{}]*\}', response_text, re.DOTALL)
                if json_match:
                    try:
                        analysis = json.loads(json_match.group(0))
                        # Normalize completion to 0-1 range
                        if "overall_completion" in analysis:
                            completion = analysis["overall_completion"]
                            if completion > 1.0:
                                analysis["overall_completion"] = completion / 100.0
                        return analysis
                    except json.JSONDecodeError:
                        logger.warning("Failed to parse JSON from LLM response")
            except Exception as e:
                logger.warning(f"Error in LLM analysis: {e}")
        
        # Fallback: Simple regex extraction
        completion = self._extract_completion_regex(combined_content)
        tasks_info = self._extract_tasks_regex(combined_content)
        
        return {
            "overall_completion": completion,
            "tasks_completed": tasks_info.get("completed", 0),
            "tasks_total": tasks_info.get("total", 0),
            "delays": [],
            "status": "analyzed"
        }
    
    def _extract_completion_regex(self, text: str) -> float:
        """Extract completion percentage using regex.
        
        Args:
            text: Text to search
            
        Returns:
            Completion percentage (0.0 to 1.0)
        """
        # Look for percentage patterns
        patterns = [
            r'(\d+\.?\d*)\s*%',  # "75%", "75.5%"
            r'completion[:\s]+(\d+\.?\d*)',  # "completion: 75"
            r'(\d+\.?\d*)\s*percent',  # "75 percent"
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                completion = float(matches[0])
                if completion > 1.0:
                    completion = completion / 100.0
                return max(0.0, min(1.0, completion))
        
        return 0.0
    
    def _extract_tasks_regex(self, text: str) -> Dict[str, int]:
        """Extract task information using regex.
        
        Args:
            text: Text to search
            
        Returns:
            Dictionary with 'completed' and 'total' task counts
        """
        # Look for patterns like "3 of 5 tasks", "3/5 tasks", "3 completed out of 5"
        patterns = [
            r'(\d+)\s*(?:of|/|out of)\s*(\d+)\s*tasks?',
            r'(\d+)\s*completed.*?(\d+)\s*total',
            r'tasks?\s*completed[:\s]+(\d+).*?total[:\s]+(\d+)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                completed, total = matches[0]
                return {
                    "completed": int(completed),
                    "total": int(total)
                }
        
        return {"completed": 0, "total": 0}
    
    async def _estimate_progress_with_llm(self, project_id: str) -> Dict[str, Any]:
        """Use LLM to estimate progress when no documents are available.
        
        Args:
            project_id: Project identifier
            
        Returns:
            Estimated progress information
        """
        if not self.llm:
            return {"overall_completion": 0.0}
        
        try:
            prompt = f"""Based on the project ID "{project_id}", provide a reasonable estimate of project progress.
Since no specific project data is available, provide a conservative estimate.

Respond with a JSON object:
{{
    "overall_completion": <number 0-100>,
    "status": "<estimated status>",
    "note": "This is an estimate based on project ID only"
}}"""
            
            response = await self.llm.ainvoke(prompt)
            response_text = response.content.strip() if hasattr(response, "content") else str(response).strip()
            
            # Extract JSON
            import json
            json_match = re.search(r'\{[^{}]*\}', response_text, re.DOTALL)
            if json_match:
                try:
                    estimate = json.loads(json_match.group(0))
                    if "overall_completion" in estimate:
                        completion = estimate["overall_completion"]
                        if completion > 1.0:
                            estimate["overall_completion"] = completion / 100.0
                    return estimate
                except json.JSONDecodeError:
                    pass
        except Exception as e:
            logger.warning(f"Error in LLM estimation: {e}")
        
        return {"overall_completion": 0.0, "status": "unknown"}
    
    async def read_timeline(
        self,
        file_path: str,
        timeline_type: str = "gantt"
    ) -> Dict[str, Any]:
        """Read timeline/Gantt chart from file.
        
        Args:
            file_path: Path to timeline file (Excel, PDF, etc.)
            timeline_type: Type of timeline (gantt, milestone, etc.)
            
        Returns:
            Parsed timeline data
        """
        # TODO: Implement timeline reading
        # 1. Parse file (Excel, PDF, etc.)
        # 2. Extract timeline data
        # 3. Structure as timeline format
        
        timeline_data = {
            "file_path": file_path,
            "timeline_type": timeline_type,
            "tasks": [],
            "milestones": [],
            "dependencies": [],
        }
        
        return timeline_data
    
    async def compare_baseline_vs_actual(
        self,
        project_id: str,
        baseline_date: datetime,
        actual_date: datetime
    ) -> Dict[str, Any]:
        """Compare baseline schedule with actual progress.
        
        Args:
            project_id: Project identifier
            baseline_date: Baseline date for comparison
            actual_date: Actual date for comparison
            
        Returns:
            Comparison results with variances
        """
        # TODO: Implement baseline vs actual comparison
        # 1. Load baseline data
        # 2. Load actual data
        # 3. Calculate variances
        # 4. Identify critical path changes
        
        comparison = {
            "project_id": project_id,
            "baseline_date": baseline_date.isoformat(),
            "actual_date": actual_date.isoformat(),
            "schedule_variance": 0,
            "cost_variance": 0,
            "task_variances": [],
        }
        
        return comparison
    
    async def generate_progress_report(
        self,
        project_id: str,
        report_type: str = "summary",
        include_charts: bool = True
    ) -> Dict[str, Any]:
        """Generate progress report.
        
        Args:
            project_id: Project identifier
            report_type: Type of report (summary, detailed, executive)
            include_charts: Whether to include visualizations
            
        Returns:
            Generated report
        """
        # TODO: Implement report generation
        # 1. Gather progress data
        # 2. Analyze trends
        # 3. Generate narrative
        # 4. Create charts if requested
        
        report = {
            "project_id": project_id,
            "report_type": report_type,
            "generated_at": datetime.now().isoformat(),
            "summary": "",
            "details": {},
            "charts": [] if include_charts else None,
        }
        
        return report

