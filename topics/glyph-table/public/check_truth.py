"""Compare each page's truth with the text of the ORIGINAL PDF (Ghostscript can change a font's text information: 最 became 昀 in one report).
Usage: python check_truth.py <prepared-dir> <issue> ... [--fix]
Per page, characters are counted (NFKC, no spaces) in both. One character only in the truth and one only in the original, equally often: with --fix
it is replaced in the truth. Anything else is only listed. Needs pdftotext.
DAMAGED (added 2026-12-23): more than 5% of the original's characters are missing from the truth. Ghostscript lacks a font that is not embedded and has drawn the page
with another one, as other characters: the outlined page is not the printed page, so neither read it nor label from it.
"""
import glob, json, re, subprocess, sys, unicodedata
from collections import Counter
def nf(t): return unicodedata.normalize("NFKC", t)
fix = "--fix" in sys.argv; d, *issues = [a for a in sys.argv[1:] if a != "--fix"]
for ym in issues:
    pages = subprocess.run(["pdftotext", f"{d}/{ym}.pdf", "-"], capture_output=True, text=True, check=True).stdout.split("\f")
    for f in sorted(glob.glob(f"{d}/{ym}-p*-truth.json"), key=lambda f: int(re.search(r"-p(\d+)-", f)[1])):
        k = int(re.search(r"-p(\d+)-", f)[1]); t = json.load(open(f)); cs = [c for l in t["lines"] for c in l["chars"]]
        a = Counter("".join(nf(c[0]) for c in cs)); b = Counter("".join(nf(pages[k - 1]).split())); more, less = a - b, b - a
        swap = {}
        for x, n in more.items():
            y = [y for y, m in less.items() if m == n]
            if a[x] == n and len(y) == 1 and sum(m == n for m in more.values()) == 1 and x.isalnum(): swap[x] = y[0]
        if more or less: print(ym, k, "truth", sum(a.values()), "original", sum(b.values()), "only in truth", dict(more.most_common(8)), "only in original", dict(less.most_common(8)), "swap", swap)
        if sum(less.values()) > 0.05 * max(1, sum(b.values())): print(ym, k, "DAMAGED")
        if fix and swap:
            for c in cs: c[0] = swap.get(c[0], c[0])
            for l in t["lines"]: l["text"] = "".join(c[0] for c in l["chars"])
            json.dump(t, open(f, "w"), ensure_ascii=False, indent=1)
