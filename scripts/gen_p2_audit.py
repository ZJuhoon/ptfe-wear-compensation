# -*- coding: ascii -*-
# P2a topology audit: dump ALL elements type/real/isolid/nodes/coords; filter in Python.
import io, os, shutil, subprocess, time, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
SRC = r"E:\r56_work\r56_p2a"
WORK = r"E:\r56_work\r56_p2a_audit"
os.makedirs(WORK, exist_ok=True)
shutil.copy(os.path.join(SRC, "p2a_d080.db"), os.path.join(WORK, "p2a_d080.db"))
w = WORK.replace("\\", "/")
o = ["/batch", "/prep7", "resume,'p2a_d080','db'",
     "*cfopen,%s/elmeta,txt" % w,
     "*do,en,1,2000",
     "*get,et,ELEM,en,ATTR,TYPE",
     "*get,real,ELEM,en,ATTR,REAL",
     "*get,isl,ELEM,en,ATTR,ISOLID",
     "*vwrite,en,et,real,isl", "(F10.0,F8.0,F8.0,F10.0)",
     "*enddo", "*cfclos",
     "*cfopen,%s/elnodes,txt" % w,
     "*do,en,1,2000",
     "*get,n1,ELEM,en,NODENUM,1", "*get,n2,ELEM,en,NODENUM,2", "*get,n3,ELEM,en,NODENUM,3",
     "*vwrite,en,n1,n2,n3", "(F10.0,3F10.0)",
     "*enddo", "*cfclos",
     "*cfopen,%s/elcoord,txt" % w,
     "*do,en,1,2000",
     "*get,n1,ELEM,en,NODENUM,1", "*get,n2,ELEM,en,NODENUM,2",
     "*get,x1,node,n1,loc,x", "*get,y1,node,n1,loc,y",
     "*get,x2,node,n2,loc,x", "*get,y2,node,n2,loc,y",
     "*vwrite,en,x1,y1,x2,y2", "(F10.0,4F12.5)",
     "*enddo", "*cfclos", "finish"]
inp = os.path.join(WORK, "p2audit.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "p2audit.out"),
    "-j", "p2audit", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-200:])
