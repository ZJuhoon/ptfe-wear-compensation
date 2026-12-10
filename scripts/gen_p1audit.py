# -*- coding: utf-8 -*-
# P1 read-only audit: topology (element -> body by centroid band) + passive-body reactions.
# Two-pass dumps to avoid vwrite line-wrap splitting numeric tokens.
import os, io, shutil, subprocess, time, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
SRC = r"E:\r56_work\r56_base"
WORK = r"E:\r56_work\r56_p1audit"
os.makedirs(WORK, exist_ok=True)
shutil.copy(os.path.join(SRC, "rb_d080.db"), os.path.join(WORK, "rb_d080.db"))
shutil.copy(os.path.join(SRC, "rb_d080.rst"), os.path.join(WORK, "rb_d080.rst"))

w = WORK.replace("\\", "/")
o = ["/batch", "/config,noeldb,1", "/prep7", "resume,'rb_d080','db'",
     "*cfopen,%s/elmeta,txt" % w,
     "*do,en,1,1800",
     "*get,et,ELEM,en,ATTR,TYPE",
     "*if,et,eq,1,then",
     "*get,mat,ELEM,en,ATTR,MAT",
     "*get,cx,ELEM,en,CENT,X",
     "*get,cy,ELEM,en,CENT,Y",
     "*vwrite,en,mat,cx,cy", "(F10.0,F8.0,2F14.6)", "*endif", "*enddo", "*cfclos",
     "*cfopen,%s/elnodes,txt" % w,
     "*do,en,1,1800",
     "*get,et,ELEM,en,ATTR,TYPE",
     "*if,et,eq,1,then"]
for k in range(1, 9):
    o.append("*get,n%d,ELEM,en,NODENUM,%d" % (k, k))
o += ["*vwrite,en,n1,n2,n3,n4,n5,n6,n7,n8",
      "(F10.0,8F10.0)", "*endif", "*enddo", "*cfclos", "finish",
      "/post1", "file,'rb_d080',rst", "set,last"]
for area, tag in ((5, "area5_shaft"), (6, "area6_housing")):
    o += ["asel,s,area,,%d$nsla,s,1" % area,
          "*get,mn,node,0,num,min", "*get,mx,node,0,num,max",
          "*cfopen,%s/rf_%s,txt" % (w, tag),
          "*do,n,mn,mx",
          "*get,fx,node,n,rf,x", "*get,fy,node,n,rf,y",
          "*vwrite,n,fx,fy", "(F10.0,2E16.7)", "*enddo",
          "*cfclos", "allsel,all"]
o.append("finish")
inp = os.path.join(WORK, "p1audit.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")

t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp,
    "-o", os.path.join(WORK, "p1audit.out"), "-j", "p1audit",
    "-dir", WORK, "-np", "1"], cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time() - t0, 1))
if p.stderr:
    print(p.stderr[-300:])
