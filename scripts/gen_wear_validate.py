# -*- coding: ascii -*-
# Independent Archard wear validation: displacement-controlled block-on-flat,
# plane strain, unit thickness. Layout follows proven calibration deck (two
# vertical blocks, approach in X, slip in Y). PROCESS VALIDATION ONLY - not R56.
import io, os, subprocess, time, glob, math
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\wear_validate"
os.makedirs(WORK, exist_ok=True)
w = WORK.replace("\\", "/")

# ---- validation constants (target values; actual p/F read back from solution) ----
H = 60.0
K_S = 1.0e-3                 # mm^3/(N*m)
SLIP_MM = 50.0
SLIP_M = SLIP_MM/1000.0
K = K_S*H/1000.0
APPROACH = 0.010             # mm X displacement on PTFE right edge
E_PTFE = 500.0
W_PTFE = 5.0                 # mm X width
P_EXP = E_PTFE*APPROACH/W_PTFE
F_EXP = P_EXP*10.0           # unit thickness, contact height 10 mm
DH_EXP = K_S*P_EXP*SLIP_M
V_EXP = K_S*F_EXP*SLIP_M
print("K=%.4e  p_exp=%.3f MPa  F_exp=%.3f N  dh_exp=%.4e mm  V_exp=%.4e mm3"
      % (K, P_EXP, F_EXP, DH_EXP, V_EXP))

o = ["/batch", "/config,noeldb,1",
     "/title,VALIDATION Archard block-on-flat wear (process check, NOT R56)",
     "/prep7", "et,1,183", "keyopt,1,3,2",
     "mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9",
     "mp,ex,2,500$mp,prxy,2,0.42$mp,dens,2,2.21e-9$mp,mu,2,0.0",
     "tb,wear,2,,,arcd",
     "tbdata,1,%.6e,%.3f,1.0,1.0,10" % (K, H),
     # steel target track: x 0..5, y -10..60 (long track, pad slides 50 mm on it)
     "k,1,0,-10$k,2,5,-10$k,3,5,60$k,4,0,60",
     "l,1,2$l,2,3$l,3,4$l,4,1",
     # PTFE pad: x 5..10, y 0..10 ; 5 bottom,6 right,7 top,8 left(contact)
     "k,5,5,0$k,6,10,0$k,7,10,10$k,8,5,10",
     "l,5,6$l,6,7$l,7,8$l,8,5",
     "lsel,s,line,,1,4$al,all",
     "lsel,s,line,,5,8$al,all",
     "allsel,all", "esize,1.0",
     "asel,s,area,,1$mat,1$amesh,1",
     "asel,s,area,,2$mat,2$amesh,2",
     "allsel,all",
     # contact real1: PTFE left line8 CONTA, steel right line2 TARGE
     "et,2,172$et,3,169", "keyopt,2,4,1",
     "lsel,s,line,,8$nsll,s,1$type,2$real,1$esurf", "allsel,all",
     "lsel,s,line,,2$nsll,s,1$type,3$real,1$esurf", "allsel,all",
     # BC: steel left UX=0, steel bottom UY=0
     "lsel,s,line,,4$nsll,s,1$d,all,ux,0", "allsel,all",
     "lsel,s,line,,1$nsll,s,1$d,all,uy,0", "allsel,all",
     # PTFE right edge: approach UX=-0.010, slip UY=50
     "lsel,s,line,,6$nsll,s,1$d,all,ux,-%.3f$d,all,uy,%.2f" % (APPROACH, SLIP_MM),
     "allsel,all",
     "cncheck,detail", "cncheck,summary",
     "/solu", "antype,static", "nlgeom,on",
     "nsubst,30,80,10", "nropt,full", "outres,all,all",
     "solve", "finish",
     "/post1", "set,last", "esel,s,type,,2",
     "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
     "*cfopen,%s/wv_contact,txt" % w,
     "*do,en,mn,mx",
     "*get,stat,ELEM,en,NMISC,19", "*get,pres,ELEM,en,SMISC,5",
     "*get,carea,ELEM,en,NMISC,27", "*get,cnfx,ELEM,en,NMISC,21",
     "*get,cnfy,ELEM,en,NMISC,22", "*get,slide,ELEM,en,NMISC,9",
     "*get,wxI,ELEM,en,NMISC,85", "*get,wyI,ELEM,en,NMISC,87",
     "*get,wxJ,ELEM,en,NMISC,86", "*get,wyJ,ELEM,en,NMISC,88",
     "*vwrite,en,stat,pres,carea,cnfx,cnfy,slide,wxI,wyI,wxJ,wyJ",
     "(F10.0,10E16.7)", "*enddo", "*cfclos", "allsel,all",
     # contact node current coords/displacements (geometry-update check)
     "esel,s,type,,2$nsle,s,1",
     "*get,nmin,NODE,0,NUM,MIN", "*get,nmax,NODE,0,NUM,MAX",
     "*cfopen,%s/wv_nodes,txt" % w,
     "*do,n,nmin,nmax",
     "*get,ux,node,n,U,X", "*get,uy,node,n,U,Y",
     "*get,xn,node,n,LOC,X", "*get,yn,node,n,LOC,Y",
     "*vwrite,n,ux,uy,xn,yn", "(F10.0,4E16.7)", "*enddo", "*cfclos",
     "allsel,all", "finish"]

for f in glob.glob(os.path.join(WORK, "*")):
    if not f.lower().endswith(".inp"):
        try: os.remove(f)
        except OSError: pass

inp = os.path.join(WORK, "wear_validate.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "wear_validate.out"),
    "-j", "wear_validate", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-300:])

with io.open(os.path.join(WORK, "wv_analytic.txt"), "w", encoding="utf-8") as f:
    f.write("approach=%.4f mm\nslip=%.2f mm=%.4f m\nk_s=%.4e mm3/(N*m)\n"
            "H=%.3f MPa\nK=%.6e (C1)\n"
            "p_expected=%.4f MPa\nF_expected=%.4f N (unit thickness)\n"
            "dh_expected=%.6e mm\nV_expected=%.6e mm3 (per unit thickness)\n"
            % (APPROACH, SLIP_MM, SLIP_M, K_S, H, K, P_EXP, F_EXP, DH_EXP, V_EXP))

# ---- parse contact dump and compare against Archard analytic (measured p/F) ----
import re
rows = []
cp = os.path.join(WORK, "wv_contact.txt")
if os.path.exists(cp):
    for line in io.open(cp, encoding="utf-8"):
        v = line.split()
        if len(v) >= 11:
            rows.append([float(x) for x in v[1:]])
closed = [r for r in rows if int(r[0]) == 2]
if closed:
    p_avg = sum(r[1] for r in closed)/len(closed)
    F_N = -sum(r[3] for r in closed)          # normal X contact force
    A_c = sum(r[2] for r in closed)
    dh = sum((abs(r[6])+abs(r[8]))/2 for r in closed)/len(closed)
    dh_an = K_S*p_avg*SLIP_M
    V_an = K_S*F_N*SLIP_M
    V_ansys = dh*A_c                           # unit thickness, 2D
    with io.open(os.path.join(WORK, "wv_comparison.txt"), "w", encoding="utf-8") as f:
        f.write("closed_elements=%d / %d\n" % (len(closed), len(rows)))
        f.write("p_avg_measured=%.4f MPa\nF_N_measured=%.4f N\nA_contact=%.4f mm2\n"
                % (p_avg, F_N, A_c))
        f.write("slip=%.4f m\n" % SLIP_M)
        f.write("dh_ansys=%.6e mm\ndh_archard(measured p)=%.6e mm\nratio ansys/analytic=%.3f\n"
                % (dh, dh_an, dh/dh_an if dh_an else float('nan')))
        f.write("V_ansys(=dh*A)=%.6e mm3\nV_archard(measured F)=%.6e mm3\nratio=%.3f\n"
                % (V_ansys, V_an, V_ansys/V_an if V_an else float('nan')))
    print("p_avg=%.3f MPa F_N=%.3f N dh=%.3e dh_an=%.3e ratio=%.2f"
          % (p_avg, F_N, dh, dh_an, dh/dh_an))
else:
    print("WARNING: no closed contact elements in dump")
