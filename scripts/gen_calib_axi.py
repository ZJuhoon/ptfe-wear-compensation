# -*- coding: ascii -*-
# Axisymmetric control: soft contact block pushed -X onto steel target block,
# vertical interface at r=0.8. Tests whether axisym CONTA172 detects contact
# with the same ESURF pattern as the R56 baseline deck.
import os, io, subprocess, time

WORK = r"E:\r56_work\r56_calib_axi"
os.makedirs(WORK, exist_ok=True)
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"

o = ["/prep7",
     "/title,CALIB-AXI 2D axisym contact control",
     "et,1,183$keyopt,1,3,1",
     "mp,ex,1,206000$mp,prxy,1,0.30",
     "mp,ex,2,2000$mp,prxy,2,0.40",
     "mp,mu,1,0.08",
     # target block r 0.4..0.8, y 0..2 ; right edge line2
     "k,1,0.4,0$k,2,0.8,0$k,3,0.8,2$k,4,0.4,2",
     "l,1,2$l,2,3$l,3,4$l,4,1",
     # contact block r 0.8..1.2, y 0..2 ; left edge line8
     "k,5,0.8,0$k,6,1.2,0$k,7,1.2,2$k,8,0.8,2",
     "l,5,6$l,6,7$l,7,8$l,8,5",
     "lsel,s,line,,1,4$al,all",
     "lsel,s,line,,5,8$al,all",
     "allsel,all", "esize,0.1",
     "asel,s,area,,1$mat,1$amesh,1",
     "asel,s,area,,2$mat,2$amesh,2",
     "allsel,all",
     "et,2,172$et,3,169",
     "lsel,s,line,,8$nsll,s,1$type,2$real,1$esurf", "allsel,all",
     "lsel,s,line,,2$nsll,s,1$type,3$real,1$esurf", "allsel,all",
     "lsel,s,line,,4$nsll,s,1$d,all,ux,0$allsel,all",
     "lsel,s,line,,6$nsll,s,1$d,all,ux,-0.100$allsel,all",
     "lsel,s,line,,1$nsll,s,1$d,all,uy,0$allsel,all",
     "lsel,s,line,,5$nsll,s,1$d,all,uy,0$allsel,all",
     "/solu", "antype,static", "nlgeom,on",
     "nsubst,10,30,5", "outres,all,all", "solve", "finish",
     "/post1", "set,last",
     "esel,s,type,,2$etable,prs,CONT,PRES$etable,st,CONT,STAT$etable,gap,CONT,GAP$ssum",
     "*GET,spr,SSUM,0,ITEM,PRS$*GET,sst,SSUM,0,ITEM,ST$*GET,sgp,SSUM,0,ITEM,GAP",
     "asel,s,area,,2$nsla,s,1$nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
     "*CFOPEN,%s/cal_axi,txt" % WORK.replace("\\", "/"),
     "*VWRITE,spr,sst,sgp,uxmin,uxmax", "(5E14.5)", "*CFCLOS", "finish"]

inp = os.path.join(WORK, "cal_axi.inp")
with io.open(inp, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(o) + "\n")

out = os.path.join(WORK, "cal_axi.out")
args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "cal_axi", "-dir", WORK, "-np", "1"]
t0 = time.time()
p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if os.path.exists(os.path.join(WORK, "cal_axi.txt")):
    print(open(os.path.join(WORK, "cal_axi.txt")).read())
