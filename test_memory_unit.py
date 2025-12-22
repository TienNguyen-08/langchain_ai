"""Unit test for conversation memory extraction (no API key required)."""

from langchain_core.messages import HumanMessage, AIMessage
from src.langchain_chatbot.nodes.answer_node import AnswerNode


def test_conversation_history_extraction():
    """Test conversation history extraction logic."""
    print("=" * 60)
    print("Unit Test: Conversation History Extraction")
    print("=" * 60)
    
    # Create a mock LLM (we won't actually call it)
    class MockLLM:
        pass
    
    answer_node = AnswerNode(llm=MockLLM())
    
    # Test Case 1: Simple conversation
    print("\n📝 Test Case 1: Simple conversation with 2 turns")
    messages1 = [
        HumanMessage(content="Hello"),
        AIMessage(content="Hi! How can I help?"),
        HumanMessage(content="Tell me about Project Alpha")  # Current query
    ]
    
    history1 = answer_node._extract_conversation_history(messages1)
    print(f"   Messages: {len(messages1)}")
    print(f"   History: {len(history1)} messages")
    print(f"   Expected: {len(messages1) - 1} messages")
    
    assert len(history1) == 2, f"Expected 2 messages in history, got {len(history1)}"
    assert isinstance(history1[0], HumanMessage), "First message should be HumanMessage"
    assert isinstance(history1[1], AIMessage), "Second message should be AIMessage"
    print("   ✅ PASS: History correctly excludes last human message")
    
    # Test Case 2: Longer conversation
    print("\n📝 Test Case 2: Longer conversation (5 turns)")
    messages2 = [
        HumanMessage(content="Hello"),
        AIMessage(content="Hi!"),
        HumanMessage(content="Tell me about Project Alpha"),
        AIMessage(content="Project Alpha is a customer portal project."),
        HumanMessage(content="What about its timeline?"),
        AIMessage(content="It's expected to finish in June 2024."),
        HumanMessage(content="Who is working on it?")  # Current query
    ]
    
    history2 = answer_node._extract_conversation_history(messages2)
    print(f"   Messages: {len(messages2)}")
    print(f"   History: {len(history2)} messages")
    print(f"   Expected: {len(messages2) - 1} messages")
    
    assert len(history2) == 6, f"Expected 6 messages in history, got {len(history2)}"
    print("   ✅ PASS: History correctly excludes last human message")
    
    # Test Case 3: Conversation with max_turns limit
    print("\n📝 Test Case 3: Conversation with max_turns limit (max 5 turns = 10 messages)")
    messages3 = [
        HumanMessage(content=f"Message {i}") if i % 2 == 0 else AIMessage(content=f"Response {i}")
        for i in range(20)  # 10 turns = 20 messages
    ]
    messages3.append(HumanMessage(content="Current query"))  # Add current query
    
    history3 = answer_node._extract_conversation_history(messages3, max_turns=5)
    print(f"   Total messages: {len(messages3)}")
    print(f"   History: {len(history3)} messages")
    print(f"   Expected: max 10 messages (5 turns * 2)")
    
    assert len(history3) <= 10, f"Expected max 10 messages, got {len(history3)}"
    print("   ✅ PASS: History correctly limited to max_turns")
    
    # Test Case 4: Single message (no history)
    print("\n📝 Test Case 4: Single message (no history)")
    messages4 = [HumanMessage(content="First message")]
    
    history4 = answer_node._extract_conversation_history(messages4)
    print(f"   Messages: {len(messages4)}")
    print(f"   History: {len(history4)} messages")
    print(f"   Expected: 0 messages (no history)")
    
    assert len(history4) == 0, f"Expected 0 messages in history, got {len(history4)}"
    print("   ✅ PASS: No history for single message")
    
    # Test Case 5: Empty messages
    print("\n📝 Test Case 5: Empty messages list")
    messages5 = []
    
    history5 = answer_node._extract_conversation_history(messages5)
    print(f"   Messages: {len(messages5)}")
    print(f"   History: {len(history5)} messages")
    print(f"   Expected: 0 messages")
    
    assert len(history5) == 0, f"Expected 0 messages in history, got {len(history5)}"
    print("   ✅ PASS: No history for empty messages")
    
    print("\n" + "=" * 60)
    print("✅ All unit tests passed!")
    print("=" * 60)
    return True


def test_conversation_history_with_dict_messages():
    """Test conversation history extraction with dict-format messages."""
    print("\n" + "=" * 60)
    print("Unit Test: Conversation History with Dict Messages")
    print("=" * 60)
    
    class MockLLM:
        pass
    
    answer_node = AnswerNode(llm=MockLLM())
    
    # Test with mixed message formats (dict and BaseMessage)
    print("\n📝 Test Case: Mixed message formats")
    messages = [
        {"type": "human", "text": "Hello"},
        {"type": "ai", "text": "Hi!"},
        HumanMessage(content="Tell me about Project Alpha"),
        AIMessage(content="Project Alpha is a customer portal."),
        {"role": "user", "content": "What about its timeline?"}  # Current query
    ]
    
    history = answer_node._extract_conversation_history(messages)
    print(f"   Messages: {len(messages)}")
    print(f"   History: {len(history)} messages")
    print(f"   Expected: {len(messages) - 1} messages")
    
    assert len(history) == 4, f"Expected 4 messages in history, got {len(history)}"
    print("   ✅ PASS: History correctly extracted from mixed formats")
    
    print("\n" + "=" * 60)
    print("✅ All dict message tests passed!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    try:
        test_conversation_history_extraction()
        test_conversation_history_with_dict_messages()
        print("\n🎉 All unit tests completed successfully!")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        raise



