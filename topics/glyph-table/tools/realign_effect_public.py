"""R3 of results/preregistration-scorer-realign-2026-11.md on the public-report outputs (pages 1-5):
score every stored output with realign off and on, page by page, and check that a count changes
only on pages where a shift pattern is found (same pattern as count_shift_patterns_public.py).
"silent" = substituted + extra. Usage: python realign_effect_public.py <prepared-dir> <out.json>"""
import glob, json, re, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score_text import score, truth_text, norm, _prep
RES = Path(__file__).parent.parent / "results/public"
KEYS = ("correct", "substituted", "extra", "missing", "unassigned")

def items():
    for f in sorted(glob.glob(str(RES / "method-text/*.txt"))):
        m = re.search(r"(\d{6})-p(\d)-(\w+)\.txt$", f); yield f"glyph-table {m[3]}", m[1], m[2], f
    for f in sorted(glob.glob(str(RES / "ocr/*.txt"))):
        m = re.search(r"(\d{6})-p(\d)\.txt$", f); yield "OCRmyPDF --force-ocr (CUNY)", m[1], m[2], f
    for f in sorted(glob.glob(str(RES / "ai/*.json"))):
        m = re.search(r"(\d{6})-p(\d)-outline\.([a-z0-9-]+)\.\d+dpi-[a-z-]+\.run(\d)\.json$", f)
        yield f"{m[3]} run{m[4]}", m[1], m[2], f

def patterns(text, tp, loose):
    w = truth_text(tp, True, loose); g = norm(_prep(text, True, loose)); n = 0
    ops = SequenceMatcher(None, w, g, autojunk=False).get_opcodes()
    for a, e, b in zip(ops, ops[1:], ops[2:]):
        n += ({a[0], b[0]} == {"insert", "delete"} and e[0] == "equal" and 1 <= e[2] - e[1] <= 3
              and max(a[2]-a[1], a[4]-a[3]) == 1 and max(b[2]-b[1], b[4]-b[3]) == 1)
    return n

def one(job):
    name, ym, k, f, loose, prep = job
    text = json.load(open(f))["text"] if f.endswith(".json") else open(f).read()
    tp = Path(prep) / f"{ym}-p{k}-truth.json"
    off, on = (score(text, tp, nfkc=True, loose=loose, realign=r) for r in (False, True))
    pick = lambda s: {x: s["counts"].get(x, 0) for x in KEYS}
    new = {x: n - off["substituted"].get(x, 0) for x, n in on["substituted"].items() if n > off["substituted"].get(x, 0)}
    return name, f"{ym}-p{k}", loose, patterns(text, tp, loose), pick(off), pick(on), new

if __name__ == "__main__":
    prep, outp = sys.argv[1:3]
    jobs = [(*i, loose, prep) for loose in (True, False) for i in items() if i[2] in "12345"]
    with ProcessPoolExecutor() as ex: rows = list(ex.map(one, jobs, chunksize=4))
    out = defaultdict(lambda: {"pages": 0, "P": 0, "off": dict.fromkeys(KEYS, 0), "on": dict.fromkeys(KEYS, 0), "changed": []})
    bad = []
    for name, page, loose, p, off, on, new in rows:
        s = out[f"{name} ({'loose' if loose else 'strict'})"]; s["pages"] += 1; s["P"] += p
        for x in KEYS: s["off"][x] += off[x]; s["on"][x] += on[x]
        if off != on:
            s["changed"].append({"page": page, "P": p, "off": off, "on": on, "new_substitutions": new})
            if not p: bad.append([name, page, loose])
    for s in out.values():
        for m in ("off", "on"): s[m]["silent"] = s[m]["substituted"] + s[m]["extra"]
    json.dump({"pass": not bad, "changed_without_pattern": bad, "sets": out}, open(outp, "w"), ensure_ascii=False, indent=1)
    for k, s in sorted(out.items()):
        print(f"{k:42s} pages {s['pages']:3d} P {s['P']:4d} changed {len(s['changed']):3d} | sub {s['off']['substituted']:5d} -> {s['on']['substituted']:5d} | silent {s['off']['silent']:6d} -> {s['on']['silent']:6d}")
    print("R3", "pass" if not bad else f"FAIL {bad}")
