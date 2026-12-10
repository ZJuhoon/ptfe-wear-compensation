# -*- coding: utf-8 -*-
# Read-only post1 audit for C2 rst: per-element radial contact STAT/ISEG/PRES/CAREA/CNF.
import os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
WORK = r"E:\r56_work\r56_c2"

CT = [8, 10, 12, 14, 16, 18]
sel = "esel,s,type,,%d" % CT[0]
for t in CT[1:]:
    sel += "$esel,a,type,,%d" % t

o = ["/post1", "file,'c2_d080',rst", "set,last", "allsel,all", sel,
     "*get,pmn,ELEM,0,NUM,MIN", "*get,pmx,ELEM,0,NUM,MAX",
     "*cfopen,%s/audit_c2_post,txt" % WORK.replace("\\","/"),
     "*do,en,pmn,pmx",
     "*get,ptyp,ELEM,en,ATTR,TYPE",
     "*if,ptyp,ge,8,then",
     "*get,preal,ELEM,en,ATTR,REAL",
     "*get,stat,ELEM,en,NMISC,19",
     "*get,iseg,ELEM,en,NMISC,23",
     "*get,pres,ELEM,en,SMISC,5",
     "*get,carea,ELEM,en,NMISC,27",
     "*get,cnfx,ELEM,en,NMISC,21",
     "*get,cnfy,ELEM,en,NMISC,22",
     "*vwrite,en,ptyp,preal,stat,iseg,pres,carea,cnfx,cnfy",
     "(9E16.7)",
     "*endif", "*enddo", "*cfclos", "allsel,all",
     "nsel,s,node,,5676",
     "*get,nx,NODE,5676,LOC,X", "*get,ny,NODE,5676,LOC,Y",
     "*get,nux,NODE,5676,U,X", "*get,nuy,NODE,5676,U,Y",
     "*cfopen,%s/audit_c2_node5676,txt" % WORK.replace("\\","/"),
     "*vwrite,nx,ny,nux,nuy", "(4E14.5)", "*cfclos", "allsel,all", "finish"]

io.open(os.path.join(WORK, "audit_c2.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(o)+"\n")
print("deck written")
