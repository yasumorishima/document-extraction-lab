"""Round 3: real misreads with the places of pages read turned by mistake put back. Usage: python round3-recount.py <prepared dir> <dir of the ITEMS pickles>"""
import json,sys,glob,pickle,re
from collections import Counter
from pathlib import Path; M=str(Path(__file__).resolve().parents[3]); sys.path[:0]=[M+"/method",M+"/tools"]; import run_other
D,I=sys.argv[1:3]; tot={}; det={}; seen=set()
for f in sorted(glob.glob(I+"/*.pickle")):
    n,a=f.split("/")[-1].split("grow")[0],f.split("|")[-1][:-7]; items,info=pickle.load(open(f,"rb")); T=[t for l in json.load(open(f"{D}/{n}-truth.json"))["lines"] for t in l["chars"]]
    if info["turn"]==90 and not n.endswith("p10"): items=[((-b[3],b[0],-b[1],b[2]),c) for b,c in items]
    elif info["turn"]: items=None
    if items is None: print("skip",n,a); continue
    c=tot.setdefault(a,Counter()); bad=[(b,ch) for b,ch in items if ch and not run_other.printed(T,b,ch)]
    c["chars"]+=len(T); c["mis"]+=len(bad); c["mis held"]+=len(bad)*info["held2"]; c["mis chart" if n[:3]=="bos" and n[-1] in "789" else "mis other"]+=len(bad); lost=0
    for t in T:
        x0,x1,y0,y1=t[1],t[1]+t[2],t[3]-.35*t[4],t[3]+t[4]
        lost+=not any(x0<(b[0]+b[2])/2<x1 and y0<(b[1]+b[3])/2<y1 or b[0]<(x0+x1)/2<b[2] and b[1]<t[3]+.3*t[4]<b[3] for b,_ in items) if info["turn"] else 0
    if info["turn"]: print(n,a,"turned: misread",len(bad),"without a shape",lost,Counter(ch for _,ch in bad).most_common(6))
    for b,ch in bad:
        det.setdefault(a,Counter())[(ch,next((t[0] for t in T if t[1]-.1*t[4]<=(b[0]+b[2])/2<=t[1]+t[2]+.1*t[4] and t[3]-.35*t[4]<=(b[1]+b[3])/2<=t[3]+t[4]),None))]+=1
for a in tot: print(a,dict(tot[a]),"per 10,000: %.1f"%(1e4*tot[a]["mis"]/tot[a]["chars"])); print("  ",det.get(a,Counter()).most_common(25))
