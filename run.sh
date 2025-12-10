#!/bin/bash

# Quick run script for LangChain Chatbot

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies if needed
if [ ! -f ".venv/.installed" ]; then
    echo "Installing dependencies..."
    pip install -e .
    touch .venv/.installed
fi

# Check for API key
if [ -z "$GOOGLE_API_KEY" ] && [ -z "$OPENAI_API_KEY" ] && [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "⚠️  Warning: No API key found!"
    echo "   Default: GOOGLE_API_KEY (for Gemini)"
    echo "   Or set: OPENAI_API_KEY, ANTHROPIC_API_KEY"
    echo ""
fi

# Run the chatbot
python -m langchain_chatbot.main "$@"

