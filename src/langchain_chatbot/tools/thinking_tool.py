"""Thinking Tool - Allows LLM to reason and plan before generating answers.

This tool implements the "Plan" pattern from deep agents architecture,
allowing the LLM to think through problems before providing answers.
"""

import logging
from typing import Any, Dict, Optional
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class ThinkingInput(BaseModel):
    """Input schema for Thinking Tool."""
    reflection: str = Field(
        description=(
            "Your detailed reflection and reasoning process structured as:\n"
            "1. Question Analysis: Restate the user's question in one sentence focusing on the main objective and any constraints.\n"
            "2. Available Information: List concrete facts or context items provided (documents, dates, entities, numeric values).\n"
            "3. Information Gaps: List specific missing facts needed to answer fully (each as a short, requestable item).\n"
            "4. Answer Structure: Provide an exact template for the final answer with headings.\n"
            "5. Key Considerations: Short bullets of important constraints or nuances.\n"
            "6. Answer Strategy: Exact sequence of actions to perform (search documents, extract quotes, check conflicts, draft answer)."
        )
    )


class ThinkingTool(BaseTool):
    """Tool for strategic thinking and reasoning before generating answers.
    
    This tool allows the LLM to:
    - Analyze the question and available context
    - Plan the answer structure
    - Identify gaps in information
    - Reason through complex problems
    - Make strategic decisions about how to answer
    
    Following the deep agents pattern, this creates a deliberate pause
    for quality decision-making before generating the final answer.
    """
    
    name: str = "think"
    description: str = (
        "Tool for strategic reflection and reasoning before generating answers.\n\n"
        "Use this tool to structure your thinking process:\n"
        "1. Question Analysis: Restate the question focusing on main objective and constraints\n"
        "2. Available Information: List concrete facts (documents, dates, entities, numeric values)\n"
        "3. Information Gaps: List specific missing facts needed to answer fully\n"
        "4. Answer Structure: Design exact template with required headings\n"
        "5. Key Considerations: Note important constraints, edge cases, and nuances\n"
        "6. Answer Strategy: Create actionable step-by-step plan for generating the answer\n\n"
        "This helps ensure high-quality, well-reasoned answers with proper structure.\n\n"
        "When to use:\n"
        "- Before generating complex answers\n"
        "- When you need to reason through multiple pieces of information\n"
        "- When the question requires careful analysis and structured response\n"
        "- When you want to ensure your answer is comprehensive and follows a clear template"
    )
    args_schema: type[BaseModel] = ThinkingInput
    
    def __init__(self, **kwargs):
        """Initialize Thinking Tool."""
        super().__init__(**kwargs)
        self._thinking_history: list[Dict[str, Any]] = []
    
    def _run(
        self,
        reflection: str,
        **kwargs: Any
    ) -> str:
        """Execute thinking/reasoning process.
        
        Args:
            reflection: Detailed reflection and reasoning
            
        Returns:
            Confirmation that thinking was recorded
        """
        # Store thinking in history
        thinking_entry = {
            "reflection": reflection,
            "timestamp": self._get_timestamp()
        }
        self._thinking_history.append(thinking_entry)
        
        logger.info(f"Thinking recorded: {reflection[:100]}...")
        
        return f"Thinking recorded. Reflection: {reflection[:200]}..."
    
    async def _arun(
        self,
        reflection: str,
        **kwargs: Any
    ) -> str:
        """Execute thinking/reasoning process asynchronously.
        
        Args:
            reflection: Detailed reflection and reasoning
            
        Returns:
            Confirmation that thinking was recorded
        """
        return self._run(reflection, **kwargs)
    
    def _get_timestamp(self) -> str:
        """Get current timestamp.
        
        Returns:
            Timestamp string
        """
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_thinking_history(self) -> list[Dict[str, Any]]:
        """Get history of thinking processes.
        
        Returns:
            List of thinking entries
        """
        return self._thinking_history.copy()
    
    def clear_history(self):
        """Clear thinking history."""
        self._thinking_history = []


async def apply_thinking_before_answer(
    llm: Any,
    query: str,
    context: Optional[str] = None,
    retrieved_docs: Optional[list] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Apply thinking process before generating answer.
    
    This function uses the LLM to think through the problem before
    generating the final answer, following the deep agents pattern.
    
    Args:
        llm: Language model
        query: User query
        context: Additional context
        retrieved_docs: Retrieved documents
        metadata: Additional metadata
        
    Returns:
        Dictionary with thinking result and reasoning
    """
    from langchain_core.messages import HumanMessage, SystemMessage
    
    # Build detailed context summary with concrete facts
    context_summary = ""
    doc_details = []
    
    if retrieved_docs:
        context_summary = f"Retrieved {len(retrieved_docs)} relevant document(s)."
        for i, doc in enumerate(retrieved_docs, 1):
            doc_metadata = doc.metadata if hasattr(doc, 'metadata') else {}
            doc_name = doc_metadata.get('source', doc_metadata.get('file_path', f'Document {i}'))
            doc_type = doc_metadata.get('type', 'unknown')
            doc_section = doc_metadata.get('section', '')
            
            # Extract key entities and values from content
            content_preview = doc.page_content[:300] if hasattr(doc, 'page_content') else str(doc)[:300]
            
            doc_info = f"  - {doc_name}"
            if doc_type != 'unknown':
                doc_info += f" (type: {doc_type})"
            if doc_section:
                doc_info += f" [section: {doc_section}]"
            if content_preview:
                doc_info += f"\n    Preview: {content_preview[:200]}..."
            
            doc_details.append(doc_info)
        
        if doc_details:
            context_summary += "\n" + "\n".join(doc_details)
    
    if context:
        context_summary += f"\nAdditional context: {context}"
    
    if metadata:
        metadata_items = []
        for key, value in metadata.items():
            if key not in ['thinking']:  # Exclude thinking from metadata summary
                metadata_items.append(f"  - {key}: {value}")
        if metadata_items:
            context_summary += "\nMetadata:\n" + "\n".join(metadata_items)
    
    from datetime import datetime
    # Format date in a cross-platform compatible way
    today = datetime.now()
    day = today.day
    today_str = today.strftime(f"%a %b {day}, %Y")
    
    # Optimized thinking prompt with structured sections
    thinking_prompt = f"""You are about to answer a user's question. Before generating your answer, analyze the problem systematically using the structure below.

Today's date is {today_str}.

User Question: {query}

Available Information:
{context_summary if context_summary else "No additional context provided."}

Analyze the following sections:

1. Question Analysis (short)
   Restate the user's question in one sentence focusing on the main objective and any constraints.

2. Available Information (summary)
   List the concrete facts or context items provided (documents, dates, entities, numeric values).
   Example format: "Context includes: Project Plan v2 (sections A–C), budget spreadsheet (line items 1–5), conversation history referencing 'safety audit'."

3. Information Gaps (explicit requests)
   List specific missing facts needed to answer fully (each as a short, requestable item).
   Example format: "Missing: latest Gantt update, approved risk register, or clarification whether the deadline is contract or internal."

4. Answer Structure (template)
   Provide an exact template for the final answer (headings to include):
   - Direct answer / verdict (1 line)
   - Key evidence (document names and sections)
   - What is unknown / assumptions avoided
   - Recommended next steps
   - 1–3 follow-up questions (drawn from the context)

5. Key Considerations / Edge Cases
   Short bullets of important constraints or nuances the answer must respect (e.g., data privacy, conflicting sources, whether to infer or not).

6. Answer Strategy (actionable plan for the assistant)
   Exact sequence of actions the assistant should perform (no internal rationale):
   - Search provided documents for specific keywords / sections
   - Extract supporting quotes/paraphrases with file/section citations
   - Check for conflicts across sources
   - Draft final answer using the template above
   - End with 1–3 follow-up questions that reference only items present in context

Provide your thinking process following this exact structure."""

    try:
        messages = [
            SystemMessage(
                content=(
                    "You are a strategic thinking assistant that analyzes questions before generating answers. "
                    "Your thinking is an internal planning step and MUST NOT be shown to the user. "
                    "Your role is to:\n"
                    "- Analyze the question's core objective and constraints\n"
                    "- Catalog available information with concrete details (documents, dates, entities, values)\n"
                    "- Identify specific information gaps as requestable items\n"
                    "- Design an exact answer template with required headings\n"
                    "- Note key constraints, edge cases, and considerations\n"
                    "- Create an actionable step-by-step plan for generating the answer\n\n"
                    "Do NOT draft the final answer here. Focus on structured analysis and planning only."
                )
            ),
            HumanMessage(content=thinking_prompt)
        ]
        
        response = await llm.ainvoke(messages)
        thinking_result = response.content if hasattr(response, "content") else str(response)
        
        return {
            "thinking": thinking_result,
            "has_thinking": True
        }
        
    except Exception as e:
        logger.warning(f"Error in thinking process: {e}")
        return {
            "thinking": "",
            "has_thinking": False,
            "error": str(e)
        }


