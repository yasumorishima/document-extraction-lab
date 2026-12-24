"""How many characters printed sideways (text matrix of the original PDF) are read right? (added 2026-12-24, results/preregistration-first4-2026-12.md, B6)
Usage: python sideways_read.py <prepared dir> <dir of the ITEMS pickles> <arm,arm> [issue prefixes]
"wrong" here may be a neighbour inside the 0.3 pt margin: misreads are counted by run_other.py."""
import json,sys,glob,pickle
from collections import Counter
from pathlib import Path
M=str(Path(__file__).resolve().parents[1]); sys.path[:0]=[M+"/method",M+"/tools"]; import run_other
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTChar
def ch(o):
    if isinstance(o,LTChar): yield o
    elif hasattr(o,"__iter__"):
        for c in o: yield from ch(c)
H,I=sys.argv[1:3]; arms=sys.argv[3].split(","); tot={a:Counter() for a in arms}
for pdf in sorted(glob.glob(H+"/*-20*.pdf")):
    n=Path(pdf).stem
    if "-p" in n: continue
    if len(sys.argv)>4 and not any(n.startswith(x) for x in sys.argv[4].split(",")): continue
    for i,p in enumerate(extract_pages(pdf,laparams=None),1):
        S=[c for c in ch(p) if abs(c.matrix[0])<.01*abs(c.matrix[1]) and c.get_text().strip()]
        if not S: continue
        for a in arms:
            items,info=pickle.load(open(glob.glob(f"{I}/{n}-p{i}grow*|{a}.pickle")[0],"rb")); k=Counter()
            for c in S:
                hit=[(b,x) for b,x in items if c.x0-.3<=(b[0]+b[2])/2<=c.x1+.3 and c.y0-.3<=(b[1]+b[3])/2<=c.y1+.3]
                cov=[b for b,x in items if b[0]<=(c.x0+c.x1)/2<=b[2] and b[1]<=(c.y0+c.y1)/2<=b[3]]
                r="right" if any(x and run_other.nf(x)==run_other.nf(c.get_text()) for b,x in hit) else "wrong" if any(x for b,x in hit) else "?" if hit else "? as one run" if cov else "no shape"
                k[r]+=1
            tot[a]+=k; print(n,"p",i,a,"held" if info["held2"] else "",len(S),dict(k))
for a in arms: print(a,sum(tot[a].values()),dict(tot[a]),"right %.1f%%"%(100*tot[a]["right"]/sum(tot[a].values())))
