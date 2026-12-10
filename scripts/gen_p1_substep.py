# -*- coding: utf-8 -*-
# P1: passive-body UY per converged substep, node loop (read-only baseline D080 rst).
import os, io, subprocess, time, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_p1audit"
w = WORK.replace("\\", "/")
o = ["/batch", "/post1", "resume,'rb_d080','db'", "file,'rb_d080',rst",
     "*cfopen,%s/substep_drift,txt" % w,
     "*do,isb,1,9", "set,1,isb"]
for area in (5, 6):
    o += ["asel,s,area,,%d$nsla,s,1" % area,
          "*get,mn,node,0,num,min", "*get,mx,node,0,num,max",
          "*do,n,mn,mx", "*get,uy,node,n,u,y",
          "*vwrite,isb,%d,n,uy" % area, "(F6.0,F6.0,F10.0,E16.7)", "*enddo",
          "allsel,all"]
o += ["*enddo", "*cfclos", "finish"]
inp = os.path.join(WORK, "substep_drift.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "substep_drift.out"),
    "-j", "substep_drift", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-200:])
