"""Shift-pattern count on the stored public-report outputs (pages 1-5, as public/summarize_public.py:
NFKC, with and without --loose). Usage: python count_shift_patterns_public.py <prepared-dir> <out.json>"""
import glob, json, re, sys
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score_text import score, truth_text, norm, _prep
prep = Path(sys.argv[1]); res = Path(__file__).parent.parent / "results/public"
items = defaultdict(list)
for f in glob.glob(str(res / "method-text/*.txt")):
    m = re.search(r"(\d{6})-p(\d)-(\w+)\.txt$", f); items[f"glyph-table {m[3]}"].append((m[1], m[2], open(f).read()))
for f in glob.glob(str(res / "ocr/*.txt")):
    m = re.search(r"(\d{6})-p(\d)\.txt$", f); items["OCRmyPDF --force-ocr (CUNY)"].append((m[1], m[2], open(f).read()))
for f in glob.glob(str(res / "ai/*.json")):
    m = re.search(r"(\d{6})-p(\d)-outline\.([a-z0-9-]+)\.(\d+)dpi-([a-z-]+)\.run(\d)\.json$", f)
    items[f"{m[3]} run{m[6]}"].append((m[1], m[2], json.load(open(f))["text"]))
out = {}
for loose in (True, False):
    for name, its in sorted(items.items()):
        s = {"silent": 0, "P": 0, "patterns": []}
        for ym, k, text in sorted(its):
            if k not in "12345": continue
            tp = prep / f"{ym}-p{k}-truth.json"; c = score(text, tp, nfkc=True, loose=loose)["counts"]
            s["silent"] += c.get("substituted", 0) + c.get("extra", 0)
            w = truth_text(tp, True, loose); g = norm(_prep(text, True, loose))
            ops = SequenceMatcher(None, w, g, autojunk=False).get_opcodes()
            for a, e, b in zip(ops, ops[1:], ops[2:]):
                if {a[0], b[0]} == {"insert", "delete"} and e[0] == "equal" and 1 <= e[2] - e[1] <= 3 \
                   and max(a[2]-a[1], a[4]-a[3]) == 1 and max(b[2]-b[1], b[4]-b[3]) == 1:
                    s["P"] += 1; s["patterns"].append({"page": f"{ym}-p{k}", "truth": w[a[1]-3:b[2]+3], "output": g[a[3]-3:b[4]+3]})
        out[f"{name}{' (loose)' if loose else ' (strict)'}"] = s
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(f"{k:40s} silent {v['silent']:6d} P {v['P']:4d}")
