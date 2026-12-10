# -*- coding: ascii -*-
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
w = WORK.replace("\\", "/")
lines = ["/batch", "/post1", "resume,'f1shaft_d080','db'", "file,'f1shaft_d080','rst'",
 "set,last", "allsel,all",
 "nsel,s,node,,1,41", "/title,inner lip nodes 1..41", "prnsol,u,comp",
 "nsel,s,node,,22,22", "*get,x22,node,22,loc,x$*get,y22,node,22,loc,y$*get,ux22,node,22,u,x$*get,uy22,node,22,u,y",
 "*cfopen,%s/f1_g5_node22,txt" % w, "*vwrite,x22,y22,ux22,uy22", "(4E16.7)", "*cfclos",
 "allsel,all", "finish"]
inp=os.path.join(WORK,"f1_g5.inp")
io.open(inp,"w",encoding="utf-8",newline="\n").write("\n".join(lines)+"\n")
t0=time.time()
p=subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"f1_g5.out"),
 "-j","f1_g5","-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode,"sec=",round(time.time()-t0,1))
