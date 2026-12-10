# -*- coding: ascii -*-
# T5b two-load-step wear validation: LS1 normal contact (zero slip), LS2 slip at
# held normal displacement. Same material/K/H/contact/mesh as single-step model.
# Independent process-validation engineering, NOT an R56 result.
import io, os, subprocess, time, glob, sys
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
TAG = sys.argv[1] if len(sys.argv) > 1 else "step30"
WORK = r"E:\r56_work\wear_twostep"
os.makedirs(WORK, exist_ok=True)
w = WORK.replace("\\", "/")

H = 60.0
K_S = 1.0e-3
SLIP_MM = 50.0
SLIP_M = SLIP_MM/1000.0
K = K_S*H/1000.0
APPROACH = 0.010
NS2 = {"step10": 10, "step20": 20, "step30": 30}[TAG]

o = ["/batch", "/config,noeldb,1",
     "/title,VALIDATION two-step Archard wear %s (NOT R56)" % TAG,
     "/prep7", "et,1,183", "keyopt,1,3,2",
     "mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9",
     "mp,ex,2,500$mp,prxy,2,0.42$mp,dens,2,2.21e-9$mp,mu,2,0.0",
     "tb,wear,2,,,arcd",
     "tbdata,1,%.6e,%.3f,1.0,1.0,10" % (K, H),
     # steel track x0-5 y-10..60; pad x5-10 y0..10
     "k,1,0,-10$k,2,5,-10$k,3,5,60$k,4,0,60",
     "l,1,2$l,2,3$l,3,4$l,4,1",
     "k,5,5,0$k,6,10,0$k,7,10,10$k,8,5,10",
     "l,5,6$l,6,7$l,7,8$l,8,5",
     "lsel,s,line,,1,4$al,all",
     "lsel,s,line,,5,8$al,all",
     "allsel,all", "esize,1.0",
     "asel,s,area,,2$mat,1$amesh,2",
     "asel,s,area,,1$mat,2$amesh,1",
     "allsel,all",
     "et,2,172$et,3,169", "keyopt,2,4,1",
     "lsel,s,line,,8$nsll,s,1$type,2$real,1$esurf", "allsel,all",
     "lsel,s,line,,2$nsll,s,1$type,3$real,1$esurf", "allsel,all",
     # steel constraints
     "lsel,s,line,,4$nsll,s,1$d,all,ux,0", "allsel,all",
     "lsel,s,line,,1$nsll,s,1$d,all,uy,0", "allsel,all",
     # pad right edge: approach UX, zero UY initially
     "lsel,s,line,,6$nsll,s,1$cm,N_pr,node",
     "d,all,ux,-%.3f$d,all,uy,0.0" % APPROACH, "allsel,all",
     "cncheck,detail", "cncheck,summary",
     "/solu", "antype,static", "nlgeom,on",
     "nsubst,10,20,5", "nropt,full", "outres,all,all",
     "time,1", "lswrite,1",
     # LS2: hold approach, ramp slip 50 mm
     "cmsel,s,N_pr,node$d,all,uy,%.2f" % SLIP_MM, "allsel,all",
     "nsubst,%d,%d,5" % (NS2, NS2*2),
     "time,2", "lswrite,2",
     "lssolve,1,2", "finish",
     "/post1", "set,last", "esel,s,type,,2",
     "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
     "*cfopen,%s/wv2_contact_%s,txt" % (w, TAG),
     "*do,en,mn,mx",
     "*get,stat,ELEM,en,NMISC,19", "*get,pres,ELEM,en,SMISC,5",
     "*get,carea,ELEM,en,NMISC,27", "*get,cnfx,ELEM,en,NMISC,21",
     "*get,cnfy,ELEM,en,NMISC,22", "*get,slide,ELEM,en,NMISC,9",
     "*get,wxI,ELEM,en,NMISC,85", "*get,wyI,ELEM,en,NMISC,87",
     "*get,wxJ,ELEM,en,NMISC,86", "*get,wyJ,ELEM,en,NMISC,88",
     "*vwrite,en,stat,pres,carea,cnfx,cnfy,slide,wxI,wyI,wxJ,wyJ",
     "(F10.0,10E16.7)", "*enddo", "*cfclos", "allsel,all", "finish"]

for f in glob.glob(os.path.join(WORK, "*" + TAG + "*")):
    if not f.lower().endswith(".inp"):
        try: os.remove(f)
        except OSError: pass

inp = os.path.join(WORK, "wear_twostep_%s.inp" % TAG)
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "wear_twostep_%s.out" % TAG),
    "-j", "wv2_%s" % TAG, "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("tag=", TAG, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-300:])
