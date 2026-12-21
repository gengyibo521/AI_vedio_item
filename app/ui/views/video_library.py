"""
视频库页面
"""
import streamlit as st
import os
from config.settings import EXPORT_FOLDER, SUPPORTED_FORMATS
from app.utils.helpers import set_work_video, get_export_folder_size


def render():
    st.header("📚 视频库")
    st.markdown("浏览和下载已生成的视频文件")
    st.markdown("---")
    
    if os.path.exists(EXPORT_FOLDER):
        video_files = [f for f in os.listdir(EXPORT_FOLDER) if f.lower().endswith(tuple(SUPPORTED_FORMATS))]
        
        if video_files:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("视频总数", len(video_files))
            with col2:
                total_size = get_export_folder_size(EXPORT_FOLDER)
                st.metric("总大小", f"{total_size:.2f} MB")
            
            st.markdown("---")
            
            search_term = st.text_input("搜索视频", placeholder="输入文件名关键词...")
            filtered_videos = [f for f in video_files if search_term.lower() in f.lower()] if search_term else video_files
            
            if filtered_videos:
                st.subheader(f"视频列表 ({len(filtered_videos)} 个)")
                display_video_grid(filtered_videos)
            else:
                st.info("没有找到匹配的视频文件")
        else:
            st.info("📭 视频库为空")
    else:
        st.warning("导出文件夹不存在")


def display_video_grid(video_files: list):
    """以网格形式显示视频"""
    cols_per_row = 3
    num_rows = (len(video_files) + cols_per_row - 1) // cols_per_row
    
    for row in range(num_rows):
        cols = st.columns(cols_per_row)
        for col_idx in range(cols_per_row):
            video_idx = row * cols_per_row + col_idx
            if video_idx < len(video_files):
                video_file = video_files[video_idx]
                video_path = os.path.join(EXPORT_FOLDER, video_file)
                
                with cols[col_idx]:
                    display_name = video_file[:22] + "..." if len(video_file) > 25 else video_file
                    st.markdown(f"**{display_name}**")
                    st.caption(f"大小: {os.path.getsize(video_path) / (1024 * 1024):.2f} MB")
                    
                    try:
                        st.video(video_path)
                    except:
                        st.error("预览失败")
                    
                    with open(video_path, "rb") as f:
                        st.download_button(
                            "⬇️ 下载",
                            f.read(),
                            file_name=video_file,
                            mime="video/mp4",
                            key=f"download_{video_idx}"
                        )
                    
                    if st.button("🗑️ 删除", key=f"delete_{video_idx}"):
                        os.remove(video_path)
                        st.success(f"已删除: {video_file}")
                        st.rerun()
                    
                    if st.button("🔄 设置为工作视频", key=f"set_work_{video_idx}"):
                        set_work_video(video_path, "视频库")
                        st.success(f"已设置为工作视频")