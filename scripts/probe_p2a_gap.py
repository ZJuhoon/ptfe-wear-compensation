# -*- coding: utf-8 -*-
# Read-only probe on P2a rst: per radial contact element gap/pressure + node
# displacements; dump band target nodes coords/UX/UY for relative radial gap.
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_p2a"
job = "p2a_d080"
w = WORK.replace("\\", "/")
lines = ["/batch", "/post1", "resume,'%s','db'" % job, "file,'%s','rst'" % job,
         "set,last", "allsel,all",
         "*cfopen,%s/p2a_gap_probe,txt" % w,
         "esel,s,type,,14",
         "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
         "*do,en,mn,mx",
         "*get,stat,ELEM,en,NMISC,19",
         "*get,pres,ELEM,en,SMISC,5",
         "*get,pene,ELEM,en,NMISC,5",
         "*get,igap,ELEM,en,NMISC,17",
         "*get,ggap,ELEM,en,NMISC,75",
         "*get,cnfx,ELEM,en,NMISC,21",
         "*get,n1,ELEM,en,NODENUM,1", "*get,n2,ELEM,en,NODENUM,2",
         "*get,x1,node,n1,loc,x$*get,y1,node,n1,loc,y$*get,u1,node,n1,u,x$*get,v1,node,n1,u,y",
         "*get,x2,node,n2,loc,x$*get,y2,node,n2,loc,y$*get,u2,node,n2,u,x$*get,v2,node,n2,u,y",
         "*vwrite,en,n1,n2,stat,pres,pene,igap,ggap,cnfx,x1,y1,u1,v1,x2,y2,u2,v2",
         "(F10.0,2F8.0,13E16.7)", "*enddo", "*cfclos", "allsel,all",
         "*cfopen,%s/p2a_tgt_nodes,txt" % w,
         "esel,s,type,,15",
         "*get,tmn,ELEM,0,NUM,MIN", "*get,tmx,ELEM,0,NUM,MAX",
         "*do,en,tmn,tmx",
         "*get,n1,ELEM,en,NODENUM,1", "*get,n2,ELEM,en,NODENUM,2",
         "*get,x1,node,n1,loc,x$*get,y1,node,n1,loc,y$*get,u1,node,n1,u,x$*get,v1,node,n1,u,y",
         "*get,x2,node,n2,loc,x$*get,y2,node,n2,loc,y$*get,u2,node,n2,u,x$*get,v2,node,n2,u,y",
         "*vwrite,en,n1,n2,x1,y1,u1,v1,x2,y2,u2,v2",
         "(F10.0,2F8.0,10E16.7)", "*enddo", "*cfclos", "finish"]
inp = os.path.join(WORK, "p2a_gap_probe.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "p2a_gap_probe.out"),
    "-j", "p2a_gap_probe", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-200:])
