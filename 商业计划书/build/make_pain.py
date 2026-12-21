# -*- coding: utf-8 -*-
"""痛点分析配图：单条短视频制作时间构成（横向堆叠条形图）。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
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

# 环节, 时长(h), 颜色
segs = [
    ("选题策划·脚本/PPT", 1.2, "#5B7B9A"),
    ("粗剪·转场", 0.8, "#C8A87A"),
    ("字幕听打·样式", 0.9, "#A88FA0"),
    ("配音·配乐", 0.6, "#9AA5B1"),
    ("合规自查·导出", 0.5, "#8FA98F"),
]
total = sum(s[1] for s in segs)

fig, ax = plt.subplots(figsize=(7.6, 3.1), dpi=300)
left = 0.0
for name, h, col in segs:
    ax.barh([0], [h], left=left, height=0.42, color=col, zorder=3,
            edgecolor="white", linewidth=1.2)
    pct = h / total * 100
    ax.text(left + h / 2, 0, f"{name}\n{h:g}h · {pct:.1f}%", ha="center", va="center",
            fontsize=8.2, color="white", linespacing=1.5)
    left += h

# 机械性重复劳动括注（粗剪转场+字幕+配音 = 0.8+0.9+0.6 = 2.3h, 57.5%）
bx0, bx1 = 1.2, 3.5
ax.plot([bx0, bx0, bx1, bx1], [0.30, 0.36, 0.36, 0.30], color="#B5544A", lw=1.3, zorder=4)
ax.text((bx0 + bx1) / 2, 0.40, "机械性重复劳动合计 2.3h，占 57.5%", ha="center", va="bottom",
        fontsize=9.5, color="#B5544A", fontweight="bold")

ax.set_xlim(0, total)
ax.set_ylim(-0.55, 0.62)
ax.set_yticks([])
ax.set_xticks([0, 1, 2, 3, 4])
ax.set_xticklabels(["0", "1", "2", "3", "4 小时"], fontsize=8.5)
ax.set_title("单条短视频典型制作流程时间构成（团队访谈测算，总时长约4小时）",
             fontsize=11.5, pad=26)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#999999")
ax.tick_params(axis="x", length=3, colors="#666666")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_pain.png"), facecolor="white")
print("pain chart done")
