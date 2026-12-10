# -*- coding: utf-8 -*-
import os, io, sys, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
SRC = r"E:\r56_work\r56_audit3b\audit3b.db"
WORK = r"E:\r56_work\r56_faceori"
os.makedirs(WORK, exist_ok=True)
shutil.copy(SRC, os.path.join(WORK, "audit3b.db"))

CT = [8, 10, 12, 14, 16, 18]
sel = "esel,s,type,,%d" % CT[0]
for t in CT[1:]:
    sel += "$esel,a,type,,%d" % t

o = ["/batch", "/config,noeldb,1", "/prep7",
     "resume,'audit3b','db'", "allsel,all", sel,
     "*get,emin,ELEM,0,NUM,MIN", "*get,emax,ELEM,0,NUM,MAX"]

# pass A: contact nodes + solid corner node ids
o += ["*cfopen,%s/faceori_nodes,txt" % WORK.replace("\\", "/"),
     "*do,en,emin,emax",
     "*get,typ,ELEM,en,ATTR,TYPE",
     "*if,typ,ge,8,then",
     "*get,real,ELEM,en,ATTR,REAL",
     "*get,i,ELEM,en,NODENUM,1", "*get,j,ELEM,en,NODENUM,2", "*get,m,ELEM,en,NODENUM,3",
     "*get,xi,NODE,i,LOC,X", "*get,yi,NODE,i,LOC,Y",
     "*get,xj,NODE,j,LOC,X", "*get,yj,NODE,j,LOC,Y",
     "*get,xm,NODE,m,LOC,X", "*get,ym,NODE,m,LOC,Y",
     "*get,isl,ELEM,en,ATTR,ISOLID",
     "*get,k1,ELEM,isl,NODENUM,1", "*get,k2,ELEM,isl,NODENUM,2",
     "*get,k3,ELEM,isl,NODENUM,3", "*get,k4,ELEM,isl,NODENUM,4",
     "*vwrite,en,real,typ,i,j,m,xi,yi,xj,yj,xm,ym,isl,k1,k2,k3,k4",
     "(17E16.7)", "*endif", "*enddo", "*cfclos"]

# pass B: solid corner coords
o += ["*cfopen,%s/faceori_coord,txt" % WORK.replace("\\", "/"),
     "*do,en,emin,emax",
     "*get,typ,ELEM,en,ATTR,TYPE",
     "*if,typ,ge,8,then",
     "*get,isl,ELEM,en,ATTR,ISOLID",
     "*get,k1,ELEM,isl,NODENUM,1", "*get,k2,ELEM,isl,NODENUM,2",
     "*get,k3,ELEM,isl,NODENUM,3", "*get,k4,ELEM,isl,NODENUM,4",
     "*get,x1,NODE,k1,LOC,X", "*get,y1,NODE,k1,LOC,Y",
     "*get,x2,NODE,k2,LOC,X", "*get,y2,NODE,k2,LOC,Y",
     "*get,x3,NODE,k3,LOC,X", "*get,y3,NODE,k3,LOC,Y",
     "*get,x4,NODE,k4,LOC,X", "*get,y4,NODE,k4,LOC,Y",
     "*vwrite,en,isl,x1,y1,x2,y2,x3,y3,x4,y4",
     "(10E16.7)", "*endif", "*enddo", "*cfclos"]

o += ["allsel,all", "finish"]
io.open(os.path.join(WORK, "faceori.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print("deck written")
