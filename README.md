# LangChain Chatbot - AI Project Management Assistant

An AI-powered assistant for construction project management, built with LangChain and LangGraph.

## Features

- 📄 **Document Management**: Upload, store, and query documents (PDF, DOCX, TXT, Excel)
- 🔍 **Intelligent Retrieval**: Semantic, keyword, and hybrid search from document storage
- 📊 **Progress Tracking**: Analyze project progress and generate reports
- 🌐 **URL Processing**: Fetch and learn from web URLs
- 🤔 **Thinking Tool**: Strategic reasoning before answering
- 🤖 **ReAct Agent**: Multi-step reasoning for complex queries
- 🧪 **LangSmith Testing**: Comprehensive evaluation framework
- ☁️ **Cloud Integration**: Sync with Google Drive and MS Teams/SharePoint (planned)
- 🤖 **Multi-Agent System**: Specialized agents for different tasks

## Architecture

See [docs/architecture/Agents_AI_DOC.md](./docs/architecture/Agents_AI_DOC.md) for detailed architecture documentation.

## Documentation

All project documentation is organized in the [`docs/`](./docs/) folder:

- 📋 **[Planning](./docs/planning/)** - Implementation plans and roadmaps
- 🔧 **[Technical](./docs/technical/)** - Technical specifications
- 🧪 **[Testing](./docs/testing/)** - Testing strategies
- 🚀 **[Deployment](./docs/deployment/)** - Deployment guides
- 🏗️ **[Architecture](./docs/architecture/)** - System architecture
- 📖 **[Guides](./docs/guides/)** - User guides and tutorials

See [docs/README.md](./docs/README.md) for a complete documentation index.

## Prerequisites

- Python 3.11 or higher
- `uv` package manager (recommended) or `pip`
- API key for Google Gemini (default):
  - Google: `GOOGLE_API_KEY`
  
  Or other providers:
  - OpenAI: `OPENAI_API_KEY`
  - Anthropic: `ANTHROPIC_API_KEY`

## Installation

### Using uv (Recommended)

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync

# Activate virtual environment
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate  # On Windows
```

### Using pip

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate  # On Windows

# Install dependencies
pip install -e .
```

## Configuration

Set your API key as an environment variable:

```bash
# For Google Gemini (default)
export GOOGLE_API_KEY="your-api-key-here"

# For OpenAI
export OPENAI_API_KEY="your-api-key-here"

# For Anthropic
export ANTHROPIC_API_KEY="your-api-key-here"
```

Or create a `.env` file:

```bash
GOOGLE_API_KEY=your-api-key-here
```

## Usage

### Interactive Chat

Run the chatbot in interactive mode:

```bash
# Using Google Gemini (default, gemini-1.5-pro)
python -m langchain_chatbot.main

# Using OpenAI
python -m langchain_chatbot.main --provider openai

# Using Anthropic
python -m langchain_chatbot.main --provider anthropic

# Specify custom model
python -m langchain_chatbot.main --provider google --model gemini-1.5-pro

# Custom storage path
python -m langchain_chatbot.main --storage ./my_storage
```

### LangChain Studio

Run the chatbot with LangChain Studio for visual debugging:

```bash
# Make sure langgraph-api is installed
pip install langgraph-api

# Start LangGraph server
langgraph dev

# Or use the convenience script (installs dependencies automatically)
./run_studio.sh
```

Then open [LangChain Studio](https://studio.langchain.com) and connect to your local server.

See [docs/guides/LANGCHAIN_STUDIO.md](./docs/guides/LANGCHAIN_STUDIO.md) for detailed instructions.

### Programmatic Usage

```python
import asyncio
from langchain_chatbot.main import ChatbotApp

async def main():
    # Initialize chatbot (defaults to Google Gemini)
    chatbot = ChatbotApp(
        model_provider="google",
        model_name="gemini-1.5-pro",
        storage_path="./storage"
    )
    
    # Process a message
    result = await chatbot.process_message(
        "What is the project progress?",
        metadata={"project_id": "project-123"}
    )
    
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

### Using Individual Components

```python
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_chatbot.agents import SupervisorAgent
from langchain_chatbot.nodes import RouterNode
from langchain_chatbot.tools import FileStorageTool

# Initialize components
llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro")
supervisor = SupervisorAgent(llm)
router = RouterNode(llm)
file_storage = FileStorageTool(storage_path="./storage")

# Use components
# ...
```

## Project Structure

```
langchain-chatbot/
├── src/
│   └── langchain_chatbot/
│       ├── agents/          # Agent implementations
│       │   ├── supervisor_agent.py
│       │   ├── document_intelligence_agent.py
│       │   ├── retrieval_agent.py
│       │   ├── project_manager_agent.py
│       │   └── file_manager_agent.py
│       ├── nodes/           # LangGraph nodes
│       │   ├── router_node.py
│       │   ├── file_upload_node.py
│       │   ├── document_parsing_node.py
│       │   ├── retrieval_node.py
│       │   ├── progress_node.py
│       │   └── answer_node.py
│       ├── tools/           # LangChain tools
│       │   ├── file_storage_tool.py
│       │   ├── document_processing_tool.py
│       │   ├── vectordb_tool.py
│       │   ├── project_tool.py
│       │   ├── python_tool.py
│       │   └── drive_teams_connector_tool.py
│       └── main.py          # Main entry point
├── docs/                    # Documentation
│   ├── planning/           # Implementation plans
│   ├── technical/          # Technical specs
│   ├── testing/            # Testing strategies
│   ├── deployment/         # Deployment guides
│   ├── architecture/       # Architecture docs
│   └── guides/             # User guides
├── notebooks/              # Jupyter notebooks
├── pyproject.toml          # Project configuration
└── README.md              # This file
```

## Development

### Running Tests

```bash
# Install dev dependencies
uv sync --dev

# Run linter
ruff check src/

# Run type checker
mypy src/
```

### Adding New Components

1. **New Agent**: Add to `src/langchain_chatbot/agents/`
2. **New Node**: Add to `src/langchain_chatbot/nodes/`
3. **New Tool**: Add to `src/langchain_chatbot/tools/`

Don't forget to update the `__init__.py` files to export new components.

## Current Status

✅ **Core Features Implemented**:
- Document processing (PDF, DOCX, TXT, Excel with OCR and table extraction)
- Vector database integration (ChromaDB with semantic/hybrid search)
- File upload and indexing workflow
- URL processing and learning
- RAG-based answer generation
- Intent classification and routing
- ReAct agent for complex queries
- Thinking tool for strategic reasoning
- LangSmith testing framework

⏳ **In Progress**:
- Testing and optimization
- Progress node enhancements
- Cloud storage integration

📋 **Next Steps**: See [docs/NEXT_STEPS.md](./docs/NEXT_STEPS.md) for detailed recommendations.

## Project Status

For detailed status information, see:
- **[Project Status](./docs/PROJECT_STATUS.md)**: Complete implementation status
- **[Next Steps](./docs/NEXT_STEPS.md)**: Improvement recommendations
- **[Implementation Plan](./docs/planning/IMPLEMENTATION_PLAN.md)**: Original plan (updated with status)

## License

See [LICENSE](./LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

