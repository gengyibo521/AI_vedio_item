# -*- coding: utf-8 -*-
"""重绘系统整体架构图：紧凑、高清、无图例遮挡。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib import font_manager
import os

OUT = os.path.dirname(os.path.abspath(__file__))
for f in ["Microsoft YaHei", "SimHei"]:
    try:
        font_manager.findfont(f, fallback_to_default=False)
        plt.rcParams["font.sans-serif"] = [f]
        break
    except Exception:
        continue
plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(12.4, 8.6), dpi=300)
fig.patch.set_facecolor("white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

def band(y0, y1, label, fill, edge, tcol):
    ax.add_patch(FancyBboxPatch((2.5, y0), 95, y1 - y0,
                 boxstyle="round,pad=0.6,rounding_size=1.2",
                 fc=fill, ec=edge, lw=1.6, alpha=0.9))
    ax.text(5.0, y1 - 2.6, label, fontsize=13.5, fontweight="bold",
            color=tcol, va="center", ha="left")

def box(cx, cy, w, h, title, sub, tech, edge):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                 boxstyle="round,pad=0.25,rounding_size=0.55",
                 fc="white", ec=edge, lw=1.5))
    if tech:
        ax.text(cx, cy + h * 0.26, title, fontsize=9.6, fontweight="bold",
                color="#1a1a1a", ha="center", va="center")
        ax.text(cx, cy - h * 0.02, sub, fontsize=8.6, color="#444444",
                ha="center", va="center")
        ax.text(cx, cy - h * 0.30, tech, fontsize=7.6, color="#8a8a8a",
                ha="center", va="center")
    else:
        ax.text(cx, cy + h * 0.16, title, fontsize=9.6, fontweight="bold",
                color="#1a1a1a", ha="center", va="center")
        ax.text(cx, cy - h * 0.22, sub, fontsize=8.6, color="#444444",
                ha="center", va="center")

def arrow(y0, y1, label):
    ax.annotate("", xy=(50, y0), xytext=(50, y1),
                arrowprops=dict(arrowstyle="-|>", color="#7a7a7a", lw=1.6,
                                shrinkA=0, shrinkB=0))
    ax.text(51.6, (y0 + y1) / 2, label, fontsize=8.6, color="#7a7a7a",
            va="center", ha="left")

# ---- 层带 ----
band(75.5, 98.5, "UI 展示层（Streamlit Web 界面）", "#EAF2FB", "#4E7FB5", "#33608F")
band(52.5, 71.0, "核心业务层", "#FDF1E7", "#D97B2F", "#A85A1C")
band(28.0, 48.0, "AI 能力层", "#EDF6EC", "#5FA052", "#3E7A34")
band(3.5, 23.5, "数据存储层", "#F3EEF8", "#8E5FA8", "#6A4080")

arrow(71.0, 75.5, "用户操作 / 自然语言指令")
arrow(48.0, 52.5, "指令调度")
arrow(23.5, 28.0, "AI 推理调用")

# ---- UI 层：4列×2行 ----
ui = [
    ("视频上传与预览", "多格式 · 在线预览"),
    ("智能视频剪辑", "自然语言驱动"),
    ("字幕生成与合成", "SRT · 样式自定义"),
    ("敏感内容过滤", "风险等级报告"),
    ("AI PPT 生成", "大纲与逐页内容"),
    ("PPT 转视频", "讲解词自动配音"),
    ("AI 智能问答", "知识库多轮对话"),
    ("视频库管理", "浏览 · 下载 · 删除"),
]
for i, (t, s) in enumerate(ui):
    r, c = divmod(i, 4)
    cx = 14.5 + c * 23.7
    cy = 88.0 - r * 8.6
    box(cx, cy, 21.5, 6.6, t, s, None, "#4E7FB5")

# ---- 业务层：6列 ----
biz = [
    ("VideoEditor", "视频剪辑引擎", "MoviePy"),
    ("ClipCommandExecutor", "指令执行器", "命令分发调度"),
    ("PPTComposer", "PPT 合成器", "python-pptx"),
    ("PPTToVideoConverter", "视频转换器", "Pillow · Edge TTS"),
    ("SubtitleGenerator", "字幕生成器", "Whisper · FFmpeg"),
    ("ContentFilter", "内容过滤器", "OpenCV"),
]
for i, (t, s, k) in enumerate(biz):
    cx = 11.0 + i * 15.6
    box(cx, 60.5, 14.2, 9.6, t, s, k, "#D97B2F")

# ---- AI 层：5列 ----
ai = [
    ("NLPParser", "自然语言解析", "Qwen · 正则回退"),
    ("PPTGenerator", "AI 内容生成", "DashScope Qwen"),
    ("RAGService", "RAG 问答链路", "LangChain"),
    ("KnowledgeBase", "知识库管理", "切块 · 向量化"),
    ("Edge TTS", "语音合成", "中英双语"),
]
for i, (t, s, k) in enumerate(ai):
    cx = 12.0 + i * 19.0
    box(cx, 36.0, 17.2, 9.6, t, s, k, "#5FA052")

# ---- 存储层：4列 ----
st = [
    ("ChromaDB", "向量数据库", "Embeddings 存储"),
    ("文件存储", "PPT / 视频素材", "本地文件系统"),
    ("Chat History", "会话历史", "JSON 存储"),
    ("MD5 索引", "去重管理", "文件指纹"),
]
for i, (t, s, k) in enumerate(st):
    cx = 15.5 + i * 23.0
    box(cx, 11.0, 20.5, 9.6, t, s, k, "#8E5FA8")

fig.savefig(os.path.join(OUT, "fig_arch.png"), dpi=300, facecolor="white")
print("arch redrawn")
