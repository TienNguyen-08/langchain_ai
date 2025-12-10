# LangSmith Testing Guide

Quick start guide for testing the chatbot with LangSmith.

## Quick Start

### 1. Install Dependencies

```bash
pip install langsmith
# Or install all dependencies
pip install -e .
```

### 2. Set API Key

```bash
export LANGCHAIN_API_KEY="your-api-key-here"
```

Get your API key from: https://smith.langchain.com/settings

### 3. Create Dataset

```bash
python create_langsmith_dataset.py
```

This creates a dataset named `chatbot-test-dataset` with 13 test cases covering:
- File upload and processing
- URL processing and learning
- Document retrieval queries
- Project progress queries
- General Q&A
- Complex queries

### 4. Run Evaluation

```bash
python run_langsmith_evaluation.py
```

This will:
- Load the dataset
- Run each test case through the chatbot
- Evaluate results
- Create an experiment in LangSmith

### 5. View Results

Visit: https://smith.langchain.com/experiments

## Test Cases Included

The dataset includes test cases for:

1. **File Upload** (2 cases)
   - Text file upload and summary
   - Excel file upload and parsing

2. **URL Processing** (2 cases)
   - Learning from URL with explicit instruction
   - Direct URL input

3. **Document Queries** (3 cases)
   - Budget query
   - Search query
   - Summarization query

4. **Progress Queries** (2 cases)
   - Project progress status
   - Completion percentage

5. **General Q&A** (2 cases)
   - Capabilities query
   - Greeting and introduction

6. **Complex Queries** (2 cases)
   - Multi-document comparison
   - Risk analysis

## Customization

### Add More Test Cases

Edit `get_test_cases()` in `create_langsmith_dataset.py`:

```python
{
    "input": {
        "messages": [{"type": "text", "text": "Your test message"}]
    },
    "expected_output": {
        "answer": ""
    },
    "metadata": {
        "test_type": "custom",
        "description": "Your test description",
        "category": "custom"
    }
}
```

### Modify Evaluation Criteria

Edit `check_answer_quality()` in `run_langsmith_evaluation.py` to customize how results are evaluated.

## Troubleshooting

### API Key Not Set

```bash
export LANGCHAIN_API_KEY="your-key"
```

### Dataset Not Found

Make sure to run `create_langsmith_dataset.py` first.

### Evaluation Errors

- Check that `GOOGLE_API_KEY` is set (for the chatbot)
- Ensure the graph can be created successfully
- Check LangSmith logs for detailed error messages

## Documentation

For detailed documentation, see: [docs/guides/LANGSMITH_TESTING.md](./docs/guides/LANGSMITH_TESTING.md)




