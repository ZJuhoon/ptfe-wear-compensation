# -*- coding: ascii -*-
# F1 minimal physical benchmark: single R3 ring + gland wedge + shaft rectangle
# (inner-lip wear counterface at r=11.000). Outer housing omitted: treated as
# guide clearance (ASSUMED pending drawing evidence). Clean target ESURF to be
# audited post-mesh. Diagnostic restraints are tagged separately from install BC.
import io, os, subprocess, time, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
os.makedirs(WORK, exist_ok=True)
BASE = [(11.00,-8.45),(11.00,-5.95),(11.00,-3.45),(11.62,-2.95),(12.25,-2.45),
        (12.87,-1.95),(13.50,-1.45),(14.13,-1.95),(14.75,-2.45),(15.38,-2.95),
        (16.00,-3.45),(16.00,-5.95),(16.00,-8.45),(14.75,-7.45),(13.50,-6.45),
        (12.25,-7.45)]

o = ["/batch", "/config,noeldb,1",
     "/title,F1 single ring + gland + shaft inner-lip benchmark D080",
     "/prep7", "et,1,183", "keyopt,1,3,1",
     "mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9",
     "mp,ex,2,420$mp,prxy,2,0.40$mp,dens,2,2.21e-9",
     "mp,mu,1,0.08"]
for i,(r,z) in enumerate(BASE):
    o.append("k,%d,%.3f,%.3f" % (101+i, r, z))
for i in range(16):
    o.append("l,%d,%d" % (101+i, 101+(i+1)%16))
# gland wedge
o += ["k,501,11.20,-3.133$k,502,13.50,-1.400$k,503,15.80,-3.133$k,504,15.80,0.000$k,505,11.20,0.000",
      "l,501,502$l,502,503$l,503,504$l,504,505$l,505,501"]
# shaft rectangle: r 9.00-11.00, z -8.45..-1.45 (bore edge line25 r=11.000)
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
# real1 axial gland-R3 frontV
o += ["lsel,s,line,,3,10$nsll,s,1$type,2$real,1$esurf", "allsel,all",
      "lsel,s,line,,17,18$nsll,s,1$type,3$real,1$esurf", "allsel,all"]
# real4 inner lip (ring lines1,2) vs shaft bore line24 (right vertical r=11.000;
# line25 is bottom horizontal -8.45, corrected after audit)
o += ["lsel,s,line,,1,2$nsll,s,1$type,4$real,4$esurf", "allsel,all",
      "lsel,s,line,,24$nsll,s,1$type,5$real,4$esurf", "allsel,all"]
# BC: R3 rear V assumed rigid rear seat (diagnostic, not install BC)
o += ["lsel,s,line,,13,16$nsll,s,1$cm,N_rear,node$d,all,uy,0", "allsel,all"]
# gland top displacement
o += ["lsel,s,line,,20$nsll,s,1$cm,N_glnd,node$d,all,uy,-0.0800", "allsel,all"]
# shaft diagnostic restraint: back edge r=9.00 line22 UX=0 + UY=0 (bearing/thrust
# reference in 2D axisym; tagged DIAG, not a real installation face)
o += ["lsel,s,line,,22$nsll,s,1$cm,N_shaf,node$d,all,ux,0$d,all,uy,0", "allsel,all"]
o += ["cncheck,detail", "cncheck,summary"]
o += ["/solu", "antype,static", "nlgeom,on",
      "nsubst,20,60,5", "nropt,full", "outres,all,all", "solve", "finish"]
w = WORK.replace("\\", "/")
o += ["/post1", "set,last",
      # radial inner pair real4 type4
      "esel,s,type,,4",
      "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
      "*cfopen,%s/f1_radial,txt" % w,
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
      "(F10.0,9E16.7)", "*enddo", "*cfclos", "allsel,all",
      # axial real1 pressure sum
      "esel,s,type,,2$etable,prs,CONT,PRES$ssum$*GET,axp,SSUM,0,ITEM,PRS",
      "cmsel,s,N_glnd,node$prrsol", "allsel,all",
      "cmsel,s,N_rear,node$prrsol", "allsel,all",
      "cmsel,s,N_shaf,node$prrsol", "allsel,all"]
for ai, rlab in ((1, "R3"), (3, "shaft")):
    o += ["asel,s,area,,%d$nsla,s,1" % ai,
          "nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
          "nsort,uy,,1$*GET,uymin,SORT,0,MIN$*GET,uymax,SORT,0,MAX",
          "*cfopen,%s/f1_%s,txt" % (w, rlab),
          "*vwrite,uxmin,uxmax,uymin,uymax", "(4E16.7)", "*cfclos", "allsel,all"]
o.append("finish")

inp = os.path.join(WORK, "f1shaft_D080.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "f1shaft_d080.out"),
    "-j", "f1shaft_d080", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-300:])
