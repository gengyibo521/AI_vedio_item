"""
页面视图模块
"""
from .video_upload import render as render_video_upload
from .video_preview import render as render_video_preview
from .video_clip import render as render_video_clip
from .subtitle_generator import render as render_subtitle_generator
from .content_filter import render as render_content_filter
from .video_library import render as render_video_library
from .ppt_generator import render as render_ppt_generator
from .about import render as render_about

__all__ = [
    'render_video_upload',
    'render_video_preview',
    'render_video_clip',
    'render_subtitle_generator',
    'render_content_filter',
    'render_video_library',
    'render_ppt_generator',
    'render_about'
]