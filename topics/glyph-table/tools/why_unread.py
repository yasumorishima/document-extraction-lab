"""Why was each missing character not read? (added 2026-12-24, results/unread-2026-12.md)
Usage: python why_unread.py <prepared dir> <issue prefix> <table.pickle> <out.json> [every n-th page]     the standard reading, threshold 0.936, size tolerance 1
The reading is watched, not changed. "size not found" is judged by the most alike entry only: "acc" lists the enlargements the page did find under which the
character was accepted, so with a full "acc" the size was found and the neighbours did not confirm it."""
import sys,json,pickle,glob,re,time
from pathlib import Path
M=str(Path(__file__).resolve().parents[1])+"/"; sys.path[:0]=[M+"method",M+"tools"]
import glyphs,read_page as rp,run_other,name_shapes as ns
from collections import Counter
from multiprocessing import Pool
glyphs.SIZE_TOL,run_other.TH=ns.TOL,ns.TH; TH=ns.TH; nf=run_other.nf
D,PRE,TP,OUT=sys.argv[1:5]; T=pickle.load(open(TP,"rb"))
BY={}
for i,e in enumerate(T):
    for c in ({e[1]} if e[1]!="?" else set(e[3])): BY.setdefault(nf(c),[]).append(i)
key=lambda b:tuple(round(v,1) for v in b[:4])
LOG={}
def spy():
    LOG.update(first={},after={},src={},rule={},zooms=[])
    if hasattr(rp,"_real"): return
    rp._real={n:getattr(rp,n) for n in("regions","stacked","paired","unvoiced","joined","alone","bold_runs")}
    rp._bz=rp.best_zoom
    def bz(table,fills,th,bold=False,own=0):
        v,z=rp._bz(table,fills,th,bold,own); q=[((min(x for t in f for x,_ in t)+max(x for t in f for x,_ in t))/2,(min(y for t in f for _,y in t)+max(y for t in f for _,y in t))/2) for f in fills[:200]]
        g={(int(x//rp.AREA),int(y//rp.AREA)) for x,y in q}
        if len(g)==1: LOG["area"].setdefault(next(iter(g)),[]).append((v,len(fills),z))
        return v,z
    rp.best_zoom=bz
    def regions(table,items,src,*a):
        LOG["area"]={}
        for (b,k,_),s in zip(items,src): LOG["first"][key(b)]=k; LOG["src"][key(b)]=s
        u=rp._real["regions"](table,items,src,*a); LOG["zooms"]=[tuple(z) for z in u]
        for i,(b,k,_) in enumerate(items):
            LOG["after"][key(b)]=k
            if len(src)==len(items) and src[i] is not None: LOG["src"][key(b)]=src[i]      # a split shape is one shape again after doubt=16; until 2026-12-26 a piece of it was compared, and it was counted as "drawn differently" or "part of a fill"
        return u
    rp.regions=regions
    def wrap(n):
        def f(items,*a,**k):
            r=list(rp._real[n](items,*a,**k))
            for i in r:
                it=items[i]; known=it[1] is not None and it[1]!=-1
                if known: LOG["rule"].setdefault(key(it[0]),n)
            return r
        setattr(rp,n,f)
    for n in("stacked","paired","unvoiced","joined","alone"): wrap(n)
def best(fl,c,turns=(0,)):
    """most alike entry of character c when the shape is scaled to the entry's own width and height: (similarity, zoom, entry, turn)"""
    out=(0,None,None,0)
    for t in turns:
        g=rp.turn([fl],t)[0] if t else fl; w,h=rp.extent(g)
        if min(w,h)<=0.05: continue
        for i in BY.get(c,()):
            e=T[i][0]; z=(e[4]/8/w,e[5]/8/h)
            if not(.2<z[0]<5 and .2<z[1]<5): continue
            for f in(1,.99,1.01):
                q=(z[0]*f,z[1]*f); s=glyphs.dice(e,glyphs.bitmap(rp.zoomed(g,q)))
                if s>out[0]: out=(s,q,i,t)
    return out
def go(pdf):
    spy(); items=[]; info={}; n=pdf.split("/")[-1][:-12]
    rp.read(pdf,T,TH,info=info,fallback=lambda b,c:items.append((b,c)) or c or "?")
    boxes=[x for l in json.load(open(pdf.replace("-outline.pdf","-truth.json")))["lines"] for x in l["chars"] if x[0].strip()]
    w,h=[float(v) for v in re.search(rb"/MediaBox\s*\[\s*[-\d.]+\s+[-\d.]+\s+([-\d.]+)\s+([-\d.]+)",open(pdf,"rb").read()).groups()]; t=info["turn"]
    plain={0:lambda b:b,90:lambda b:(b[0],b[1]+w,b[2],b[3]+w),180:lambda b:(b[0]+w,b[1]+h,b[2]+w,b[3]+h),270:lambda b:(b[0]+h,b[1],b[2]+h,b[3])}[t]
    back={0:lambda b:b,90:lambda b:(-b[3],b[0],-b[1],b[2]),180:lambda b:(-b[2],-b[3],-b[0],-b[1]),270:lambda b:(b[1],-b[2],b[3],-b[0])}[t]
    def on(f): return sum(any(x[1]-.1*x[4]<=(q[0]+q[2])/2<=x[1]+x[2]+.1*x[4] and x[3]-.35*x[4]<=(q[1]+q[3])/2<=x[3]+x[4] for x in boxes) for b,_ in items[::7] for q in[f(b[:4])])
    fr=max((plain,back),key=on) if t else plain
    P=[(fr(b[:4]),key(b),c) for b,c in items]; G={}
    for i,(q,_,_) in enumerate(P):
        for a in range(int(q[0]//12),int(q[2]//12)+1):
            for b in range(int(q[1]//12),int(q[3]//12)+1): G.setdefault((a,b),set()).add(i)
    rows=[]; hold={}
    for ch,x,a,y,s,*_ in boxes:
        c=nf(ch); lo=(x-.1*s,y-.35*s,x+a+.1*s,y+s); I=set().union(*[G.get((i,j),set()) for i in range(int(lo[0]//12),int(lo[2]//12)+1) for j in range(int(lo[1]//12),int(lo[3]//12)+1)])
        mid=lambda q:((q[0]+q[2])/2,(q[1]+q[3])/2)
        hit=[i for i in I if lo[0]<=mid(P[i][0])[0]<=lo[2] and lo[1]<=mid(P[i][0])[1]<=lo[3]]
        if any(P[i][2] and nf(P[i][2])==c for i in hit): continue
        cx,cy=x+a/2,y+.3*s
        un=[i for i in hit if P[i][2] is None and x-.02*s<=mid(P[i][0])[0]<=x+a+.02*s]
        cov=[i for i in I if P[i][2] is None and P[i][0][0]<=cx<=P[i][0][2] and P[i][0][1]<=cy<=P[i][0][3]]
        r={"c":ch,"p":n,"at":[round(v,1) for v in(x,y,a,s)],"held":info["held2"]}
        wide=[i for i in cov if P[i][0][2]-P[i][0][0]>1.6*s or P[i][0][3]-P[i][0][1]>1.6*s]
        if c not in BY: r["why"]="not in the table"
        elif not un and wide: r["why"]="several characters in one shape"
        elif not un: r["why"]="read as something else" if any(P[i][2] for i in hit) else "no shape"
        else:
            i=max(un,key=lambda i:(P[i][0][2]-P[i][0][0])*(P[i][0][3]-P[i][0][1])); k=P[i][1]; src=LOG["src"].get(k); r["n"]=len(un)
            f,af=LOG["first"].get(k,-1),LOG["after"].get(k,-1); r["box"]=[round(v,1) for v in P[i][0]]
            if k in LOG["rule"]: r["why"]="turned to ? by "+LOG["rule"][k]
            elif f>=0 and af<0: r["why"]="turned to ? by regions"
            elif src is None: r["why"]="part of a fill"
            else:
                S=(*(round(v,2) for v in rp.extent(src)),sum(map(len,src)),c)
                if S not in hold: hold[S]=best(src,c)
                b=hold[S]; r["sim"],r["z"]=round(b[0],3),b[1] and [round(v,3) for v in b[1]]
                if b[0]<TH:
                    if ("t",S) not in hold: hold["t",S]=best(src,c,(90,270,180))
                    u=hold["t",S]; r["simt"],r["zt"],r["tt"]=round(u[0],3),u[1] and [round(v,3) for v in u[1]],u[3]
                    r["why"]="known only in another direction" if u[0]>=TH else "drawn differently"
                else:
                    near=any(max(abs(b[1][0]/z[0]-1),abs(b[1][1]/z[1]-1))<=.02 for z in LOG["zooms"]+[(1,1)])
                    r["ambiguous"]=T[b[2]][1]=="?" or bool(rp.unsure(T,glyphs.bitmap(src),TH))
                    r["why"]="its shape stands as ? in the table" if r["ambiguous"] else ("size pair or twin" if ch in rp.SIZE_PAIRS or ch in rp.TWINS else "size found, neighbours do not confirm") if near else "size not found"
            if r["why"] in("size not found","size found, neighbours do not confirm"):
                w,h=rp.extent(src); zs=[]
                for e in BY[c]:
                    e=T[e][0]; z=(e[4]/8/w,e[5]/8/h)
                    if rp.Z_MIN<z[0]<rp.Z_MAX and rp.Z_MIN<z[1]<rp.Z_MAX and max(glyphs.dice(e,glyphs.bitmap(rp.zoomed(src,(z[0]*q,z[1]*q)))) for q in(1,.99,1.01))>=TH: zs.append([round(z[0],3),round(z[1],3)])
                U=[(1.,1.)]+LOG["zooms"]; r["acc"]=[]
                for u in U:
                    j=rp._draw(T,rp.zoomed(src,u),rp.Z_TH if rp.Z_TH>TH else TH)[1]
                    if j>=0 and nf(T[j][1])==c: r["acc"].append(u)
                r["zs"]=zs; r["g"]=[int((k[0]+k[2])/2//rp.AREA),int((k[1]+k[3])/2//rp.AREA)]
        rows.append(r)
    return n,len(boxes),info["held2"],{"used":LOG["zooms"],"area":[[*g,a] for g,a in LOG["area"].items()]},rows
if __name__=="__main__":
    F=sorted(glob.glob(f"{D}/{PRE}*-outline.pdf")); R={}; t=time.time(); C=Counter(); H=Counter()
    if len(sys.argv)>5: F=F[::int(sys.argv[5])]
    with Pool(4) as p:
        for n,k,held,z,rows in p.imap_unordered(go,F):
            R[n]={"chars":k,"held":held,"zooms":z,"rows":rows}; json.dump(R,open(OUT,"w"),ensure_ascii=False); print(n,k,len(rows),held,round(time.time()-t),flush=True)
    for v in R.values():
        for r in v["rows"]: C[r["why"]]+=1; H[r["why"]]+=r["held"]
    s=sum(C.values()); print("pages",len(R),"chars",sum(v["chars"] for v in R.values()),"missing",s)
    for w,n in C.most_common(): print(f"{n:6d} {100*n/s:5.1f}%  on held pages {H[w]:6d}  {w}")
