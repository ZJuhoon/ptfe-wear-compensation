# -*- coding: ascii -*-
# F1-P pressure sensitivity parametric copy (independent of f1shaft_d080.*).
# LS1: pure preload control (reproduces F1 D080).
# LS2-LS4: preload + ASSUMED internal pressure on rearV lines13-16 (medium side,
#          face identity pending drawing/enterprise confirmation).
# Pressure levels 0.5 / 1.0 / 2.0 MPa are an exploratory ASSUMED bracket, NOT the
# equipment design working pressure. Red lines: no artificial interference, no
# auto CNOF/ICONT, contact results in ASSUMED archive only.
import io, os, subprocess, time, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1press"
os.makedirs(WORK, exist_ok=True)
P_LEVELS = [0.0, 0.5, 1.0, 2.0]

BASE = [(11.00,-8.45),(11.00,-5.95),(11.00,-3.45),(11.62,-2.95),(12.25,-2.45),
        (12.87,-1.95),(13.50,-1.45),(14.13,-1.95),(14.75,-2.45),(15.38,-2.95),
        (16.00,-3.45),(16.00,-5.95),(16.00,-8.45),(14.75,-7.45),(13.50,-6.45),
        (12.25,-7.45)]

o = ["/batch", "/config,noeldb,1",
     "/title,F1-P preload + assumed pressure sensitivity (ASSUMED face/levels)",
     "/prep7", "et,1,183", "keyopt,1,3,1",
     "mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9",
     "mp,ex,2,420$mp,prxy,2,0.40$mp,dens,2,2.21e-9",
     "mp,mu,1,0.08"]
for i,(r,z) in enumerate(BASE):
    o.append("k,%d,%.3f,%.3f" % (101+i, r, z))
for i in range(16):
    o.append("l,%d,%d" % (101+i, 101+(i+1)%16))
o += ["k,501,11.20,-3.133$k,502,13.50,-1.400$k,503,15.80,-3.133$k,504,15.80,0.000$k,505,11.20,0.000",
      "l,501,502$l,502,503$l,503,504$l,504,505$l,505,501"]
o += ["k,611,9.000,-8.450$k,612,9.000,-1.450$k,613,11.000,-1.450$k,614,11.000,-8.450",
      "l,611,612$l,612,613$l,613,614$l,614,611"]
o += ["lsel,s,line,,1,16$al,all",
      "lsel,s,line,,17,21$al,all",
      "lsel,s,line,,22,25$al,all",
      "allsel,all", "esize,0.25",
      "asel,s,area,,1$mat,2$amesh,1",
      "asel,s,area,,2$mat,1$amesh,2",
      "asel,s,area,,3$mat,1$amesh,3",
      "allsel,all"]
o += ["et,2,172$et,3,169$et,4,172$et,5,169"]
o += ["lsel,s,line,,3,10$nsll,s,1$type,2$real,1$esurf", "allsel,all",
      "lsel,s,line,,17,18$nsll,s,1$type,3$real,1$esurf", "allsel,all"]
o += ["lsel,s,line,,1,2$nsll,s,1$type,4$real,4$esurf", "allsel,all",
      "lsel,s,line,,24$nsll,s,1$type,5$real,4$esurf", "allsel,all"]
o += ["lsel,s,line,,13,16$nsll,s,1$cm,N_rear,node$d,all,uy,0", "allsel,all"]
o += ["lsel,s,line,,20$nsll,s,1$cm,N_glnd,node$d,all,uy,-0.0800", "allsel,all"]
o += ["lsel,s,line,,22$nsll,s,1$cm,N_shaf,node$d,all,ux,0$d,all,uy,0", "allsel,all"]
o += ["cncheck,detail", "cncheck,summary"]

# ---- solution: 4 load steps, pressure ramped on rearV lines13-16 ----
# Explicit TIME per LS so the gland preload D=-0.080 is fully applied in LS1
# (default ramp across the whole multi-LS span left LS1 at 5% displacement).
o += ["/solu", "antype,static", "nlgeom,on",
      "nsubst,20,60,5", "nropt,full", "outres,all,all", "kbc,0"]
o.append("time,1")
o.append("lswrite,1")
for ls, p in enumerate(P_LEVELS[1:], start=2):
    o.append("time,%d" % ls)
    o.append("sfl,13,PRES,%.3f$sfl,14,PRES,%.3f$sfl,15,PRES,%.3f$sfl,16,PRES,%.3f" % (p,p,p,p))
    o.append("lswrite,%d" % ls)
o.append("lssolve,1,4")
o.append("finish")

w = WORK.replace("\\", "/")
# ---- post1: per-LS radial pair dump + summary ----
o += ["/post1"]
o.append("*do,ls,1,4")
o.append("set,ls,0")
o += ["esel,s,type,,4",
      "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
      "*cfopen,%s/f1p_radial_ls%%ls%%,txt" % w,
      "*do,en,mn,mx",
      "*get,stat,ELEM,en,NMISC,19",
      "*get,iseg,ELEM,en,NMISC,23",
      "*get,pres,ELEM,en,SMISC,5",
      "*get,carea,ELEM,en,NMISC,27",
      "*get,pene,ELEM,en,NMISC,5",
      "*get,igap,ELEM,en,NMISC,17",
      "*get,ggap,ELEM,en,NMISC,75",
      "*get,cnfx,ELEM,en,NMISC,21",
      "*get,cnfy,ELEM,en,NMISC,22",
      "*vwrite,en,stat,iseg,pres,carea,pene,igap,ggap,cnfx,cnfy",
      "(F10.0,9E16.7)", "*enddo", "*cfclos", "allsel,all"]
# axial real1 pressure sum
o += ["esel,s,type,,2$etable,prs,CONT,PRES$ssum$*GET,axp,SSUM,0,ITEM,PRS"]
# reactions
o += ["cmsel,s,N_glnd,node$*GET,gfx,NODE,0,RF,FX$*GET,gfy,NODE,0,RF,FY", "allsel,all",
      "cmsel,s,N_rear,node$*GET,rfx,NODE,0,RF,FX$*GET,rfy,NODE,0,RF,FY", "allsel,all",
      "cmsel,s,N_shaf,node$*GET,sfx,NODE,0,RF,FX$*GET,sfy,NODE,0,RF,FY", "allsel,all"]
# ring extrema
o += ["asel,s,area,,1$nsla,s,1",
      "nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
      "nsort,uy,,1$*GET,uymin,SORT,0,MIN$*GET,uymax,SORT,0,MAX", "allsel,all"]
o += ["*cfopen,%s/f1p_summary_ls%%ls%%,txt" % w,
      "*vwrite,ls,axp,gfx,gfy,rfx,rfy,sfx,sfy,uxmin,uxmax,uymin,uymax",
      "(F6.0,11E16.7)", "*cfclos"]
o.append("*enddo")
o.append("finish")

inp = os.path.join(WORK, "f1press_ls.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "f1press.out"),
    "-j", "f1press", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-300:])
