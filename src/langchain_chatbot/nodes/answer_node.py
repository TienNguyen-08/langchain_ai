"""AnswerNode - Synthesize answers, format output, and cite sources."""

from pathlib import Path
from typing import Any, Dict

from typing_extensions import TypedDict
from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from ..tools.thinking_tool import apply_thinking_before_answer
from .node_prompts import ANSWER_RAG_SYSTEM_PROMPT


class AnswerState(TypedDict):
    """State for Answer Node."""
    messages: list[BaseMessage]
    query: str
    retrieved_documents: list[Document]
    progress_data: Dict[str, Any]
    answer: str
    sources: list[Dict[str, Any]]
    metadata: Dict[str, Any]


class AnswerNode:
    """AnswerNode synthesizes final answers.
    
    Responsibilities:
    - Synthesize answers
    - Format output
    - Cite sources
    """
    
    def __init__(self, llm: BaseChatModel, document_indexer: Any = None):
        """Initialize Answer Node.
        
        Args:
            llm: Language model for answer generation
            document_indexer: Document indexer tool for folder indexing
        """
        self.llm = llm
        self.document_indexer = document_indexer
    
    def _extract_conversation_history(self, messages: list[BaseMessage], max_turns: int = 5) -> list[BaseMessage]:
        """Extract conversation history from messages, excluding the last human message.
        
        This provides context from previous conversation turns to help the LLM
        understand references to earlier messages.
        
        Args:
            messages: List of all messages in the conversation
            max_turns: Maximum number of previous turns to include (default: 5)
            
        Returns:
            List of previous messages (excluding the current query)
        """
        if not messages or len(messages) <= 1:
            return []
        
        # Find the index of the last human message (current query)
        # We want to exclude this and any messages after it
        last_human_idx = -1
        for i in range(len(messages) - 1, -1, -1):
            msg = messages[i]
            is_human = False
            if isinstance(msg, HumanMessage):
                is_human = True
            elif isinstance(msg, dict):
                msg_type = str(msg.get("type", "")).lower()
                msg_role = str(msg.get("role", "")).lower()
                if msg_type in ["human", "text", "user"] or msg_role in ["user", "human"]:
                    is_human = True
            
            if is_human:
                last_human_idx = i
                break
        
        # If we found a human message, exclude it and everything after it
        # Otherwise, exclude just the last message
        if last_human_idx >= 0:
            history = messages[:last_human_idx]
        else:
            history = messages[:-1]
        
        # Limit to last max_turns * 2 messages (each turn has user + assistant)
        # This keeps context manageable while preserving recent conversation
        if len(history) > max_turns * 2:
            history = history[-(max_turns * 2):]
        
        return history
    
    async def __call__(self, state: AnswerState) -> AnswerState:
        """Process answer generation workflow.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with generated answer
        """
        # Always derive query from the latest human/user message in the thread.
        # This ensures we answer the most recent user question, not an older one.
        query = ""
        if state.get("messages"):
            messages = state["messages"]
            last_human_msg: BaseMessage | dict | None = None
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    last_human_msg = msg
                    break
                if isinstance(msg, dict):
                    # Check if it's a human/user message in dict format
                    msg_type = str(msg.get("type", "")).lower()
                    msg_role = str(msg.get("role", "")).lower()
                    if msg_type in ["human", "text", "user"] or msg_role in ["user", "human"]:
                        last_human_msg = msg
                        break
            
            # Extract query from the found HumanMessage
            if last_human_msg is not None:
                if isinstance(last_human_msg, HumanMessage):
                    query = last_human_msg.content if hasattr(last_human_msg, "content") else str(last_human_msg)
                elif isinstance(last_human_msg, dict):
                    query = last_human_msg.get("text") or last_human_msg.get("content", "") or str(last_human_msg)
                else:
                    query = str(last_human_msg)
            else:
                # Fallback: use the last message if no HumanMessage found
                last_msg = messages[-1]
                if isinstance(last_msg, dict):
                    query = last_msg.get("text") or last_msg.get("content", "") or str(last_msg)
                elif hasattr(last_msg, "content"):
                    query = last_msg.content
                else:
                    query = str(last_msg)
        
        retrieved_docs = state.get("retrieved_documents", [])
        progress_data = state.get("progress_data", {})
        # Normalize metadata and intent
        metadata = state.get("metadata", {}) or {}
        intent = metadata.get("intent", state.get("intent", ""))
        metadata["intent"] = intent
        state["metadata"] = metadata
        # Check if retrieval was attempted (indicated by query being set and intent being document_query)
        retrieval_attempted = bool(query and intent == "document_query")
        folder_path = state.get("folder_path", "")
        
        # Extract conversation history for context
        conversation_history = []
        if state.get("messages"):
            conversation_history = self._extract_conversation_history(state["messages"])
        
        # Apply thinking before generating answer (deep agents pattern)
        thinking_result = None
        # Decide whether to run thinking step:
        # - Skip for pure file upload summary and folder indexing
        is_file_upload_intent = intent == "file_upload"
        should_think = bool(
            query and
            not is_file_upload_intent and
            intent != "index_folder"
        )
        
        if should_think:
            try:
                thinking_result = await apply_thinking_before_answer(
                    llm=self.llm,
                    query=query,
                    context=None,
                    retrieved_docs=retrieved_docs,
                    metadata=metadata
                )
                # Store thinking in metadata
                if thinking_result.get("has_thinking"):
                    metadata["thinking"] = thinking_result.get("thinking", "")
                    state["metadata"] = metadata
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Thinking process failed: {e}")
        
        try:
            # Check if file upload was just completed - generate summary
            # Only trigger this when the current intent is file_upload
            if (
                intent == "file_upload"
                and metadata.get("file_upload_completed")
                and metadata.get("extracted_content")
            ):
                answer = await self._generate_file_summary(metadata.get("extracted_content"), state.get("file_path", ""))
                sources = []
            # Handle folder indexing request
            elif intent == "index_folder" and self.document_indexer:
                if folder_path:
                    answer = await self._handle_folder_indexing(folder_path)
                    sources = []
                else:
                    # Try to extract folder path from query
                    answer = await self._handle_folder_indexing_from_query(query)
                    sources = []
            # Generate answer based on available data
            elif retrieved_docs and len(retrieved_docs) > 0:
                # Have relevant documents - generate answer from them
                # Use thinking result if available to inform answer generation
                answer = await self._generate_answer_from_documents(
                    query, 
                    retrieved_docs,
                    intent=intent,
                    thinking=thinking_result.get("thinking") if thinking_result and thinking_result.get("has_thinking") else None,
                    conversation_history=conversation_history
                )
                sources = self._extract_sources(retrieved_docs)
            elif progress_data:
                # Have progress data - generate answer from progress
                # Use thinking result if available
                answer = await self._generate_answer_from_progress(
                    query, 
                    progress_data,
                    thinking=thinking_result.get("thinking") if thinking_result and thinking_result.get("has_thinking") else None,
                    conversation_history=conversation_history
                )
                sources = []
            elif retrieval_attempted:
                # Retrieval was attempted but no documents found - provide helpful response
                answer = await self._generate_helpful_response(
                    query,
                    thinking=thinking_result.get("thinking") if thinking_result and thinking_result.get("has_thinking") else None,
                    conversation_history=conversation_history
                )
                sources = []
            else:
                # General query without specific context - provide helpful response
                answer = await self._generate_helpful_response(
                    query,
                    thinking=thinking_result.get("thinking") if thinking_result and thinking_result.get("has_thinking") else None,
                    conversation_history=conversation_history
                )
                sources = []
            
            # Format answer
            formatted_answer = self._format_answer(answer, sources)
            
            state["answer"] = formatted_answer
            state["sources"] = sources
            
            # Add answer as AI message
            state["messages"].append(AIMessage(content=formatted_answer))
            
        except Exception as e:
            state["answer"] = f"Error generating answer: {str(e)}"
            state["metadata"]["error"] = str(e)
        
        return state
    
    async def _generate_answer_from_documents(
        self,
        query: str,
        documents: list[Document],
        intent: str | None = None,
        thinking: str = None,
        conversation_history: list[BaseMessage] = None
    ) -> str:
        """Generate answer from retrieved documents using RAG.
        
        Args:
            query: User query
            documents: Retrieved documents
            intent: High-level intent label (e.g. document_query)
            thinking: Optional thinking result from deep agents pattern
            conversation_history: Previous conversation messages for context
            
        Returns:
            Generated answer
        """
        from langchain_core.messages import HumanMessage, SystemMessage
        
        if not documents:
            return await self._generate_helpful_response(query, conversation_history=conversation_history)
        
        conversation_history = conversation_history or []
        
        # Format documents as context with source information
        context_parts = []
        # Also build a short metadata summary to give the model more structure
        metadata_summaries = []
        # Extract key topics/entities from documents for better follow-up suggestions
        document_topics = set()
        
        for i, doc in enumerate(documents[:5], 1):  # Limit to top 5 documents
            source_info = doc.metadata.get("source", doc.metadata.get("file_path", "Unknown"))
            doc_type = doc.metadata.get("document_type", doc.metadata.get("file_type", ""))
            metadata_summaries.append(
                f"- Source {i}: {source_info}"
                + (f" (type: {doc_type})" if doc_type else "")
            )
            context_parts.append(f"[Source {i}: {source_info}]\n{doc.page_content}")
            
            # Extract potential topics from document content and source path
            content_lower = doc.page_content.lower()[:500]  # First 500 chars for efficiency
            source_lower = str(source_info).lower()
            
            # Look for key terms that indicate topics
            if any(term in content_lower or term in source_lower for term in ["pmp", "quy trình", "process"]):
                document_topics.add("quy trình PMP")
            if any(term in content_lower or term in source_lower for term in ["wbs", "phân rã", "scope"]):
                document_topics.add("WBS và phân rã phạm vi")
            if any(term in content_lower or term in source_lower for term in ["rủi ro", "risk", "rui_ro"]):
                document_topics.add("quản lý rủi ro")
            if any(term in content_lower or term in source_lower for term in ["chi phí", "cost", "budget", "ngân sách"]):
                document_topics.add("quản lý chi phí")
            if any(term in content_lower or term in source_lower for term in ["tiến độ", "schedule", "timeline"]):
                document_topics.add("quản lý tiến độ")
            if any(term in content_lower or term in source_lower for term in ["stakeholder", "bên liên quan"]):
                document_topics.add("quản lý stakeholder")
            if any(term in content_lower or term in source_lower for term in ["thi công", "construction", "execution"]):
                document_topics.add("thi công dự án")
            if any(term in content_lower or term in source_lower for term in ["nghiệm thu", "acceptance", "delivery"]):
                document_topics.add("nghiệm thu")
            if any(term in content_lower or term in source_lower for term in ["le bruder", "baumarkt", "le_bruder"]):
                document_topics.add("Le Bruder E&C")
        
        context = "\n\n---\n\n".join(context_parts)
        metadata_summary = "\n".join(metadata_summaries)
        
        # Build topics summary for follow-up suggestions
        topics_summary = ""
        if document_topics:
            topics_list = sorted(list(document_topics))[:5]
            topics_summary = f"\n\nKey topics available in the context: {', '.join(topics_list)}"
        
        # Enhanced RAG prompt with thinking integration
        thinking_section = ""
        if thinking:
            thinking_section = f"""

Your previous thinking about this question:
{thinking}

Use this thinking to inform your answer, but ensure your answer is based on the provided context."""
        
        # Build conversation history section if available
        conversation_context = ""
        if conversation_history:
            history_text = []
            for msg in conversation_history:
                if isinstance(msg, HumanMessage):
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    history_text.append(f"User: {content}")
                elif isinstance(msg, AIMessage):
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    history_text.append(f"Assistant: {content}")
                elif isinstance(msg, dict):
                    role = msg.get("role", msg.get("type", "user"))
                    content = msg.get("content", msg.get("text", str(msg)))
                    if role in ["user", "human"]:
                        history_text.append(f"User: {content}")
                    elif role in ["assistant", "ai"]:
                        history_text.append(f"Assistant: {content}")
            
            if history_text:
                conversation_context = f"""

Previous conversation context (for reference - the user may be referring to earlier messages):
{chr(10).join(history_text)}

Current question (answer this one):"""
        
        system_prompt = ANSWER_RAG_SYSTEM_PROMPT

        intent_line = f"High-level intent: {intent}" if intent else "High-level intent: (not specified)"

        user_prompt = f"""You are answering a question based on internal company documents about construction project management.

DOMAIN: All questions about "dự án" (projects), "checklist", "quy trình" (processes), or project management refer to CONSTRUCTION PROJECTS. Do NOT ask users to clarify project type - assume construction projects.

{intent_line}

Context metadata summary:
{metadata_summary}
{topics_summary}

Full context from documents:
{context}
{thinking_section}{conversation_context}

User question:
{query}

Task:
1. Provide a clear, specific answer based ONLY on the context above.
2. If the answer is yes/no in nature, state the yes/no explicitly first, then give a short explanation with evidence.
3. If the context is incomplete, say what you can answer and what is missing.
4. Do not invent company-specific facts that are not visible in the context.
5. Consider the conversation history - if the user's question references something from earlier messages, use that context to provide a better answer.
6. IMPORTANT: Never ask users what type of project they mean (IT, construction, marketing, etc.) - always assume construction projects.
7. IMPORTANT: At the end, suggest 1–3 short follow-up questions that the user could ask next. These follow-up questions MUST be about information that is ACTUALLY PRESENT in the context above. Use the key topics listed above and specific details, entities, or concepts mentioned in the provided documents to create relevant follow-up questions. Do NOT suggest questions about topics not covered in the context. The follow-up questions should be written in the same language as the user's question."""
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            response = await self.llm.ainvoke(messages)
            return response.content if hasattr(response, "content") else str(response)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error generating answer: {e}", exc_info=True)
            return f"I encountered an error while generating an answer. Please try again or rephrase your question."
    
    async def _generate_answer_from_progress(
        self,
        query: str,
        progress_data: Dict[str, Any],
        thinking: str = None,
        conversation_history: list[BaseMessage] = None
    ) -> str:
        """Generate answer from progress data.
        
        Args:
            query: User query
            progress_data: Progress analysis data
            thinking: Optional thinking result from deep agents pattern
            conversation_history: Previous conversation messages for context
            
        Returns:
            Generated answer
        """
        # TODO: Implement progress-based answer generation
        # 1. Format progress data
        # 2. Use LLM to generate answer
        # 3. Return answer
        
        conversation_history = conversation_history or []
        
        completion = progress_data.get("overall_completion", 0.0) * 100
        tasks_completed = progress_data.get("tasks_completed", 0)
        tasks_total = progress_data.get("tasks_total", 0)
        
        thinking_section = ""
        if thinking:
            thinking_section = f"""

Your previous thinking about this question:
{thinking}

Use this thinking to inform your answer."""
        
        # Build conversation history section if available
        conversation_context = ""
        if conversation_history:
            history_text = []
            for msg in conversation_history:
                if isinstance(msg, HumanMessage):
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    history_text.append(f"User: {content}")
                elif isinstance(msg, AIMessage):
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    history_text.append(f"Assistant: {content}")
                elif isinstance(msg, dict):
                    role = msg.get("role", msg.get("type", "user"))
                    content = msg.get("content", msg.get("text", str(msg)))
                    if role in ["user", "human"]:
                        history_text.append(f"User: {content}")
                    elif role in ["assistant", "ai"]:
                        history_text.append(f"Assistant: {content}")
            
            if history_text:
                conversation_context = f"""

Previous conversation context (for reference):
{chr(10).join(history_text)}

Current question:"""
        
        prompt = f"""Based on the following project progress data, answer the user's question.
        
Progress Data:
- Overall Completion: {completion:.1f}%
- Tasks Completed: {tasks_completed}/{tasks_total}
{thinking_section}{conversation_context}

Question: {query}

Answer:"""
        
        response = await self.llm.ainvoke(prompt)
        return response.content if hasattr(response, "content") else str(response)
    
    async def _generate_helpful_response(
        self, 
        query: str, 
        thinking: str = None,
        conversation_history: list[BaseMessage] = None
    ) -> str:
        """Generate helpful response when no relevant documents found.
        
        This response tells the user what the bot CAN help with.
        
        Args:
            query: User query
            thinking: Optional thinking result from deep agents pattern
            conversation_history: Previous conversation messages for context
            
        Returns:
            Helpful response listing capabilities
        """
        conversation_history = conversation_history or []
        
        # Check if there are any indexed documents to suggest questions about
        available_topics = []
        if self.document_indexer:
            try:
                indexed_files = self.document_indexer.get_indexed_files()
                if indexed_files:
                    # Extract topics from file paths and document metadata
                    topics = set()
                    for file_path in indexed_files[:30]:  # Check first 30 files
                        path_str = str(file_path).lower()
                        file_name = Path(file_path).stem.lower()
                        
                        # Extract meaningful topic names from paths
                        if "quanlyduan" in path_str or "quan_ly_du_an" in path_str:
                            topics.add("quản lý dự án / project management")
                        if "pmp" in path_str or "quy_trinh" in path_str:
                            topics.add("PMP process / quy trình quản lý dự án")
                        if "baumarkt" in path_str or "le_bruder" in path_str or "lebruder" in path_str:
                            topics.add("Le Bruder E&C / Baumarkt")
                        if "risk" in path_str or "rui_ro" in path_str:
                            topics.add("quản lý rủi ro / risk management")
                        if "stakeholder" in path_str:
                            topics.add("quản lý stakeholder")
                        if "wbs" in path_str or "phan_ra" in path_str:
                            topics.add("WBS / phân rã phạm vi")
                        if "chi_phi" in path_str or "cost" in path_str or "khoi_luong" in path_str:
                            topics.add("quản lý chi phí / cost management")
                        if "tien_do" in path_str or "schedule" in path_str or "progress" in path_str:
                            topics.add("quản lý tiến độ / schedule management")
                        if "chat_luong" in path_str or "quality" in path_str:
                            topics.add("quản lý chất lượng / quality management")
                        if "thi_cong" in path_str or "construction" in path_str:
                            topics.add("thi công / construction")
                        if "nghiem_thu" in path_str or "acceptance" in path_str:
                            topics.add("nghiệm thu / acceptance")
                        if "hop_dong" in path_str or "contract" in path_str:
                            topics.add("hợp đồng / contracts")
                        if "template" in path_str or "bieu_mau" in path_str or "checklist" in path_str:
                            topics.add("biểu mẫu và checklist / templates and checklists")
                    
                    if topics:
                        available_topics = sorted(list(topics))[:5]  # Limit to 5 topics, sorted
            except Exception:
                pass
        
        capabilities = [
            "I can provide information about projects in the company",
            "I can help you find documents, contracts, procedures, and reports",
            "I can analyze project progress and timelines",
            "I can answer questions about company documents and policies",
            "I can help you search through uploaded documents",
            "I can process and analyze PDF, DOCX, Excel, and text files",
        ]
        
        thinking_section = ""
        if thinking:
            thinking_section = f"""

Your previous thinking about this question:
{thinking}

Use this thinking to provide a more thoughtful response."""
        
        # Build conversation history section if available
        conversation_context = ""
        if conversation_history:
            history_text = []
            for msg in conversation_history:
                if isinstance(msg, HumanMessage):
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    history_text.append(f"User: {content}")
                elif isinstance(msg, AIMessage):
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    history_text.append(f"Assistant: {content}")
                elif isinstance(msg, dict):
                    role = msg.get("role", msg.get("type", "user"))
                    content = msg.get("content", msg.get("text", str(msg)))
                    if role in ["user", "human"]:
                        history_text.append(f"User: {content}")
                    elif role in ["assistant", "ai"]:
                        history_text.append(f"Assistant: {content}")
            
            if history_text:
                conversation_context = f"""

Previous conversation context (for reference - the user may be referring to earlier messages):
{chr(10).join(history_text)}

Current question:"""
        
        # Build available topics section
        topics_section = ""
        if available_topics:
            topics_section = f"""

I have indexed documents about the following topics that you can ask about:
{chr(10).join(f"- {topic}" for topic in available_topics)}"""
        
        prompt = f"""The user asked: "{query}"
{thinking_section}{conversation_context}

I don't have relevant information about this specific topic in my knowledge base. However, I can help you with the following:

{chr(10).join(f"- {capability}" for capability in capabilities)}
{topics_section}

Please let me know how I can assist you with these capabilities, or upload relevant documents if you'd like me to learn about new topics.

IMPORTANT: After your main response, suggest 1–3 short follow-up questions the user could ask next. These questions MUST be about topics that I actually have information about (based on the available topics listed above, if any). If I have indexed documents about specific topics, suggest questions about those topics. If I don't have specific topics available, suggest general questions about document search or file upload. Do NOT suggest questions about topics I don't have information about. The follow-up questions must be in the same language as the user's question.

Respond in a friendly and helpful manner in the same language as the user's question. Keep the response concise and welcoming."""
        
        response = await self.llm.ainvoke(prompt)
        return response.content if hasattr(response, "content") else str(response)
    
    def _extract_sources(self, documents: list[Document]) -> list[Dict[str, Any]]:
        """Extract source information from documents with enhanced formatting.
        
        Args:
            documents: Retrieved documents
            
        Returns:
            List of source metadata
        """
        sources = []
        seen_sources = set()
        
        for doc in documents:
            # Get source identifier
            source_path = doc.metadata.get("source") or doc.metadata.get("file_path", "Unknown")
            
            # Avoid duplicates
            if source_path in seen_sources:
                continue
            seen_sources.add(source_path)
            
            source = {
                "source": source_path,
                "content_preview": doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content,
                "document_type": doc.metadata.get("document_type", "unknown"),
                "page": doc.metadata.get("page", doc.metadata.get("chunk_index", "N/A")),
                "metadata": doc.metadata,
            }
            sources.append(source)
        
        return sources
    
    def _format_answer(self, answer: str, sources: list[Dict[str, Any]]) -> str:
        """Format answer without source citations.
        
        Args:
            answer: Generated answer
            sources: List of sources (not displayed, kept for internal tracking)
            
        Returns:
            Formatted answer without citations
        """
        # Return answer without sources section
        return answer
    
    async def _generate_file_summary(self, extracted_content: Dict[str, Any], file_path: str) -> str:
        """Generate summary of uploaded file content.
        
        Args:
            extracted_content: Extracted content from file (text, tables, metadata)
            file_path: Path to the uploaded file (saved in document folder)
            
        Returns:
            Summary of the file content
        """
        text = extracted_content.get("text", "")
        tables = extracted_content.get("tables", [])
        metadata = extracted_content.get("metadata", {})
        
        # Build context for summary
        context_parts = []
        
        if text:
            # Limit text length for prompt
            text_preview = text[:3000] if len(text) > 3000 else text
            context_parts.append(f"Text content:\n{text_preview}")
            if len(text) > 3000:
                context_parts.append(f"\n(Total text length: {len(text)} characters)")
        
        if tables:
            context_parts.append(f"\n\nFound {len(tables)} table(s):")
            for i, table in enumerate(tables[:3], 1):  # Show first 3 tables
                if isinstance(table, dict):
                    sheet_name = table.get("sheet_name", f"Table {i}")
                    rows = table.get("rows", 0)
                    context_parts.append(f"- {sheet_name}: {rows} rows")
        
        file_name = Path(file_path).name if file_path else "uploaded file"
        file_type = metadata.get("file_type", "")
        pages = metadata.get("pages", 0)
        
        context = "\n".join(context_parts) if context_parts else "No extractable content found."
        
        prompt = f"""Bạn đã upload và lưu file thành công vào thư mục document: {file_name}
File type: {file_type}
Pages: {pages if pages > 0 else 'N/A'}

File đã được đọc từ thư mục document và nội dung đã được trích xuất:

{context}

Hãy tạo một bản tổng hợp ngắn gọn về nội dung của file này bằng tiếng Việt. Tổng hợp nên bao gồm:
1. Loại tài liệu (nếu có thể xác định)
2. Các thông tin chính trong file
3. Số lượng bảng/biểu (nếu có)
4. Tóm tắt nội dung chính

Hãy viết một cách tự nhiên và dễ hiểu."""
        
        response = await self.llm.ainvoke(prompt)
        summary = response.content if hasattr(response, "content") else str(response)
        
        # Add file location info and note that user can ask questions
        file_location = f"\n\n📁 File đã được lưu và đọc từ thư mục: document/{file_name}"
        note = "\n\n💡 Bạn có thể hỏi tôi về nội dung trong file này, tôi sẽ trả lời dựa trên thông tin đã được trích xuất."
        return summary + file_location + note
    
    async def _handle_folder_indexing(self, folder_path: str) -> str:
        """Handle folder indexing request.
        
        Args:
            folder_path: Path to folder to index
            
        Returns:
            Response message about indexing result
        """
        if not self.document_indexer:
            return "Document indexer is not available. Cannot index folder."
        
        try:
            result = await self.document_indexer._arun(
                operation="index_folder",
                folder_path=folder_path
            )
            
            if result.get("success"):
                indexed_count = result.get("indexed_count", 0)
                failed_count = result.get("failed_count", 0)
                response = f"✅ Successfully indexed {indexed_count} document(s) from folder: {folder_path}\n\n"
                
                if failed_count > 0:
                    response += f"⚠️ {failed_count} file(s) failed to index.\n"
                    failed_files = result.get("failed_files", [])
                    for failed in failed_files[:5]:  # Show first 5 failures
                        response += f"  - {failed.get('file', 'unknown')}: {failed.get('error', 'Unknown error')}\n"
                
                response += "\nYou can now ask questions about the documents in this folder!"
                return response
            else:
                return f"❌ Failed to index folder: {result.get('error', 'Unknown error')}"
        except Exception as e:
            return f"❌ Error indexing folder: {str(e)}"
    
    async def _handle_folder_indexing_from_query(self, query: str) -> str:
        """Extract folder path from query and index it.
        
        Args:
            query: User query that may contain folder path
            
        Returns:
            Response message about indexing result
        """
        # Try to extract folder path from query
        # Look for paths that start with / or contain common folder indicators
        import re
        # Match paths like "/path/to/folder" or "folder path: /path/to/folder"
        path_pattern = r'(?:folder|path|directory)[\s:]*([/\~][^\s]+|\./[^\s]+)'
        match = re.search(path_pattern, query, re.IGNORECASE)
        
        if match:
            folder_path = match.group(1).strip()
            return await self._handle_folder_indexing(folder_path)
        else:
            return """Please provide the folder path to index. You can:
1. Set 'folder_path' in the Input panel, or
2. Include the path in your message like: "index folder /path/to/documents"

Example: "Index folder /Users/username/documents"
"""

