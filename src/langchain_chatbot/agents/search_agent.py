"""Search Agent - Agent 2: Searches external sources."""

import logging
from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel

logger = logging.getLogger(__name__)


class SearchAgent:
    """Agent 2: Search Agent.
    
    Responsibilities:
    - Search external search engines (Kagi, Google, etc.)
    - Fetch web content
    - Access real-time information
    """
    
    def __init__(self, llm: BaseChatModel, url_fetcher: Any = None):
        """Initialize Search Agent.
        
        Args:
            llm: Language model
            url_fetcher: URL fetcher tool for web content
        """
        self.llm = llm
        self.url_fetcher = url_fetcher
    
    async def process(self, task: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """Process a task and return search results.
        
        Args:
            task: Search query
            metadata: Additional metadata
            
        Returns:
            List of documents from search results
        """
        try:
            logger.info(f"Search Agent processing task: {task[:100]}...")
            
            # TODO: Integrate with search engine MCP server
            # For now, return empty list
            # In production: call Kagi Search API or Google Custom Search
            
            # Placeholder: use URL fetcher if available for web content
            if self.url_fetcher and metadata and metadata.get("urls"):
                # If URLs are provided in metadata, fetch them
                documents = []
                for url in metadata.get("urls", []):
                    try:
                        result = await self.url_fetcher._arun(
                            operation="fetch",
                            url=url
                        )
                        if result.get("success") and result.get("content"):
                            from langchain_core.documents import Document
                            documents.append(Document(
                                page_content=result["content"],
                                metadata={"source": url, "agent": "search_agent"}
                            ))
                    except Exception as e:
                        logger.warning(f"Failed to fetch URL {url}: {e}")
                
                if documents:
                    logger.info(f"Search Agent found {len(documents)} documents from URLs")
                    return documents
            
            # No search engine integration yet
            logger.info("Search Agent: No search engine integration available")
            return []
            
        except Exception as e:
            logger.error(f"Error in Search Agent: {e}", exc_info=True)
            return []



