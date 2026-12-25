"""Give names to the shapes the table does not know, with an AI, once per shape (added 2026-12-24, results/preregistration-names-2026-12.md).
For an issue that needs_table.py says should be added, when it has no text to take the names from.
  python name_shapes.py shapes <dir> <table issue> <new issue> <out.json>     no cost: the unread shapes, grouped, up to MEMBERS places each, and the
                                                                              nearest of the table's own glyphs (ml_knn2.py) as candidates
  python name_shapes.py ask <max USD> <out.json> ...                          Haiku says what each place shows; it is NOT told the suggestion. Replies are
                                                                              kept in <out.json>.replies.json and are not asked again (key: ANTHROPIC_API_KEY)
names() then takes a name only when Haiku's answer is among the nearest glyphs of the table; run_names.py measures the result.
Files in <dir>: <issue>-p<n>-outline.pdf, for the table issue also -truth.json. The names of the new issue are never read here.
"""
import collections, json, os, pickle, re, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.path.insert(0, str(here.parent / "tools"))
import glyphs, read_page, run_other, ml_knn2
from run_checked import HEADS, nf, picture2
from run_donors import pages, labels
TOP, CHOICE, BIG = 5, 3, 1.6
TH, TOL, MEMBERS, MODEL, PRICE = 0.936, 1, 2, "claude-haiku-5-5", (0.10, 0.50)
PROMPT = HEADS["arrow"] + ("この字は何ですか。JSON だけを返してください：{\"typed\": 字 1 字。字でない図形や字の一部なら \"NON\"、読めなければ \"UNKNOWN\"}")

DASHES = str.maketrans({c: "-" for c in "−‐‑‒–—―－"})      # one drawn line, many code points; not ー and 一, which are other characters
def same(c): return read_page.width_free(c).translate(DASHES)

def unread(pdf):
    """[(box, bitmap, character or None)] of the fills of this page that the table (global T) does not know at their printed size, drawings left out: those it left
    unread (a fill read in part counts as a whole) and those it read only under an enlargement (read_page.regions), with the character it read."""
    got, info = [], {}
    read_page.read(pdf, T, TH, info=info, fallback=lambda b, c: (got.append((b, -1 if c is None else 0, c)), "x")[1])
    if info["turn"] or info["scale"] != 1.0 or abs(info["skew"] or 0) > read_page.SKEW_MIN_DEG: return Path(pdf).name[:-12], None
    skip = read_page.drawings(got); cells, out = {}, []
    for i, (b, k, _) in enumerate(got):
        if i not in skip: cells.setdefault((int((b[0] + b[2]) / 2 // 20), int((b[1] + b[3]) / 2 // 20)), []).append(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, _))
    for fl in glyphs.page_fills(pdf)[0]:
        xs = [x for s in fl for x, _ in s]; ys = [y for s in fl for _, y in s]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        if not 1.0 <= max(x1 - x0, y1 - y0) <= 40: continue
        here = [c for cx in range(int(x0 // 20), int(x1 // 20) + 1) for cy in range(int(y0 // 20), int(y1 // 20) + 1) for x, y, c in cells.get((cx, cy), ()) if x0 - .05 <= x <= x1 + .05 and y0 - .05 <= y <= y1 + .05]
        if not here: continue
        b = glyphs.bitmap(fl, evenodd=getattr(fl, "evenodd", False))
        if not b[6]: continue
        if None in here: out.append(([round(v, 2) for v in b[:4]], b, None))
        elif len(here) == 1:
            s, k = read_page.nearest(T, b)
            if not (k >= 0 and read_page.accepts(T[k], s, TH)): out.append(([round(v, 2) for v in b[:4]], b, here[0]))
    return Path(pdf).name[:-12], out

def group(found):
    """Shape groups made the way the table makes its own: [[bitmap, [(page, box), ...], characters read under an enlargement], ...], commonest first"""
    t = read_page.Table(); mem = []
    for name, us in found:
        for box, b, c in us or ():
            s, k = read_page.nearest(t, b)
            if k >= 0 and s >= TH: mem[k][1].append((name, box)); mem[k][2].add(c)
            else: t.append([b, str(len(t)), 1, set(), 1.0]); mem.append([b, [(name, box)], {c}])
    return sorted(mem, key=lambda m: -len(m[1]))

def candidates(knn, b, read):
    """Up to TOP characters: what was read under an enlargement, then the nearest of the table issue's glyphs, each character once."""
    import numpy as np
    f = ml_knn2.feature(b, knn.beta); out = sorted(read)
    if f is None: return out
    for i in np.argsort(((knn.X - f) ** 2).sum(1))[:2000]:
        if len(out) >= TOP: break
        if same(knn.y[i]) not in {same(c) for c in out}: out.append(knn.y[i])
    return out

def largest(glyph):
    out = {}
    for b, c in glyph: w, h = out.get(c, (0, 0)); out[c] = (round(max(w, b[2] - b[0]), 2), round(max(h, b[3] - b[1]), 2))
    return out

def shapes(d, old, new, W):
    global T
    glyphs.SIZE_TOL, run_other.TH = TOL, TH
    with Pool(W) as p: L = [x for _, x in p.map(labels, pages(d, old), chunksize=1)]
    T = run_other.extend(read_page.Table(), L, True, True, read_page.LABELS)
    with Pool(W) as p: found = p.map(unread, pages(d, new), chunksize=1)
    knn = ml_knn2.KNN2([(g[0], g[1]) for gl, _ in L for g in gl], [], 2.0)
    G = group(found); sug = [candidates(knn, b, {c for c in cs if c}) for b, _, cs in G]
    return T, {"table": old, "largest": largest([(g[0], g[1]) for gl, _ in L for g in gl]), "issue": new, "dir": str(d), "skipped_pages": [n for n, u in found if u is None],
               "shapes": [{"bitmap": list(b), "count": len(m), "suggestion": s, "enlarged": None not in cs, "read": sorted(c for c in cs if c), "places": [m[i] for i in sorted({0, len(m) // 2})][:MEMBERS]} for (b, m, cs), s in zip(G, sug)]}

def names(D, replies, agree=True):
    """[(shape, character)] to put into the table. A shape read under an enlargement keeps the character it was read as (the AI is not asked; full and half
    width count as one since 2026-12-24, after the registered run). Any other shape: the
    AI gave the same single character at every place and, with agree, that character is among the CHOICE nearest of the table issue's glyphs. The AI is not told
    them, so both have to make the same mistake for a wrong name to get in. The character is written the way the table writes it."""
    out = []
    for i, s in enumerate(D["shapes"]):
        if s["enlarged"]:
            if len({same(c) for c in s["read"]}) == 1: out.append((s, s["read"][0]))
            continue
        a = [replies.get(f"{i}/{j}", {}).get("typed") for j in range(len(s["places"]))]
        if None in a or len({same(x) for x in a}) != 1 or len(same(a[0])) != 1: continue
        c = next((c for c in s["suggestion"][:CHOICE] if same(c) == same(a[0])), None)
        if agree and c:
            x0, y0, x1, y1 = s["places"][0][1]; w, h = D["largest"][c]
            if x1 - x0 > BIG * max(w, h) or y1 - y0 > BIG * max(w, h): c = None                            # part of a drawing, far larger than any such character
            elif same(c) in "ー一" and any(same(o) in "ー一-" and same(o) != same(c) for o in s["suggestion"][:CHOICE]): c = None   # one line, three characters
        if c or not agree: out.append((s, c or a[0]))
    return out

def extended(table, named):
    """The table with these shapes added, by the table's own rules (a shape like an entry of another character makes that entry unsure)."""
    t = read_page.copy(table)
    for s, c in named: read_page.add(t, tuple(s["bitmap"]), c, TH, bars=read_page.LABELS)
    return t

def ask(cap, files, workers=24, model=MODEL, price=PRICE, dest_end=".replies.json", want=None, effort="high", turned=False):
    """want(D, f): the keys i/j to ask, default every place of every shape not read under an enlargement. turned: show the place turned, for a line printed sideways: 1 (or True) clockwise, -1 the other way, or a function of the key."""
    import anthropic
    from PIL import Image
    client = anthropic.Anthropic(max_retries=8); spent = 0.0; lock = threading.Lock()
    for f in files:
        D = json.load(open(f)); dest = f + dest_end; got = json.load(open(dest)) if os.path.exists(dest) else {}; per = {}; only = want and want(D, f)
        for i, s in enumerate(D["shapes"]):
            if s["enlarged"]: continue
            for j, (page, box) in enumerate(s["places"]):
                if f"{i}/{j}" not in got and (only is None or f"{i}/{j}" in only): per.setdefault(page, []).append((f"{i}/{j}", box))
        for page, jobs in per.items():
            pdf = f"{D['dir']}/{page}-outline.pdf"; H = float(re.search(r"Page size:\s+[\d.]+ x ([\d.]+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout)[1])
            with tempfile.TemporaryDirectory() as td:
                subprocess.run(["pdftoppm", "-png", "-r", "400", "-singlefile", pdf, f"{td}/p"], check=True); im = Image.open(f"{td}/p.png").convert("RGB"); im.load()
            def one(job):
                nonlocal spent
                key, (x0, y0, x1, y1) = job; k = 400 / 72
                if spent > cap: return key, None
                way = turned(key) if callable(turned) else int(turned); mx, my = (14, 90) if way else (90, 14)
                L_, T_ = int(max(0, x0 - mx) * k), int(max(0, H - y1 - my) * k); crop = im.crop((L_, T_, int((x1 + mx) * k), int((H - y0 + my) * k)))
                at = [round(x0 * k) - L_, round((H - y1) * k) - T_, max(1, round((x1 - x0) * k)), max(1, round((y1 - y0) * k))]
                if way > 0: at = [crop.height - at[1] - at[3], at[0], at[3], at[2]]; crop = crop.rotate(-90, expand=True)
                elif way < 0: at = [at[1], crop.width - at[0] - at[2], at[3], at[2]]; crop = crop.rotate(90, expand=True)
                pic = picture2(crop, at, "arrow"); out = {}
                try:
                    r = client.messages.create(model=model, max_tokens=4000, thinking={"type": "adaptive"}, output_config={"effort": effort}, messages=[{"role": "user", "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": pic}}, {"type": "text", "text": PROMPT}]}])
                    u = r.usage; out = {"usd": round((u.input_tokens * price[0] + u.output_tokens * price[1]) / 1e6, 7), "served": r.model, "stop": r.stop_reason}
                    text = "".join(b.text for b in r.content if b.type == "text")
                    try: out["typed"] = json.loads(text[text.index("{"):text.rindex("}") + 1])["typed"]; assert isinstance(out["typed"], str)
                    except Exception as e: out.update(broken=type(e).__name__, text=text); out.pop("typed", None)
                except Exception as e: out = {"broken": f"api {type(e).__name__}: {str(e)[:150]}", "usd": 0}
                if way: out["way"] = way
                with lock: spent += out["usd"]
                return key, out
            with ThreadPoolExecutor(workers) as ex:
                for key, o in ex.map(one, jobs):
                    if o: got[key] = o
            json.dump(got, open(dest, "w"), ensure_ascii=False)
        print(Path(f).name, "asked", len(got), "broken", sum("broken" in o for o in got.values()), "spent in this run", round(spent, 4), "file total", round(sum(o["usd"] for o in got.values()), 4), flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "ask": ask(float(sys.argv[2]), sys.argv[3:])
    else:
        d, old, new, out = sys.argv[2:6]; t, D = shapes(Path(d), old, new, int(os.environ.get("W", 4)))
        json.dump(D, open(out, "w"), ensure_ascii=False); pickle.dump(t, open(out + ".table.pickle", "wb"))
        S = D["shapes"]; print(new, "shapes", len(S), "covering", sum(s["count"] for s in S), "places to ask", sum(len(s["places"]) for s in S if not s["enlarged"]), "skipped", D["skipped_pages"],
                               "| seen once", sum(s["count"] == 1 for s in S), "| no suggestion", sum(not s["suggestion"] for s in S), "| read under an enlargement", sum(s["enlarged"] for s in S))
