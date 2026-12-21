"""
视频上传页面
"""
import streamlit as st
import os
from config.settings import UPLOAD_FOLDER, SUPPORTED_FORMATS
from app.utils.helpers import set_work_video, format_duration, get_video_info_display


def render():
    st.header("📤 视频上传")
    st.info("支持格式: MP4, AVI, MOV, MKV")

    uploaded_file = st.file_uploader("选择视频文件", type=SUPPORTED_FORMATS)
    
    if uploaded_file is not None:
        file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.success(f"✅ 视频上传成功！")
        
        st.session_state['original_video'] = file_path
        set_work_video(file_path, "上传")
        
        with st.expander("视频信息", expanded=True):
            info = get_video_info_display(file_path)
            if info:
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("时长", info['duration'])
                col2.metric("帧率", info['fps'])
                col3.metric("分辨率", info['resolution'])
                col4.metric("文件大小", info['file_size'])
        
        st.subheader("视频预览")
        st.video(file_path)