"""Animated figure for the README (added 2026-12-03): images/readme/how-it-works.gif.

Everything shown is real: one line of the public report (Statistics Bureau "Population Estimates",
2026-06 issue, page 1, outlined with Ghostscript as in public/prepare.sh), read with the table built
from the 2025-12 issue exactly as method/run_ml.py does. The "?" glyph and the ML suggestion for it
("５"; the right character is "６") are item q13 of check set A (results/method/ml-check/key.json).

Usage: python3 readme_figures.py <jinsui dir> <out dir> <NotoSansJP-Regular.ttf>
The Bold file must sit next to the font as NotoSansJP-Bold.ttf (Noto Sans JP, OFL).
"""
import io, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
here = Path(__file__).parent
sys.path.insert(0, str(here.parent / "method"))
import read_page, run_ml

D, OUT, FONT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
OUT.mkdir(parents=True, exist_ok=True)
PAGE, START, N = "202606-p1", "【2026年（令和８年）", 24
SUGGEST, RIGHT = "５", "６"            # check set A, q13
W, H, DPI = 960, 600, 300
INK, MUTED, LINE = (31, 41, 51), (95, 107, 122), (227, 230, 234)
BLUE, ORANGE, RED, GREEN = (42, 120, 214), (217, 130, 43), (214, 69, 65), (30, 138, 76)
PALETTE = [(42, 120, 214), (217, 130, 43), (30, 138, 76), (142, 68, 173), (214, 69, 65), (23, 162, 184),
           (180, 120, 40), (100, 110, 200), (200, 80, 140), (90, 150, 60)]
f = lambda s, bold=False: ImageFont.truetype(FONT.replace("Regular", "Bold") if bold else FONT, s)

# --- read the page with the table, keep the glyphs of the chosen line ---
th, _, table, _, _ = run_ml.setup_public(D, ["202512", "202606"], {"1"})
got = []
read_page.read(str(D / f"{PAGE}-outline.pdf"), table, th, fallback=lambda b, c: got.append((b[:4], c)) or (c or "?"), **read_page.FIRST)
s = "".join(c or "?" for _, c in got); i = s.find(START)
line = got[i:i + N]
x0 = min(b[0] for b, _ in line) - 4; x1 = max(b[2] for b, _ in line) + 4
y0 = min(b[1] for b, _ in line) - 4; y1 = max(b[3] for b, _ in line) + 4
pdf = D / f"{PAGE}-outline.pdf"; PH = 842.0; sc = DPI / 72
subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-f", "1", "-l", "1", "-singlefile",
                "-x", str(int(x0 * sc)), "-y", str(int((PH - y1) * sc)), "-W", str(int((x1 - x0) * sc)),
                "-H", str(int((y1 - y0) * sc)), str(pdf), str(OUT / "_line")], check=True)
crop = Image.open(OUT / "_line.png").convert("RGB"); (OUT / "_line.png").unlink()
k = (W - 60) / crop.width; crop = crop.resize((W - 60, round(crop.height * k)), Image.LANCZOS)
CX, CY = 30, 170
def box(b):   # glyph box in frame coordinates
    return (CX + (b[0] - x0) * sc * k, CY + (y1 - b[3]) * sc * k, CX + (b[2] - x0) * sc * k, CY + (y1 - b[1]) * sc * k)
chars = []
for _, c in line:
    if c and c not in chars: chars.append(c)
color = {c: PALETTE[j % len(PALETTE)] for j, c in enumerate(chars)}

def base(step, title, sub=""):
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    d.text((30, 26), step, font=f(20, True), fill=BLUE)
    d.text((30, 58), title, font=f(30, True), fill=INK)
    if sub: d.text((30, 108), sub, font=f(19), fill=MUTED)
    im.paste(crop, (CX, CY)); d.rectangle([CX - 1, CY - 1, CX + crop.width, CY + crop.height], outline=LINE)
    d.text((30, H - 34), "実データ：総務省統計局「人口推計」2026年6月号 1ページ（図形に変換）", font=f(15), fill=MUTED)
    return im, d

def outline(d, b, col, w=3, dash=False):
    l, t, r, btm = box(b)
    if not dash: d.rectangle([l - 2, t - 2, r + 2, btm + 2], outline=col, width=w); return
    for xa in range(int(l - 2), int(r + 2), 8): d.line([xa, t - 2, min(xa + 4, r + 2), t - 2], fill=col, width=w); d.line([xa, btm + 2, min(xa + 4, r + 2), btm + 2], fill=col, width=w)
    for ya in range(int(t - 2), int(btm + 2), 8): d.line([l - 2, ya, l - 2, min(ya + 4, btm + 2)], fill=col, width=w); d.line([r + 2, ya, r + 2, min(ya + 4, btm + 2)], fill=col, width=w)

def glyph_tile(b):
    l, t, r, btm = box(b)
    g = crop.crop((int(l - CX) - 1, int(t - CY) - 1, int(r - CX) + 2, int(btm - CY) + 2))
    tile = Image.new("RGB", (g.width + 12, g.height + 12), "white"); tile.paste(g, (6, 6))
    return tile

frames, durs = [], []
def add(im, ms): frames.append(im); durs.append(ms)

# 1 the problem
im, d = base("問題", "文字が「図形」で描かれた PDF", "見た目は文字。でも中身は線と塗りつぶしなので、コピーしても文字が出てこない")
d.text((30, 330), "コピーして貼り付けると →", font=f(24), fill=INK)
d.rectangle([360, 322, 700, 366], outline=LINE, width=2); d.text((376, 330), "（何も出ない）", font=f(22), fill=MUTED)
add(im, 3200)

# 2 group shapes
im, d = base("① まとめる", "同じ形の図形を、同じ字としてまとめる", "色が同じ枠 ＝ 同じ形。プログラムが自動で見分ける")
for b, c in line:
    if c: outline(d, b, color[c])
add(im, 3200)

# 3 the table
im, d = base("② 帳簿をつくる", "形ごとに「これは何の字か」を書いた帳簿", "最初の1か月分だけ。生成AIが下書きし、人が確認する")
for b, c in line:
    if c: outline(d, b, color[c])
x, y = 30, 320
seen = set()
for b, c in line:
    if not c or c in seen: continue
    seen.add(c); t = glyph_tile(b); t = t.resize((round(t.width * 46 / t.height), 46))
    if x + t.width + 70 > W - 30: x = 30; y += 72
    im.paste(t, (x, y)); d.rectangle([x - 1, y - 1, x + t.width, y + t.height], outline=color[c], width=2)
    d.text((x + t.width + 8, y + 4), "→" + c, font=f(26, True), fill=color[c]); x += t.width + 78
add(im, 4200)

# 4 reading = lookup (typed out)
out = [(c or "?") for _, c in line]
for n in range(0, N + 1, 2):
    im, d = base("③ 読む", "次の月からは、帳簿を引くだけ", "無料・オフライン・毎回同じ結果。帳簿にない字はつくらない")
    for b, c in line[:n]:
        if c: outline(d, b, color[c])
        else: outline(d, b, ORANGE, dash=True)
    xx = 30
    for ch in out[:n]:
        col = ORANGE if ch == "?" else INK
        d.text((xx, 330), ch, font=f(34, True), fill=col); xx += d.textlength(ch, font=f(34, True)) + 2
    add(im, 140 if n < N else 2600)

# 5 the "?"
q = next(b for b, c in line if c is None)
im, d = base("④ 迷ったら「?」", "自信のない形は、推測せずに「?」で残す", "帳簿にある形と少しだけ違ったので、決めつけない")
for b, c in line:
    if c: outline(d, b, LINE, w=2)
outline(d, q, ORANGE, w=4)
xx = 30
for ch in out:
    col = ORANGE if ch == "?" else MUTED
    d.text((xx, 330), ch, font=f(34, True), fill=col); xx += d.textlength(ch, font=f(34, True)) + 2
d.text((30, 410), "間違えて別の字にする（黙った誤り）より、「分からない」と言うほうが安全", font=f(21), fill=INK)
add(im, 3600)

# 6 ML suggestion, checked by looking at the neighbours
im, d = base("⑤ 機械学習は「候補」として", "「?」に機械学習が候補を出し、前後を見て確かめる", "そのまま入れると、似た字の取り違えが黙って入る（5 と 6、0 と 8 など）")
for b, c in line:
    if c: outline(d, b, LINE, w=2)
outline(d, q, ORANGE, w=4)
t = glyph_tile(q); t = t.resize((round(t.width * 120 / t.height), 120), Image.LANCZOS)
im.paste(t, (40, 318)); d.rectangle([39, 317, 40 + t.width, 318 + t.height], outline=ORANGE, width=3)
d.text((80 + t.width, 322), "候補", font=f(20), fill=MUTED)
d.text((80 + t.width, 350), SUGGEST, font=f(64, True), fill=RED)
l = 80 + t.width; d.line([l - 6, 420, l + 72, 352], fill=RED, width=6)
d.text((190 + t.width, 322), "確認", font=f(20), fill=MUTED)
d.text((190 + t.width, 350), RIGHT, font=f(64, True), fill=GREEN)
d.text((300 + t.width, 340), "「2026年（令和８年）□月１日現在」", font=f(22), fill=INK)
d.text((300 + t.width, 376), "前後を見れば 6 と分かる", font=f(22), fill=INK)
d.text((30, 470), "60問ずつの確認で、間違った候補を 32 回中 31 回見抜いた（確認役は AI。人の手間は未測定）", font=f(19), fill=MUTED)
add(im, 5200)

frames[0].save(OUT / "how-it-works.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True)
frames[-1].save(OUT / "ml-suggestion.png"); frames[2].save(OUT / "table.png")
print(len(frames), (OUT / "how-it-works.gif").stat().st_size)
