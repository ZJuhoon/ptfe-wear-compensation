# -*- coding: ascii -*-
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
w = WORK.replace("\\", "/")

# Pass A: contact side, <=18 fields/record
A = ["/batch", "/post1", "resume,'f1shaft_d080','db'", "file,'f1shaft_d080','rst'",
 "set,last", "allsel,all", "esel,s,type,,4",
 "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
 "*cfopen,%s/f1_g3_contact,txt" % w,
 "*do,en,mn,mx",
 "*get,n1,ELEM,en,NODENUM,1$*get,n2,ELEM,en,NODENUM,2$*get,n3,ELEM,en,NODENUM,3",
 "*get,x1,node,n1,loc,x$*get,y1,node,n1,loc,y$*get,ux1,node,n1,u,x$*get,uy1,node,n1,u,y",
 "*get,x2,node,n2,loc,x$*get,y2,node,n2,loc,y$*get,ux2,node,n2,u,x$*get,uy2,node,n2,u,y",
 "*get,x3,node,n3,loc,x$*get,y3,node,n3,loc,y$*get,ux3,node,n3,u,x$*get,uy3,node,n3,u,y",
 "*get,stat,ELEM,en,NMISC,19$*get,iseg,ELEM,en,NMISC,23",
 "*get,peneI,ELEM,en,NMISC,5$*get,peneJ,ELEM,en,NMISC,6",
 "*get,igapI,ELEM,en,NMISC,17$*get,ggapI,ELEM,en,NMISC,75$*get,ggapJ,ELEM,en,NMISC,76",
 "*vwrite,en,n1,n2,n3,stat,iseg,x1,y1,ux1,uy1,x2,y2,ux2,uy2,x3,y3,ux3,uy3",
 "(F10.0,3F8.0,2F8.0,12E16.7)",
 "*enddo", "*cfclos"]
# pass A2: solver scalar gap per node
A2 = ["*cfopen,%s/f1_g3_solver,txt" % w,
 "*do,en,mn,mx",
 "*get,peneI,ELEM,en,NMISC,5$*get,peneJ,ELEM,en,NMISC,6",
 "*get,igapI,ELEM,en,NMISC,17$*get,igapJ,ELEM,en,NMISC,18",
 "*get,ggapI,ELEM,en,NMISC,75$*get,ggapJ,ELEM,en,NMISC,76",
 "*get,iseg,ELEM,en,NMISC,23",
 "*vwrite,en,iseg,peneI,peneJ,igapI,igapJ,ggapI,ggapJ",
 "(F10.0,2F8.0,6E16.7)", "*enddo", "*cfclos", "finish"]

# Pass B: target segments referenced by iseg (fixed shaft)
B = ["/batch", "/post1", "resume,'f1shaft_d080','db'", "file,'f1shaft_d080','rst'",
 "set,last", "allsel,all", "esel,s,type,,4",
 "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
 "*cfopen,%s/f1_g3_target,txt" % w,
 "*do,en,mn,mx",
 "*get,iseg,ELEM,en,NMISC,23",
 "*get,t1,ELEM,iseg,NODENUM,1$*get,t2,ELEM,iseg,NODENUM,2",
 "*get,tx1,node,t1,loc,x$*get,ty1,node,t1,loc,y$*get,tux1,node,t1,u,x$*get,tuy1,node,t1,u,y",
 "*get,tx2,node,t2,loc,x$*get,ty2,node,t2,loc,y$*get,tux2,node,t2,u,x$*get,tuy2,node,t2,u,y",
 "*vwrite,en,iseg,t1,t2,tx1,ty1,tux1,tuy1,tx2,ty2,tux2,tuy2",
 "(F10.0,2F8.0,2F8.0,8E16.7)",
 "*enddo", "*cfclos", "finish"]

def run(lines, job, out):
    inp = os.path.join(WORK, job+".inp")
    io.open(inp,"w",encoding="utf-8",newline="\n").write("\n".join(lines)+"\n")
    t0=time.time()
    p=subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,out),
        "-j",job,"-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
    print(job,"rc=",p.returncode,"sec=",round(time.time()-t0,1))

run(A+A2, "f1_g3a", "f1_g3a.out")
run(B, "f1_g3b", "f1_g3b.out")
