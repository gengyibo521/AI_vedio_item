# -*- coding: utf-8 -*-
"""Generate charts + cropped architecture image for the business plan."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
import os

OUT = os.path.dirname(os.path.abspath(__file__))

# Chinese font
for f in ["Microsoft YaHei", "SimHei"]:
    try:
        font_manager.findfont(f, fallback_to_default=False)
        plt.rcParams["font.sans-serif"] = [f]
        break
    except Exception:
        continue
plt.rcParams["axes.unicode_minus"] = False

MORANDI = ["#5B7B9A", "#C8A87A", "#8FA98F", "#A88FA0", "#9AA5B1"]

# ---------- Chart 1: instruction parsing accuracy (real test data from paper) ----------
fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=200)
cats = ["裁剪\n(20条)", "静音\n(5条)", "淡入淡出\n(10条)", "变速\n(15条)", "总体\n(50条)"]
vals = [95.0, 100.0, 90.0, 93.3, 94.0]
colors = [MORANDI[0]] * 4 + [MORANDI[1]]
bars = ax.bar(cats, vals, color=colors, width=0.62, zorder=3)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center",
            fontsize=9, color="#333333")
ax.set_ylim(0, 118)
ax.set_ylabel("解析准确率（%）", fontsize=9)
ax.set_title("AI自然语言剪辑指令解析准确率实测（50条测试集）", fontsize=11, pad=10)
ax.grid(axis="y", color="#DDDDDD", lw=0.7, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
ax.tick_params(labelsize=8.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_accuracy.png"))
plt.close(fig)

# ---------- Chart 2: financial projection 2026-2028 ----------
fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=200)
years = ["第一年\n(2026)", "第二年\n(2027)", "第三年\n(2028)"]
rev = [62, 235, 640]
cost = [88, 150, 300]
profit = [-26, 85, 340]
x = range(3)
w = 0.28
b1 = ax.bar([i - w / 2 for i in x], rev, width=w, color=MORANDI[0], label="营业收入", zorder=3)
b2 = ax.bar([i + w / 2 for i in x], cost, width=w, color=MORANDI[3], label="营业成本与费用", zorder=3)
ax.plot(list(x), profit, color=MORANDI[1], marker="o", lw=2, zorder=4, label="净利润")
for i, (r, c, p) in enumerate(zip(rev, cost, profit)):
    ax.text(i - w / 2, r + 8, str(r), ha="center", fontsize=8.5, color="#333333")
    ax.text(i + w / 2, c + 8, str(c), ha="center", fontsize=8.5, color="#333333")
    ax.text(i + 0.06, p + (14 if p >= 0 else -34), f"{p}", ha="center", fontsize=8.5,
            color=MORANDI[1], fontweight="bold")
ax.set_xticks(list(x))
ax.set_xticklabels(years, fontsize=9)
ax.set_ylabel("金额（万元）", fontsize=9)
ax.set_title("未来三年收入、成本与净利润预测（团队测算）", fontsize=11, pad=10)
ax.set_ylim(-80, 760)
ax.axhline(0, color="#999999", lw=0.8)
ax.grid(axis="y", color="#DDDDDD", lw=0.7, zorder=0)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(fontsize=8.5, frameon=False, loc="upper left")
ax.tick_params(labelsize=8.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_finance.png"))
plt.close(fig)

# ---------- Crop architecture image (remove bottom caption strip) ----------
src = r"D:\MyItem_important\AI_vedio_item\论文图片\fig2-1_architecture.png"
im = Image.open(src).convert("RGB")
W, H = im.size
im2 = im.crop((0, 0, W, H - 110))
im2.save(os.path.join(OUT, "fig_arch.png"))
print("arch size:", im2.size)
print("charts done")
