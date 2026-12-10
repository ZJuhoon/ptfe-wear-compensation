# -*- coding: ascii -*-
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
lines = ["/batch","/post1","resume,'f1shaft_d080','db'","file,'f1shaft_d080','rst'","set,last",
 "/show,png","/gfile,1400","/title,F1 D080 deformed overlay (wire=undeformed, color=deformed)",
 "/edge,1","pldisp,1","allsel,all","/show,term","finish"]
inp=os.path.join(WORK,"f1_plot.inp")
io.open(inp,"w",encoding="utf-8",newline="\n").write("\n".join(lines)+"\n")
t0=time.time()
p=subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"f1_plot.out"),
 "-j","f1_plot","-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode,"sec=",round(time.time()-t0,1))
print([x for x in os.listdir(WORK) if x.endswith(".png")])
