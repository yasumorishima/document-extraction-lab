"""Add the shapes of another print size to the glyph table, instead of asking an AI about every "?" (added 2026-12-22).
Pre-registration: results/preregistration-extended-2026-12.md.
Usage:
  python run_extended.py build <prepared-dir> <table month> <donor months> <checked-records dir> <out-dir>
      -> tables.pickle (arms base, truth, ai1, ai3) and groups.json. No API call: the AI's answers are the stored Haiku replies on the donor issues.
  python run_extended.py read <out-dir> <pages dir> <name regex> [workers]     reads every matching page with every arm
  python run_extended.py score <out-dir> <pages dir> <out.json> <name regex>
Arms: base = the table as it is. truth = every glyph of the donor issues confirmed (what a careful person would give; read_page.build).
ai1 / ai3 = the donor's "?" are grouped by shape; the ML suggestion of the first 1 / up to 3 glyphs of a group is checked by Haiku; the group enters the
table only if all were asked, all were "ok" and all have the same character. Look-alikes were never asked, so their groups stay out.
"""
import glob, json, pickle, re, sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.path.insert(0, str(here.parent / "tools"))
import glyphs, read_page
from run_checked import BASE, footer, nf
ARMS = ("base", "truth", "ai1", "ai3")

def unknown(job):
    """(page name, [(index among the page's glyphs, bitmap)]) of the glyphs the base table does not read."""
    pdf, name = job; items = []
    def fb(b, c): items.append((b, c)); return "x"
    read_page.read(pdf, T["base"], TH, fallback=fb, **read_page.FIRST)
    return name, [(i, b) for i, (b, c) in enumerate(items) if c is None]

def group(found):
    """Shape groups as read_page.add makes them: [[bitmap, [(page, index), ...], lowest similarity], ...]"""
    t = read_page.Table(); mem = []
    for name, us in found:
        for i, b in us:
            if len(b[6]) == 0: continue                    # merged leftovers of a split have no bitmap
            s, k = read_page.nearest(t, b)
            if k >= 0 and s >= TH: mem[k][1].append((name, i)); mem[k][2] = min(mem[k][2], s)
            else: t.append([b, str(len(t)), 1, set(), 1.0]); mem.append([b, [(name, i)], 1.0])
    return mem

def read_one(job):
    pdf, name = job; out = {}
    for arm in ARMS:
        items = []
        def fb(b, c): items.append((b, c)); return chr(BASE + len(items) - 1)
        text, _ = read_page.read(pdf, T[arm], TH, fallback=fb, **read_page.FIRST)
        out[arm] = {"text": text, "glyphs": [[None if footer(b) else c, [round(v, 2) for v in b[:4]]] for b, c in items]}
    json.dump(out, open(OUT / "pages" / f"{name}.json", "w"), ensure_ascii=False); return name

def score_one(job):
    from score_text import score, bag
    from make_check_set import truth_char
    name, tr = job; rec = json.load(open(OUT / "pages" / f"{name}.json")); boxes = [c for l in json.load(open(tr))["lines"] for c in l["chars"]]; out = {}
    basis = {tuple(b): c for c, b in rec["base"]["glyphs"]}
    for arm in ARMS:
        g = rec[arm]["glyphs"]; text = "".join((g[ord(c) - BASE][0] or "?") if ord(c) >= BASE else c for c in rec[arm]["text"])
        c = score(text, tr, nfkc=True, loose=True)["counts"]; b = bag(text, tr, nfkc=True, loose=True)
        wrong = []
        for c1, bx in g:
            if c1 and basis.get(tuple(bx)) != c1:
                t = truth_char(boxes, bx)
                if t is None or nf(t) != nf(c1): wrong.append([name, c1, t, bx])
        out[arm] = {"over": b["over"], "q": b["unassigned"], "truth_chars": b["truth_chars"], "seq": c.get("substituted", 0) + c.get("extra", 0), "wrong": wrong}
    return name, out

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "build":
        import run_ml
        d, OUT = Path(sys.argv[2]), Path(sys.argv[6]); OUT.mkdir(parents=True, exist_ok=True); donors = sys.argv[4].split(","); recs = Path(sys.argv[5])
        TH, detail, base, _, _ = run_ml.setup_public(d, [sys.argv[3]], None); T = {"base": base}
        jobs = [(p, Path(p).name[:-12]) for ym in donors for p in sorted(glob.glob(str(d / f"{ym}-p*-outline.pdf")))]
        with Pool(4) as pool: found = pool.map(unknown, jobs, chunksize=1)
        groups = group(found); rep = {}; sug = {}
        for _, n in jobs:
            rep[n] = json.load(open(recs / "haiku" / f"{n}.json")); r = json.load(open(recs / f"{n}.json"))
            assert [i for i, g in enumerate(r["glyphs"]) if g[0] is None] == [i for i, _ in dict(found)[n]], n; sug[n] = r["glyphs"]
        info = {"threshold": detail, "base_groups": len(base), "donor_unknown": sum(len(u) for _, u in found), "shape_groups": len(groups), "arms": {}}
        for arm, k in (("ai1", 1), ("ai3", 3)):
            t = read_page.copy(base); calls = 0; st = Counter(); added = []
            for b, mem, low in groups:
                a = [rep[n].get(str(i)) for n, i in mem[:k]]; calls += sum(x is not None for x in a)
                if None in a: st["not asked (look-alike, not a character, page number)"] += 1; continue
                if any(x.get("verdict") != "ok" for x in a): st["AI said wrong"] += 1; continue
                if len({nf(x["suggestion"]) for x in a}) > 1: st["different characters"] += 1; continue
                c = a[0]["suggestion"]; t.append([b, c, len(mem), {c}, low]); st["added"] += 1; added.append([c, len(mem), *mem[0], *sug[mem[0][0]][mem[0][1]][2]])
            T[arm] = t; info["arms"][arm] = {"calls": calls, **st, "added_groups": added}
        t = read_page.copy(base)
        for p, _ in jobs: t = read_page.build(p, p.replace("-outline.pdf", "-truth.json"), TH, t)
        T["truth"] = t; info["arms"]["truth"] = {"added": len(t) - len(base), "ambiguous": sum(e[1] == "?" for e in t), "base_ambiguous": sum(e[1] == "?" for e in base)}
        pickle.dump({"T": T, "TH": TH, "tol": glyphs.SIZE_TOL}, open(OUT / "tables.pickle", "wb"))
        json.dump(info, open(OUT / "groups.json", "w"), ensure_ascii=False, indent=1)
        print(json.dumps({**info, "arms": {a: {k: v for k, v in x.items() if k != "added_groups"} for a, x in info["arms"].items()}}, ensure_ascii=False, indent=1))
    else:
        OUT, d = Path(sys.argv[2]), Path(sys.argv[3]); (OUT / "pages").mkdir(exist_ok=True)
        rx = sys.argv[5] if mode == "score" else sys.argv[4]
        names = [Path(p).name[:-12] for p in sorted(glob.glob(str(d / "*-outline.pdf"))) if re.fullmatch(rx, Path(p).name[:-12])]
        if mode == "read":
            z = pickle.load(open(OUT / "tables.pickle", "rb")); T, TH, glyphs.SIZE_TOL = z["T"], z["TH"], z["tol"]
            with Pool(int(sys.argv[5]) if len(sys.argv) > 5 else 4) as pool:
                for n in pool.imap_unordered(read_one, [(str(d / f"{n}-outline.pdf"), n) for n in names if not (OUT / "pages" / f"{n}.json").exists()]): print(n, flush=True)
        else:
            res = {}
            with Pool(4) as pool:
                for n, o in pool.map(score_one, [(n, str(d / f"{n}-truth.json")) for n in names]):
                    for a, v in o.items():
                        r = res.setdefault(n[:6], {}).setdefault(a, {"wrong": []}); r["wrong"] += v.pop("wrong")
                        for k, x in v.items(): r[k] = r.get(k, 0) + x
            json.dump(res, open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
            for ym, r in res.items(): print(ym, {a: (v["over"], v["q"], len(v["wrong"])) for a, v in r.items()}, "chars", r["base"]["truth_chars"], "(silent, ?, wrong by position)")
