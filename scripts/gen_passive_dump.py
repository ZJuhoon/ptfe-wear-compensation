# -*- coding: utf-8 -*-
import os, io, shutil, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
WORK = r"E:\r56_work\r56_passive"
os.makedirs(WORK, exist_ok=True)
shutil.copy(r"E:\r56_work\r56_base\rb_d080.db", os.path.join(WORK, "rb_d080.db"))
shutil.copy(r"E:\r56_work\r56_base\rb_d080.rst", os.path.join(WORK, "rb_d080.rst"))
o = ["/batch", "/post1", "resume,'rb_d080','db'", "file,'rb_d080',rst", "set,last",
 "allsel,all", "*get,mn,NODE,0,NUM,MIN", "*get,nn,NODE,0,NUM,MAX",
 "*cfopen,%s/passive_dump,txt" % WORK.replace("\\", "/"),
 "*do,n,mn,nn", "*if,n,gt,0,then",
 "*get,x,node,n,loc,x", "*get,y,node,n,loc,y",
 "*get,ux,node,n,u,x", "*get,uy,node,n,u,y",
 "*vwrite,n,x,y,ux,uy", "(F10.0,4E16.7)", "*endif", "*enddo", "*cfclos",
 "allsel,all", "finish"]
io.open(os.path.join(WORK, "passive_dump.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
print("deck written")
