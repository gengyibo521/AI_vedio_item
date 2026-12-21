"""
视频预览页面
"""
import streamlit as st
import os
from app.utils.helpers import get_work_video, get_video_info_display


def render():
    st.header("🎥 视频预览")
    
    work_video = get_work_video()
    if work_video and os.path.exists(work_video):
        st.info(f"当前工作视频: {os.path.basename(work_video)}")
        
        with st.expander("视频信息", expanded=False):
            info = get_video_info_display(work_video)
            if info:
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("时长", info['duration'])
                col2.metric("帧率", info['fps'])
                col3.metric("分辨率", info['resolution'])
                col4.metric("文件大小", info['file_size'])
        
        st.video(work_video)
        
        with open(work_video, "rb") as f:
            st.download_button(
                "⬇️ 下载当前视频",
                f.read(),
                file_name=os.path.basename(work_video),
                mime="video/mp4"
            )
    else:
        st.warning("请先上传视频或选择工作视频")