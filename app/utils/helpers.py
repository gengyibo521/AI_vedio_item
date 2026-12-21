"""
工具函数模块
"""
import os
from typing import List, Dict, Any
from app.core.content_filter import VideoInfoExtractor


def format_duration(seconds: float) -> str:
    """格式化时长显示"""
    mins, secs = divmod(int(seconds), 60)
    hours, mins = divmod(mins, 60)
    if hours > 0:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def get_video_info_display(video_path: str) -> Dict[str, Any]:
    """获取视频信息用于显示"""
    info = VideoInfoExtractor.get_video_info(video_path)
    if not info:
        return {}
    
    return {
        'duration': format_duration(info['duration']),
        'fps': f"{info['fps']} FPS",
        'resolution': info['resolution'],
        'file_size': f"{info['file_size'] / 1024 / 1024:.2f} MB"
    }


def init_session_state_defaults():
    """初始化session state默认值"""
    import streamlit as st
    
    defaults = {
        'work_video': None,
        'video_history': [],
        'original_video': None,
        'show_uploaded_list': False,
        'subtitles_generated': False,
        'srt_path': None,
        'filter_obj': None,
        'detection_summary': None,
        'audio_result': None,
        'ppt_generator': None,
        'ppt_step': 1,
        'ppt_outline': None,
        'ppt_content': None,
        'ppt_topic': None,
        'ai_messages': [],
        'custom_style': {
            'font_name': '微软雅黑',
            'title_font_size': 32,
            'content_font_size': 18,
            'bullet_font_size': 16,
            'title_color': '#003366',
            'content_color': '#333333',
            'subtitle_color': '#666666',
            'background_color': '#FFFFFF'
        }
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def set_work_video(video_path: str, source: str = "操作") -> bool:
    """设置当前工作视频"""
    import streamlit as st
    
    if video_path and os.path.exists(video_path):
        st.session_state['work_video'] = video_path
        
        history_entry = {
            'path': video_path,
            'source': source,
            'timestamp': len(st.session_state['video_history'])
        }
        if not any(h['path'] == video_path for h in st.session_state['video_history']):
            st.session_state['video_history'].append(history_entry)
        
        return True
    return False


def get_work_video() -> str:
    """获取当前工作视频路径"""
    import streamlit as st
    return st.session_state.get('work_video')


def get_export_folder_size(export_folder: str) -> float:
    """获取导出文件夹总大小（MB）"""
    if not os.path.exists(export_folder):
        return 0.0
    
    total_size = 0
    for f in os.listdir(export_folder):
        f_path = os.path.join(export_folder, f)
        if os.path.isfile(f_path):
            total_size += os.path.getsize(f_path)
    
    return total_size / (1024 * 1024)
