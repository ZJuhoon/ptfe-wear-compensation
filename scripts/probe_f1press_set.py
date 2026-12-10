# -*- coding: ascii -*-
# Inspect RST load-step/substep list and gland/R3 node UY per result set.
import io, os, subprocess
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1press"
o = ["/batch", "/post1", "resume,'f1press','db'", "file,'f1press','rst'",
 "set,list",
 "*do,ls,1,4", "set,ls,0",
 "*get,uyg,NODE,1537,U,Y", "*get,uxg,NODE,1537,U,X",
 "*get,uy1,NODE,1,U,Y",
 "*cfopen,E:/r56_work/r56_f1press/f1p_setprobe_ls%ls%,txt",
 "*vwrite,ls,uxg,uyg,uy1", "(F6.0,3E16.7)", "*cfclos", "*enddo", "finish"]
inp = os.path.join(WORK, "f1p_setprobe.inp")
io.open(inp,"w",encoding="utf-8",newline="\n").write("\n".join(o)+"\n")
p = subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"f1p_setprobe.out"),
 "-j","f1p_setprobe","-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode)
