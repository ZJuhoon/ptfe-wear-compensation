# -*- coding: utf-8 -*-
# Read-only post1 dump: ALL nodes x,y,ux,uy (D080 baseline rst); Python filters r=11/16.
import io, os, subprocess, time

WORK = r"E:\r56_work\r56_audit3b"
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
inp = os.path.join(WORK, "gapdump.inp")

lines = ["/batch", "/post1",
         "resume,'%s/audit3b.db'" % WORK.replace("\\", "/"),
         "file,'audit3b',rst", "set,last", "allsel,all",
         "*get,mn,NODE,0,NUM,MIN", "*get,nn,NODE,0,NUM,MAX",
         "*cfopen,%s/gapdump,txt" % WORK.replace("\\", "/"),
         "*do,n,mn,nn",
         "*if,n,gt,0,then",
         "*get,x,node,n,loc,x", "*get,y,node,n,loc,y",
         "*get,ux,node,n,u,x", "*get,uy,node,n,u,y",
         "*vwrite,n,x,y,ux,uy", "(F10.0,4E16.7)", "*endif", "*enddo",
         "*cfclos", "allsel,all", "finish"]
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

args = [ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "gapdump.out"),
        "-j", "gapdump", "-dir", WORK, "-np", "1"]
t0 = time.time()
p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr:
    print(p.stderr[-300:])
