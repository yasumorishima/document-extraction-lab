"""Newly read glyphs against the truth at their place (results/signs-2026-12.md): agree, other or none.  python check_places.py <newly.json: [[page, turn, box, char], ...]> <pages dir> <out prefix>"""
import json,sys,re,unicodedata
from collections import Counter
N=json.load(open(sys.argv[1])); d,out=sys.argv[2:4]; nf=lambda c:unicodedata.normalize("NFKC",c).replace("‐","-").replace("−","-").replace("–","-"); C={}; R=Counter(); A=[];O=[]
P={}
for x in N: P.setdefault((x[0],x[1]),[]).append(x)
for (p,t),X in P.items():
    ch=[x for l in json.load(open(f"{d}/{p}-truth.json"))["lines"] for x in l["chars"] if x[0].strip()]
    w,h=[float(v) for v in re.search(rb"/MediaBox\s*\[\s*[-\d.]+\s+[-\d.]+\s+([-\d.]+)\s+([-\d.]+)",open(f"{d}/{p}-outline.pdf","rb").read()).groups()]
    F=[lambda b:b]
    if t: F=[{90:lambda b:(b[0],b[1]+w,b[2],b[3]+w),180:lambda b:(b[0]+w,b[1]+h,b[2]+w,b[3]+h),270:lambda b:(b[0]+h,b[1],b[2]+h,b[3])}[t],{90:lambda b:(-b[3],b[0],-b[1],b[2]),180:lambda b:(-b[2],-b[3],-b[0],-b[1]),270:lambda b:(b[1],-b[2],b[3],-b[0])}[t]]
    def at(b):
        cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2; q=[(abs(x[1]+x[2]/2-cx),x[0]) for x in ch if x[1]-.1*x[4]<=cx<=x[1]+x[2]+.1*x[4] and x[3]-.35*x[4]<=cy<=x[3]+x[4]]
        return min(q)[1] if q else None
    r=max(([ (x,at(f(x[2]))) for x in X] for f in F),key=lambda r:sum(c is not None and nf(c)==nf(x[3]) for x,c in r))
    for x,c in r:
        k="none" if c is None else "agree" if nf(c)==nf(x[3]) else "other"; R[p.split("-")[0],x[3],k]+=1; (A if k=="agree" else O).append(x+([c] if k!="agree" else []))
print(R); json.dump([x[:4] for x in O],open(out+"-other.json","w"),ensure_ascii=False); json.dump(A,open(out+"-agree.json","w"),ensure_ascii=False); print(len(A),len(O),O[:12])
