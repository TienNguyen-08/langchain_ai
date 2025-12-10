"""RouterNode - Determines user intent and routes to appropriate nodes."""

import re
from typing import Any, Dict
from urllib.parse import urlparse

from typing_extensions import TypedDict
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage

from .node_prompts import ROUTER_INTENT_CLASSIFIER_PROMPT


class RouterState(TypedDict):
    """State for Router Node."""
    messages: list[BaseMessage]
    intent: str
    next_node: str
    metadata: Dict[str, Any]


class RouterNode:
    """RouterNode determines user intent and routes to appropriate nodes.
    
    Responsibilities:
    - Determine user intent: document query, progress query, file upload, etc.
    - Route to appropriate processing node
    """
    
    def __init__(self, llm: BaseChatModel):
        """Initialize Router Node.
        
        Args:
            llm: Language model for intent classification
        """
        self.llm = llm
    
    async def __call__(self, state: RouterState) -> RouterState:
        """Process state and determine routing.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with intent and next_node
        """
        # Extract last user message
        last_message = state["messages"][-1] if state["messages"] else None
        
        if not last_message:
            state["intent"] = "unknown"
            state["next_node"] = "answer_node"
            return state
        
        # Check for URL first (before file upload)
        url = self._extract_url_from_message(last_message)
        if url:
            state["intent"] = "url_processing"
            state["next_node"] = "url_processing_node"
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["url"] = url
            return state
        
        # Check for file attachments
        if isinstance(last_message, dict):
            # Check for file attachments in message
            if "attachments" in last_message and last_message["attachments"]:
                state["intent"] = "file_upload"
                state["next_node"] = "file_upload_node"
                return state
            # Check for file_path in message
            if "file_path" in last_message and last_message["file_path"]:
                state["intent"] = "file_upload"
                state["next_node"] = "file_upload_node"
                return state
            # Check content for file info
            content = last_message.get("content", "")
            if isinstance(content, list):
                # Check if content list contains file info
                for item in content:
                    if isinstance(item, dict) and (item.get("path") or item.get("file_path") or item.get("type") == "file"):
                        state["intent"] = "file_upload"
                        state["next_node"] = "file_upload_node"
                        return state
            # Handle LangGraph Studio format: {'type': 'text', 'text': '...'}
            if not content or content == "":
                content = last_message.get("text") or last_message.get("content", str(last_message))
        elif hasattr(last_message, "content"):
            content = last_message.content
            # Check if content is a list with file info
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and (item.get("path") or item.get("file_path") or item.get("type") == "file"):
                        state["intent"] = "file_upload"
                        state["next_node"] = "file_upload_node"
                        return state
        else:
            content = str(last_message)
        
        # Handle content that might be a list or other types
        if isinstance(content, list):
            # If content is a list, join all string elements or convert to string
            message_content = " ".join(str(item) for item in content if item)
        elif isinstance(content, str):
            message_content = content
        else:
            message_content = str(content)
        
        # Classify intent
        intent = await self._classify_intent(message_content)
        state["intent"] = intent
        state["next_node"] = self._get_next_node(intent)
        
        return state
    
    async def _classify_intent(self, message_content: str) -> str:
        """Classify user intent from message content using LLM.
        
        Args:
            message_content: User message content (should be a string)
            
        Returns:
            Classified intent type
        """
        from langchain_core.messages import HumanMessage, SystemMessage
        
        # Ensure message_content is a string
        if not isinstance(message_content, str):
            if isinstance(message_content, list):
                message_content = " ".join(str(item) for item in message_content if item)
            else:
                message_content = str(message_content)
        
        # Intent types (must match what the router and graph expect)
        intent_types = [
            "document_query",  # Questions about documents/content
            "progress_query",  # Questions about project progress
            "file_upload",     # User wants to upload a file
            "url_processing", # User wants to learn from a URL
            "index_folder",    # User wants to index a folder
            "complex_query",   # Complex queries requiring multi-step reasoning
            "general_query"    # General questions
        ]
        
        # LLM-based classification using shared node prompt
        system_prompt = ROUTER_INTENT_CLASSIFIER_PROMPT

        user_prompt = f"Classify this user message: {message_content}"
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            response = await self.llm.ainvoke(messages)
            intent = response.content if hasattr(response, "content") else str(response)
            intent = intent.strip().lower()
            
            # Validate intent
            if intent in intent_types:
                return intent
            
            # Fallback to keyword-based if LLM returns invalid intent
            message_lower = message_content.lower()
            if any(keyword in message_lower for keyword in ["index folder", "index documents", "load folder"]):
                return "index_folder"
            elif any(keyword in message_lower for keyword in ["learn from", "fetch", "read from", "load from url", "get from url"]) or self._extract_url_from_text(message_content):
                return "url_processing"
            elif any(keyword in message_lower for keyword in ["upload", "file", "document"]) and "folder" not in message_lower:
                return "file_upload"
            elif any(keyword in message_lower for keyword in ["progress", "status", "timeline", "gantt"]):
                return "progress_query"
            elif any(keyword in message_lower for keyword in ["compare", "analyze", "evaluate", "complex", "multiple", "several", "different"]):
                return "complex_query"
            elif any(keyword in message_lower for keyword in ["what", "how", "when", "where", "why", "tell me", "find", "search"]):
                return "document_query"
            else:
                return "document_query"  # Default
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"LLM intent classification failed, using keyword-based: {e}")
            
            # Fallback to keyword-based classification
            message_lower = message_content.lower()
            if any(keyword in message_lower for keyword in ["index folder", "index documents", "load folder"]):
                return "index_folder"
            elif any(keyword in message_lower for keyword in ["learn from", "fetch", "read from", "load from url", "get from url"]) or self._extract_url_from_text(message_content):
                return "url_processing"
            elif any(keyword in message_lower for keyword in ["upload", "file", "document"]) and "folder" not in message_lower:
                return "file_upload"
            elif any(keyword in message_lower for keyword in ["progress", "status", "timeline", "gantt"]):
                return "progress_query"
            elif any(keyword in message_lower for keyword in ["compare", "analyze", "evaluate", "complex", "multiple", "several", "different"]):
                return "complex_query"
            else:
                return "document_query"
    
    def _get_next_node(self, intent: str) -> str:
        """Get next node based on intent.
        
        Args:
            intent: Classified intent
            
        Returns:
            Next node name
        """
        routing_map = {
            "file_upload": "file_upload_node",
            "url_processing": "url_processing_node",
            "index_folder": "answer_node",  # Handle indexing in answer node
            "document_query": "retrieval_node",
            "complex_query": "react_agent_node",  # Use ReAct agent for complex queries
            "progress_query": "progress_node",
            "document_processing": "document_parsing_node",
            "unknown": "answer_node",
        }
        
        return routing_map.get(intent, "answer_node")
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid.
        
        Args:
            url: URL string to validate
            
        Returns:
            True if URL is valid
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def _extract_url_from_text(self, text: str) -> str:
        """Extract URL from text message.
        
        Args:
            text: Text that may contain URL
            
        Returns:
            Extracted URL or empty string
        """
        # Common URL patterns
        url_patterns = [
            r'https?://[^\s<>"{}|\\^`\[\]]+',  # Standard HTTP/HTTPS URLs
            r'www\.[^\s<>"{}|\\^`\[\]]+',     # www. URLs
        ]
        
        for pattern in url_patterns:
            matches = re.findall(pattern, text)
            if matches:
                url = matches[0]
                # Add https:// if missing
                if url.startswith('www.'):
                    url = 'https://' + url
                if self._is_valid_url(url):
                    return url
        
        return ""
    
    def _extract_url_from_message(self, message: Any) -> str:
        """Extract URL from message.
        
        Args:
            message: Message object or dict
            
        Returns:
            Extracted URL or empty string
        """
        if isinstance(message, dict):
            # Check for url in message (direct field)
            if "url" in message and message["url"]:
                url = str(message["url"]).strip()
                if self._is_valid_url(url):
                    return url
            
            # Check content for URL
            content = message.get("content", "")
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "url":
                        url = item.get("url") or item.get("text", "")
                        if url:
                            url = str(url).strip()
                            if self._is_valid_url(url):
                                return url
                    elif isinstance(item, str):
                        extracted = self._extract_url_from_text(item)
                        if extracted:
                            return extracted
            
            # Extract URL from text content
            text = message.get("text") or message.get("content", "")
            if isinstance(text, str):
                return self._extract_url_from_text(text)
        
        elif hasattr(message, "content"):
            content = message.content
            if isinstance(content, str):
                return self._extract_url_from_text(content)
            elif isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "url":
                        url = item.get("url") or item.get("text", "")
                        if url:
                            url = str(url).strip()
                            if self._is_valid_url(url):
                                return url
                    elif isinstance(item, str):
                        extracted = self._extract_url_from_text(item)
                        if extracted:
                            return extracted
        
        return ""

