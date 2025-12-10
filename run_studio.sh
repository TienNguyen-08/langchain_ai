#!/bin/bash

# Script to run LangGraph server for LangChain Studio

echo "🚀 Starting LangGraph server for LangChain Studio..."
echo ""

# Check for virtual environment
if [ -d ".venv" ]; then
    echo "✓ Virtual environment found"
    source .venv/bin/activate
else
    echo "⚠️  No virtual environment found. Creating one..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e .
fi

# Check for API key
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "⚠️  Warning: GOOGLE_API_KEY not set!"
    echo "   Set it with: export GOOGLE_API_KEY='your-key-here'"
    echo "   Or create a .env file with GOOGLE_API_KEY=your-key-here"
    echo ""
fi

# Check if langgraph-cli and langgraph-api are installed
if ! python -c "import langgraph_cli" 2>/dev/null; then
    echo "Installing langgraph-cli..."
    pip install langgraph-cli
fi

if ! python -c "import langgraph_api" 2>/dev/null; then
    echo "Installing langgraph-api..."
    pip install langgraph-api
fi

echo ""
echo "Starting LangGraph dev server..."
echo "The server will be available at http://localhost:8123"
echo "Open LangChain Studio at https://studio.langchain.com to connect"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
langgraph dev

