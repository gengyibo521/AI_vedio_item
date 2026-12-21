"""
AI智能问答与知识库页面 - 基于RAG的智能问答
"""
import streamlit as st

from app.rag.core.rag_service import RAGService


def render():
    st.title("🤖 AI智能问答")
    st.markdown("基于知识库的智能问答服务")
    st.markdown("💡 提示：通过左侧边栏上传和管理知识库文件，AI将基于知识库内容回答问题")
    st.markdown("---")

    # 初始化服务
    if 'rag_service' not in st.session_state:
        with st.spinner("正在加载AI模型..."):
            try:
                st.session_state['rag_service'] = RAGService()
            except Exception as e:
                st.error(f"AI模型加载失败: {str(e)}")
                st.info("请检查DashScope API密钥配置")
                return

    # 知识库状态提示
    render_knowledge_status()

    # 初始化聊天历史
    if "ai_messages" not in st.session_state:
        st.session_state["ai_messages"] = [
            {"role": "assistant", "content": "你好！我是你的AI智能问答助手。你可以通过左侧边栏上传文件来丰富我的知识库，然后向我提问，我会基于知识库内容为你提供专业解答。"}
        ]

    # 主区域：聊天界面
    st.subheader("💬 智能对话")
    
    # 显示历史消息
    for message in st.session_state["ai_messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # 获取用户输入
    if prompt := st.chat_input("请输入您的问题..."):
        # 显示用户消息
        st.chat_message("user").write(prompt)
        st.session_state["ai_messages"].append({"role": "user", "content": prompt})

        # 获取AI回复
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            with st.spinner("思考中..."):
                try:
                    # 调用RAG链路
                    response_stream = st.session_state["rag_service"].chain.stream(
                        {"input": prompt}, 
                        config={"configurable": {"session_id": "default_user"}}
                    )
                    
                    for chunk in response_stream:
                        full_response += chunk
                        message_placeholder.markdown(full_response + "▌")
                    
                    message_placeholder.markdown(full_response)
                except Exception as e:
                    error_msg = str(e)
                    if "api_key" in error_msg.lower() or "dashscope" in error_msg.lower():
                        full_response = "抱歉，API配置有误，请检查DashScope API密钥配置。"
                    else:
                        full_response = f"抱歉，我遇到了一些问题: {error_msg}"
                    message_placeholder.markdown(full_response)

        # 保存AI回复
        st.session_state["ai_messages"].append({"role": "assistant", "content": full_response})

    # 操作按钮区
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ 清空对话记录"):
            st.session_state["ai_messages"] = [
                {"role": "assistant", "content": "对话已清空。有什么我可以帮你的吗？"}
            ]
            try:
                from app.rag.core.history_store import get_history_store
                history_store = get_history_store("default_user")
                history_store.clear()
            except Exception:
                pass
            st.rerun()
    with col2:
        if st.button("📤 导出对话"):
            export_chat_history()


def render_knowledge_status():
    """渲染知识库状态提示"""
    try:
        from app.rag.core.knowledge_base import KnowledgeBaseService
        kb_service = KnowledgeBaseService()
        files = kb_service.get_all_files()
        
        if files:
            st.success(f"📚 知识库已加载 {len(files)} 个文件")
            with st.expander("查看已加载文件"):
                for file_name, create_time in files:
                    st.markdown(f"- 📄 {file_name} ({create_time})")
        else:
            st.warning("📚 知识库为空，请通过左侧边栏上传文件")
    except Exception:
        st.info("📚 知识库服务加载中...")


def export_chat_history():
    """导出聊天记录"""
    messages = st.session_state.get("ai_messages", [])
    if not messages:
        st.warning("没有对话记录可导出")
        return
    
    export_text = "# AI智能问答 - 对话记录\n\n"
    for msg in messages:
        role = "👤 用户" if msg["role"] == "user" else "🤖 AI"
        export_text += f"{role}:\n{msg['content']}\n\n---\n\n"
    
    st.download_button(
        "⬇️ 下载对话记录",
        export_text,
        file_name="ai_chat_history.txt",
        mime="text/plain"
    )