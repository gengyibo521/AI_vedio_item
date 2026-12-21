"""
字幕生成与合成页面
"""
import streamlit as st
import os
from config.settings import EXPORT_FOLDER
from app.core.subtitle_generator import SubtitleGenerator, SubtitleComposer
from app.utils.helpers import get_work_video, set_work_video


def render():
    st.header("📝 字幕生成与合成")
    
    work_video = get_work_video()
    if not work_video or not os.path.exists(work_video):
        st.warning("请先上传视频或选择工作视频")
        return
    
    st.info(f"当前工作视频: {os.path.basename(work_video)}")
    
    st.subheader("字幕样式设置")
    col1, col2 = st.columns(2)
    
    with col1:
        font_size = st.slider("字体大小", min_value=12, max_value=48, value=24, step=2)
        font_position = st.selectbox("字幕位置", ["底部", "顶部", "居中"], index=0)
    
    with col2:
        color_options = {
            "白色": (255, 255, 255),
            "黄色": (255, 255, 0),
            "红色": (255, 0, 0),
            "蓝色": (0, 0, 255),
            "绿色": (0, 255, 0)
        }
        color_name = st.selectbox("字体颜色", list(color_options.keys()), index=0)
        margin = st.slider("边距", min_value=20, max_value=100, value=50, step=5)
    
    font_color = color_options[color_name]
    position_map = {"底部": "bottom", "顶部": "top", "居中": "middle"}
    
    st.subheader("字幕生成")
    
    if st.button("🎙️ 使用AI生成字幕"):
        generate_subtitles(work_video)
    
    if st.session_state.get('subtitles_generated'):
        st.subheader("合成字幕到视频")
        
        srt_path = st.session_state['srt_path']
        
        if st.button("🎬 合成字幕"):
            compose_subtitles(work_video, srt_path, font_size, font_color, position_map[font_position], margin)


def generate_subtitles(work_video: str):
    """生成字幕"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("加载Whisper模型...")
    progress_bar.progress(20)
    
    generator = SubtitleGenerator(model_name="base")
    
    status_text.text("正在识别语音...")
    progress_bar.progress(50)
    
    subtitles = generator.transcribe_audio(work_video)
    
    status_text.text("生成SRT文件...")
    progress_bar.progress(80)
    
    srt_filename = f"{os.path.splitext(os.path.basename(work_video))[0]}.srt"
    srt_path = os.path.join(EXPORT_FOLDER, srt_filename)
    generator.generate_srt(srt_path)
    
    progress_bar.progress(100)
    status_text.text(f"✅ 字幕生成完成！共识别 {len(subtitles)} 条")
    
    st.info(f"📄 SRT字幕文件已保存")
    
    st.subheader("预览字幕内容")
    for i, sub in enumerate(subtitles[:5], 1):
        start = generator._format_time(sub['start'])
        end = generator._format_time(sub['end'])
        st.text(f"{i}. [{start} --> {end}] {sub['text']}")
    
    if len(subtitles) > 5:
        st.text(f"... 还有 {len(subtitles) - 5} 条字幕")
    
    st.session_state['subtitles_generated'] = True
    st.session_state['srt_path'] = srt_path


def compose_subtitles(work_video: str, srt_path: str, font_size: int, font_color: tuple, position: str, margin: int):
    """合成字幕到视频"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("初始化合成器...")
    progress_bar.progress(20)
    
    composer = SubtitleComposer()
    composer.set_style(
        font_size=font_size,
        font_color=font_color,
        position=position,
        margin=margin
    )
    
    output_filename = f"subtitled_{os.path.basename(work_video)}"
    output_path = os.path.join(EXPORT_FOLDER, output_filename)
    
    status_text.text("合成字幕中...")
    progress_bar.progress(60)
    
    composer.compose_subtitles(work_video, srt_path, output_path)
    
    progress_bar.progress(100)
    status_text.text("✅ 字幕合成完成！")
    
    set_work_video(output_path, "字幕合成")
    st.video(output_path)
    
    with open(output_path, "rb") as f:
        st.download_button(
            "⬇️ 下载带字幕的视频",
            f.read(),
            file_name=output_filename,
            mime="video/mp4"
        )