# Hướng Dẫn Test Chatbot với LangSmith

Hướng dẫn chi tiết về cách tạo dataset và chạy evaluation trên LangSmith để test chatbot.

## Mục Lục

1. [Prerequisites](#prerequisites)
2. [Thiết Lập LangSmith](#thiết-lập-langsmith)
3. [Tạo Dataset](#tạo-dataset)
4. [Chạy Evaluation](#chạy-evaluation)
5. [Xem Kết Quả](#xem-kết-quả)
6. [Tùy Chỉnh Dataset](#tùy-chỉnh-dataset)

## Prerequisites

### 1. Cài Đặt Dependencies

Đảm bảo đã cài đặt langsmith:

```bash
pip install langsmith
```

Hoặc cài đặt tất cả dependencies:

```bash
pip install -e .
```

### 2. Lấy LangSmith API Key

1. Đăng ký/đăng nhập tại [LangSmith](https://smith.langchain.com/)
2. Vào Settings → API Keys
3. Tạo API key mới hoặc copy API key hiện có

### 3. Thiết Lập Environment Variable

```bash
export LANGCHAIN_API_KEY="your-api-key-here"
```

Hoặc thêm vào file `.env`:

```bash
LANGCHAIN_API_KEY=your-api-key-here
```

## Thiết Lập LangSmith

### Kiểm Tra Kết Nối

```bash
python -c "from langsmith import Client; print('✓ Connected to LangSmith')"
```

## Tạo Dataset

### Sử Dụng Script Tự Động

Script `create_langsmith_dataset.py` sẽ tạo dataset với các test cases:

```bash
python create_langsmith_dataset.py
```

Script sẽ:
- Tạo dataset tên `chatbot-test-dataset`
- Thêm các test cases bao gồm:
  - **File Upload**: Test upload file và tạo summary
  - **URL Processing**: Test fetch và học từ URL
  - **Document Queries**: Test tìm kiếm tài liệu
  - **Progress Queries**: Test query về tiến độ dự án
  - **General Q&A**: Test câu hỏi chung
  - **Complex Queries**: Test query phức tạp

### Dataset Structure

Dataset bao gồm các test cases với format:

```python
{
    "input": {
        "messages": [...],
        "file_path": "...",  # Optional
        "url": "..."          # Optional
    },
    "expected_output": {
        "processing_status": "completed",
        "metadata": {...}
    },
    "metadata": {
        "test_type": "file_upload",
        "description": "...",
        "category": "..."
    }
}
```

### Xem Dataset

Sau khi tạo dataset, bạn có thể xem tại:
- LangSmith Dashboard: https://smith.langchain.com/datasets
- Hoặc link được in ra khi chạy script

## Chạy Evaluation

### Sử Dụng Script Tự Động

```bash
python run_langsmith_evaluation.py
```

Script sẽ:
- Load dataset `chatbot-test-dataset`
- Chạy từng test case qua chatbot
- Đánh giá kết quả
- Tạo experiment trong LangSmith

### Evaluation Metrics

Script đánh giá dựa trên:

1. **Processing Status**: Kiểm tra status có đúng không
2. **Answer Quality**: Kiểm tra có answer không và độ dài
3. **Metadata Flags**: Kiểm tra các flags như `file_upload_completed`
4. **Retrieved Documents**: Kiểm tra có retrieve được documents không
5. **Overall Score**: Điểm tổng hợp (0-1)

### Chạy Evaluation Thủ Công

Bạn cũng có thể chạy evaluation thủ công:

```python
from langsmith import Client, evaluate
from langchain_chatbot.graph import create_graph

async def chatbot_predict(example):
    graph = create_graph()
    result = await graph.ainvoke(example.inputs)
    return {"answer": result.get("answer", "")}

# Run evaluation
results = await evaluate(
    chatbot_predict,
    data="chatbot-test-dataset",
    evaluators=[...],
    experiment_prefix="chatbot-eval"
)
```

## Xem Kết Quả

### Trong LangSmith Dashboard

1. Truy cập: https://smith.langchain.com/experiments
2. Tìm experiment với prefix `chatbot-eval`
3. Xem chi tiết từng test case:
   - Input/Output
   - Evaluation scores
   - Traces và logs
   - Performance metrics

### Metrics Quan Trọng

- **Pass Rate**: Tỷ lệ test cases pass
- **Average Score**: Điểm trung bình
- **Status Match Rate**: Tỷ lệ status đúng
- **Answer Quality**: Chất lượng câu trả lời

## Tùy Chỉnh Dataset

### Thêm Test Cases Mới

Chỉnh sửa function `get_test_cases()` trong `create_langsmith_dataset.py`:

```python
def get_test_cases() -> List[Dict[str, Any]]:
    return [
        # ... existing test cases ...
        {
            "input": {
                "messages": [
                    {"type": "text", "text": "Your test message"}
                ]
            },
            "expected_output": {
                "answer": ""
            },
            "metadata": {
                "test_type": "custom",
                "description": "Your custom test",
                "category": "custom"
            }
        }
    ]
```

### Tạo Dataset Mới

```python
from langsmith import Client

client = Client()

dataset = client.create_dataset(
    dataset_name="my-custom-dataset",
    description="My custom test dataset"
)

# Add examples
client.create_examples([
    {
        "inputs": {"messages": [...]},
        "outputs": {...},
        "dataset_id": dataset.id
    }
])
```

### Xóa Dataset

```python
from langsmith import Client

client = Client()
datasets = list(client.list_datasets(dataset_name="chatbot-test-dataset"))
for dataset in datasets:
    client.delete_dataset(dataset_id=dataset.id)
```

## Best Practices

### 1. Test Coverage

Đảm bảo dataset bao gồm:
- ✅ Happy path cases
- ✅ Edge cases
- ✅ Error cases
- ✅ Different input formats
- ✅ Different file types

### 2. Expected Outputs

Định nghĩa expected outputs rõ ràng:
- Status codes
- Metadata flags
- Answer format
- Document structure

### 3. Evaluation Metrics

Chọn metrics phù hợp:
- Accuracy cho classification
- BLEU/ROUGE cho text generation
- Custom metrics cho domain-specific tasks

### 4. Regular Testing

Chạy evaluation thường xuyên:
- Sau mỗi code change
- Trước khi deploy
- Khi thêm features mới

## Troubleshooting

### API Key Issues

**Vấn đề**: `LANGCHAIN_API_KEY not set`

**Giải pháp**:
```bash
export LANGCHAIN_API_KEY="your-key"
# Hoặc
echo "LANGCHAIN_API_KEY=your-key" >> .env
```

### Dataset Not Found

**Vấn đề**: `Dataset 'chatbot-test-dataset' not found`

**Giải pháp**:
- Chạy `create_langsmith_dataset.py` trước
- Kiểm tra tên dataset có đúng không
- Kiểm tra API key có quyền truy cập dataset không

### Evaluation Errors

**Vấn đề**: Evaluation fails với errors

**Giải pháp**:
- Kiểm tra GOOGLE_API_KEY đã set chưa
- Kiểm tra graph có chạy được không
- Xem logs chi tiết trong LangSmith

### Rate Limits

**Vấn đề**: Rate limit errors

**Giải pháp**:
- Giảm `max_concurrency` trong evaluation
- Chạy evaluation vào giờ off-peak
- Upgrade LangSmith plan nếu cần

## Tài Liệu Tham Khảo

- [LangSmith Documentation](https://docs.smith.langchain.com/)
- [LangSmith Python SDK](https://github.com/langchain-ai/langsmith-sdk)
- [Evaluation Guide](https://docs.smith.langchain.com/evaluation)
- [Dataset Management](https://docs.smith.langchain.com/datasets)

## Ví Dụ Sử Dụng

### Example 1: Test File Upload

```python
{
    "input": {
        "messages": [{"type": "text", "text": "Upload file này"}],
        "file_path": "./document/test.txt"
    },
    "expected_output": {
        "processing_status": "completed",
        "metadata": {"file_upload_completed": True}
    }
}
```

### Example 2: Test URL Processing

```python
{
    "input": {
        "messages": [{"type": "text", "text": "Learn from https://example.com"}]
    },
    "expected_output": {
        "processing_status": "completed",
        "metadata": {"url_processing_completed": True}
    }
}
```

### Example 3: Test Document Query

```python
{
    "input": {
        "messages": [{"type": "text", "text": "Ngân sách dự án là bao nhiêu?"}]
    },
    "expected_output": {
        "retrieved_documents": [],
        "answer": ""
    }
}
```

## Lưu Ý

- Dataset và experiments được lưu trên LangSmith cloud
- Cần internet connection để chạy evaluation
- API key cần có quyền tạo dataset và experiments
- Evaluation có thể tốn thời gian với nhiều test cases






