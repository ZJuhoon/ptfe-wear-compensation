# -*- coding: ascii -*-
# F1 signed-gap audit: per contact element, contact I/J nodes + associated target
# segment nodes (ISEG), initial/deformed coords and solver PENE/IGAP/GGAP.
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
w = WORK.replace("\\", "/")
L = ["/batch", "/post1", "resume,'f1shaft_d080','db'", "file,'f1shaft_d080','rst'",
 "set,last", "allsel,all", "esel,s,type,,4",
 "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
 "*cfopen,%s/f1_gap2,txt" % w,
 "*do,en,mn,mx",
 "*get,stat,ELEM,en,NMISC,19",
 "*get,iseg,ELEM,en,NMISC,23",
 "*get,pres,ELEM,en,SMISC,5",
 "*get,pene,ELEM,en,NMISC,5",
 "*get,igap,ELEM,en,NMISC,17",
 "*get,ggap,ELEM,en,NMISC,75",
 "*get,cnfx,ELEM,en,NMISC,21",
 "*get,n1,ELEM,en,NODENUM,1", "*get,n2,ELEM,en,NODENUM,2",
 "*get,x1,node,n1,loc,x$*get,y1,node,n1,loc,y$*get,u1,node,n1,u,x$*get,v1,node,n1,u,y",
 "*get,x2,node,n2,loc,x$*get,y2,node,n2,loc,y$*get,u2,node,n2,u,x$*get,v2,node,n2,u,y",
 "*get,t1,ELEM,iseg,NODENUM,1", "*get,t2,ELEM,iseg,NODENUM,2",
 "*get,tx1,node,t1,loc,x$*get,ty1,node,t1,loc,y$*get,tu1,node,t1,u,x$*get,tv1,node,t1,u,y",
 "*get,tx2,node,t2,loc,x$*get,ty2,node,t2,loc,y$*get,tu2,node,t2,u,x$*get,tv2,node,t2,u,y",
 "*vwrite,en,stat,iseg,pres,pene,igap,ggap,cnfx,n1,n2,x1,y1,u1,v1,x2,y2,u2,v2,t1,t2,tx1,ty1,tu1,tv1,tx2,ty2,tu2,tv2",
 "(F10.0,2F8.0,24E16.7)",
 "*enddo", "*cfclos", "finish"]
inp = os.path.join(WORK, "f1_gap2.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(L)+"\n")
t0=time.time()
p=subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"f1_gap2.out"),
 "-j","f1_gap2","-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode,"sec=",round(time.time()-t0,1))
