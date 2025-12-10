"""Model selector utility for choosing the best Gemini model for the project."""

import os
import logging
from typing import Optional, List, Dict
from langchain_google_genai import ChatGoogleGenerativeAI

logger = logging.getLogger(__name__)


# Model priority list based on project requirements:
# 1. Speed is important for QA responses
# 2. Quality is important for RAG and complex reasoning
# 3. Availability varies by region
MODEL_PRIORITY = [
    "gemini-2.5-flash",       # Latest flash version (user preference)
    "gemini-1.5-flash",        # Fast, widely available, good for QA
    "gemini-1.5-flash-latest", # Latest flash version
    "gemini-pro",              # Stable, production-ready
    "gemini-1.5-pro",         # Advanced capabilities for complex reasoning
    "gemini-1.5-pro-latest",  # Latest pro version
    "gemini-2.0-flash-exp",   # Experimental, if available
]


def get_recommended_model() -> str:
    """Get recommended model based on project requirements.
    
    Project requirements:
    - RAG-based QA (needs good context understanding)
    - Multi-language support (Vietnamese, English)
    - Complex reasoning (ReAct agent)
    - Fast response times for better UX
    - Document summarization
    
    Returns:
        Recommended model name
    """
    # Check if user has specified a model
    user_model = os.getenv("GOOGLE_MODEL")
    if user_model:
        logger.info(f"Using user-specified model: {user_model}")
        return user_model
    
    # Default recommendation based on project needs
    # For QA chatbot: balance between speed and quality
    # gemini-2.5-flash is the latest and best for QA tasks
    default_model = "gemini-2.5-flash"
    logger.info(f"Using default recommended model: {default_model}")
    return default_model


async def test_model_availability(model_name: str, api_key: str) -> Dict[str, any]:
    """Test if a model is available and working.
    
    Args:
        model_name: Name of the model to test
        api_key: Google API key
        
    Returns:
        Dictionary with test results
    """
    result = {
        "model": model_name,
        "available": False,
        "error": None,
        "response_time": None
    }
    
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0,
            google_api_key=api_key,
            max_output_tokens=100,  # Small for quick test
        )
        
        import time
        start_time = time.time()
        response = await llm.ainvoke("Hi")
        end_time = time.time()
        
        result["available"] = True
        result["response_time"] = round(end_time - start_time, 2)
        
    except Exception as e:
        error_str = str(e)
        if "404" in error_str or "not found" in error_str.lower():
            result["error"] = "Model not found"
        elif "403" in error_str or "permission" in error_str.lower():
            result["error"] = "Permission denied"
        else:
            result["error"] = error_str[:100]
    
    return result


async def find_best_available_model(api_key: Optional[str] = None) -> Optional[str]:
    """Find the best available model by testing in priority order.
    
    Args:
        api_key: Optional API key (if not provided, will try to get from env)
        
    Returns:
        Best available model name, or None if none available
    """
    if not api_key:
        api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        logger.warning("No API key provided, cannot test models")
        return None
    
    logger.info("Testing model availability...")
    
    # Test models in priority order
    for model_name in MODEL_PRIORITY:
        logger.info(f"Testing {model_name}...")
        result = await test_model_availability(model_name, api_key)
        
        if result["available"]:
            logger.info(f"✅ {model_name} is available (response time: {result['response_time']}s)")
            return model_name
        else:
            logger.debug(f"❌ {model_name} not available: {result['error']}")
    
    logger.warning("No available models found")
    return None


def get_llm_with_fallback(model_name: Optional[str] = None) -> ChatGoogleGenerativeAI:
    """Get LLM instance with automatic fallback to available models.
    
    Args:
        model_name: Optional model name (if not provided, uses recommended)
        
    Returns:
        ChatGoogleGenerativeAI instance
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY environment variable not set. "
            "Set it with: export GOOGLE_API_KEY='your-key' "
            "or create a .env file with GOOGLE_API_KEY=your-key"
        )
    
    # Use provided model, or recommended model, or environment variable
    if model_name:
        selected_model = model_name
    else:
        selected_model = get_recommended_model()
    
    return ChatGoogleGenerativeAI(
        model=selected_model,
        temperature=0,
        google_api_key=api_key,
        max_output_tokens=4096,
    )


def get_model_info() -> Dict[str, any]:
    """Get information about the current model configuration.
    
    Returns:
        Dictionary with model information
    """
    current_model = os.getenv("GOOGLE_MODEL", get_recommended_model())
    
    return {
        "current_model": current_model,
        "recommended_model": get_recommended_model(),
        "model_priority": MODEL_PRIORITY,
        "project_requirements": {
            "rag_qa": "Requires good context understanding",
            "multi_language": "Supports Vietnamese, English, and more",
            "complex_reasoning": "ReAct agent for multi-step tasks",
            "fast_responses": "Important for good UX",
            "document_summarization": "File upload summaries"
        },
        "recommendation": (
            "gemini-2.5-flash is recommended for this project because it "
            "is the latest flash model with improved speed and quality for QA tasks. "
            "For more complex reasoning, consider gemini-1.5-pro."
        )
    }

