Kiến trúc chi tiết — AI Project Management Assistant (Xây dựng)
1. Tổng quan hệ thống
Hệ thống trợ lý AI được thiết kế để hỗ trợ quản lý dự án xây dựng, bao gồm: - Upload & lưu trữ tài liệu - Truy vấn thông tin từ kho lưu trữ (Drive/Teams) - Theo dõi tiến độ dự án - Trích xuất & phân tích tài liệu - Trả lời câu hỏi người dùng dựa trên kiến thức nội bộ
2. Thành phần kiến trúc
2.1 Agents
1. Supervisor Agent
Điều phối toàn bộ LangGraph workflow
Phân loại intent
Gọi các agent con/nodes phù hợp
2. Document Intelligence Agent
OCR, parsing, extract text
Chunk + embed + index vào VectorDB
Nhận dạng loại tài liệu (hợp đồng, quy trình, bản vẽ…)
3. Retrieval Agent
Semantic search
Keyword filtering
Hybrid retrieval từ VectorDB
4. Project Manager Agent
Phân tích tiến độ
Đọc timeline/gantt
So sánh baseline vs actual
Tạo báo cáo tiến độ
5. File Manager Agent
Upload/download file
Kết nối Google Drive / MS Teams
Lưu metadata

2.2 Nodes
RouterNode
Xác định ý định người dùng: hỏi tài liệu, hỏi tiến độ, upload file…
FileUploadNode
Nhận file → lưu → extract → embed → index
DocumentParsingNode
OCR + extract tables
Chuẩn hoá dữ liệu
RetrievalNode
Semantic + keyword search
ProgressNode
Tính % hoàn thành
Phân tích dữ liệu từ file Excel/PDF
AnswerNode
Tổng hợp câu trả lời
Format đầu ra
Trích dẫn nguồn

2.3 Tools
FileStorage Tool — lưu / đọc file
DocumentProcessing Tool — OCR / PDF / DOCX parsing
VectorDB Tool — add/search documents
ProjectTool — phân tích tiến độ
PythonTool — xử lý dữ liệu (bảng, gantt)
Drive/Teams Connector Tool — đồng bộ tài liệu

3. MCP servers đề xuất
filesystem — quản lý file backend
google-drive-mcp — truy cập Drive
sharepoint-mcp — truy cập Teams / SharePoint
pdf-tools-mcp — OCR & xử lý PDF nâng cao
excel-tools-mcp — đọc Gantt/excel
qdrant-mcp — VectorDB nhanh & nhẹ
python-mcp — execute code để phân tích dữ liệu

4. Sơ đồ tổng quan
User → Supervisor Agent → RouterNode     ├─ FileUploadNode → DocumentParsingNode → VectorDB     ├─ RetrievalNode → VectorDB → AnswerNode     ├─ ProgressNode → PythonTool → AnswerNode     └─ DirectLLM → AnswerNode

5. Lợi ích kiến trúc
Dễ mở rộng
Async workflow tối ưu hiệu năng
Có thể gắn thêm tool/agent mà không phá vỡ kiến trúc
Dễ track bằng LangSmith