# -*- coding: ascii -*-
# PRRSOL dump per LS/component with /com markers; parse in Python.
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1press"

o = ["/batch", "/post1", "resume,'f1press','db'", "file,'f1press','rst'", "*do,ls,1,4",
 "set,ls,0", "allsel,all"]
for tag, comp in (("GLND","N_glnd"), ("REAR","N_rear"), ("SHAF","N_shaf")):
    o += ["/com,===MARKER %s LS===" % tag,
          "cmsel,s,%s,node" % comp, "prrsol", "allsel,all"]
o += ["*enddo", "finish"]

inp = os.path.join(WORK, "f1p_react3.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "f1p_react3.out"),
    "-j", "f1p_react3", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-300:])
