"""Still figures for the README (added 2026-12-03), in the style of blog_figures.py.
Numbers are copied from results/docling-2026-11.md (round 2-3, default scale) and results/ml-2026-12.md.

Usage: python3 readme_charts.py <out dir> <NotoSansJP-Regular.ttf>   (Bold next to it; needs matplotlib)
Writes fig-docling.png and fig-ml.png.
"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

OUT, FONT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
fm.fontManager.addfont(FONT); fm.fontManager.addfont(FONT.replace("Regular", "Bold"))
plt.rcParams["font.family"] = fm.FontProperties(fname=FONT).get_name()
INK, MUTED, GRID, GRAY, BLUE, ORANGE, GREEN, RED = "#1f2933", "#5f6b7a", "#e3e6ea", "#c9cdd6", "#2a78d6", "#d9822b", "#1e8a4c", "#d64541"

def titles(fig, title, sub):
    fig.text(0.03, 0.95, title, fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(0.03, 0.875, sub, fontsize=11, color=MUTED, va="top")

def hbar(ax, rows, xmax, head):
    labels = [r[0] for r in rows]; vals = [r[1] for r in rows]
    ys = list(range(len(rows)))[::-1]
    ax.barh(ys, vals, height=0.6, color=[BLUE if v == 0 else GRAY for v in vals])
    for y, v in zip(ys, vals):
        ax.text(v + xmax * 0.015, y, f"{v}", va="center", fontsize=11, color=BLUE if v == 0 else INK, fontweight="bold" if v == 0 else "normal")
    ax.set_yticks(ys, labels, fontsize=11, color=INK); ax.set_xlim(0, xmax); ax.set_xticks([])
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0)
    ax.set_title(head, fontsize=12, color=INK, loc="left")

# docling: OCR fallback for PDFs without ToUnicode (months 2-12, default scale)
fig = plt.figure(figsize=(11, 4.6), dpi=150)
titles(fig, "文字情報のない PDF を OCR で読み直すと、似た字が黙って置き換わる",
       "docling（PDF 読み取りの OSS）の読み直し機能、自作の明細 11 か月分。数字は「黙った誤り」の字数（入れ替わりの数え方により下限）")
ax1 = fig.add_axes([0.20, 0.10, 0.30, 0.62]); ax2 = fig.add_axes([0.68, 0.10, 0.29, 0.62])
hbar(ax1, [("帳簿方式", 0), ("RapidOCR（既定）", 113), ("Tesseract", 137), ("EasyOCR", 157)], 190, "英語")
hbar(ax2, [("帳簿方式", 0), ("Tesseract", 328), ("EasyOCR", 149)], 390, "日本語")
fig.savefig(os.path.join(OUT, "fig-docling.png")); plt.close(fig)

# ML: three rounds as cards
fig = plt.figure(figsize=(11, 4.4), dpi=150)
titles(fig, "機械学習は「自動で埋める」より「候補を出して確かめる」",
       "帳簿方式が「?」にした字を、小さな機械学習（最近傍法）に読ませた 3 回の試し。どれも事前に基準を決めてから測った")
cards = [
    ("第1回  自動で埋める", "「?」は 44% 減った", "でも黙った誤りが 0 → 47 に", "飾りの点を「.」と読む、W と w の取り違えなど", RED),
    ("第2回  大きさと「字ではない」を学習", "公的資料は誤り 0 のまま", "自作サンプルで 1 → 29 に", "「一」と「ー」、I と l は形も大きさも同じ", RED),
    ("第3回  候補を出して確かめる", "正しい候補を疑ったのは 128 回中 1 回", "間違いを 32 回中 31 回見抜いた", "確認役は AI。人の手間はまだ測っていない", GREEN),
]
for i, (h, a, b, note, col) in enumerate(cards):
    x = 0.03 + i * 0.325; ax = fig.add_axes([x, 0.06, 0.30, 0.70]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01, 0.01), 0.98, 0.98, boxstyle="round,pad=0,rounding_size=0.04", fc="#f7f8fa", ec=GRID, lw=1.2))
    ax.text(0.06, 0.86, h, fontsize=12, fontweight="bold", color=INK)
    ax.text(0.06, 0.62, a, fontsize=12, color=INK)
    ax.text(0.06, 0.44, b, fontsize=13.5, fontweight="bold", color=col)
    ax.text(0.06, 0.16, note, fontsize=9.5, color=MUTED, wrap=True)
fig.savefig(os.path.join(OUT, "fig-ml.png")); plt.close(fig)
print("ok")
