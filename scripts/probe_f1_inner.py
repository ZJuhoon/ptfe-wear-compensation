# -*- coding: ascii -*-
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
w = WORK.replace("\\", "/")
lines = ["/batch", "/post1", "resume,'f1shaft_d080','db'", "file,'f1shaft_d080','rst'",
 "set,last", "allsel,all", "esel,s,type,,4",
 "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
 "*cfopen,%s/f1_inner_nodes,txt" % w,
 "*do,en,mn,mx",
 "*get,n1,ELEM,en,NODENUM,1", "*get,n2,ELEM,en,NODENUM,2",
 "*get,x1,node,n1,loc,x$*get,y1,node,n1,loc,y$*get,u1,node,n1,u,x$*get,v1,node,n1,u,y",
 "*get,x2,node,n2,loc,x$*get,y2,node,n2,loc,y$*get,u2,node,n2,u,x$*get,v2,node,n2,u,y",
 "*vwrite,en,n1,n2,x1,y1,u1,v1,x2,y2,u2,v2", "(F10.0,2F8.0,8E16.7)",
 "*enddo", "*cfclos", "finish"]
inp = os.path.join(WORK, "f1_inner_nodes.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines)+"\n")
t0=time.time()
p=subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"f1_inner_nodes.out"),
 "-j","f1_inner_nodes","-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode,"sec=",round(time.time()-t0,1))
