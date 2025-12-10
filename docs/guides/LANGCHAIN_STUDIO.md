# Running with LangChain Studio

This guide explains how to run the chatbot with LangChain Studio for visual debugging and testing.

## Prerequisites

1. **Install LangGraph CLI and API** (already in dependencies):
   ```bash
   pip install langgraph-cli langgraph-api
   ```
   
   Or install all dependencies:
   ```bash
   pip install -e .
   ```

2. **Set your API key**:
   ```bash
   export GOOGLE_API_KEY="your-api-key-here"
   ```
   
   Or create a `.env` file:
   ```bash
   GOOGLE_API_KEY=your-api-key-here
   ```

## Running LangGraph Server

1. **Start the LangGraph server**:
   ```bash
   langgraph dev
   ```

   This will:
   - Start a local server (usually on `http://localhost:8123`)
   - Automatically detect the graph from `langgraph.json`
   - Enable LangChain Studio integration

2. **Open LangChain Studio**:
   - The server will provide a URL to open LangChain Studio
   - Or visit: `https://studio.langchain.com`
   - Connect to your local server

## Configuration

The `langgraph.json` file configures:
- **dependencies**: Points to the current directory (`.`)
- **graphs**: Maps graph name to Python module path
- **env**: Environment file location (`.env`)

```json
{
  "dependencies": ["."],
  "graphs": {
    "chatbot": "src.langchain_chatbot.graph:graph"
  },
  "env": ".env"
}
```

## Persistence

The graph uses LangGraph API's built-in persistence. No custom checkpointer is needed. If you want to customize the database connection, set the `POSTGRES_URI` environment variable. See the [LangGraph documentation](https://langchain-ai.github.io/langgraph/cloud/reference/env_var/#postgres_uri_custom) for details.

## Graph Structure

The graph is defined in `src/langchain_chatbot/graph.py` and includes:

- **router**: Routes user input to appropriate node
- **file_upload**: Handles file uploads
- **retrieval**: Performs document retrieval
- **progress**: Analyzes project progress
- **answer**: Generates final answer

## Usage in Studio

1. **Start the server**:
   ```bash
   langgraph dev
   ```

2. **In LangChain Studio**:
   - Select the `chatbot` graph
   - Send messages to test the workflow
   - Visualize the graph execution
   - Debug node outputs
   - Inspect state transitions

## Troubleshooting

### Server won't start
- Make sure `GOOGLE_API_KEY` is set
- Check that all dependencies are installed: `pip install -e .`
- Verify `langgraph.json` is in the project root

### Graph not found
- Ensure `src/langchain_chatbot/graph.py` exists
- Check that `graph` variable is exported in the file
- Verify the path in `langgraph.json` matches your structure

### Import errors
- Make sure the package is installed: `pip install -e .`
- Check Python path includes the project root
- Verify all dependencies in `pyproject.toml` are installed

## Alternative: Direct Graph Execution

You can also test the graph directly:

```python
from langchain_chatbot.graph import graph
from langchain_core.messages import HumanMessage

# Invoke the graph
result = graph.invoke({
    "messages": [HumanMessage(content="Hello!")]
})

print(result)
```

## Next Steps

- Customize the graph in `src/langchain_chatbot/graph.py`
- Add more nodes or modify routing logic
- Use Studio's visual interface to debug and optimize

