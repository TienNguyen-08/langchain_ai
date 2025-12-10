"""Main entry point for LangChain Chatbot - AI Project Management Assistant."""

import asyncio
import os
from typing import Optional, Dict, List

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver

from .agents.supervisor_agent import SupervisorAgent, SupervisorState
from .nodes.router_node import RouterNode
from .nodes.file_upload_node import FileUploadNode
from .nodes.retrieval_node import RetrievalNode
from .nodes.progress_node import ProgressNode
from .nodes.answer_node import AnswerNode
from .tools.file_storage_tool import FileStorageTool


def get_llm(model_provider: str = "openai", model_name: Optional[str] = None):
    """Initialize language model based on provider.
    
    Args:
        model_provider: Provider name ('openai', 'anthropic', 'google')
        model_name: Optional model name override
        
    Returns:
        Initialized LLM instance
    """
    if model_provider.lower() == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        return ChatOpenAI(
            model=model_name or "gpt-4o-mini",
            temperature=0,
            api_key=api_key
        )
    elif model_provider.lower() == "anthropic":
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        return ChatAnthropic(
            model=model_name or "claude-3-5-sonnet-20241022",
            temperature=0,
            api_key=api_key
        )
    elif model_provider.lower() == "google":
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        # Default to gemini-2.5-flash (latest flash model)
        default_model = os.getenv("GOOGLE_MODEL", "gemini-2.5-flash")
        return ChatGoogleGenerativeAI(
            model=model_name or default_model,
            temperature=0,
            google_api_key=api_key
        )
    else:
        raise ValueError(f"Unknown model provider: {model_provider}")


class ChatbotApp:
    """Main chatbot application."""
    
    def __init__(
        self,
        model_provider: str = "google",
        model_name: Optional[str] = None,
        storage_path: str = "./storage",
        thread_id: Optional[str] = None
    ):
        """Initialize chatbot application.
        
        Args:
            model_provider: LLM provider ('openai', 'anthropic', 'google')
            model_name: Optional model name
            storage_path: Path for file storage
            thread_id: Optional thread ID for conversation continuity
        """
        # Initialize LLM
        self.llm = get_llm(model_provider, model_name)
        
        # Initialize tools
        self.file_storage_tool = FileStorageTool(storage_path=storage_path)
        
        # Initialize nodes
        self.router_node = RouterNode(self.llm)
        self.file_upload_node = FileUploadNode(
            file_storage_tool=self.file_storage_tool
        )
        self.retrieval_node = RetrievalNode()
        self.progress_node = ProgressNode()
        self.answer_node = AnswerNode(self.llm)
        
        # Initialize supervisor agent
        self.supervisor_agent = SupervisorAgent(self.llm)
        
        # Thread ID for conversation continuity
        self.thread_id = thread_id or "default_thread"
        
        # Initialize LangGraph checkpointer for thread-based message history
        self._checkpointer = MemorySaver()
        
        # Initialize graph with checkpointer for message history (thread-based)
        from .graph import create_graph
        self.graph = create_graph(checkpointer=self._checkpointer)
    
    async def process_message(self, message: str, metadata: Optional[dict] = None, thread_id: Optional[str] = None) -> dict:
        """Process a user message.
        
        Args:
            message: User message
            metadata: Optional metadata
            thread_id: Optional thread ID for conversation continuity (uses instance thread_id if not provided)
            
        Returns:
            Processing result with message history
        """
        from langchain_core.messages import HumanMessage
        
        # Use provided thread_id or fall back to instance thread_id
        current_thread_id = thread_id or self.thread_id
        
        # Prepare config with thread_id for conversation continuity
        config = {
            "configurable": {
                "thread_id": current_thread_id
            }
        }
        
        # Build initial state with just the new user message.
        # LangGraph + MemorySaver will manage full history per thread.
        state: Dict[str, object] = {
            "messages": [HumanMessage(content=message)],
        }
        if metadata is not None:
            state["metadata"] = metadata
        
        result = await self.graph.ainvoke(
            state,
            config=config
        )
        
        return result
    
    async def chat(self, thread_id: Optional[str] = None):
        """Interactive chat interface.
        
        Args:
            thread_id: Optional thread ID for conversation continuity
        """
        # Use provided thread_id or instance thread_id
        current_thread_id = thread_id or self.thread_id
        
        print("🤖 AI Project Management Assistant")
        print(f"Thread ID: {current_thread_id}")
        print("Type 'exit' or 'quit' to end the conversation")
        print("Type 'new' to start a new conversation thread\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if user_input.lower() in ["exit", "quit", "q"]:
                    print("Goodbye!")
                    break
                
                if user_input.lower() == "new":
                    # Start new thread
                    import uuid
                    current_thread_id = str(uuid.uuid4())
                    self.thread_id = current_thread_id
                    print(f"🆕 New conversation thread: {current_thread_id}\n")
                    continue
                
                if not user_input:
                    continue
                
                print("🤔 Processing...")
                result = await self.process_message(user_input, thread_id=current_thread_id)
                
                # Extract and display full Human/AI history for this thread
                from langchain_core.messages import HumanMessage, AIMessage
                
                print("\n----- Conversation history (this thread) -----")
                messages = result.get("messages", []) if isinstance(result, dict) else []
                for msg in messages:
                    role = None
                    content = ""
                    if isinstance(msg, HumanMessage):
                        role = "You"
                        content = msg.content if hasattr(msg, "content") else str(msg)
                    elif isinstance(msg, AIMessage):
                        role = "Assistant"
                        content = msg.content if hasattr(msg, "content") else str(msg)
                    elif isinstance(msg, dict):
                        # Fallback for dict-based messages
                        msg_type = msg.get("type") or msg.get("role")
                        if msg_type in ["human", "user", "text"]:
                            role = "You"
                        elif msg_type in ["ai", "assistant"]:
                            role = "Assistant"
                        content = msg.get("content") or msg.get("text") or str(msg)
                    
                    if role and content:
                        print(f"{role}: {content}")
                print("----- End of history -----\n")
                    
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {str(e)}\n")


async def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Project Management Assistant")
    parser.add_argument(
        "--provider",
        type=str,
        default="google",
        choices=["openai", "anthropic", "google"],
        help="LLM provider (default: google)"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Model name (default: gemini-1.5-pro for Google provider)"
    )
    parser.add_argument(
        "--storage",
        type=str,
        default="./storage",
        help="Storage path for files (default: ./storage)"
    )
    
    args = parser.parse_args()
    
    # Initialize chatbot
    chatbot = ChatbotApp(
        model_provider=args.provider,
        model_name=args.model,
        storage_path=args.storage
    )
    
    # Start interactive chat
    await chatbot.chat()


if __name__ == "__main__":
    asyncio.run(main())

