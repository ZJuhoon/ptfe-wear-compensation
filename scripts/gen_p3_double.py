# -*- coding: ascii -*-
# P3 double-ring axial-chain diagnostic: gland + R3 + R2, no passive bodies,
# no radial contacts. Rear support = R2 rear V UY=0 (ASSUMED rigid rear, diagnostic).
# Purpose: check whether inter-ring axial contact real2 closes in a 2-ring stack,
# isolating axial load transfer from radial contact / passive-body issues.
import io, os, subprocess, time, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_p3double"
os.makedirs(WORK, exist_ok=True)
BASE = [(11.00,-8.45),(11.00,-5.95),(11.00,-3.45),(11.62,-2.95),(12.25,-2.45),
        (12.87,-1.95),(13.50,-1.45),(14.13,-1.95),(14.75,-2.45),(15.38,-2.95),
        (16.00,-3.45),(16.00,-5.95),(16.00,-8.45),(14.75,-7.45),(13.50,-6.45),
        (12.25,-7.45)]

def ring(base, dz):
    kk, ln = [], []
    for i,(r,z) in enumerate(BASE):
        kk.append("k,%d,%.3f,%.3f" % (base+i, r, round(z+dz,3)))
    for i in range(16):
        ln.append("l,%d,%d" % (base+i, base+(i+1)%16))
    return "\n".join(kk), "\n".join(ln)

r3k, r3l = ring(101, 0.0)
r2k, r2l = ring(201, -5.0)
o = ["/batch", "/config,noeldb,1",
     "/title,P3 double-ring axial chain D080 disp=-0.080 diagnostic, no radial/passive",
     "/prep7", "et,1,183", "keyopt,1,3,1",
     "mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9",
     "mp,ex,2,420$mp,prxy,2,0.40$mp,dens,2,2.21e-9",
     "mp,mu,1,0.08",
     r3k, r3l, r2k, r2l,
     "k,501,11.20,-3.133$k,502,13.50,-1.400$k,503,15.80,-3.133$k,504,15.80,0.000$k,505,11.20,0.000",
     "l,501,502$l,502,503$l,503,504$l,504,505$l,505,501",
     "lsel,s,line,,1,16$al,all",
     "lsel,s,line,,17,32$al,all",
     "lsel,s,line,,33,37$al,all",
     "allsel,all", "esize,0.25",
     "asel,s,area,,1$mat,2$amesh,1",
     "asel,s,area,,2$mat,2$amesh,2",
     "asel,s,area,,3$mat,1$amesh,3",
     "allsel,all",
     "et,2,172$et,3,169$et,4,172$et,5,169",
     # real1: gland-R3 frontV
     "lsel,s,line,,3,10$nsll,s,1$type,2$real,1$esurf", "allsel,all",
     "lsel,s,line,,34,35$nsll,s,1$type,3$real,1$esurf", "allsel,all",
     # real2: R3 rearV - R2 frontV
     "lsel,s,line,,13,16$nsll,s,1$type,4$real,2$esurf", "allsel,all",
     "lsel,s,line,,19,26$nsll,s,1$type,5$real,2$esurf", "allsel,all",
     # BC: R2 rear V rigid rear seat; gland top displacement
     "lsel,s,line,,29,32$nsll,s,1$cm,N_rear,node$d,all,uy,0", "allsel,all",
     "lsel,s,line,,36$nsll,s,1$cm,N_glnd,node$d,all,uy,-0.0800", "allsel,all",
     "cncheck,summary",
     "/solu", "antype,static", "nlgeom,on",
     "nsubst,20,60,5", "nropt,full", "outres,all,all", "solve", "finish",
     "/post1", "set,last"]
for tp, lab in ((2, "real1_gland_R3"), (4, "real2_R3_R2")):
    o += ["esel,s,type,,%d$etable,prs,CONT,PRES$etable,st,CONT,STAT$ssum" % tp,
          "*GET,px,SSUM,0,ITEM,PRS", "*GET,sx,SSUM,0,ITEM,ST",
          "*cfopen,%s/p3d_%s,txt" % (WORK.replace("\\","/"), lab),
          "*vwrite,px,sx", "(2E16.7)", "*cfclos", "allsel,all"]
o += ["cmsel,s,N_glnd,node$prrsol", "allsel,all",
      "cmsel,s,N_rear,node$prrsol", "allsel,all"]
for ai, rlab in ((1, "R3"), (2, "R2")):
    o += ["asel,s,area,,%d$nsla,s,1" % ai,
          "nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
          "nsort,uy,,1$*GET,uymin,SORT,0,MIN$*GET,uymax,SORT,0,MAX",
          "*cfopen,%s/p3d_ring%s,txt" % (WORK.replace("\\","/"), rlab),
          "*vwrite,uxmin,uxmax,uymin,uymax", "(4E16.7)", "*cfclos", "allsel,all"]
o.append("finish")
inp = os.path.join(WORK, "p3double_D080.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "p3double_d080.out"),
    "-j", "p3double_d080", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-200:])
