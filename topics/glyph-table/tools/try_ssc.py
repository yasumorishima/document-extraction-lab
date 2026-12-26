"""A trial, not part of the method (results/unread-ssc-2026-12.md): the standard reading with three changes. A: when a table is built, a label that is odd in size
among all fonts is kept if it is not odd within its own font (seen at least MIN times there). B: a shape the table knows as , or ' is named by its height on the line.
C: a shape known as 0 or O is named by its neighbours.
Usage: python try_ssc.py <prepared dir> <issue of the table> <out.json> <issue> ..."""
import json,sys,glob,pickle,time,os,unicodedata
from collections import Counter
from multiprocessing import Pool
sys.path[:0]=[str(__import__("pathlib").Path(__file__).resolve().parents[1]/"method")]
import run_other as ro, glyphs, read_page as rp, name_shapes as ns
glyphs.SIZE_TOL,ro.TH=ns.TOL,ns.TH
MIN=5
def build(P,lab,fix=True):
    real=ro.strangers
    F=[[c[5] for l in json.load(open(x.replace("-outline.pdf","-truth.json")))["lines"] for c in l["chars"]] for x in P]
    def strangers(L,lying=False):
        out=real(L,lying); groups={}
        for i,(gl,_) in enumerate(L):
            for j,g in enumerate(gl):
                if g[4] is not None: groups.setdefault(F[i][g[4]],[]).append((i,j))
        ok=set()
        for f,m in groups.items():                       # the same test inside one font
            n=Counter(L[i][0][j][1] for i,j in m); own=real([([L[i][0][j] for i,j in m],[])],lying)
            ok|={ij for q,ij in enumerate(m) if (0,q) not in own and n[L[ij[0]][0][ij[1]][1]]>=MIN}
        return out-ok
    if fix: ro.strangers=strangers
    try: return ro.extend(rp.Table(),lab,True,True,rp.LABELS)
    finally: ro.strangers=real
old=rp.signs; LOG=[]
def place(table,items):
    name=lambda k: unicodedata.normalize("NFKC",table[k][1]) if k>=0 else ""
    idx={c:next((i for i,e in enumerate(table) if e[1]==c),None) for c in ",'0O"}
    cells={}
    for i,(b,k,_) in enumerate(items):
        if k>=0 and name(k).isalnum() and len(name(k))==1: cells.setdefault((int(b[0]//20),int(b[1]//10)),[]).append(i)
    U=[(i,rp.unsure(table,items[i][0],ro.TH)) for i,(b,k,_) in enumerate(items) if k<0]
    def near(b,reach,H0=None):
        r=[]
        for a in(-1,0,1):
            for c in(-1,0,1):
                for j in cells.get((int(b[0]//20)+a,int(b[1]//10)+c),()):
                    n=items[j][0]; H=n[3]-n[1]; g=max(n[0]-b[2],b[0]-n[2]); 
                    if H>2 and -.3*H<=g<=reach*H and n[1]-.4*H<=(b[1]+b[3])/2<=n[3]+.5*H: r.append((g,j,n[0]>b[0]))
        return sorted(r)
    out=[]
    for i,u in U:
        if u=={",","'"}:
            b=items[i][0]; q=near(b,.6)
            if not q: continue
            v={(1 if ((b[1]+b[3])/2-n[1])/(n[3]-n[1])>.7 else 0 if ((b[1]+b[3])/2-n[1])/(n[3]-n[1])<.25 else 2) for _,j,_ in q for n in[items[j][0]]}
            if len(v)==1 and v!={2}: out.append((i,",'"[v.pop()]))
    todo=[i for i,u in U if u=={"0","O"}]; done={}
    for _ in range(12):
        new={}
        for i in todo:
            if i in done: continue
            b=items[i][0]; s=set()
            for right in(True,False):
                c=[(max(items[j][0][0]-b[2],b[0]-items[j][0][2]),name(items[j][1])) for g,j,r in near(b,1.2) if r==right]+[((o[0]-b[2]) if right else (b[0]-o[2]),done[k]) for k in done for o in[items[k][0]] if abs(o[1]-b[1])<.5 and (o[0]>b[0])==right and 0<=((o[0]-b[2]) if right else (b[0]-o[2]))<8]
                if any(k not in done and k!=i and abs(o[1]-b[1])<.5 and (o[0]>b[0])==right and (o[0]-b[2] if right else b[0]-o[2])<min(c,default=(8,))[0] for k in todo for o in[items[k][0]]): s={"0","O"}; break      # an undecided one stands nearer: wait
                if c: s.add("0" if min(c)[1].isdigit() else "O")
            if len(s)==1: new[i]=s.pop()
        if not new: break
        done.update(new)
    out+=done.items()
    for i,c in out:
        if idx[c] is not None: items[i]=(items[i][0],idx[c],False); LOG.append(c)
def signs(table,items): place(table,items); return old(table,items)
rp.signs=signs
def go(p):
    LOG.clear(); t=time.time(); r=ro.read_one((p,"grow+++."+"!"*18,(1.0,)))
    return r[0],r[2],Counter(LOG),time.time()-t
if __name__=="__main__":
    D,first,out=sys.argv[1:4]; P=sorted(glob.glob(f"{D}/{first}-p*-outline.pdf")); R={}
    with Pool(4) as p: lab=p.map(ro.labels_scaled,[(x,1.0) for x in P],chunksize=1)
    ro.TABLE={"grow+++."+"!"*18:build(P,lab)}
    with Pool(4) as p:
        for a,x,c,s in p.imap_unordered(go,[f for n in sys.argv[4:] for f in sorted(glob.glob(f"{D}/{n}-p*-outline.pdf"))]):
            R[a]={**x,"placed":dict(c)}; json.dump(R,open(out,"w"),ensure_ascii=False)
    print("pages",len(R),"missing",sum(x["short"] for x in R.values()),"of",sum(x["truth_chars"] for x in R.values()),"flagged",sum(len(x["misread"]) for x in R.values()))
