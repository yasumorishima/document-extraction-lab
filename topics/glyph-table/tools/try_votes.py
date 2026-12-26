"""Trial for results/bos-2026-12.md, not part of the reading: a shape that has the size and form of a "?" entry of the table under an enlargement already found no longer votes for the next one.
Usage: python3 try_votes.py <script that reads with read_page> <its arguments>"""
import sys,runpy
import os; M=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","method"); sys.path.insert(0,M)
import read_page as rp
if not hasattr(rp,"_bz"):
    rp._bz,rp._rg=rp.best_zoom,rp.regions; rp._zs=[]; rp._am={}
    def regions(*a,**k): rp._zs.clear(); rp._am.clear(); return rp._rg(*a,**k)
    def bz(table,fills,th,bold=False,own=0):
        def amb(f):
            for z in rp._zs:
                q=(id(f),z)
                if q not in rp._am: rp._am[q]=bool(rp.unsure(table,rp.glyphs.bitmap(rp.zoomed(f,z)),th))
                if rp._am[q]: return True
            return False
        g=[f for f in fills if not amb(f)]
        r=rp._bz(table,g,th,bold,own) if g else (0,(1.0,1.0))
        if r[0]>=rp.Z_VOTES and r[1] not in rp._zs: rp._zs.append(r[1])
        return r
    rp.best_zoom,rp.regions=bz,regions
sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name="__main__")
