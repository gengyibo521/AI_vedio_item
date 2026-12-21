"""
敏感内容过滤页面
"""
import streamlit as st
import os
from config.settings import EXPORT_FOLDER
from app.core.content_filter import ContentFilter
from app.utils.helpers import get_work_video, set_work_video, format_duration


def render():
    st.header("🔍 敏感内容过滤")
    
    work_video = get_work_video()
    if not work_video or not os.path.exists(work_video):
        st.warning("请先上传视频或选择工作视频")
        return
    
    st.info(f"当前工作视频: {os.path.basename(work_video)}")
    
    st.subheader("处理选项")
    col1, col2, col3 = st.columns(3)
    with col1:
        fix_blur = st.checkbox("🔍 修复模糊画面", value=True)
    with col2:
        fix_brightness = st.checkbox("☀️ 修复亮度异常", value=True)
    with col3:
        fix_audio = st.checkbox("🔊 修复音频问题", value=True)
    
    init_session_state()
    
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🚀 开始检测"):
            start_detection(work_video)
    
    if st.session_state['detection_summary']:
        display_detection_results(fix_blur, fix_brightness, fix_audio, work_video)
    else:
        st.info("请点击「开始检测」按钮分析视频内容")


def init_session_state():
    """初始化session state"""
    keys = ['filter_obj', 'detection_summary', 'audio_result']
    for key in keys:
        if key not in st.session_state:
            st.session_state[key] = None


def start_detection(work_video: str):
    """开始检测敏感内容"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("初始化过滤器...")
    progress_bar.progress(10)
    
    filter_obj = ContentFilter()
    st.session_state['filter_obj'] = filter_obj
    
    status_text.text("分析画面内容...")
    progress_bar.progress(40)
    
    frame_results = filter_obj.detect_sensitive_content(work_video)
    
    status_text.text("分析音频内容...")
    progress_bar.progress(70)
    
    audio_result = filter_obj.analyze_audio(work_video)
    st.session_state['audio_result'] = audio_result
    
    status_text.text("生成检测报告...")
    progress_bar.progress(90)
    
    summary = filter_obj.get_summary()
    st.session_state['detection_summary'] = summary
    
    progress_bar.progress(100)
    status_text.text("✅ 检测完成！")
    st.rerun()


def display_detection_results(fix_blur: bool, fix_brightness: bool, fix_audio: bool, work_video: str):
    """显示检测结果"""
    summary = st.session_state['detection_summary']
    audio_result = st.session_state['audio_result']
    
    st.markdown("---")
    st.subheader("📊 检测结果")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("检测到的问题数", summary['total_issues'])
    col2.metric("风险等级", summary['risk_level'])
    col3.metric("检测帧数", len(st.session_state['filter_obj'].detected_issues))
    
    if audio_result['has_audio']:
        audio_status = "✅ 正常" if not audio_result['is_silent'] else "⚠️ 静音"
        st.info(f"🔊 音频状态: {audio_status}")
    else:
        st.warning("🔇 视频无音频轨道")
    
    if summary['issues']:
        st.subheader("📋 问题详情")
        
        issue_types = {}
        for issue in summary['issues']:
            for problem in issue['issues']:
                issue_types[problem] = issue_types.get(problem, 0) + 1
        
        st.markdown("**问题类型分布:**")
        for issue_type, count in issue_types.items():
            st.write(f"- {issue_type}: {count} 处")
        
        st.markdown("---")
        st.markdown("**问题时间轴:**")
        for i, issue in enumerate(summary['issues'][:10], 1):
            with st.expander(f"⏱️ {format_duration(issue['time'])}"):
                st.write(f"**检测到问题**: {', '.join(issue['issues'])}")
                if 'blur_score' in issue:
                    st.write(f"模糊程度: {issue['blur_score']:.1f} (阈值: 100)")
                if 'brightness' in issue:
                    st.write(f"亮度: {issue['brightness']:.2%}")
        
        if len(summary['issues']) > 10:
            st.info(f"还有 {len(summary['issues']) - 10} 个问题未显示...")
    else:
        st.success("🎉 未检测到敏感内容")