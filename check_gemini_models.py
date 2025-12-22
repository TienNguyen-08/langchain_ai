"""Check which Gemini models are available and working for this project."""

import asyncio
import os
from langchain_google_genai import ChatGoogleGenerativeAI


async def test_model(model_name: str, api_key: str) -> dict:
    """Test if a Gemini model is available and working.
    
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
        "response_time": None,
        "sample_response": None
    }
    
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0,
            google_api_key=api_key,
            max_output_tokens=512,
        )
        
        import time
        start_time = time.time()
        
        # Test with a simple query
        response = await llm.ainvoke("Say 'Hello' in one word.")
        
        end_time = time.time()
        response_time = end_time - start_time
        
        answer = response.content if hasattr(response, "content") else str(response)
        
        result["available"] = True
        result["response_time"] = round(response_time, 2)
        result["sample_response"] = answer[:50]
        
    except Exception as e:
        result["error"] = str(e)
        # Check if it's a 404 (model not found) or other error
        if "404" in str(e) or "not found" in str(e).lower():
            result["error"] = "Model not found or not available"
        elif "403" in str(e) or "permission" in str(e).lower():
            result["error"] = "Permission denied or API key invalid"
        else:
            result["error"] = f"Error: {str(e)[:100]}"
    
    return result


async def check_all_models():
    """Check all potential Gemini models."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not set.")
        print("   Set it with: export GOOGLE_API_KEY='your-key'")
        return
    
    # List of models to test (most common Gemini models)
    models_to_test = [
        "gemini-1.5-flash",      # Fast, widely available
        "gemini-1.5-flash-latest",  # Latest flash version
        "gemini-1.5-pro",       # Advanced capabilities
        "gemini-1.5-pro-latest", # Latest pro version
        "gemini-pro",           # Stable production model
        "gemini-2.0-flash-exp", # Experimental (if available)
        "gemini-1.0-pro",       # Older version
    ]
    
    print("=" * 70)
    print("Testing Gemini Models Availability")
    print("=" * 70)
    print(f"API Key: {'*' * 20}{api_key[-4:] if len(api_key) > 4 else '****'}\n")
    
    results = []
    
    for model_name in models_to_test:
        print(f"Testing {model_name}...", end=" ", flush=True)
        result = await test_model(model_name, api_key)
        results.append(result)
        
        if result["available"]:
            print(f"✅ Available (Response time: {result['response_time']}s)")
            print(f"   Sample: {result['sample_response']}")
        else:
            print(f"❌ Not available")
            print(f"   Error: {result['error']}")
        print()
    
    # Summary
    print("=" * 70)
    print("Summary")
    print("=" * 70)
    
    available_models = [r for r in results if r["available"]]
    
    if available_models:
        print(f"\n✅ Available Models ({len(available_models)}):")
        for result in available_models:
            print(f"   - {result['model']} (Response time: {result['response_time']}s)")
        
        # Recommend best model
        if available_models:
            # Prefer flash models for speed, but pro for quality
            flash_models = [m for m in available_models if "flash" in m["model"]]
            pro_models = [m for m in available_models if "pro" in m["model"]]
            
            if flash_models:
                # Get fastest flash model
                best_flash = min(flash_models, key=lambda x: x["response_time"])
                print(f"\n🚀 Recommended for Speed: {best_flash['model']}")
            
            if pro_models:
                # Get fastest pro model
                best_pro = min(pro_models, key=lambda x: x["response_time"])
                print(f"🎯 Recommended for Quality: {best_pro['model']}")
            
            # Overall recommendation
            fastest = min(available_models, key=lambda x: x["response_time"])
            print(f"\n⭐ Overall Best (Fastest): {fastest['model']}")
            
    else:
        print("\n❌ No models are available. Please check:")
        print("   1. Your API key is valid")
        print("   2. Billing is enabled for your Google Cloud project")
        print("   3. The models are available in your region")
    
    print("\n" + "=" * 70)
    
    return results


if __name__ == "__main__":
    asyncio.run(check_all_models())



