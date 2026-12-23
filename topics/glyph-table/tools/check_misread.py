"""Is the measure "misread" (run_other.printed) blind? Wrong characters are injected into the readings of 10 held-out pages and counted; 60 random
glyphs are also drawn beside what was read (rand.png). Usage: python check_misread.py <dir that holds run/, prepared as in results/touch-2026-12.md>
"""
import sys,json,random,subprocess
from pathlib import Path
M=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(M/"method"));sys.path.insert(0,str(M/"tools"))
import run_other,read_page,glob
from run_checked import nf
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
F=sys.argv[1]
J=[("roudou-202202",[("roudou-202203",k) for k in(1,3,5)]+[("roudou-202206",1)]),("juchu-202504",[("juchu-202507",k) for k in(2,4,6)]),("service-202407",[("service-202410",k) for k in(1,6,19)])]
def lab(p): return run_other.labels_scaled((p,1.0))
def go(a):
    first,pages=a; T=run_other.extend(read_page.Table(),[lab(p) for p in run_other.pages(run_other.Path(F+"/run"),first)],True);out=[]
    for n,k in pages:
        it=[];i={};read_page.read(f"{F}/run/{n}-p{k}-outline.pdf",T,run_other.TH,info=i,fallback=lambda b,c:it.append((b[:4],c)) or "x",beside=2, zoom_parts=False, point=False, doubt=False)
        if i["turn"] or (i["skew"] and abs(i["skew"])>.05): print("skip",n,k,i);continue
        bx=[x for l in json.load(open(f"{F}/run/{n}-p{k}-truth.json"))["lines"] for x in l["chars"]]
        out.append((f"{n}-p{k}",[x for x in it if x[1]],bx))
    return out
if __name__=="__main__":
    with Pool(3) as p: P=[x for r in p.map(go,J) for x in r]
    rnd=random.Random(20261223);tot=hit=0;clean=0
    for n,it,bx in P:
        clean+=sum(not run_other.printed(bx,b,c) for b,c in it); S=[c for _,c in it]
        for b,c in rnd.sample(it,min(300,len(it))):
            d=rnd.choice(S)
            if nf(d)==nf(c): continue
            tot+=1;hit+=not run_other.printed(bx,b,d)
        # drawings read as marks: put a mark where nothing is printed
        for _ in range(50):
            x,y=rnd.uniform(40,550),rnd.uniform(40,800)
            if any(q[1]-3<x<q[1]+q[2]+3 and q[3]-6<y<q[3]+q[4]+6 for q in bx): continue
            tot+=1;hit+=not run_other.printed(bx,[x,y,x+3,y+.7],"－")
    print("pages",len(P),"glyphs",sum(len(x[1]) for x in P),"flagged without injection",clean,"injected",tot,"found",hit)
    f=ImageFont.truetype(subprocess.run("fc-list :lang=ja file | head -1 | cut -d: -f1",shell=True,capture_output=True,text=True).stdout.strip(),40);o=Image.new("RGB",(1560,900),"white");pg={}
    for i in range(60):
        n,it,_=rnd.choice(P);b,c=rnd.choice(it)
        if n not in pg: subprocess.run(["pdftoppm","-png","-r","300","-singlefile",f"{F}/run/{n}-text.pdf",F+"/v"]);pg[n]=Image.open(F+"/v.png").convert("RGB")
        im=pg[n];q=300/72;H=im.height/q;cx,cy=(b[0]+b[2])/2*q,(H-(b[1]+b[3])/2)*q;w=im.crop((int(cx-30),int(cy-22),int(cx+30),int(cy+30))).resize((90,78));d=ImageDraw.Draw(w);d.polygon([(45,64),(39,77),(51,77)],fill="red")
        X,Y=(i%10)*156,(i//10)*150;o.paste(w,(X,Y));ImageDraw.Draw(o).text((X+95,Y+15),c,font=f,fill="blue")
    o.save(F+"/rand.png")
