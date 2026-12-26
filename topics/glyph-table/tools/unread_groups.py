"""Groups the causes of why_unread.py (results/unread2-2026-12.md). Usage: python unread_groups.py <results/method/unread2/unread.json>"""
import json,sys
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/"method")]
import read_page as rp
R=["shohi","jinsui","shukur","roudou","juchu"]; MARK=set("-－‐―—–−・.．。、，,'’~～…･")
def g(r):
    c,w=r["c"],r["why"]
    if c in MARK: return "1 dash or dot"
    if c in rp.SIZE_PAIRS or c in rp.TWINS or w=="size pair or twin": return "2 told apart by size or a stroke only"
    if w in("size not found","size found, neighbours do not confirm"): return "3 enlargement found, not confirmed" if r["acc"] else "4 enlargement not found"
    if w=="drawn differently" or w=="known only in another direction": return "5 other typeface or direction"
    if w=="not in the table": return "6 not in the table"
    if w=="part of a fill": return "7 split into parts"
    if w=="its shape stands as ? in the table": return "8 ? in the table"
    return "9 taken back by a rule, or no shape"
if __name__=="__main__":
    rs=[(n,dict(zip(("c","at","why","sim","z","acc"),r))) for n,P in json.load(open(sys.argv[1])).items() for v in P.values() for r in v]; C=Counter((g(r),n) for n,r in rs)
    for k in sorted({k for k,_ in C}):
        s=sum(C[k,n] for n in R); q=[(n,r) for n,r in rs if g(r)==k]
        print(f"{k:42s}{s:5d} {100*s/len(rs):5.1f}% ",[C[k,n] for n in R],"kinds",len({(n,r["c"],round(r["at"][3])) for n,r in q}),Counter(r["c"] for _,r in q).most_common(9))
    for n in R:
        q=[r for m,r in rs if m==n and g(r)[0]!="1"]; print(n,"letters",len(q),"print sizes",Counter(r["at"][3] for r in q).most_common(6))
