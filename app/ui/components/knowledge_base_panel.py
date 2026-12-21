"""
知识库管理面板组件 - 可在多个AI页面中复用
支持TXT/MD等文本文件上传
"""
import streamlit as st
from app.rag.core.knowledge_base import KnowledgeBaseService


def render():
    """渲染知识库管理面板"""
    # 初始化服务
    if 'kb_service' not in st.session_state:
        st.session_state['kb_service'] = KnowledgeBaseService()
    
    st.subheader("📚 知识库管理")
    
    # 文件上传
    uploaded_file = st.file_uploader(
        "上传文本文件", 
        type=['txt', 'md'], 
        key="kb_uploader",
        help="支持TXT和Markdown格式文件"
    )
    
    if uploaded_file is not None:
        file_name = uploaded_file.name
        file_size = uploaded_file.size / 1024
        st.write(f"**文件名**: {file_name}")
        st.write(f"**大小**: {file_size:.2f} KB")
        
        if st.button("📤 存入知识库", key="kb_upload_btn"):
            with st.spinner("正在处理并上传到知识库..."):
                try:
                    text = uploaded_file.getvalue().decode("utf-8")
                    result = st.session_state['kb_service'].upload_by_str(text, file_name)
                    if '成功' in result:
                        st.success(result)
                        st.session_state['knowledge_uploaded'] = True
                    elif '跳过' in result:
                        st.warning(result)
                    else:
                        st.info(result)
                except UnicodeDecodeError:
                    st.error("文件编码错误，请确保文件为UTF-8编码")
                except Exception as e:
                    st.error(f"上传失败: {str(e)}")
    
    # 文件列表和删除功能
    st.markdown("---")
    st.subheader("📋 已上传文件")
    
    files = st.session_state['kb_service'].get_all_files()
    
    if files:
        st.caption(f"共 {len(files)} 个文件")
        
        for file_name, create_time in files:
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"📄 {file_name}")
                st.caption(f"上传时间: {create_time}")
            with col2:
                if st.button("🗑️", key=f"delete_{file_name}"):
                    with st.spinner("正在删除..."):
                        result = st.session_state['kb_service'].delete_by_file_name(file_name)
                        st.success(result)
                        st.rerun()
        
        # 清空知识库按钮
        st.markdown("---")
        if st.button("⚠️ 清空全部知识库", type="secondary"):
            if st.session_state.get('confirm_clear_kb'):
                with st.spinner("正在清空..."):
                    result = st.session_state['kb_service'].clear_all()
                    st.success(result)
                    st.session_state['confirm_clear_kb'] = False
                    st.session_state['knowledge_uploaded'] = False
                    st.rerun()
            else:
                st.session_state['confirm_clear_kb'] = True
                st.warning("⚠️ 确定要清空全部知识库吗？此操作不可恢复！")
                st.button("取消", on_click=lambda: st.session_state.update({'confirm_clear_kb': False}))
    else:
        st.info("暂无已上传的文件，请上传TXT或MD文件")