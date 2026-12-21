"""
PPT转视频生成页面 - 将上传的PPT文件转换为带讲解的视频
"""
import streamlit as st
import os
import tempfile
from config.settings import EXPORT_FOLDER
from app.core.ppt_to_video import PPTToVideoConverter
from pptx import Presentation


def render():
    st.header("🎥 PPT转讲解视频")
    st.markdown("上传PPT文件，AI自动提取内容并生成带语音讲解的专业视频。支持自定义字体、语速及转场效果。")
    st.markdown("---")

    # 初始化转换器
    if 'ppt_converter' not in st.session_state:
        st.session_state['ppt_converter'] = PPTToVideoConverter()

    # 侧边栏：参数设置
    with st.sidebar:
        st.subheader("⚙️ 视频参数设置")
        slide_duration = st.slider("每页幻灯片时长 (秒)", 3, 20, 8)
        transition_duration = st.slider("转场时长 (秒)", 0.0, 2.0, 0.5)
        audio_language = st.selectbox("语音语言", ["zh-cn", "en-us"], index=0, format_func=lambda x: "中文" if x == "zh-cn" else "English")
        font_path = st.text_input("字体路径 (可选)", placeholder="例如: C:/Windows/Fonts/simhei.ttf")
        
        st.session_state['ppt_converter'].set_params(
            slide_duration=slide_duration,
            transition_duration=transition_duration,
            audio_language=audio_language,
            font_path=font_path if font_path and os.path.exists(font_path) else None
        )

    # 主区域：文件上传与处理
    uploaded_file = st.file_uploader("请上传您的PPT文件 (.pptx)", type=['pptx'], help="支持 .pptx 格式文件")
    
    if uploaded_file is not None:
        # 保存临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pptx") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_ppt_path = tmp_file.name
        
        try:
            # 解析PPT内容
            prs = Presentation(tmp_ppt_path)
            slides_data = []
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader(f"📄 正在处理: {uploaded_file.name}")
                st.info(f"共检测到 {len(prs.slides)} 页幻灯片")
            
            # 详细预览（使用折叠面板避免刷屏）
            with st.expander("点击展开查看详细内容提取情况", expanded=False):
                for i, slide in enumerate(prs.slides):
                    title = ""
                    content = []
                    
                    # 提取标题和内容
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            text = shape.text.strip()
                            if text:
                                if not title and len(text) < 50:
                                    title = text
                                else:
                                    content.append(text)
                    
                    # 提取讲解词（PPT备注）
                    note_text = ""
                    if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                        note_text = slide.notes_slide.notes_text_frame.text.strip()
                    
                    slides_data.append({
                        "type": "content",
                        "title": title or f"第 {i+1} 页",
                        "points": content,
                        "speaker_note": note_text
                    })
                    
                    st.markdown(f"**第 {i+1} 页:** {title[:50]}...")
                    if note_text:
                        st.caption(f"   🗣️ 讲解词: {note_text[:100]}...")
                    else:
                        st.caption(f"   ⚠️ 该页无讲解词，将使用默认时长")

            # 生成视频按钮
            st.markdown("---")
            if st.button("🚀 开始合成讲解视频", type="primary", use_container_width=True):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                with st.spinner("正在合成视频，请稍候...（包含语音合成与画面渲染）"):
                    try:
                        total_slides = len(slides_data)
                        for idx in range(total_slides):
                            progress_bar.progress(((idx + 1) / total_slides) * 0.5)

                        # 输出路径
                        video_filename = f"{os.path.splitext(uploaded_file.name)[0]}_converted.mp4"
                        output_path = os.path.join(EXPORT_FOLDER, video_filename)
                        
                        status_text.text("正在渲染画面并合成语音...")
                        # 直接传入幻灯片数据，使用PPT中的讲解词生成语音
                        st.session_state['ppt_converter'].convert_from_slides(slides_data, output_path)
                        
                        progress_bar.progress(100)
                        status_text.text("✅ 视频生成完成！")
                        
                        st.success(f"✅ 视频已保存到: {video_filename}")
                        
                        # 展示视频
                        st.video(output_path)
                        
                        # 下载按钮
                        with open(output_path, "rb") as f:
                            st.download_button(
                                label="⬇️ 点击下载视频文件",
                                data=f.read(),
                                file_name=video_filename,
                                mime="video/mp4",
                                type="primary"
                            )
                    except Exception as e:
                        st.error(f"视频生成失败: {str(e)}")
                        st.exception(e)
        
        finally:
            # 清理临时文件
            if os.path.exists(tmp_ppt_path):
                os.remove(tmp_ppt_path)
    else:
        # 初始状态提示
        st.markdown("""
        ### 💡 使用指南
        1. **上传文件**: 点击上方的上传框选择您的 `.pptx` 文件。
        2. **调整参数**: 在左侧侧边栏设置视频时长、语言和字体。
        3. **一键生成**: 点击"开始合成"按钮，系统将自动提取文字、生成配音并合成视频。
        
        > **注意**: 首次生成可能需要几分钟时间，取决于PPT页数和语音时长。
        """)
