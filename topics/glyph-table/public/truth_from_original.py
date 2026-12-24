"""Truth of prepared pages from the ORIGINAL PDF's own pages instead of Ghostscript's rewritten ones (added 2026-12-23,
results/preregistration-fresh-2026-12.md): for reports whose text information Ghostscript damages although it draws the characters right.
Usage: python truth_from_original.py <prepared-dir> <issue>[:<page,page..>] ...     Needs pdfseparate (poppler). Only for pages without /Rotate.
"""
import glob, os, re, subprocess, sys, tempfile
d, *issues = sys.argv[1:]; here = os.path.dirname(os.path.abspath(__file__))
for ym in issues:
    ym, _, only = ym.partition(":")
    for k in [int(k) for k in only.split(",") if k] or range(1, len(glob.glob(f"{d}/{ym}-p*-outline.pdf")) + 1):
        if b"/Encrypt" in open(f"{d}/{ym}.pdf", "rb").read():       # pdfseparate spoils it: read it where it is
            if re.search(rf"Page +{k} rot: +(?!0)", subprocess.run(["pdfinfo", "-f", str(k), "-l", str(k), f"{d}/{ym}.pdf"], capture_output=True, text=True).stdout): sys.exit(f"{ym} p{k} is turned: not supported")
            subprocess.run([sys.executable, f"{here}/truth_from_text.py", f"{d}/{ym}.pdf", f"{d}/{ym}-p{k}-truth.json", f"--page={k}"], check=True, stdout=subprocess.DEVNULL); continue
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["pdfseparate", "-f", str(k), "-l", str(k), f"{d}/{ym}.pdf", f"{t}/p.pdf"], check=True)
            if b"/Rotate 90" in open(f"{t}/p.pdf", "rb").read(): sys.exit(f"{ym} p{k} is turned: not supported")
            subprocess.run([sys.executable, f"{here}/truth_from_text.py", f"{t}/p.pdf", f"{d}/{ym}-p{k}-truth.json"], check=True, stdout=subprocess.DEVNULL)
