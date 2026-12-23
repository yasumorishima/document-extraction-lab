"""Table -> ML suggestion -> Haiku check, end to end (added 2026-12-22).
Pre-registration: results/preregistration-checked-2026-12.md. Settings are those frozen earlier (beta = 2; prompt and picture of
tools/check_ml_api.py).
Usage:
  python run_checked.py records sample <variants-dir> <prefix> <out-dir>
  python run_checked.py records public <prepared-dir> <months, first = table month> <out-dir> [pages]
      -> one JSON per page: text with one private-use character per glyph, glyphs [table char or null, ML char or null, bbox]
  python run_checked.py ask <max USD> <set.json> ...     one Haiku call per "?" with a suggestion (key: ANTHROPIC_API_KEY); replies on disk are kept
  python run_checked.py score <out.json> <set.json> ...
set.json: {"name", "records": dir, "pdf": "<path with {name}>", "truth": "<path with {name}>", "months": regex or null, "kind": "public" | "sample", "nfkc": bool}
"""
import glob, json, math, re, subprocess, sys, tempfile, threading, time, unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.path.insert(0, str(here.parent / "tools"))
BASE = 0xF0000
MODEL = "claude-haiku-5-5"

# Round 2 (2026-12-22, results/preregistration-checked2-2026-12.md). A set with "round": 2 leaves look-alikes as "?" without
# asking and marks the glyph with "mark" instead of the red bars above and below it.
LOOKALIKE = {unicodedata.normalize("NFKC", c) for c in
             "Il|!" "一ー-―—–−二ニ=三ミ~〜" "ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ" "あいうえおつやゆよわアイウエオツヤユヨワカケ"
             "力カ口ロ夕タ工エ八ハ卜トヘへべベぺペ"}
HEADS = {
    "dim": "画像は公的資料や表の一部です。上段は拡大、下段は同じ字を含む前後の行です。どちらも、黒く濃い字 1 つが対象で、薄い灰色の字は前後の文字です。\n",
    "arrow": "画像は公的資料や表の一部です。上段は拡大、下段は同じ字を含む前後の行です。どちらも、赤い三角が下から指している字 1 つが対象です。三角は印で、字の一部ではありません。\n"}

def marked(im, box, mark, span, W, H):
    """One view of the glyph: 'dim' greys everything outside its box, 'arrow' puts a small red triangle below it."""
    from PIL import Image, ImageDraw
    x, y, w, h = box; im = im.copy()
    if mark == "dim":
        inner = im.crop((x - 1, y - 1, x + w + 1, y + h + 1)); im = im.point(lambda v: 255 - (255 - v) * 3 // 10); im.paste(inner, (x - 1, y - 1))
    k = min(W / (span * 400 / 72 + w), (H - 36) / h); cx, cy = x + w / 2, y + h / 2
    out = Image.new("RGB", (W, H), "white")
    out.paste(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS), (round(W / 2 - cx * k), round(H / 2 - cy * k)))
    if mark == "arrow":
        b = H / 2 + h * k / 2 + 5; ImageDraw.Draw(out).polygon([(W / 2, b), (W / 2 - 7, b + 12), (W / 2 + 7, b + 12)], fill="#e0302b")
    return out

def picture2(im, box, mark):
    import base64, io
    from PIL import Image
    out = Image.new("RGB", (800, 350), "#888888")
    out.paste(marked(im, box, mark, 44, 800, 220), (0, 0)); out.paste(marked(im, box, mark, 150, 800, 124), (0, 226))
    f = io.BytesIO(); out.save(f, "PNG"); return base64.standard_b64encode(f.getvalue()).decode()

def read_one(job):
    import read_page
    pdf, name = job; items = []
    def fb(b, c): items.append((b, c)); return chr(BASE + len(items) - 1)
    info = {}; text, _ = read_page.read(pdf, TABLE, TH, info=info, fallback=fb, **read_page.FIRST)
    q = [i for i, (_, c) in enumerate(items) if c is None]
    ml = dict(zip(q, (r[0] for r in KNN.classify_many([items[i][0] for i in q])))) if q else {}
    import ml_knn2
    # boxes are in the straightened page; turn them back so that they point at the glyph on the original one (fixed 2026-12-22)
    tilt = info.get("skew") or 0; items = [(b[:4], c) for b, c in items]
    if info.get("turn"): raise ValueError(f"{name}: page turned by {info['turn']}, boxes not mapped back")
    if abs(tilt) > read_page.SKEW_MIN_DEG:
        co, si = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); back = []
        for b, c in items:
            x, y, w, h = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[2] - b[0], b[3] - b[1]
            X, Y = co * x - si * y, si * x + co * y; back.append(([X - w / 2, Y - h / 2, X + w / 2, Y + h / 2], c))
        items = back
    recs = [[c, None if ml.get(i) in (None, ml_knn2.NON) else ml[i], [round(v, 2) for v in b[:4]]] for i, (b, c) in enumerate(items)]
    json.dump({"text": text, "info": info, "glyphs": recs}, open(OUT / f"{name}.json", "w"), ensure_ascii=False)
    return name

def footer(b): return b[3] < 35 and b[0] > 285 and b[2] < 315      # page number, see the pre-registration

def pages(s):
    for p in sorted(glob.glob(f"{s['records']}/*.json")):
        name = Path(p).stem
        if s.get("months") and not re.match(s["months"], name): continue
        rec = json.load(open(p)); rec["name"] = name; yield name, rec

def path(s, key, name):
    if s["kind"] == "sample": pre, ym = name.rsplit("-2026-", 1); return s[key].format(prefix=pre, ym="2026-" + ym)
    return s[key].format(name=name)

def todo(s, rec):
    return [i for i, (t, m, b) in enumerate(rec["glyphs"]) if t is None and m and not (s["kind"] == "public" and footer(b))
            and not (s.get("round") == 2 and nf(m) in LOOKALIKE) and (s.get("only") is None or i in s["only"].get(rec["name"], ()))]

def ask(cap, sets):
    import anthropic, check_ml_api as api
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    client = anthropic.Anthropic(max_retries=8); spent = 0.0; lock = threading.Lock(); pi, po = api.PRICE[MODEL]
    for s in sets:
        for name, rec in pages(s):
            dest = Path(s["records"]) / s.get("replies", "haiku") / f"{name}.json"; dest.parent.mkdir(exist_ok=True)
            got = json.load(open(dest)) if dest.exists() else {}
            idx = [i for i in todo(s, rec) if str(i) not in got]
            if idx and spent < cap:
                pdf = path(s, "pdf", name)
                H = float(re.search(r"Page size:\s+[\d.]+ x ([\d.]+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout)[1])
                with tempfile.TemporaryDirectory() as td:
                    subprocess.run(["pdftoppm", "-png", "-r", "400", "-singlefile", pdf, f"{td}/p"], check=True)
                    im = Image.open(f"{td}/p.png").convert("RGB"); im.load()
                k = 400 / 72
                def one(i):
                    if spent > cap: return i, None
                    x0, y0, x1, y1 = rec["glyphs"][i][2]
                    L, T = int(max(0, x0 - 90) * k), int(max(0, H - y1 - 14) * k); R, B = int((x1 + 90) * k), int((H - y0 + 14) * k)
                    crop = im.crop((L, T, R, B)); f = Crop(crop)
                    box = [round(x0 * k) - L, round((H - y1) * k) - T, round((x1 - x0) * k), round((y1 - y0) * k)]
                    pic = picture2(crop, box, s["mark"]) if s.get("round") == 2 else api.picture(f, {"img": "x", "box": box})
                    prompt = api.SUGGEST.replace(api.HEAD, HEADS[s["mark"]]) if s.get("round") == 2 else api.SUGGEST
                    sug = rec["glyphs"][i][1]; out = {"suggestion": sug}
                    try:
                        r = client.messages.create(model=MODEL, max_tokens=4000, thinking={"type": "adaptive"}, output_config={"effort": "high"},
                            messages=[{"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": pic}},
                                                                   {"type": "text", "text": prompt.format(s=sug)}]}])
                        u = r.usage; out.update(usd=round((u.input_tokens * pi + u.output_tokens * po) / 1e6, 7), served=r.model, stop=r.stop_reason)
                        text = "".join(b.text for b in r.content if b.type == "text")
                        try: out.update(api.parse(text, "suggest"))
                        except Exception as e: out.update(broken=type(e).__name__, text=text)
                    except Exception as e: return i, {"suggestion": sug, "broken": f"api {type(e).__name__}: {str(e)[:150]}", "usd": 0}
                    return i, out
                with ThreadPoolExecutor(24) as ex:
                    for i, o in ex.map(one, idx):
                        if o: got[str(i)] = o; spent += o["usd"]
                json.dump(got, open(dest, "w"), ensure_ascii=False)
            print(s["name"], name, "asked", len(got), "broken", sum("broken" in o for o in got.values()), "spent", round(spent, 4), flush=True)

class Crop:
    """Lets api.picture open an image already in memory."""
    def __init__(self, im): import io; self.f = io.BytesIO(); im.save(self.f, "PNG")
    def __truediv__(self, _): self.f.seek(0); return self.f

ARMS = ("table", "ml", "rule", "checked", "checked_fix")   # rule: suggestions without look-alikes, no AI check
def nf(c): return unicodedata.normalize("NFKC", c)

def final(s, arm, i, g, hk):
    t, m, b = g
    if t: return t
    if arm == "table" or not m or (s["kind"] == "public" and footer(b)): return "?"
    if arm == "ml": return m
    if arm == "rule": return "?" if nf(m) in LOOKALIKE else m
    a = hk.get(str(i), {})
    if a.get("verdict") == "ok": return m
    f = a.get("fix")
    return f if arm == "checked_fix" and a.get("verdict") == "wrong" and isinstance(f, str) and len(f) == 1 else "?"

def one_page(job):
    from score_text import score, bag
    from make_check_set import truth_char
    s, name, rec = job; tr = path(s, "truth", name); hk_p = Path(s["records"]) / s.get("replies", "haiku") / f"{name}.json"
    hk = json.load(open(hk_p)) if hk_p.exists() else {}
    boxes = [c for l in json.load(open(tr))["lines"] for c in l["chars"]]; out = {}
    done = all(str(i) in hk for i in todo(s, rec))
    for arm in ARMS:
        ch = [final(s, arm, i, g, hk) for i, g in enumerate(rec["glyphs"])]
        text = "".join(ch[ord(c) - BASE] if ord(c) >= BASE else c for c in rec["text"]); loose = s["kind"] == "public"
        c = score(text, tr, nfkc=s["nfkc"], loose=loose)["counts"]; b = bag(text, tr, nfkc=s["nfkc"], loose=loose)
        wrong = []
        for i, (g, x) in enumerate(zip(rec["glyphs"], ch)):
            if g[0] is None and x != "?":
                t = truth_char(boxes, g[2])
                if t is None or nf(t) != nf(x): wrong.append([name, i, x, t, g[2]])
        seq = c.get("substituted", 0) + c.get("extra", 0)
        out[arm] = {"silent": b["over"] if loose else seq, "silent_seq": seq, "over": b["over"], "q": b["unassigned"], "wrong": wrong,
                    "truth_chars": b["truth_chars"], "short": b["short"]}
    cost = sum(o.get("usd", 0) for o in hk.values())
    return s["name"], done, out, {"asked": len(hk), "broken": sum("broken" in o for o in hk.values()), "said_wrong": sum(o.get("verdict") == "wrong" for o in hk.values()), "usd": cost}

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "records":
        import read_page, run_ml, run_ml2, ml_knn2
        kind, d = sys.argv[2], Path(sys.argv[3]); OUT = Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
        if kind == "sample":
            TH, detail, TABLE, gl, jobs = run_ml.setup_sample(d, sys.argv[4]); first = [str(d / f"{sys.argv[4]}-statement-2026-01.pdf")]
        else:
            months = sys.argv[4].split(","); want = set(sys.argv[6].split(",")) if len(sys.argv) > 6 else None
            TH, detail, TABLE, gl, jobs = run_ml.setup_public(d, months, want); first = sorted(glob.glob(str(d / f"{months[0]}-p*-outline.pdf")))
        negs = [b for p in first for b in run_ml2.unknowns(p, read_page.copy(TABLE), TH, False)]
        KNN = ml_knn2.KNN2(gl, negs, 2.0)
        with Pool(4) as pool:
            for n in pool.imap_unordered(read_one, jobs): print(n, flush=True)
    elif mode == "ask": ask(float(sys.argv[2]), [json.load(open(p)) for p in sys.argv[3:]])
    else:
        sets = [json.load(open(p)) for p in sys.argv[3:]]; res = {}
        with Pool(4) as pool: rows = pool.map(one_page, [(s, n, r) for s in sets for n, r in pages(s)], chunksize=1)
        for name, done, arms, api in rows:
            r = res.setdefault(name, {"pages": 0, "complete": True, "api": Counter(), "arms": {a: Counter() for a in ARMS}, "wrong": {a: [] for a in ARMS}})
            r["pages"] += 1; r["complete"] &= done; r["api"].update(api)
            for a, v in arms.items(): r["wrong"][a] += v.pop("wrong"); r["arms"][a].update(v)
        json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
        for n, r in res.items():
            print(n, "pages", r["pages"], "complete", r["complete"], dict(r["api"]))
            for a in ARMS: print(f"   {a:12s} silent {r['arms'][a]['silent']:5d}  seq {r['arms'][a]['silent_seq']:5d}  ? {r['arms'][a]['q']:5d}  wrong by position {len(r['wrong'][a])}")
