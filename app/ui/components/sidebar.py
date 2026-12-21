"""
侧边栏组件
"""
import streamlit as st
import os
from config.settings import UPLOAD_FOLDER, SUPPORTED_FORMATS
from app.utils.helpers import get_work_video, set_work_video, format_duration
from app.core.content_filter import VideoInfoExtractor


def render():
    with st.sidebar:
        st.header("功能菜单")
        
        # 功能分类下拉框
        category = st.selectbox("功能分类", [
            "📹 视频功能",
            "🤖 AI功能",
            "其他"
        ])
        
        if category == "📹 视频功能":
            menu = st.radio("选择视频功能", [
                "视频上传", "视频预览", "视频剪辑",
                "字幕生成与合成", "敏感内容过滤", "视频库"
            ])
        elif category == "🤖 AI功能":
            menu = st.radio("选择AI功能", [
                "AI PPT生成", "PPT转视频", "AI智能问答"
            ])
            # AI页面显示知识库管理
            st.sidebar.markdown("---")
            show_knowledge_base_panel()
        else:
            menu = "关于"
        
        # 仅在视频功能下显示"当前工作视频"选择器
        if category == "📹 视频功能":
            show_work_video_selector()
    
    return menu


def show_knowledge_base_panel():
    """显示知识库管理面板"""
    from app.ui.components.knowledge_base_panel import render as render_kb_panel
    render_kb_panel()


def show_work_video_selector():
    """显示工作视频选择器"""
    work_video = get_work_video()
    original_video = st.session_state.get('original_video')
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("📹 当前工作视频")
    
    if work_video:
        video_name = os.path.basename(work_video)
        st.sidebar.info(f"当前: {video_name[:30]}...")
        
        info = VideoInfoExtractor.get_video_info(work_video)
        if info:
            st.sidebar.caption(f"时长: {format_duration(info['duration'])} | {info['resolution']}")
    
    uploaded_videos = get_uploaded_videos()
    if uploaded_videos:
        if 'show_uploaded_list' not in st.session_state:
            st.session_state['show_uploaded_list'] = False
        
        if st.sidebar.button("📁 选择已上传视频"):
            st.session_state['show_uploaded_list'] = not st.session_state['show_uploaded_list']
        
        if st.session_state['show_uploaded_list']:
            st.sidebar.subheader("📂 已上传视频")
            for i, video_file in enumerate(uploaded_videos, 1):
                video_path = os.path.join(UPLOAD_FOLDER, video_file)
                is_current = work_video == video_path
                if st.sidebar.button(f"{'✓ ' if is_current else ''}{video_file[:20]}...", 
                                    key=f"uploaded_{i}",
                                    disabled=is_current):
                    st.session_state['original_video'] = video_path
                    set_work_video(video_path, "已上传")
                    st.rerun()
    
    if st.session_state.get('video_history'):
        st.sidebar.subheader("📋 历史记录")
        for i, entry in enumerate(reversed(st.session_state['video_history'][-5:]), 1):
            entry_name = os.path.basename(entry['path'])
            is_current = entry['path'] == work_video
            if st.sidebar.button(f"{'✓ ' if is_current else ''}{entry_name[:20]}...", 
                                key=f"history_{i}",
                                disabled=is_current):
                set_work_video(entry['path'], "历史")
                st.rerun()
    
    if original_video and st.sidebar.button("🔄 重置为原始视频"):
        set_work_video(original_video, "原始")
        st.rerun()


def get_uploaded_videos():
    """获取上传目录下的视频文件"""
    if not os.path.exists(UPLOAD_FOLDER):
        return []
    return [f for f in os.listdir(UPLOAD_FOLDER) if f.lower().endswith(tuple(SUPPORTED_FORMATS))]