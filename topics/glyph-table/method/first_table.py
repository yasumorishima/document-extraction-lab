"""The first table of a report made by AI alone, without any text to take the names from (added 2026-12-24, results/preregistration-first-2026-12.md).
  python first_table.py shapes <dir> <issue> <out.json>              no cost: every shape of the issue's pages, grouped, up to PLACES places each
  python name_shapes.py ask <max USD> <out.json> ...                 Haiku says what each place shows, one picture per place
  python first_table.py single <max USD> <out.json> ...              Haiku says what the shape is when it is shown alone, without its neighbours; replies in <out.json>.single.json
  python first_table.py second <max USD> <out.json> ...              a larger model is asked about one place of the shapes that Haiku did not settle; replies in <out.json>.second.json
  python first_table.py turned <max USD> <out.json> ...              the places of characters in a line printed sideways, the picture turned upright, to both models; replies in .turned.json and .third.json (6 and 9 also turned the other way: .other.json)
  python first_table.py sheet <model> <max USD> <out.json> ...       tried and not used: CELLS places per picture; large models then often name the neighbour
names() says which answers are kept. Every other shape enters the table as "?", so that nothing like it is read.
Files in <dir>: <issue>-p<n>-outline.pdf. The truth of the issue is never read here.
"""
import base64, io, json, os, re, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.path.insert(0, str(here.parent / "tools"))
import glyphs, read_page, name_shapes as ns
from run_checked import LOOKALIKE, marked
PLACES, CELLS, SMALL, BIGGEST, SECOND, TIGHT = 3, 16, 0.5, 40.0, "claude-opus-5-5", 0.36
SHEET = ("画像は公的資料や表から切り出した {n} 個のますです。左上に番号があります。各ますの左は拡大、右は同じ字を含む行です。どちらも、赤い三角が下から指している字 1 つが対象です。三角は印で、字の一部ではありません。\n"
         "番号ごとに、その字が何かを答えてください。前後の文字も手がかりにして、形の似た字（一とー、力とカ、0とO、1とlとI など）を見分けてください。JSON だけを返してください：{{\"1\": 字 1 字, ...}}。"
         "字でない図形や字の一部なら \"NON\"、読めなければ \"UNKNOWN\"。")

from read_page import cut

def sideways(B, b, packed=False):
    """Is the line this glyph stands in printed sideways, as in the labels of a chart's axis? The neighbour above or below is close, and nearer than the one left or right.
    (added 2026-12-24 after round 3; characters set one below the other are found too, and keep the name the shape alone was taken for)
    packed: the neighbour above or below is very close, whatever stands left and right, as in an axis whose next column is nearer (added after round 4; tight lines of text are found too)."""
    w, h = b[2] - b[0], b[3] - b[1]; m = max(w, h); gx = gy = float("inf")
    for q in B:
        if list(q[:4]) == list(b[:4]) or max(q[2] - q[0], q[3] - q[1]) > 3 * m + 2: continue
        if min(q[3], b[3]) - max(q[1], b[1]) > 0.3 * min(h, q[3] - q[1]): gx = min(gx, max(q[0] - b[2], b[0] - q[2], 0))
        if min(q[2], b[2]) - max(q[0], b[0]) > 0.3 * min(w, q[2] - q[0]): gy = min(gy, max(q[1] - b[3], b[1] - q[3], 0))
    return 0 < gy < TIGHT * m if packed else gy < 0.45 * m and gy < 0.8 * gx

def fills(pdf):
    """[(box, bitmap, in imitated bold?)] of every fill of the page that can be a character; lines, large shapes and rows of equal dots are left out."""
    out, parts = [], []
    for fl in (c for f in glyphs.page_fills(pdf)[0] for c in cut(f)):
        xs = [x for s in fl for x, _ in s]; ys = [y for s in fl for _, y in s]
        if not SMALL <= max(max(xs) - min(xs), max(ys) - min(ys)) <= BIGGEST: continue
        b = glyphs.bitmap(fl, evenodd=getattr(fl, "evenodd", False))
        if b[6]: out.append((b[:4], b, fl.bold)); parts.append(len(fl))
    skip = {i for i in read_page.drawings([(b, -1, False) for b, *_ in out]) if parts[i] < 3 or max(out[i][0][2] - out[i][0][0], out[i][0][3] - out[i][0][1]) > 6}      # a small shape of three contours or more is no marker (the 月 in every label of an axis)
    return Path(pdf).name[:-12], [([round(v, 2) for v in b], x, bold) for i, (b, x, bold) in enumerate(out) if i not in skip]

def shapes(d, issue, W):
    glyphs.SIZE_TOL = ns.TOL
    with Pool(W) as p: found = p.map(fills, ns.pages(d, issue), chunksize=1)
    G = ns.group(found); B = {n: [b for b, *_ in v or ()] for n, v in found}; lying_ = lambda P, packed=False: 2 * sum(sideways(B[n], b, packed) for n, b in P) > len(P)
    pick = lambda n: sorted({round(i * (n - 1) / (PLACES - 1)) for i in range(PLACES)})
    return {"table": None, "issue": issue, "dir": str(d), "shapes": [{"bitmap": list(b), "count": len(m), "enlarged": False, "bold": all(only), "sideways": lying_([m[i] for i in pick(len(m))]), "packed": lying_([m[i] for i in pick(len(m))], True), "places": [m[i] for i in pick(len(m))]} for b, m, only in G]}

ALONE = ("画像は、公的資料から字を 1 つだけ切り出して拡大したものです。何の字ですか。JSON だけを返してください：{\"typed\": 字 1 字。字でない図形（矢印、線、図の部品など）や、字の一部だけなら \"NON\"、読めなければ \"UNKNOWN\"}")
KIN = ["Il|1!ij／/\\\\()（）「」[]〔〕｜'’`´", "Oo0○〇。°゜ﾟ◯Q", "一ー-_~～〜=二ニ三ミ", ".・,、。'’`:;", "へヘ", "べベ", "ぺペ", "りリ", "力カか", "口ロ囗□", "夕タ", "工エェ", "八ハ", "卜トﾄ", "9g", "<〈＜くく", ">〉＞", "×xX", "千干于チ", "士土", "日曰", "未末", "己已巳"]
SMALL_KANA = str.maketrans("ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ", "あいうえおつやゆよわアイウエオツヤユヨワカケ")

VARIANT = str.maketrans("揭查每參數對續國說內產稅戶兩價寢黑−‐‑‒–—―〜〇«»", "掲査毎参数対続国説内産税戸両価寝黒-------～○≪≫")      # the same character, written as Japanese public documents print it; all dashes are one drawn line
OLD = set("揭查每參數對續國說內產稅戶兩價寢黑")
LINES = "ー一-"
FLIPPED = set(map(ns.same, "()[]{}「」『』〔〕【】《》<>〈〉«»"))      # printed sideways, an opening one in a line that runs up is a closing one in a line that runs down (after round 6)
DOTS = {ns.same("."), ns.same("・")}
def standard(c): return c.translate(VARIANT)

ANGLES, NARROW = {**dict.fromkeys("<＜〈", "<＜〈"), **dict.fromkeys(">＞〉", ">＞〉")}, 0.43
def angled(c, b):
    """A less-than sign or an angle bracket, whichever the shape (its bitmap) is: the models mix them up, but on the public reports a bracket is 0.29-0.38 times as wide as high,
    the half-width sign 0.48-0.59 times and the full-width one 0.94 times or more (added 2026-12-24, results/conversions-2026-12.md)."""
    if c not in ANGLES: return c
    w, h = b[2] - b[0], b[3] - b[1]; q = min(w, h) / max(w, h); return ANGLES[c][2 if q < NARROW else 0 if q < 0.75 else 1]

def akin(a, b):
    """Could the same drawing be either character, once its size, its height on the line and its neighbours are gone?"""
    f = lambda c: standard(ns.same(c)).translate(SMALL_KANA); a, b = f(a), f(b)
    return a == b or (a.lower() == b.lower() and a.lower() in "ckopsuvwxz") or any(a in k and b in k for k in (ns.same(k) for k in KIN))

def names(D, places, single=None, second=None, ask=None, turned=None, third=None, other=None):
    """[(shape, character or "?")] of every shape. Rules of round 2 (addendum 2 of the pre-registration; round 1 took more on trust, see results/first-2026-12.md).
    A character said at every place is kept when it has a second support:
      - the shape alone was taken for it (`akin`; a look-alike seen at fewer than PLACES places also needs the larger model), or
      - one of the CHOICE nearest among the issue's other shapes that were named alike at PLACES places has it too: enough for a shape with PLACES places, else only for marks.
        Not for a voiced kana: a half-width one is printed as two shapes, and both are then called by the whole character.
    Every other shape is shown once to a larger model (`second`). Its answer is kept when Haiku said the same at two places, or for the shape alone while the places did not
    all agree on something else, or, for a mark, at its only place. ask, if a set, receives the places to show the larger model.
    A shape in a line printed sideways that was not taken for its name alone is named from the places turned upright: the same character at all of them (turned) and from the larger model (third);
    since round 5 two places are enough when an answer for the picture as it stands is that character too. A packed shape is tried this way only when it got no name as it stands.
    6 and 9 are each other upside down, and a line may run down instead of up: they also need the same answer from the places turned the other way (other)."""
    import numpy as np, ml_knn2, unicodedata
    S = D["shapes"]; get = lambda d, k: angled(standard(d.get(k, {}).get("typed") or ""), S[int(k.split("/")[0])]["places"][0][1]); is_char = lambda c: len(c) == 1 or len(ns.same(c)) == 1; mark = lambda c: unicodedata.category(c[0])[0] not in "LN"
    said = [[get(places, f"{i}/{j}") for j in range(len(s["places"]))] for i, s in enumerate(S)]
    char = [a[0] if is_char(a[0]) and len({ns.same(x) for x in a}) == 1 else None for a in said]
    if single is None: return [(s, c or "?") for s, c in zip(S, char)]
    F = [ml_knn2.feature(tuple(s["bitmap"]), 2.0) for s in S]; sure = [i for i, c in enumerate(char) if c and len(said[i]) >= PLACES and F[i] is not None]; X = np.array([F[i] for i in sure]); out = []
    for i, (s, c) in enumerate(zip(S, char)):
        b, full = get(single, str(i)), len(said[i]) >= PLACES
        ok = bool(c) and is_char(b) and akin(c, b) and (full or ns.nf(c) not in LOOKALIKE)
        if c and not ok and (full or mark(c)) and F[i] is not None and len(unicodedata.normalize("NFD", ns.nf(c))) == 1:
            seen = []
            for k in np.argsort(((X - F[i]) ** 2).sum(1)):
                if sure[k] == i or ns.same(char[sure[k]]) in seen: continue
                seen.append(ns.same(char[sure[k]]))
                if len(seen) == ns.CHOICE: break
            ok = ns.same(c) in seen
        a = [get(turned or {}, f"{i}/{j}") for j in range(len(said[i]))]; o = get(third or {}, f"{i}/{len(a) // 2}"); n = sum(ns.same(x) == ns.same(o) for x in a)
        up = is_char(o) and any(ns.same(x) == ns.same(o) for x in said[i] + [b, get(second or {}, f"{i}/{len(a) // 2}")])
        lie = o if is_char(o) and ns.same(o) not in LINES and (n == len(a) or (n >= 2 and up)) else None
        if lie and ns.same(lie) in "69" and not all(ns.same(get(other or {}, f"{i}/{j}")) == ns.same(lie) for j in range(len(a))): lie = None
        if lie and ns.same(lie) in FLIPPED: lie = None
        if s.get("sideways") and not (c and is_char(b) and akin(c, b)): out.append((s, lie or "?")); continue
        if not ok:
            key = f"{i}/{len(said[i]) // 2}"
            if ask is not None and any(map(is_char, said[i] + [b])): ask.add(key)
            o = get(second or {}, key); n = sum(ns.same(o) == ns.same(x) for x in said[i]); alone = is_char(b) and (akin(o, b) if c else ns.same(o) == ns.same(b)) if is_char(o) else False
            c = o if is_char(o) and (n >= 2 or (alone and (not c or n)) or (n and mark(o))) else None
            if c and ns.same(c) in LINES and (n < 2 or (ns.same(c) != "-" and read_page.solid(tuple(s["bitmap"])) and len({ns.same(x) for x in said[i]}) > 1)): c = None      # one line, three characters
        if c and ns.same(c) in DOTS and len(DOTS & {ns.same(x) for x in said[i] + [get(second or {}, f"{i}/{len(a) // 2}")]}) > 1: c = None      # the same dot: a point or a bullet (after round 5)
        o2 = get(second or {}, f"{i}/{len(a) // 2}")
        if not up and (f"{i}/{len(a) // 2}" not in (second or {}) or (is_char(o2) and ns.same(o2) != ns.same(lie or ""))): lie = None      # another answer as it stands, and the larger model was not asked, or gave another too: a ど became に (after round 6)
        out.append((s, c or (s.get("packed") and lie) or "?"))
    raw = lambda i: {(d or {}).get(k, {}).get("typed") for d in (places, single, second, turned, third) for k in [str(i)] + [f"{i}/{j}" for j in range(len(said[i]))]}
    return [(s, "?" if c in {standard(o) for o in OLD} and c not in (r := raw(i)) and r & OLD else c) for i, (s, c) in enumerate(out)]      # only ever called by its old form: it may be printed so

def unsupported(D, f):
    """The one place to show the larger model, for each shape that is not named by Haiku alone."""
    a = set(); names(D, json.load(open(f + ".replies.json")), json.load(open(f + ".single.json")), ask=a); return a

def lying(D, f):
    """The places to show turned: those of sideways shapes the shape alone does not settle, and of packed shapes without a name (ask `second` first)."""
    P, S = (json.load(open(f + e)) for e in (".replies.json", ".single.json")); Z = json.load(open(f + ".second.json")) if os.path.exists(f + ".second.json") else {}
    left = [c == "?" for _, c in names({**D, "shapes": [{**s, "packed": False} for s in D["shapes"]]}, P, S, Z)]; n = names({**D, "shapes": [{**s, "sideways": False} for s in D["shapes"]]}, P); out = set()
    for i, (s, (_, c)) in enumerate(zip(D["shapes"], n)):
        b = standard(S.get(str(i), {}).get("typed") or "")
        if s.get("sideways") and not (c != "?" and len(ns.same(b)) == 1 and akin(c, b)) or s.get("packed") and left[i]: out |= {f"{i}/{j}" for j in range(len(s["places"]))}
    return out

def middle(D, f): return {f"{k.split('/')[0]}/{len(D['shapes'][int(k.split('/')[0])]['places']) // 2}" for k in lying(D, f)}

def spun(D, f):
    """The places to show turned the other way too: those of shapes both models take for 6 or 9."""
    V = json.load(open(f + ".third.json")); six = {k.split("/")[0] for k in middle(D, f) if ns.same(standard(V.get(k, {}).get("typed") or "")) in ("6", "9")}
    return {k for k in lying(D, f) if k.split("/")[0] in six}

def table(named):
    t = read_page.Table()
    for s, c in named: read_page.add(t, (glyphs.Bold if s.get("bold") else tuple)(s["bitmap"]), c, ns.TH, bars=read_page.LABELS)
    return t

def single(cap, files, workers=24):
    import anthropic
    from PIL import Image
    client = anthropic.Anthropic(max_retries=8); spent = 0.0; lock = threading.Lock()
    for f in files:
        D = json.load(open(f)); dest = f + ".single.json"; got = json.load(open(dest)) if os.path.exists(dest) else {}
        def one(i):
            nonlocal spent
            if spent > cap: return i, None
            *_, w, h, rows = D["shapes"][i]["bitmap"]; im = Image.new("L", (w, h), 255); im.putdata([0 if r >> x & 1 else 255 for r in rows for x in range(w)]); k = 150 / max(w, h)
            pic = Image.new("L", (220, 220), 255); im = im.resize((max(3, round(w * k)), max(3, round(h * k))), Image.LANCZOS); pic.paste(im, ((220 - im.width) // 2, (220 - im.height) // 2)); b = io.BytesIO(); pic.save(b, "PNG"); out = {"usd": 0}
            try:
                r = client.messages.create(model=ns.MODEL, max_tokens=4000, thinking={"type": "adaptive"}, output_config={"effort": "high"}, messages=[{"role": "user", "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": base64.standard_b64encode(b.getvalue()).decode()}}, {"type": "text", "text": ALONE}]}])
                u = r.usage; out = {"usd": round((u.input_tokens * ns.PRICE[0] + u.output_tokens * ns.PRICE[1]) / 1e6, 7), "served": r.model, "stop": r.stop_reason}; text = "".join(x.text for x in r.content if x.type == "text")
                try: out["typed"] = json.loads(text[text.index("{"):text.rindex("}") + 1])["typed"]; assert isinstance(out["typed"], str)
                except Exception as e: out.update(broken=type(e).__name__, text=text); out.pop("typed", None)
            except Exception as e: out["broken"] = f"api {type(e).__name__}: {str(e)[:150]}"
            with lock: spent += out["usd"]
            return i, out
        with ThreadPoolExecutor(workers) as ex:
            for i, o in ex.map(one, [i for i in range(len(D["shapes"])) if str(i) not in got]):
                if o: got[str(i)] = o
        json.dump(got, open(dest, "w"), ensure_ascii=False)
        print(Path(f).name, "asked", len(got), "broken", sum("broken" in o for o in got.values()), "spent in this run", round(spent, 4), flush=True)

def cell(im, box, n):
    from PIL import Image, ImageDraw
    out = Image.new("RGB", (640, 124), "white"); out.paste(marked(im, box, "arrow", 26, 190, 120), (30, 2)); out.paste(marked(im, box, "arrow", 150, 410, 100), (226, 12))
    d = ImageDraw.Draw(out); d.rectangle((0, 0, 639, 123), outline="#888888"); d.text((4, 4), str(n), fill="black", font_size=20); return out

def sheet(model, cap, files, workers=8):
    import anthropic
    from PIL import Image
    from check_ml_api import PRICE
    client = anthropic.Anthropic(max_retries=8); spent = 0.0; lock = threading.Lock(); pi, po = PRICE[model]
    for f in files:
        D = json.load(open(f)); dest = f"{f}.{model}.json"; got = json.load(open(dest)) if os.path.exists(dest) else {"typed": {}, "calls": []}; pages = {}
        todo = [i for i in range(len(D["shapes"])) if str(i) not in got["typed"]]; crops = {}
        for i in todo: page, box = D["shapes"][i]["places"][len(D["shapes"][i]["places"]) // 2]; pages.setdefault(page, []).append((i, box))
        for page, jobs in pages.items():
            pdf = f"{D['dir']}/{page}-outline.pdf"; H = float(re.search(r"Page size:\s+[\d.]+ x ([\d.]+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout)[1]); k = 400 / 72
            with tempfile.TemporaryDirectory() as td:
                subprocess.run(["pdftoppm", "-png", "-r", "400", "-singlefile", pdf, f"{td}/p"], check=True); im = Image.open(f"{td}/p.png").convert("RGB"); im.load()
            for i, (x0, y0, x1, y1) in jobs:
                L, T = int(max(0, x0 - 90) * k), int(max(0, H - y1 - 14) * k)
                crops[i] = (im.crop((L, T, int((x1 + 90) * k), int((H - y0 + 14) * k))), [round(x0 * k) - L, round((H - y1) * k) - T, max(1, round((x1 - x0) * k)), max(1, round((y1 - y0) * k))])
        def one(ids):
            nonlocal spent
            if spent > cap: return ids, None, None
            pic = Image.new("RGB", (1284, 126 * ((len(ids) + 1) // 2)), "white")
            for n, i in enumerate(ids): pic.paste(cell(*crops[i], n + 1), (n % 2 * 642, n // 2 * 126))
            b = io.BytesIO(); pic.save(b, "PNG"); rec = {"ids": ids, "usd": 0}; ans = None
            try:
                r = client.messages.create(model=model, max_tokens=16000, thinking={"type": "adaptive"}, output_config={"effort": "medium"}, messages=[{"role": "user", "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": base64.standard_b64encode(b.getvalue()).decode()}}, {"type": "text", "text": SHEET.format(n=len(ids))}]}])
                u = r.usage; rec.update(usd=round((u.input_tokens * pi + u.output_tokens * po) / 1e6, 6), served=r.model, stop=r.stop_reason, tokens=[u.input_tokens, u.output_tokens])
                text = "".join(x.text for x in r.content if x.type == "text")
                try: a = json.loads(text[text.index("{"):text.rindex("}") + 1]); ans = {i: a[str(n + 1)] for n, i in enumerate(ids)}; assert all(isinstance(c, str) for c in ans.values())
                except Exception as e: rec.update(broken=type(e).__name__, text=text); ans = None
            except Exception as e: rec["broken"] = f"api {type(e).__name__}: {str(e)[:150]}"
            with lock: spent += rec["usd"]
            return ids, rec, ans
        with ThreadPoolExecutor(workers) as ex:
            for ids, rec, ans in ex.map(one, [todo[i:i + CELLS] for i in range(0, len(todo), CELLS)]):
                if rec: got["calls"].append(rec)
                if ans: got["typed"].update({str(i): c for i, c in ans.items()})
        json.dump(got, open(dest, "w"), ensure_ascii=False)
        print(Path(f).name, model, "shapes", len(D["shapes"]), "answered", len(got["typed"]), "broken calls", sum("broken" in c for c in got["calls"]), "spent in this run", round(spent, 4), flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "single": single(float(sys.argv[2]), sys.argv[3:])
    elif sys.argv[1] == "second": from check_ml_api import PRICE; ns.ask(float(sys.argv[2]), sys.argv[3:], 8, SECOND, PRICE[SECOND], ".second.json", unsupported, "medium")
    elif sys.argv[1] == "turned":
        from check_ml_api import PRICE
        ns.ask(float(sys.argv[2]), sys.argv[3:], dest_end=".turned.json", want=lying, turned=True); ns.ask(float(sys.argv[2]), sys.argv[3:], 8, SECOND, PRICE[SECOND], ".third.json", middle, "medium", turned=True); ns.ask(float(sys.argv[2]), sys.argv[3:], dest_end=".other.json", want=spun, turned=-1)
    elif sys.argv[1] == "sheet": sheet(sys.argv[2], float(sys.argv[3]), sys.argv[4:])
    else:
        D = shapes(Path(sys.argv[2]).resolve(), sys.argv[3], int(os.environ.get("W", 4))); json.dump(D, open(sys.argv[4], "w"), ensure_ascii=False)
        print(sys.argv[3], "shapes", len(D["shapes"]), "covering", sum(s["count"] for s in D["shapes"]), "places", sum(len(s["places"]) for s in D["shapes"]))
