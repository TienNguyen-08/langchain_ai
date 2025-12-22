"""Local Data Agent - Agent 1: Searches local documents and VectorDB."""

import logging
from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel

logger = logging.getLogger(__name__)


class LocalDataAgent:
    """Agent 1: Local Data Agent.
    
    Responsibilities:
    - Search local VectorDB
    - Search local file system
    - Access local document indexer
    """
    
    def __init__(
        self,
        llm: BaseChatModel,
        retrieval_agent: Any,
        document_indexer: Any = None
    ):
        """Initialize Local Data Agent.
        
        Args:
            llm: Language model
            retrieval_agent: Retrieval agent for VectorDB search
            document_indexer: Document indexer for folder-based search
        """
        self.llm = llm
        self.retrieval_agent = retrieval_agent
        self.document_indexer = document_indexer
    
    async def process(self, task: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """Process a task and return relevant documents.
        
        Args:
            task: Task description or query
            metadata: Additional metadata
            
        Returns:
            List of relevant documents
        """
        try:
            logger.info(f"Local Data Agent processing task: {task[:100]}...")
            
            # Use retrieval agent to search local data
            documents = await self.retrieval_agent.retrieve(
                query=task,
                retrieval_type="hybrid",
                top_k=5
            )
            
            logger.info(f"Local Data Agent found {len(documents)} documents")
            return documents
            
        except Exception as e:
            logger.error(f"Error in Local Data Agent: {e}", exc_info=True)
            return []



