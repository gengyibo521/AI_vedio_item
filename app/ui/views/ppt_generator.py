"""
AI PPT生成页面 - 步骤化工作流
1. 输入主题或上传大纲
2. AI生成大纲（可基于知识库）
3. 编辑/修改大纲
4. AI生成每页内容+讲解词（可编辑修改）
5. 确认后生成PPT文件
"""
import streamlit as st
import os
import json
from config.settings import EXPORT_FOLDER
from app.ai.ppt_generator import PPTGenerator
from app.core.ppt_composer import PPTComposer
from app.rag.core.rag_service import RAGService


# ===================== 页面入口 =====================

def render():
    st.header("🎤 AI PPT生成")
    st.markdown("基于知识库查询，自动生成专业PPT演示文稿（每页附带讲解词）")
    st.markdown("💡 提示：可通过左侧边栏上传知识库文件，AI将基于知识库内容生成更专业的PPT")
    st.markdown("---")
    
    init_ppt_state()
    render_workflow()


# ===================== 状态初始化 =====================

def init_ppt_state():
    """初始化PPT生成器相关状态"""
    if 'ppt_generator' not in st.session_state or st.session_state['ppt_generator'] is None:
        with st.spinner("正在加载PPT生成器..."):
            try:
                st.session_state['ppt_generator'] = PPTGenerator()
            except ValueError as e:
                st.error(f"初始化失败: {str(e)}")
                st.info("请在config/settings.py中配置有效的DashScope API密钥")
                st.stop()
    
    if 'ppt_step' not in st.session_state:
        st.session_state['ppt_step'] = 1
    
    if 'ppt_outline' not in st.session_state:
        st.session_state['ppt_outline'] = None
    
    if 'ppt_content' not in st.session_state:
        st.session_state['ppt_content'] = None
    
    if 'custom_style' not in st.session_state:
        st.session_state['custom_style'] = {
            'font_name': '微软雅黑',
            'title_font_size': 32,
            'content_font_size': 18,
            'bullet_font_size': 16,
            'title_color': '#003366',
            'content_color': '#333333',
            'subtitle_color': '#666666',
            'background_color': '#FFFFFF'
        }


# ===================== 步骤化工作流 =====================

def render_workflow():
    """渲染步骤化工作流"""
    step = st.session_state.get('ppt_step', 1)
    
    # 步骤进度条
    step_names = ["1️⃣ 输入主题", "2️⃣ 生成大纲", "3️⃣ 编辑大纲", "4️⃣ 内容+讲解词", "5️⃣ 生成PPT"]
    cols = st.columns(5)
    for i, col in enumerate(cols):
        with col:
            if i + 1 == step:
                st.success(step_names[i])
            elif i + 1 < step:
                st.info(step_names[i])
            else:
                st.markdown(f"~~{step_names[i]}~~")
    
    st.markdown("---")
    
    # 根据步骤渲染对应内容
    if step == 1:
        render_step1_input()
    elif step == 2:
        render_step2_generate_outline()
    elif step == 3:
        render_step3_edit_outline()
    elif step == 4:
        render_step4_content_and_script()
    elif step == 5:
        render_step5_generate()
    
    # 底部导航按钮
    render_navigation(step)


# ===================== 步骤1: 输入主题/上传大纲 =====================

def render_step1_input():
    """步骤1: 输入主题或上传大纲"""
    st.subheader("1️⃣ 输入PPT主题或上传大纲")
    
    # 用户自定义提示词
    with st.expander("⚙️ 高级设置 - 自定义提示词（可选）", expanded=False):
        st.markdown("输入你对PPT生成的额外要求，AI将优先遵循你的指示")
        user_prompt = st.text_area(
            "自定义提示词",
            placeholder="例如：请使用轻松幽默的风格、每页要点不超过3个、重点突出实际案例...",
            key="ppt_user_prompt",
            height=100
        )
        if user_prompt:
            st.info("✅ 已设置自定义提示词，AI将优先遵循你的要求")
            st.button("❌ 取消自定义", key="cancel_custom_prompt", type="secondary",
                     on_click=lambda: st.session_state.update(ppt_user_prompt=""))
    
    input_mode = st.radio(
        "选择输入方式",
        ["🎯 输入主题", "📄 上传大纲"],
        horizontal=True,
        key="ppt_input_mode"
    )
    
    if input_mode == "🎯 输入主题":
        st.markdown("请输入PPT主题，AI将根据知识库内容自动生成大纲")
        topic = st.text_input(
            "PPT主题",
            placeholder="例如：人工智能+教育、Python学习路线、项目管理方法论",
            key="ppt_topic_input"
        )
        
        if topic:
            st.session_state['ppt_topic'] = topic
            kb_has_content = check_knowledge_base()
            if kb_has_content:
                st.info("📚 检测到知识库中有内容，AI将结合知识库生成大纲")
            else:
                st.warning("📚 知识库为空，AI将基于通用知识生成大纲（建议先在侧边栏上传知识库文件）")
    else:
        st.markdown("上传文本格式的大纲，AI将根据大纲生成详细内容")
        
        outline_format = st.radio(
            "大纲格式",
            ["📝 文本格式", "📋 JSON格式"],
            horizontal=True,
            key="outline_format"
        )
        
        if outline_format == "📝 文本格式":
            uploaded_file = st.file_uploader(
                "上传TXT文本大纲",
                type=['txt'],
                key="txt_outline_uploader"
            )
            if uploaded_file is not None:
                text_content = uploaded_file.getvalue().decode('utf-8')
                st.text_area("大纲预览", text_content, height=200, key="txt_outline_preview")
                if st.button("✅ 使用此大纲", key="use_txt_outline"):
                    outline = st.session_state['ppt_generator'].parse_text_outline(text_content)
                    st.session_state['ppt_outline'] = outline
                    st.session_state['ppt_step'] = 3
                    st.rerun()
        else:
            uploaded_file = st.file_uploader(
                "上传JSON格式大纲",
                type=['json'],
                key="json_outline_uploader"
            )
            if uploaded_file is not None:
                try:
                    outline_content = json.load(uploaded_file)
                    st.json(outline_content)
                    if st.button("✅ 使用此大纲", key="use_json_outline"):
                        st.session_state['ppt_outline'] = outline_content
                        st.session_state['ppt_step'] = 3
                        st.rerun()
                except json.JSONDecodeError:
                    st.error("无效的JSON文件，请检查格式")


# ===================== 步骤2: AI生成大纲 =====================

def render_step2_generate_outline():
    """步骤2: AI生成大纲"""
    topic = st.session_state.get('ppt_topic', '')
    if not topic:
        st.warning("请先输入PPT主题")
        st.session_state['ppt_step'] = 1
        st.rerun()
        return
    
    existing_outline = st.session_state.get('ppt_outline')
    if existing_outline and existing_outline.get('title') == topic:
        st.subheader(f"2️⃣ 主题「{topic}」的大纲已生成")
        st.success("✅ 大纲已存在")
        display_outline(existing_outline)
        
        col1, col2 = st.columns(2)
        with col1:
            st.info("👉 请点击「下一步」编辑大纲")
        with col2:
            if st.button("🔄 重新生成大纲"):
                st.session_state['ppt_outline'] = None
                st.rerun()
        return
    
    st.subheader(f"2️⃣ AI正在为主题「{topic}」生成大纲")
    
    knowledge_context = get_knowledge_context(topic)
    user_prompt = st.session_state.get('ppt_user_prompt', '')
    
    with st.spinner("AI正在生成大纲，请稍候..."):
        try:
            outline = st.session_state['ppt_generator'].generate_outline(topic, knowledge_context, user_prompt)
            st.session_state['ppt_outline'] = outline
            
            st.success("✅ 大纲生成成功！")
            display_outline(outline)
            
            st.info("👉 请点击「下一步」编辑大纲")
        except Exception as e:
            st.error(f"大纲生成失败: {str(e)}")
            if st.button("🔄 重新生成"):
                st.rerun()


# ===================== 步骤3: 编辑大纲 =====================

def render_step3_edit_outline():
    """步骤3: 编辑和修改大纲"""
    outline = st.session_state.get('ppt_outline')
    if not outline:
        st.warning("请先生成大纲")
        st.session_state['ppt_step'] = 1
        st.rerun()
        return
    
    st.subheader("3️⃣ 编辑PPT大纲")
    
    title = st.text_input("PPT标题", outline.get('title', ''), key="edit_outline_title")
    subtitle = st.text_input("副标题", outline.get('subtitle', ''), key="edit_outline_subtitle")
    
    outline_items = outline.get('outline', [])
    edited_items = []
    
    st.markdown("**大纲章节:**")
    for i, item in enumerate(outline_items):
        if isinstance(item, dict):
            section_name = item.get('section', '')
            section_desc = item.get('description', '')
        else:
            section_name = str(item)
            section_desc = ''
        
        col1, col2, col3 = st.columns([5, 3, 1])
        with col1:
            new_name = st.text_input(f"章节{i+1}", section_name, key=f"outline_section_{i}")
        with col2:
            new_desc = st.text_input(f"说明{i+1}", section_desc, key=f"outline_desc_{i}")
        with col3:
            if st.button("🗑️", key=f"del_section_{i}"):
                outline_items.pop(i)
                st.session_state['ppt_outline']['outline'] = outline_items
                st.rerun()
        
        edited_items.append({"section": new_name, "description": new_desc})
    
    
    if st.button("➕ 添加章节"):
        edited_items.append({"section": "新章节", "description": ""})
        outline['outline'] = edited_items
        st.session_state['ppt_outline'] = outline
        st.rerun()
    
    if st.button("💾 保存修改"):
        outline['title'] = title
        outline['subtitle'] = subtitle
        outline['outline'] = edited_items
        st.session_state['ppt_outline'] = outline
        st.success("✅ 大纲已保存")
    
    # AI修改大纲
    st.markdown("---")
    st.subheader("🤖 AI辅助修改")
    st.markdown("输入修改意见，AI将根据您的反馈调整大纲")
    
    refine_input = st.text_input(
        "修改意见",
        placeholder="例如：增加一个关于xxx的章节、删除第二个章节、把标题改为xxx",
        key="refine_outline_input"
    )
    
    if refine_input and st.button("🔄 AI修改大纲", key="refine_outline_btn"):
        with st.spinner("AI正在修改大纲..."):
            try:
                knowledge_context = get_knowledge_context(refine_input)
                refined = st.session_state['ppt_generator'].refine_outline(
                    st.session_state['ppt_outline'], refine_input, knowledge_context
                )
                st.session_state['ppt_outline'] = refined
                st.success("✅ 大纲修改成功！")
                st.rerun()
            except Exception as e:
                st.error(f"修改失败: {str(e)}")


# ===================== 步骤4: 生成并编辑内容+讲解词 =====================

def render_step4_content_and_script():
    """步骤4: AI生成每页内容+讲解词，供用户编辑修改"""
    outline = st.session_state.get('ppt_outline')
    if not outline:
        st.warning("大纲不存在，请重新开始")
        st.session_state['ppt_step'] = 1
        st.rerun()
        return
    
    st.subheader("4️⃣ 生成并编辑PPT内容与讲解词")
    st.markdown("AI将根据大纲生成每页PPT内容及对应的讲解词，你可以逐页编辑修改")
    
    # 如果还没有生成内容，先让用户选择是否生成
    ppt_content = st.session_state.get('ppt_content')
    
    if ppt_content is None:
        st.markdown(f"**PPT标题:** {outline.get('title', '')}")
        st.markdown(f"**大纲章节数:** {len(outline.get('outline', []))}")
        
        # 显示自定义提示词状态
        user_prompt = st.session_state.get('ppt_user_prompt', '')
        if user_prompt:
            st.info(f"📝 已设置自定义提示词，AI将优先遵循你的要求")
        
        if st.button("🚀 开始生成PPT内容与讲解词", type="primary", key="generate_content_btn"):
            with st.spinner("AI正在根据大纲生成每页内容及讲解词，请稍候..."):
                try:
                    topic = outline.get('title', '')
                    knowledge_context = get_knowledge_context(topic)
                    user_prompt = st.session_state.get('ppt_user_prompt', '')
                    
                    ppt_content = st.session_state['ppt_generator'].generate_detailed_content(
                        outline, knowledge_context, user_prompt
                    )
                    st.session_state['ppt_content'] = ppt_content
                    st.success("✅ PPT内容与讲解词生成成功！请在下方向导中逐页编辑确认")
                    st.rerun()
                except Exception as e:
                    st.error(f"生成失败: {str(e)}")
        return
    
    # 内容已生成，展示可编辑的每页内容+讲解词
    st.success("✅ PPT内容与讲解词已生成，请逐页检查并编辑")
    
    slides = ppt_content.get('slides', [])
    st.markdown(f"**共 {len(slides)} 页幻灯片**")
    st.markdown("---")
    
    # 逐页展示可编辑区域
    edited_slides = []
    
    for i, slide in enumerate(slides):
        slide_type = slide.get('type', 'content')
        type_icon = {"title": "🏠", "content": "📄", "conclusion": "🏁"}.get(slide_type, "📄")
        
        with st.expander(f"{type_icon} 第 {i+1} 页: {slide.get('title', '')}", expanded=True):
            st.markdown(f"**类型:** {slide_type}")
            
            # 编辑标题
            new_title = st.text_input(
                f"标题",
                slide.get('title', ''),
                key=f"slide_title_{i}"
            )
            
            # 根据类型显示不同编辑区域
            if slide_type == 'title':
                new_subtitle = st.text_input(
                    "副标题",
                    slide.get('subtitle', ''),
                    key=f"slide_subtitle_{i}"
                )
                slide['subtitle'] = new_subtitle
                
            elif slide_type == 'content':
                st.markdown("**要点列表（每行一个要点）:**")
                points = slide.get('points', [])
                points_text = "\n".join(points) if isinstance(points, list) else str(points)
                new_points_text = st.text_area(
                    "要点",
                    points_text,
                    height=100,
                    key=f"slide_points_{i}"
                )
                slide['points'] = [p.strip() for p in new_points_text.split('\n') if p.strip()]
                
            elif slide_type == 'conclusion':
                new_summary = st.text_area(
                    "总结内容",
                    slide.get('summary', ''),
                    height=80,
                    key=f"slide_summary_{i}"
                )
                slide['summary'] = new_summary
            
            # 编辑讲解词（speaker_note）- 这是核心功能
            st.markdown("**🎙️ 讲解词（用于视频配音）:**")
            new_speaker_note = st.text_area(
                "讲解词",
                slide.get('speaker_note', ''),
                height=120,
                key=f"slide_speaker_note_{i}",
                help="修改讲解词将影响后续PPT转视频的配音内容"
            )
            slide['speaker_note'] = new_speaker_note
            
            # 保存修改后的slide
            slide['title'] = new_title
            edited_slides.append(slide)
    
    # 保存所有修改
    ppt_content['slides'] = edited_slides
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 保存所有修改", type="primary", key="save_all_slides"):
            st.session_state['ppt_content'] = ppt_content
            st.success("✅ 所有修改已保存！")
    
    with col2:
        if st.button("🔄 重新生成内容", key="regenerate_content"):
            st.session_state['ppt_content'] = None
            st.rerun()


# ===================== 步骤5: 生成PPT =====================

def render_step5_generate():
    """步骤5: 确认后生成PPT文件"""
    ppt_content = st.session_state.get('ppt_content')
    if not ppt_content:
        st.warning("PPT内容不存在，请先生成内容")
        st.session_state['ppt_step'] = 4
        st.rerun()
        return
    
    st.subheader("5️⃣ 确认并生成PPT")
    
    # 显示最终内容预览
    st.markdown(f"**PPT标题:** {ppt_content.get('title', '')}")
    st.markdown(f"**副标题:** {ppt_content.get('subtitle', '')}")
    
    slides = ppt_content.get('slides', [])
    st.markdown(f"**共 {len(slides)} 页幻灯片**")
    
    # 显示每页摘要
    st.markdown("---")
    st.markdown("**📋 最终内容预览:**")
    for i, slide in enumerate(slides):
        type_icon = {"title": "🏠", "content": "📄", "conclusion": "🏁"}.get(slide.get('type', 'content'), "📄")
        with st.expander(f"{type_icon} 第 {i+1} 页: {slide.get('title', '')}"):
            st.markdown(f"**标题:** {slide.get('title', '')}")
            if slide.get('subtitle'):
                st.markdown(f"**副标题:** {slide['subtitle']}")
            if slide.get('points'):
                st.markdown("**要点:**")
                for p in slide.get('points', []):
                    st.markdown(f"- {p}")
            if slide.get('summary'):
                st.markdown(f"**总结:** {slide['summary']}")
            st.markdown(f"**🎙️ 讲解词:**")
            st.info(slide.get('speaker_note', '（无讲解词）'))
    
    st.markdown("---")
    st.markdown("✅ **请确认以上内容无误后，点击下方按钮生成PPT文件**")
    
    if st.button("📊 生成PPT文件", type="primary", key="generate_ppt_btn"):
        with st.spinner("正在合成PPT文件..."):
            try:
                composer = PPTComposer()
                
                style = st.session_state['custom_style']
                composer.set_style(
                    font_name=style['font_name'],
                    title_size=style['title_font_size'],
                    content_size=style['content_font_size'],
                    bullet_size=style['bullet_font_size'],
                    background_color=style['background_color']
                )
                
                composer.title_color = composer._hex_to_rgb(style['title_color'])
                composer.content_color = composer._hex_to_rgb(style['content_color'])
                composer.subtitle_color = composer._hex_to_rgb(style['subtitle_color'])
                
                title = ppt_content.get('title', 'presentation')
                safe_title = title.replace(' ', '_').replace('/', '_').replace('\\', '_')
                ppt_filename = f"{safe_title}.pptx"
                ppt_path = os.path.join(EXPORT_FOLDER, ppt_filename)
                
                composer.create_from_content(ppt_content, ppt_path)
                
                st.success(f"✅ PPT生成成功！")
                st.info(f"📄 文件: {ppt_filename}")
                
                # 显示幻灯片摘要
                st.markdown(f"**共 {len(slides)} 页幻灯片**")
                for i, slide in enumerate(slides[:8], 1):
                    type_icon = {"title": "🏠", "content": "📄", "conclusion": "🏁"}.get(slide.get('type', 'content'), "📄")
                    st.markdown(f"{type_icon} {i}. {slide.get('title', '')}")
                if len(slides) > 8:
                    st.caption(f"... 还有 {len(slides) - 8} 页")
                
                # 下载按钮
                with open(ppt_path, "rb") as f:
                    st.download_button(
                        "⬇️ 下载PPT文件",
                        f.read(),
                        file_name=ppt_filename,
                        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                        type="primary"
                    )
                    
                # 提示讲解词用途
                st.markdown("---")
                st.info("💡 **提示:** 生成的PPT每页都包含讲解词，可在「PPT转视频」功能中使用这些讲解词生成配音视频")
                
            except Exception as e:
                st.error(f"PPT文件生成失败: {str(e)}")


# ===================== 导航控制 =====================

def render_navigation(step):
    """渲染底部导航按钮"""
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if step > 1:
            if st.button("⬅️ 上一步"):
                st.session_state['ppt_step'] = step - 1
                st.rerun()
    
    with col2:
        if st.button("🔄 重新开始"):
            reset_ppt_state()
            st.rerun()
    
    with col3:
        if step < 5 and can_proceed(step):
            if st.button("下一步 ➡️"):
                st.session_state['ppt_step'] = step + 1
                st.rerun()


def can_proceed(step) -> bool:
    """判断是否可以进入下一步"""
    if step == 1:
        return bool(st.session_state.get('ppt_topic') or st.session_state.get('ppt_outline'))
    elif step == 2:
        return bool(st.session_state.get('ppt_outline'))
    elif step == 3:
        return bool(st.session_state.get('ppt_outline'))
    elif step == 4:
        return bool(st.session_state.get('ppt_content'))
    return False


# ===================== 辅助函数 =====================

def check_knowledge_base() -> bool:
    """检查知识库是否有内容"""
    try:
        from app.rag.core.knowledge_base import KnowledgeBaseService
        kb_service = KnowledgeBaseService()
        files = kb_service.get_all_files()
        return len(files) > 0
    except Exception:
        return False


def get_knowledge_context(query: str) -> str:
    """从知识库获取相关上下文"""
    try:
        if not check_knowledge_base():
            return None
        
        rag_service = RAGService()
        docs = rag_service.vector_store_service.get_retriever().invoke(query)
        if docs:
            return "\n".join([doc.page_content for doc in docs])
    except Exception as e:
        print(f"知识库查询失败: {str(e)}")
    return None


def display_outline(outline: dict):
    """显示大纲内容"""
    st.markdown(f"### {outline.get('title', '')}")
    if outline.get('subtitle'):
        st.markdown(f"*{outline['subtitle']}*")
    st.markdown("---")
    
    outline_items = outline.get('outline', [])
    if outline_items:
        for i, item in enumerate(outline_items, 1):
            if isinstance(item, dict):
                section = item.get('section', '')
                desc = item.get('description', '')
                st.markdown(f"**{i}. {section}**")
                if desc:
                    st.caption(f"   {desc}")
            else:
                st.markdown(f"**{i}. {item}**")


def render_style_preview(style: dict):
    """渲染样式预览"""
    bg_color = style.get('background_color', '#FFFFFF')
    title_color = style.get('title_color', '#003366')
    content_color = style.get('content_color', '#333333')
    subtitle_color = style.get('subtitle_color', '#666666')
    font_name = style.get('font_name', '微软雅黑')
    
    st.markdown(f"""
    <div style="
        background-color: {bg_color};
        padding: 30px;
        border-radius: 10px;
        border: 1px solid #ddd;
        min-height: 200px;
    ">
        <h2 style="color: {title_color}; font-family: {font_name}; text-align: center; margin-bottom: 10px;">
            PPT标题预览
        </h2>
        <p style="color: {subtitle_color}; font-family: {font_name}; text-align: center; font-size: 16px; margin-bottom: 20px;">
            副标题预览
        </p>
        <hr style="border-color: {title_color}; opacity: 0.3;">
        <p style="color: {content_color}; font-family: {font_name}; font-size: 14px;">
            · 这是内容要点的预览效果<br>
            · 字体: {font_name}，内容字号: {style.get('content_font_size', 18)}<br>
            · 标题字号: {style.get('title_font_size', 32)}，列表字号: {style.get('bullet_font_size', 16)}
        </p>
    </div>
    """, unsafe_allow_html=True)


def reset_ppt_state():
    """重置PPT生成状态"""
    st.session_state['ppt_step'] = 1
    st.session_state['ppt_outline'] = None
    st.session_state['ppt_content'] = None
    st.session_state['ppt_topic'] = None
    if st.session_state.get('ppt_generator'):
        st.session_state['ppt_generator'].clear_history()
