# Tổng Hợp Nội Dung Notebook: Tạo ReAct Agent

## Giới Thiệu

Notebook này hướng dẫn cách xây dựng một **ReAct Agent** (Reasoning and Acting Agent) sử dụng LangGraph. Đây là một agent AI kết hợp suy luận (reasoning) và hành động (acting) để giải quyết các nhiệm vụ phức tạp.

## 1. ReAct Agent Là Gì?

**ReAct Agent** là một agent AI sử dụng framework "Reasoning and Acting" để kết hợp:
- **Suy luận theo chuỗi** (Chain-of-Thought reasoning)
- **Sử dụng công cụ bên ngoài** (External tool use)

### Cách Hoạt Động

Agent hoạt động theo một vòng lặp:

1. **LLM xem xét ngữ cảnh**: Bao gồm danh sách các công cụ có sẵn
2. **Quyết định có cần gọi tool không**: LLM phân tích và quyết định
3. **Chọn và gọi tool**: Nếu cần, LLM chọn tool phù hợp và tạo lời gọi tool
4. **Tool node thực thi**: Tool được thực thi và trả về kết quả (observations)
5. **LLM nhận kết quả**: Sử dụng kết quả để thông báo hành động tiếp theo
6. **Lặp lại**: Tiếp tục cho đến khi đạt điều kiện dừng

### Các Thành Phần

- **LLM** (Large Language Model): Mô hình ngôn ngữ lớn
- **Tools**: Tập hợp các công cụ agent có thể sử dụng
- **Prompt**: Hướng dẫn cho agent

## 2. Xây Dựng Agent Với Tools

### Ví Dụ: Calculator Tool

Notebook bắt đầu với một ví dụ đơn giản - tạo một agent có thể sử dụng công cụ máy tính:

```python
@tool
def calculator(operation, a, b):
    """Máy tính hai số"""
    # Thực hiện các phép toán: add, subtract, multiply, divide
```

### Tạo Agent

Sử dụng `create_react_agent` từ LangGraph:

```python
agent = create_react_agent(
    model,           # LLM model
    tools,           # Danh sách tools
    prompt,          # System prompt
).with_config({"recursion_limit": 20})  # Giới hạn số bước
```

### Chạy Agent

```python
result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": "What is 3.1 * 4.2?"
    }]
})
```

## 3. Graph, State và Messages

### Graph (Đồ Thị)

Khi tạo agent, LangGraph tự động tạo một đồ thị xử lý:
- **Agent Node**: Nơi LLM quyết định hành động
- **Tool Node**: Nơi các tools được thực thi
- **Luồng dữ liệu**: Messages được truyền giữa các node

### State (Trạng Thái)

State là cấu trúc dữ liệu được chia sẻ giữa các node:

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    remaining_steps: NotRequired[RemainingSteps]
```

- **messages**: Danh sách các tin nhắn (từ user, từ LLM, từ tools)
- **remaining_steps**: Số bước còn lại (được quản lý tự động)

### Messages (Tin Nhắn)

Có 3 loại messages chính:

1. **UserMessage**: Tin nhắn từ người dùng
2. **AIMessage**: Phản hồi từ LLM, có thể chứa `tool_calls`
3. **ToolMessage**: Kết quả từ tool execution

### Quy Trình Hoạt Động

```
User → LLM → Tool Calls → Tool Execution → Tool Results → LLM → Final Response
```

1. User gửi câu hỏi
2. LLM phân tích và quyết định gọi tool
3. Tool được thực thi
4. Kết quả trả về cho LLM
5. LLM tạo phản hồi cuối cùng

## 4. Truy Cập và Sửa Đổi State Trong Tools

### Custom State

Có thể mở rộng state để lưu thông tin bổ sung:

```python
class CalcState(AgentState):
    ops: Annotated[List[str], reduce_list]  # Lưu lịch sử các phép toán
```

### InjectedState

Khi tool cần truy cập state, sử dụng `InjectedState`:

```python
@tool
def calculator_wstate(
    operation, a, b,
    state: Annotated[CalcState, InjectedState],  # ← Không gửi cho LLM
    tool_call_id: Annotated[str, InjectedToolCallId]  # ← Không gửi cho LLM
):
    # Tool có thể truy cập và cập nhật state
```

**Lưu ý quan trọng**: 
- `state` và `tool_call_id` được **inject** sau khi LLM tạo tool call
- LLM không thấy các tham số này trong tool description

### Cập Nhật State

Để cập nhật state, sử dụng `Command`:

```python
return Command(
    update={
        "ops": ops,  # Cập nhật lịch sử
        "messages": [
            ToolMessage(f"{result}", tool_call_id=tool_call_id)
        ]
    }
)
```

## 5. Hooks và Structured Responses

`create_react_agent` hỗ trợ nhiều tính năng nâng cao:

### Pre-Hook
- Chèn một node **trước** agent node
- Có quyền truy cập state
- Thường dùng để: tóm tắt, nén messages, xử lý trước

### Post-Hook
- Chèn một node **sau** LLM call, **trước** tool call
- Dùng cho: human-in-the-loop, guardrails, validation

### Response Format
- Thêm node trước `END`
- Gọi `LLM.with_structured_output`
- Định dạng output theo schema và trả về trong `structured_response`

## Tóm Tắt Kiến Thức Chính

1. **ReAct Agent** = LLM + Tools + Prompt, hoạt động theo vòng lặp reasoning-acting
2. **create_react_agent** là abstraction đơn giản để tạo agent
3. **State** cho phép chia sẻ dữ liệu giữa các node
4. **InjectedState** cho phép tools truy cập state mà không làm LLM thấy
5. **Command** cho phép tools cập nhật state một cách có cấu trúc
6. **Hooks** cho phép tùy chỉnh luồng xử lý

## Lợi Ích Của LangGraph

- **Memory**: Hỗ trợ memory ngắn hạn và dài hạn
- **Human-in-the-loop**: Có thể tạm dừng để chờ phản hồi từ người
- **Streaming**: Streaming real-time của agent state và tokens
- **Deployment**: Công cụ triển khai với LangGraph Platform, Studio, LangSmith


