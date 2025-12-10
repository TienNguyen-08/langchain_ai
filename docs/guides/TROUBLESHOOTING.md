# Troubleshooting Guide

## Common Errors and Solutions

### Error: "Required package 'langgraph-api' is not installed"

**Solution:**
```bash
pip install langgraph-api
```

Or install all dependencies:
```bash
pip install -e .
```

### Error: "GOOGLE_API_KEY environment variable not set"

**Solution:**

1. **Set environment variable:**
   ```bash
   export GOOGLE_API_KEY="your-api-key-here"
   ```

2. **Or create a `.env` file:**
   ```bash
   echo "GOOGLE_API_KEY=your-api-key-here" > .env
   ```

3. **LangGraph CLI automatically loads `.env` files**, so this is the recommended approach.

### Error: "ModuleNotFoundError: No module named 'langchain_chatbot'"

**Solution:**
```bash
# Install the package in editable mode
pip install -e .
```

### Error: "FileStorageTool object has no field 'storage_path'"

**Solution:**
This has been fixed in the latest version. If you see this error:
```bash
# Reinstall the package
pip install -e . --force-reinstall
```

### Error when running `langgraph dev`

**Common issues:**

1. **API key not found:**
   - Make sure `.env` file exists with `GOOGLE_API_KEY=your-key`
   - Or set `export GOOGLE_API_KEY=your-key` before running

2. **Graph import error:**
   - Verify the graph can be imported: `python -c "from langchain_chatbot.graph import graph"`
   - Check that all dependencies are installed: `pip install -e .`

3. **Port already in use:**
   - LangGraph dev server uses port 8123 by default
   - Kill the process using that port or use a different port

### Dependency Conflicts

If you see dependency conflicts (especially with `protobuf`):

```bash
# Reinstall all dependencies
pip install -e . --force-reinstall --no-cache-dir
```

### Testing the Setup

Run these commands to verify everything is working:

```bash
# 1. Check package installation
python -c "import langchain_chatbot; print('✓ Package installed')"

# 2. Check graph import
python -c "from langchain_chatbot.graph import graph; print('✓ Graph imported')"

# 3. Check LangGraph CLI
langgraph --version

# 4. Check API key (if .env exists)
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('API Key set:', bool(os.getenv('GOOGLE_API_KEY')))"
```

### Getting Help

If you continue to have issues:

1. Check the error message carefully
2. Verify all dependencies are installed: `pip list | grep langgraph`
3. Make sure you're in the project root directory
4. Check that your Python version is 3.11+: `python --version`
5. Try reinstalling: `pip install -e . --force-reinstall`

