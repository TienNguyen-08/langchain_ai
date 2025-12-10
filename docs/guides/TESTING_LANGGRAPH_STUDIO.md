# Hướng Dẫn Test Trên LangGraph Studio

Hướng dẫn chi tiết về cách test chatbot trên LangGraph Studio để debug và kiểm thử các tính năng.

## Mục Lục

1. [Prerequisites](#prerequisites)
2. [Khởi Động LangGraph Studio](#khởi-động-langgraph-studio)
3. [Cấu Hình](#cấu-hình)
4. [Các Kịch Bản Test](#các-kịch-bản-test)
5. [Sử Dụng Giao Diện Visual](#sử-dụng-giao-diện-visual)
6. [Debugging và Troubleshooting](#debugging-và-troubleshooting)
7. [Test Cases Mẫu](#test-cases-mẫu)

## Prerequisites

### 1. Cài Đặt Dependencies

Đảm bảo đã cài đặt các package cần thiết:

```bash
# Cài đặt package chính
pip install -e .

# Hoặc cài đặt riêng LangGraph CLI và API
pip install langgraph-cli langgraph-api
```

### 2. Thiết Lập API Key

Tạo file `.env` trong thư mục gốc của project:

```bash
GOOGLE_API_KEY=your-api-key-here
```

Hoặc export environment variable:

```bash
export GOOGLE_API_KEY="your-api-key-here"
```

### 3. Kiểm Tra Cấu Hình

Đảm bảo file `langgraph.json` tồn tại và có nội dung đúng:

```json
{
  "dependencies": ["."],
  "graphs": {
    "chatbot": "src.langchain_chatbot.graph:graph"
  },
  "env": ".env"
}
```

## Khởi Động LangGraph Studio

### Cách 1: Sử Dụng Script

```bash
# Sử dụng script có sẵn
./run_studio.sh

# Hoặc nếu không có quyền execute
bash run_studio.sh
```

### Cách 2: Chạy Thủ Công

```bash
# Kích hoạt virtual environment (nếu có)
source .venv/bin/activate

# Khởi động LangGraph dev server
langgraph dev
```

Server sẽ chạy tại `http://localhost:8123` (mặc định).

### Kết Nối Với LangChain Studio

1. Mở trình duyệt và truy cập: `https://studio.langchain.com`
2. Kết nối với local server (thường tự động phát hiện)
3. Chọn graph `chatbot` từ danh sách

## Cấu Hình

### Graph Structure

Graph bao gồm các nodes sau:

- **router**: Phân tích intent và routing đến node phù hợp
- **file_upload**: Xử lý upload file và tạo summary
- **url_processing**: Fetch và xử lý content từ URL
- **retrieval**: Tìm kiếm tài liệu từ vector database
- **progress**: Phân tích tiến độ dự án
- **answer**: Tạo câu trả lời cuối cùng

### State Structure

State của graph bao gồm các trường:

```python
{
    "messages": [],  # Danh sách messages
    "intent": "",  # Intent được phân tích
    "next_node": "",  # Node tiếp theo
    "file_path": "",  # Đường dẫn file
    "file_metadata": {},  # Metadata của file
    "url": "",  # URL để xử lý
    "url_metadata": {},  # Metadata từ URL fetch
    "processing_status": "",  # Trạng thái xử lý
    "query": "",  # Câu hỏi
    "retrieved_documents": [],  # Tài liệu đã retrieve
    "answer": "",  # Câu trả lời
    "metadata": {}  # Metadata bổ sung
}
```

## Các Kịch Bản Test

### 1. Test File Upload và Summary Generation

**Mục đích**: Kiểm tra việc upload file, lưu vào thư mục document, và tạo summary.

**Các bước test**:

1. Trong LangGraph Studio, gửi message:
   ```
   Upload file này và tổng hợp thông tin
   ```

2. Đính kèm file (nếu Studio hỗ trợ) hoặc set `file_path` trong state:
   ```json
   {
     "messages": [{"type": "text", "text": "Upload file này và tổng hợp thông tin"}],
     "file_path": "/path/to/your/file.txt"
   }
   ```

3. Quan sát workflow:
   - Router node phân tích intent → `file_upload`
   - File upload node xử lý file
   - File được lưu vào `./storage/document/`
   - File được parse và index vào vector DB
   - Answer node tạo summary

4. Kiểm tra kết quả:
   - `processing_status` = `"completed"`
   - `file_path` trỏ đến file trong `storage/document/`
   - `metadata.file_upload_completed` = `true`
   - `answer` chứa summary của file

**Test case mẫu** (từ `test_file_upload_summary.py`):

```python
# Tạo file test
test_content = """Đây là tài liệu test về quản lý dự án.

Dự án bao gồm các thành phần sau:
1. Phân tích yêu cầu
2. Thiết kế hệ thống
3. Phát triển phần mềm
4. Kiểm thử
5. Triển khai

Ngân sách dự án: 500 triệu VNĐ
Thời gian thực hiện: 6 tháng
Nhóm dự án: 5 người
"""

# Gửi message với file_path
{
  "messages": [{"type": "text", "text": "Upload file này và tổng hợp thông tin"}],
  "file_path": "/path/to/test_file.txt"
}
```

### 2. Test URL Processing và Learning

**Mục đích**: Kiểm tra việc fetch content từ URL, lưu vào document folder, và index vào vector database.

**Các bước test**:

1. Trong LangGraph Studio, gửi message với URL:
   ```
   Learn from this URL: https://www.python.org/about/
   ```
   
   Hoặc đơn giản chỉ cần gửi URL:
   ```
   https://www.python.org/about/
   ```

2. Quan sát workflow:
   - Router node phát hiện URL → `url_processing`
   - URL processing node fetch content từ URL
   - Content được lưu vào `./document/`
   - Content được parse và index vào vector DB
   - Answer node tạo summary

3. Kiểm tra kết quả:
   - `processing_status` = `"completed"`
   - `metadata.url_processing_completed` = `true`
   - `metadata.url` chứa URL đã fetch
   - `metadata.saved_file_path` trỏ đến file đã lưu
   - `answer` chứa summary của content

**Test case mẫu**:

```json
{
  "messages": [{"type": "text", "text": "Learn from this URL: https://www.python.org/about/"}]
}
```

Hoặc set URL trực tiếp trong state:

```json
{
  "messages": [{"type": "text", "text": "Learn from this URL"}],
  "url": "https://www.python.org/about/"
}
```

**Lưu ý**:
- URL phải là HTTP hoặc HTTPS
- Content quá lớn (>10MB) sẽ bị từ chối
- HTML sẽ được convert sang markdown/text
- PDF, JSON, và text files cũng được hỗ trợ

### 3. Test Document Retrieval

**Mục đích**: Kiểm tra khả năng tìm kiếm và retrieve tài liệu từ vector database.

**Các bước test**:

1. Đảm bảo đã có tài liệu trong vector DB (upload file trước đó)

2. Gửi câu hỏi về nội dung tài liệu:
   ```
   Ngân sách dự án là bao nhiêu?
   ```

3. Quan sát workflow:
   - Router node phân tích intent → `retrieval`
   - Retrieval node tìm kiếm trong vector DB
   - Answer node tạo câu trả lời dựa trên retrieved documents

4. Kiểm tra kết quả:
   - `retrieved_documents` không rỗng
   - `answer` chứa thông tin từ tài liệu
   - `sources` chứa nguồn tham khảo

**Test case mẫu**:

```json
{
  "messages": [{"type": "text", "text": "Ngân sách dự án là bao nhiêu?"}]
}
```

### 4. Test Project Progress Query

**Mục đích**: Kiểm tra khả năng phân tích tiến độ dự án.

**Các bước test**:

1. Gửi câu hỏi về tiến độ:
   ```
   Tiến độ dự án hiện tại như thế nào?
   ```

2. Quan sát workflow:
   - Router node phân tích intent → `progress`
   - Progress node phân tích dữ liệu
   - Answer node tạo báo cáo tiến độ

3. Kiểm tra kết quả:
   - `progress_data` chứa thông tin tiến độ
   - `completion_percentage` có giá trị
   - `answer` chứa báo cáo tiến độ

### 5. Test General Q&A

**Mục đích**: Kiểm tra khả năng trả lời câu hỏi chung.

**Các bước test**:

1. Gửi câu hỏi chung:
   ```
   Bạn có thể làm gì?
   ```

2. Quan sát workflow:
   - Router node phân tích intent → `answer`
   - Answer node tạo câu trả lời

3. Kiểm tra kết quả:
   - `answer` chứa câu trả lời phù hợp

## Sử Dụng Giao Diện Visual

### 1. Visualize Graph Execution

- Xem flow của graph từ node này sang node khác
- Quan sát state transitions
- Kiểm tra thời gian thực thi của từng node

### 2. Inspect Node Outputs

- Click vào từng node để xem:
  - Input state
  - Output state
  - Execution time
  - Errors (nếu có)

### 3. Debug State

- Xem toàn bộ state tại mỗi bước
- Kiểm tra các trường trong state
- Tìm lỗi trong data flow

### 4. Test với Different Inputs

- Thử nhiều loại messages khác nhau
- Test với các file formats khác nhau
- Kiểm tra edge cases

## Debugging và Troubleshooting

### 1. Server Không Khởi Động

**Vấn đề**: `langgraph dev` không chạy

**Giải pháp**:
- Kiểm tra `GOOGLE_API_KEY` đã được set
- Đảm bảo đã cài đặt dependencies: `pip install -e .`
- Kiểm tra `langgraph.json` tồn tại và đúng format
- Xem logs để tìm lỗi cụ thể

### 2. Graph Không Tìm Thấy

**Vấn đề**: Studio không thấy graph `chatbot`

**Giải pháp**:
- Kiểm tra `src/langchain_chatbot/graph.py` tồn tại
- Đảm bảo biến `graph` được export
- Kiểm tra path trong `langgraph.json` đúng với cấu trúc project

### 3. Import Errors

**Vấn đề**: Lỗi import khi chạy graph

**Giải pháp**:
- Cài đặt package: `pip install -e .`
- Kiểm tra Python path bao gồm project root
- Kiểm tra tất cả dependencies trong `pyproject.toml` đã được cài đặt

### 4. File Upload Không Hoạt Động

**Vấn đề**: File không được upload hoặc xử lý

**Giải pháp**:
- Kiểm tra `file_path` trong state có đúng không
- Kiểm tra quyền ghi vào `./storage/document/`
- Kiểm tra file format có được hỗ trợ không
- Xem logs của file_upload node

### 5. Retrieval Không Trả Về Kết Quả

**Vấn đề**: Không tìm thấy documents

**Giải pháp**:
- Kiểm tra vector DB đã có documents chưa (upload file trước)
- Kiểm tra `CHROMA_PERSIST_DIR` đúng path
- Kiểm tra embedding model hoạt động
- Xem logs của retrieval node

### 6. API Key Errors

**Vấn đề**: Lỗi về API key

**Giải pháp**:
- Kiểm tra `.env` file có `GOOGLE_API_KEY`
- Hoặc export environment variable
- Đảm bảo API key hợp lệ và có quota

## Test Cases Mẫu

### Test Case 1: Upload Text File và Tạo Summary

**Input**:
```json
{
  "messages": [{"type": "text", "text": "Upload file này và tổng hợp thông tin"}],
  "file_path": "./document/test_document.txt"
}
```

**Expected Output**:
- `processing_status`: `"completed"`
- `file_path`: Path trong `storage/document/`
- `metadata.file_upload_completed`: `true`
- `answer`: Summary của file (ít nhất 50 ký tự)

### Test Case 2: URL Processing và Learning

**Input**:
```json
{
  "messages": [{"type": "text", "text": "Learn from https://www.python.org/about/"}]
}
```

**Expected Output**:
- `processing_status`: `"completed"`
- `metadata.url_processing_completed`: `true`
- `metadata.url`: URL đã fetch
- `metadata.saved_file_path`: Path đến file đã lưu trong `document/`
- `answer`: Summary của content từ URL (ít nhất 50 ký tự)

### Test Case 3: Câu Hỏi về Nội Dung Tài Liệu

**Input**:
```json
{
  "messages": [{"type": "text", "text": "Ngân sách dự án là bao nhiêu?"}]
}
```

**Expected Output**:
- `retrieved_documents`: Không rỗng
- `answer`: Chứa thông tin về ngân sách
- `sources`: Có ít nhất 1 source

### Test Case 4: Câu Hỏi Chung

**Input**:
```json
{
  "messages": [{"type": "text", "text": "Bạn có thể làm gì?"}]
}
```

**Expected Output**:
- `answer`: Câu trả lời về khả năng của chatbot
- `intent`: Được phân tích đúng

### Test Case 5: Upload Multiple Files

**Input**:
```json
{
  "messages": [{"type": "text", "text": "Upload các file này"}],
  "file_path": "./document/file1.txt"
}
```

Sau đó upload file thứ 2:
```json
{
  "messages": [{"type": "text", "text": "Upload file này nữa"}],
  "file_path": "./document/file2.txt"
}
```

**Expected Output**:
- Cả 2 file đều được lưu và index
- Có thể query về cả 2 file

### Test Case 6: Complex Query với Multiple Documents

**Input**:
```json
{
  "messages": [{"type": "text", "text": "So sánh ngân sách của 2 dự án"}]
}
```

**Expected Output**:
- `retrieved_documents`: Chứa thông tin từ nhiều documents
- `answer`: So sánh được thực hiện
- `sources`: Nhiều sources được trích dẫn

## Best Practices

### 1. Test Từng Node Riêng Lẻ

- Bắt đầu với router node để đảm bảo routing đúng
- Test từng node một để isolate issues
- Kiểm tra state transitions giữa các nodes

### 2. Sử Dụng Visual Interface

- Quan sát graph execution flow
- Kiểm tra state tại mỗi node
- Sử dụng breakpoints nếu có

### 3. Log và Monitor

- Xem logs của server để catch errors
- Monitor execution time của từng node
- Kiểm tra memory usage

### 4. Test với Real Data

- Test với các file thực tế
- Test với các câu hỏi thực tế
- Kiểm tra performance với large files

### 5. Clean Up

- Xóa test files sau khi test
- Reset vector DB nếu cần
- Clear state giữa các test runs

## Tài Liệu Tham Khảo

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Studio Guide](./LANGCHAIN_STUDIO.md)
- [Troubleshooting Guide](./TROUBLESHOOTING.md)
- [Testing Strategy](../../testing/TESTING_STRATEGY.md)

## Lưu Ý

- LangGraph Studio có thể có giới hạn về file size
- Một số file formats có thể không được hỗ trợ trực tiếp trong Studio
- Đảm bảo vector DB được persist đúng cách để không mất dữ liệu
- Kiểm tra API quota để tránh hết quota khi test nhiều

