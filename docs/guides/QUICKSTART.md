# Quick Start Guide

## 1. Install Dependencies

### Using uv (Recommended)

```bash
# Install uv if needed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
uv sync

# Activate virtual environment
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate  # Windows
```

### Using pip

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -e .
```

## 2. Set API Key

Choose one LLM provider and set the API key:

```bash
# Option 1: Google Gemini (default)
export GOOGLE_API_KEY="your-google-api-key"

# Option 2: OpenAI
export OPENAI_API_KEY="your-openai-api-key"

# Option 3: Anthropic
export ANTHROPIC_API_KEY="your-anthropic-api-key"
```

Or create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your-openai-api-key
```

## 3. Run the Chatbot

### Interactive Chat Mode

```bash
# Basic usage (Google Gemini - default)
python -m langchain_chatbot.main

# With options
python -m langchain_chatbot.main --provider google --model gemini-1.5-pro

# Using OpenAI
python -m langchain_chatbot.main --provider openai

# Using Anthropic
python -m langchain_chatbot.main --provider anthropic
```

### Run Examples

```bash
# Run example usage script
python example_usage.py
```

### Programmatic Usage

```python
import asyncio
from langchain_chatbot.main import ChatbotApp

async def main():
    chatbot = ChatbotApp(
        model_provider="google",
        model_name="gemini-1.5-pro"
    )
    
    result = await chatbot.process_message("Hello!")
    print(result)

asyncio.run(main())
```

## 4. Test Individual Components

```python
# Test Supervisor Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_chatbot.agents import SupervisorAgent
from langchain_core.messages import HumanMessage

llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro")
supervisor = SupervisorAgent(llm)

result = await supervisor.process(
    messages=[HumanMessage(content="Test message")]
)
```

## Troubleshooting

### Import Errors

If you get import errors, make sure you've installed the package:

```bash
pip install -e .
# or
uv sync
```

### API Key Not Found

Make sure your API key is set:

```bash
echo $GOOGLE_API_KEY  # Should show your key
```

### Module Not Found

Make sure you're in the project root and the virtual environment is activated:

```bash
pwd  # Should show .../langchain-chatbot
which python  # Should show .../.venv/bin/python
```

## Next Steps

1. Read [README.md](./README.md) for detailed documentation
2. Check [Agents_AI_DOC.md](./Agents_AI_DOC.md) for architecture details
3. Explore the code in `src/langchain_chatbot/`
4. Implement the TODO sections in each component

