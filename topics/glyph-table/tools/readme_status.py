"""The figure "いまの実力" of the README (added 2026-12-26), from the two latest evaluations on unread pages.

Usage: python3 readme_status.py <out dir> <NotoSansJP-Regular.otf or .ttf> [--en]   (Bold next to it; needs matplotlib; --en writes fig-status-en.png)
Reads results/method/absent/unread-after.json (doubt=17) and results/method/signs/unread-after.json (doubt=18); prints the numbers it draws.
The flagged glyphs in them (23) were all looked at in the image and are right, so the count of silent errors is 0 (results/signs-2026-12.md).
"""
import json, os, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

OUT, FONT = sys.argv[1], sys.argv[2]; EN = "--en" in sys.argv
def t(ja, en): return en if EN else ja
fm.fontManager.addfont(FONT); fm.fontManager.addfont(FONT.replace("Regular", "Bold"))
plt.rcParams["font.family"] = fm.FontProperties(fname=FONT).get_name()
INK, MUTED, GRID, BLUE = "#1f2933", "#5f6b7a", "#e3e6ea", "#2a78d6"
NAME = dict(maikin="毎月勤労統計", roudou="労働力調査", juchu="機械受注統計", shukur="宿泊旅行統計 年報", jinsui="人口推計", ssc="法人企業統計（初めて読む資料）", shohi="訪日客の消費 年報")
if EN: NAME = dict(maikin="Monthly labour survey", roudou="Labour force survey", juchu="Machinery orders", shukur="Overnight travel, yearly", jinsui="Population estimates", ssc="Corporations, quarterly (new to me)", shohi="Visitor spending, yearly")

R = Path(__file__).parent.parent / "results/method"; D = {}
for f in ("absent", "signs"):
    for k, v in json.load(open(R / f / "unread-after.json")).items():
        d = D.setdefault(k.split("-")[0], [0, 0, 0]); d[0] += 1; d[1] += v["truth_chars"]; d[2] += v["short"]
pages, chars, short = (sum(d[i] for d in D.values()) for i in range(3))
rows = sorted(((NAME[r], n, c, s, 100 * s / c) for r, (n, c, s) in D.items()), key=lambda x: x[4])
print(pages, chars, short, round(100 * short / chars, 2)); [print(r) for r in rows]

fig = plt.figure(figsize=(11, 6.2), dpi=150, facecolor="white")
fig.text(0.03, 0.955, t("いまの実力：読んだ字の誤りは 0、読めずに残る字は 2.4%", "404 unread pages: 0 silent errors, 2.4% of characters left unread"), fontsize=17, fontweight="bold", color=INK, va="top")
fig.text(0.03, 0.895, t("公的統計 7 種類の、まだ読んでいなかったページ。おもに同じ資料の別の号（1〜2 号分）で帳簿を作ってから読んだ", "7 public statistics reports of Japan, pages not read before. Table built mostly from 1 or 2 other issues of the same report"), fontsize=11, color=MUTED, va="top")
for i, (big, small) in enumerate(((t(f"{pages} ページ・約 {round(chars / 1e4)} 万字", f"{pages} pages, {round(chars / 1e4)}0k chars"), t("読んだ量", "Read")), (t("0 字", "0"), t("黙った誤り（別の字に読み違えた数）", "Silent errors (read as another character)")), (f"{100 * short / chars:.1f}%", t("読めずに残った字（「?」など）", "Left unread (? and the like)")))):
    ax = fig.add_axes([0.03 + i * 0.318, 0.665, 0.30, 0.16]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.add_patch(FancyBboxPatch((0.005, 0.01), 0.99, 0.98, boxstyle="round,pad=0,rounding_size=0.03", fc="#f7f8fa", ec=GRID, lw=1.2, mutation_aspect=3))
    ax.text(0.06, 0.70, small, fontsize=10.5, color=MUTED, va="center"); ax.text(0.06, 0.33, big, fontsize=18, fontweight="bold", color=INK, va="center")
fig.text(0.03, 0.61, t("資料ごとの「読めずに残った字」の割合", "Share of characters left unread, by report"), fontsize=12, fontweight="bold", color=INK, va="top")
ax = fig.add_axes([0.30, 0.09, 0.66, 0.47]); ys = list(range(len(rows)))[::-1]
ax.barh(ys, [r[4] for r in rows], height=0.52, color=BLUE)
for y, r in zip(ys, rows):
    ax.text(r[4] + 0.2, y, f"{r[4]:.1f}%", va="center", fontsize=11, color=INK, fontweight="bold")
ax.set_yticks(ys, [f"{r[0]}" for r in rows], fontsize=11, color=INK); ax.set_xlim(0, 18); ax.set_xticks([]); ax.tick_params(length=0)
for s in ("top", "right", "bottom"): ax.spines[s].set_visible(False)
ax.spines["left"].set_color(GRID)
fig.text(0.03, 0.025, t("帳簿は PDF の文字データから作った（正しい帳簿があるときの成績）。訪日客の消費は 6 ページだけで、同じ調査の別の資料で帳簿を作った。", "The table was made from the PDFs' own text (results with a correct table). Visitor spending: 6 pages only, table from another report of the same survey."), fontsize=10, color=MUTED)
fig.savefig(os.path.join(OUT, t("fig-status.png", "fig-status-en.png"))); print("ok")
