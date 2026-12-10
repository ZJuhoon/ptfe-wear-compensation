# -*- coding: ascii -*-
# 2D axisymmetric-independent contact convention calibration: two vertical blocks,
# soft contact block pushed -X onto steel target block. Four reversal variants.
import os, io

WORK = r"E:\r56_work\r56_calib"
os.makedirs(WORK, exist_ok=True)

def deck(tag, rev_c, rev_t):
    o = ["/prep7", "/config,noeldb,1",
         "/title,CALIB 2D contact convention %s revC=%d revT=%d" % (tag, rev_c, rev_t),
         "et,1,183",
         "mp,ex,1,206000$mp,prxy,1,0.30",
         "mp,ex,2,2000$mp,prxy,2,0.40",
         "mp,mu,1,0.08"]
    # target block (steel): x 0..0.4, y 0..2 ; right edge = line2
    o += ["k,1,0,0$k,2,0.4,0$k,3,0.4,2$k,4,0,2",
          "l,1,2$l,2,3$l,3,4$l,4,1"]
    # contact block (soft): x 0.4..0.8, y 0..2 ; left edge = line8
    o += ["k,5,0.4,0$k,6,0.8,0$k,7,0.8,2$k,8,0.4,2",
          "l,5,6$l,6,7$l,7,8$l,8,5"]
    o += ["lsel,s,line,,1,4$al,all",
          "lsel,s,line,,5,8$al,all",
          "allsel,all", "esize,0.1"]
    o += ["asel,s,area,,1$mat,1$amesh,1",
          "asel,s,area,,2$mat,2$amesh,2",
          "allsel,all"]
    o += ["et,2,172$et,3,169"]
    o += ["lsel,s,line,,8$nsll,s,1$type,2$real,1$esurf", "allsel,all"]
    o += ["lsel,s,line,,2$nsll,s,1$type,3$real,1$esurf", "allsel,all"]
    if rev_c:
        o += ["esel,s,type,,2$esurf,,reverse", "allsel,all"]
    if rev_t:
        o += ["esel,s,type,,3$esurf,,reverse", "allsel,all"]
    # BC: target left edge DX=0; contact right edge UX=-0.100; both bottoms UY=0
    o += ["lsel,s,line,,4$nsll,s,1$d,all,ux,0$allsel,all",
          "lsel,s,line,,6$nsll,s,1$d,all,ux,-0.100$allsel,all",
          "lsel,s,line,,1$nsll,s,1$d,all,uy,0$allsel,all",
          "lsel,s,line,,5$nsll,s,1$d,all,uy,0$allsel,all"]
    o += ["/solu", "antype,static", "nlgeom,on",
          "nsubst,10,30,5", "outres,all,all", "solve", "finish"]
    o += ["/post1", "set,last",
          "esel,s,type,,2$etable,prs,CONT,PRES$etable,st,CONT,STAT$etable,gap,CONT,GAP$ssum",
          "*GET,spr,SSUM,0,ITEM,PRS$*GET,sst,SSUM,0,ITEM,ST$*GET,sgp,SSUM,0,ITEM,GAP",
          "asel,s,area,,2$nsla,s,1$nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
          "*CFOPEN,%s/cal_%s,txt" % (WORK.replace("\\", "/"), tag),
          "*VWRITE,spr,sst,sgp,uxmin,uxmax",
          "(5E14.5)", "*CFCLOS", "finish"]
    return "\n".join(o) + "\n"

variants = [("A", 0, 0), ("B", 1, 0), ("C", 0, 1), ("D", 1, 1)]
for tag, rc, rt in variants:
    p = os.path.join(WORK, "cal_%s.inp" % tag)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(deck(tag, rc, rt))
    print("written", p)
