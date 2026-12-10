# -*- coding: ascii -*-
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
w = WORK.replace("\\", "/")
lines = ["/batch", "/prep7", "resume,'f1shaft_d080','db'",
 "*cfopen,%s/f1_meta,txt" % w,
 "*do,en,1,1000",
 "*get,et,ELEM,en,ATTR,TYPE", "*get,real,ELEM,en,ATTR,REAL", "*get,isl,ELEM,en,ATTR,ISOLID",
 "*get,n1,ELEM,en,NODENUM,1", "*get,n2,ELEM,en,NODENUM,2",
 "*get,x1,node,n1,loc,x$*get,y1,node,n1,loc,y",
 "*get,x2,node,n2,loc,x$*get,y2,node,n2,loc,y",
 "*vwrite,en,et,real,isl,n1,n2,x1,y1,x2,y2",
 "(F10.0,3F8.0,2F8.0,4E14.5)", "*enddo", "*cfclos", "finish"]
inp = os.path.join(WORK, "f1_audit.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines)+"\n")
t0=time.time()
p=subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"f1_audit.out"),
 "-j","f1_audit","-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode,"sec=",round(time.time()-t0,1))
