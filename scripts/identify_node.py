# -*- coding: utf-8 -*-
import io, os, subprocess, time
WORK = r"E:\r56_work\r56_h1b"
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
inp = os.path.join(WORK, "nodeid.inp")
lines = ["/batch", "/post1", "resume,'h1b_d080','db'", "file,'h1b_d080','rst'", "set,last",
         "*get,x,node,24815,loc,x", "*get,y,node,24815,loc,y",
         "*get,ux,node,24815,u,x", "*get,uy,node,24815,u,y",
         "*cfopen,E:/r56_work/r56_h1b/nodeid,txt",
         "*vwrite,x,y,ux,uy", "(4E16.7)", "*cfclos", "finish"]
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines)+"\n")
args = [ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"nodeid.out"),"-j","nodeid","-dir",WORK,"-np","1"]
t0=time.time(); p=subprocess.run(args,cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode,"sec=",round(time.time()-t0,1))
print(io.open(os.path.join(WORK,"nodeid.txt"),encoding="utf-8").read())
