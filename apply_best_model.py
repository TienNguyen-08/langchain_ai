"""Apply the best Gemini model for this project based on availability and requirements."""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from langchain_chatbot.utils.model_selector import (
    find_best_available_model,
    get_model_info,
    get_recommended_model
)


async def main():
    """Check available models and apply the best one."""
    print("=" * 70)
    print("Gemini Model Selection for LangChain Chatbot Project")
    print("=" * 70)
    print()
    
    # Show project requirements
    model_info = get_model_info()
    print("📋 Project Requirements:")
    for req, desc in model_info["project_requirements"].items():
        print(f"   • {req.replace('_', ' ').title()}: {desc}")
    print()
    
    # Show recommended model
    recommended = get_recommended_model()
    print(f"💡 Recommended Model: {recommended}")
    print(f"   Reason: {model_info['recommendation']}")
    print()
    
    # Check API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("⚠️  GOOGLE_API_KEY not set.")
        print("   Set it with: export GOOGLE_API_KEY='your-key'")
        print()
        print("📝 Using recommended model without testing:")
        print(f"   Model: {recommended}")
        print()
        print("To test model availability, set GOOGLE_API_KEY and run again.")
        return recommended
    
    # Test models
    print("🔍 Testing model availability...")
    print()
    
    best_model = await find_best_available_model(api_key)
    
    if best_model:
        print("=" * 70)
        print(f"✅ Best Available Model: {best_model}")
        print("=" * 70)
        print()
        
        if best_model == recommended:
            print("🎉 Perfect! The recommended model is available and will be used.")
        else:
            print(f"ℹ️  Note: Recommended model ({recommended}) is not available.")
            print(f"   Using {best_model} instead.")
        
        print()
        print("📝 To use this model, set:")
        print(f"   export GOOGLE_MODEL='{best_model}'")
        print()
        print("   Or add to your .env file:")
        print(f"   GOOGLE_MODEL={best_model}")
        print()
        
        return best_model
    else:
        print("=" * 70)
        print("❌ No models are available")
        print("=" * 70)
        print()
        print("Please check:")
        print("   1. Your API key is valid")
        print("   2. Billing is enabled for your Google Cloud project")
        print("   3. The models are available in your region")
        print()
        print("📝 Falling back to recommended model:")
        print(f"   Model: {recommended}")
        print()
        return recommended


if __name__ == "__main__":
    result = asyncio.run(main())
    print("=" * 70)
    print(f"✅ Model selection complete: {result}")
    print("=" * 70)



