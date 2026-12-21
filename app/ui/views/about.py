"""
关于页面
"""
import streamlit as st


def render():
    st.header("ℹ️ 关于")
    st.markdown("""
    ### 我的AI助手

    基于MoviePy和AI大模型的智能视频剪辑工具，提供自然语言交互剪辑、字幕生成、敏感内容过滤等功能。

    ## 🎯 功能特性

    - 🎬 **自然语言交互剪辑**（基于千问大模型）
    - ✂️ **视频基础剪辑**（裁剪、分割、拼接、静音）
    - ✨ **特效添加**（淡入淡出、转场）
    - 📝 **AI字幕生成与合成**（基于OpenAI Whisper）
    - 🔍 **敏感内容过滤**（画面检测、音频分析）
    - 📚 **视频库管理**（浏览、预览、下载、删除）
    - 🎤 **AI PPT生成**（对话生成PPT内容和视频）

    ## 🛠️ 技术栈

    - **Streamlit** - Web界面框架
    - **MoviePy** - 视频处理引擎
    - **OpenAI Whisper** - 语音识别
    - **DashScope** - AI大模型（千问）
    - **OpenCV** - 图像处理
    - **python-pptx** - PPT生成
    - **Edge TTS** - 文字转语音

    ## 📁 项目结构

    ```
    AI_vedio_item/
    ├── app/
    │   ├── ai/                    # AI模块
    │   │   ├── nlp_parser.py      # 自然语言解析器
    │   │   └── ppt_generator.py   # PPT内容生成器
    │   ├── core/                  # 核心模块
    │   │   ├── video_editor.py        # 视频编辑器
    │   │   ├── command_executor.py    # 剪辑指令执行器
    │   │   ├── subtitle_generator.py  # 字幕生成器
    │   │   ├── content_filter.py      # 敏感内容过滤器
    │   │   ├── ppt_composer.py        # PPT文件合成器
    │   │   └── ppt_to_video.py        # PPT转视频合成器
    │   ├── rag/                   # RAG知识库模块
    │   │   └── core/              # RAG核心服务
    │   ├── ui/
    │   │   ├── components/        # UI组件
    │   │   ├── views/             # 页面视图
    │   │   └── main_app.py        # 主应用
    │   └── utils/                 # 工具函数
    ├── config/                    # 配置文件
    ├── uploads/                   # 上传目录
    └── exports/                   # 导出目录
    ```

    ## 🚀 快速开始

    ```bash
    # 安装依赖
    pip install -r requirements.txt

    # 运行项目
    streamlit run app/ui/main_app.py
    ```

    ## 🔑 API配置

    请在 `config/settings.py` 中配置DashScope API密钥：
    ```python
    DASHSCOPE_API_KEY = "your_api_key_here"
    ```

    ---

    **版本**: 1.0.0  
    **作者**: 我的AI助手开发团队
    **许可证**: MIT License
    """)