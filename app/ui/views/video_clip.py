"""
视频剪辑页面
"""
import streamlit as st
import os
from config.settings import EXPORT_FOLDER
from app.core.video_editor import VideoEditor
from app.core.command_executor import ClipCommandExecutor
from app.ai.nlp_parser import NLPParser
from app.utils.helpers import get_work_video, set_work_video, format_duration


def validate_time_params(params: dict, duration: float):
    """校验并自动调整超出范围的时间参数，返回提示信息列表"""
    warnings = []
    
    if "start_time" in params:
        if params["start_time"] >= duration:
            warnings.append(f"⚠️ 开始时间 {params['start_time']}s 超出视频时长({duration:.1f}s)，已自动调整为 0s")
            params["start_time"] = 0.0
    
    if "end_time" in params:
        if params["end_time"] > duration:
            old_end = params["end_time"]
            warnings.append(f"⚠️ 结束时间 {old_end}s 超出视频时长({duration:.1f}s)，已自动调整为 {duration:.1f}s")
            params["end_time"] = duration
    
    if "start_time" in params and "end_time" in params:
        if params["start_time"] >= params["end_time"]:
            warnings.append("⚠️ 开始时间不能大于等于结束时间，已自动调整")
            params["start_time"] = 0.0
    
    return warnings


def render():
    st.header("🎬 视频剪辑")
    
    work_video = get_work_video()
    if not work_video or not os.path.exists(work_video):
        st.warning("请先上传视频或选择工作视频")
        return
    
    st.info(f"当前工作视频: {os.path.basename(work_video)}")
    
    clip_mode = st.radio("选择剪辑模式", ["🤖 AI智能剪辑", "✂️ 手动剪辑"], index=0)
    
    try:
        editor = VideoEditor(work_video)
        duration = editor.duration
        st.info(f"视频时长: {format_duration(duration)}")
        
        if clip_mode == "🤖 AI智能剪辑":
            render_ai_clip_mode(work_video, duration)
        else:
            render_manual_clip_mode(work_video, duration)
        
        editor.close()
        
    except Exception as e:
        st.error(f"处理视频时出错: {str(e)}")


def render_ai_clip_mode(work_video: str, duration: float):
    """AI智能剪辑模式"""
    st.subheader("自然语言剪辑指令")
    st.markdown("""
    💡 **试试这些示例：**
    - "剪掉前10秒"
    - "从第5秒到第20秒截取"
    - "从第5秒到第15秒加速2倍"
    - "从第10秒开始减速到0.5倍"
    - "添加2秒淡入效果"
    - "静音处理"
    """)
    
    natural_input = st.text_input("输入您的剪辑需求")
    
    if natural_input:
        with st.spinner("AI正在分析您的需求..."):
            try:
                parser = NLPParser()
                parsed_result = parser.parse(natural_input, use_llm=True)
                
                st.success("✅ AI解析成功！")
                st.json(parsed_result)
                
                command_type = parsed_result.get("command_type")
                params = parsed_result.get("parameters", {})
                
                # 校验时间参数
                time_warnings = validate_time_params(params, duration)
                for warning in time_warnings:
                    st.warning(warning)
                
                if command_type == "unknown":
                    st.warning("⚠️ 未能识别操作类型")
                else:
                    if 'trim_last' in params and command_type == 'crop':
                        trim_last = params.pop('trim_last')
                        params['start_time'] = 0.0
                        params['end_time'] = max(0, duration - trim_last)
                        st.info(f"📝 自动调整：剪掉最后 {trim_last} 秒")
                    
                    if st.button("执行剪辑"):
                        execute_clip_command(work_video, command_type, params)
            
            except ValueError as e:
                st.error(f"配置错误: {str(e)}")
            except Exception as e:
                st.error(f"处理失败: {str(e)}")


def render_manual_clip_mode(work_video: str, duration: float):
    """手动剪辑模式"""
    st.subheader("手动剪辑参数设置")
    
    operations = st.multiselect(
        "选择剪辑操作（可多选）",
        ["裁剪视频", "添加淡入效果", "添加淡出效果", "静音处理", "变速处理"]
    )
    
    params = {}
    if "裁剪视频" in operations:
        col1, col2 = st.columns(2)
        with col1:
            start_time = st.slider("开始时间（秒）", min_value=0.0, max_value=duration, value=0.0, step=0.1)
        with col2:
            end_time = st.slider("结束时间（秒）", min_value=0.0, max_value=duration, value=duration, step=0.1)
        if start_time >= end_time:
            st.warning("⚠️ 开始时间不能大于或等于结束时间")
        params.update({'crop_start': start_time, 'crop_end': end_time})
    
    if "添加淡入效果" in operations:
        fade_in_duration = st.slider("淡入时长（秒）", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
        params['fade_in_duration'] = fade_in_duration
    
    if "添加淡出效果" in operations:
        fade_out_duration = st.slider("淡出时长（秒）", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
        params['fade_out_duration'] = fade_out_duration
    
    if "变速处理" in operations:
        st.markdown("---")
        st.subheader("⚡ 变速设置")
        col1, col2, col3 = st.columns(3)
        with col1:
            speed_start = st.slider("开始时间（秒）", min_value=0.0, max_value=duration, value=0.0, step=0.1)
        with col2:
            speed_end = st.slider("结束时间（秒）", min_value=speed_start, max_value=duration, value=duration, step=0.1)
        with col3:
            speed_factor = st.slider("速度倍数", min_value=0.25, max_value=4.0, value=2.0, step=0.25)
        
        if speed_factor > 1.0:
            speed_label = f"加速 {speed_factor}x"
        elif speed_factor < 1.0:
            speed_label = f"减速到 {speed_factor}x"
        else:
            speed_label = "正常速度"
        
        st.info(f"⏱️ {speed_label}（{speed_start}s - {speed_end}s）")
        
        params['speed_change'] = {
            'start_time': speed_start,
            'end_time': speed_end,
            'factor': speed_factor
        }
    
    if operations:
        if st.button("执行手动剪辑"):
            execute_manual_clip(work_video, operations, params, duration)


def execute_clip_command(work_video: str, command_type: str, params: dict):
    """执行单个剪辑命令"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("初始化编辑器...")
    progress_bar.progress(10)
    
    executor = ClipCommandExecutor(work_video)
    executor.execute_command(command_type, **params)
    
    output_filename = f"ai_{command_type}_{os.path.basename(work_video)}"
    output_path = os.path.join(EXPORT_FOLDER, output_filename)
    
    status_text.text("导出视频...")
    progress_bar.progress(80)
    
    executor.export_result(output_path)
    executor.close()
    
    progress_bar.progress(100)
    status_text.text("✅ 剪辑完成！")
    
    set_work_video(output_path, "AI剪辑")
    st.video(output_path)
    
    with open(output_path, "rb") as f:
        st.download_button(
            "⬇️ 下载剪辑后的视频",
            f.read(),
            file_name=output_filename,
            mime="video/mp4"
        )


def execute_manual_clip(work_video: str, operations: list, params: dict, duration: float):
    """执行手动剪辑操作"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("初始化编辑器...")
    progress_bar.progress(10)
    
    executor = ClipCommandExecutor(work_video)
    
    if "裁剪视频" in operations:
        if params['crop_start'] < params['crop_end']:
            status_text.text("裁剪视频...")
            progress_bar.progress(30)
            executor.execute_command('crop', start_time=params['crop_start'], end_time=params['crop_end'])
    
    if "添加淡入效果" in operations:
        status_text.text("添加淡入效果...")
        progress_bar.progress(50)
        executor.execute_command('fade_in', duration=params['fade_in_duration'])
    
    if "添加淡出效果" in operations:
        status_text.text("添加淡出效果...")
        progress_bar.progress(70)
        executor.execute_command('fade_out', duration=params['fade_out_duration'])
    
    if "静音处理" in operations:
        status_text.text("静音处理...")
        progress_bar.progress(60)
        executor.execute_command('mute')
    
    if "变速处理" in operations:
        speed_params = params['speed_change']
        status_text.text(f"变速处理（{speed_params['factor']}x）...")
        progress_bar.progress(80)
        executor.execute_command(
            'speed_change',
            start_time=speed_params['start_time'],
            end_time=speed_params['end_time'],
            factor=speed_params['factor']
        )
    
    output_filename = f"manual_clip_{os.path.basename(work_video)}"
    output_path = os.path.join(EXPORT_FOLDER, output_filename)
    
    status_text.text("导出视频...")
    progress_bar.progress(90)
    
    executor.export_result(output_path)
    executor.close()
    
    progress_bar.progress(100)
    status_text.text("✅ 剪辑完成！")
    
    set_work_video(output_path, "手动剪辑")
    st.video(output_path)
    
    with open(output_path, "rb") as f:
        st.download_button(
            "⬇️ 下载剪辑后的视频",
            f.read(),
            file_name=output_filename,
            mime="video/mp4"
        )
