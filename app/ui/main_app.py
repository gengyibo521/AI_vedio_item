"""
我的AI助手 - Streamlit主应用
"""
import streamlit as st
import os
import sys

# 添加项目根目录到路径
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from config.settings import UPLOAD_FOLDER, EXPORT_FOLDER
from app.utils.helpers import init_session_state_defaults
from app.ui.components.sidebar import render as render_sidebar

# 导入页面模块（使用views目录而非pages，避免Streamlit多页面自动检测）
from app.ui.views.video_upload import render as render_video_upload
from app.ui.views.video_preview import render as render_video_preview
from app.ui.views.video_clip import render as render_video_clip
from app.ui.views.subtitle_generator import render as render_subtitle_generator
from app.ui.views.content_filter import render as render_content_filter
from app.ui.views.video_library import render as render_video_library
from app.ui.views.ppt_generator import render as render_ppt_generator
from app.ui.views.ppt_to_video import render as render_ppt_to_video
from app.ui.views.about import render as render_about
from app.ui.views.ai_chat import render as render_ai_chat


def main():
    # 设置页面配置
    st.set_page_config(
        page_title="我的AI助手",
        page_icon="🎬",
        layout="wide"
    )
    
    # 确保目录存在
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(EXPORT_FOLDER, exist_ok=True)
    
    # 初始化session state
    init_session_state_defaults()

    # 页面标题
    st.title("🎬 我的AI助手")
    st.markdown("---")

    # 渲染侧边栏并获取用户选择的菜单
    menu = render_sidebar()

    # 根据菜单选择渲染对应页面
    page_renderers = {
        "视频上传": render_video_upload,
        "视频预览": render_video_preview,
        "视频剪辑": render_video_clip,
        "字幕生成与合成": render_subtitle_generator,
        "敏感内容过滤": render_content_filter,
        "视频库": render_video_library,
        "AI PPT生成": render_ppt_generator,
        "PPT转视频": render_ppt_to_video,
        "AI智能问答": render_ai_chat,
        "关于": render_about
    }
    
    if menu in page_renderers:
        page_renderers[menu]()


if __name__ == "__main__":
    main()