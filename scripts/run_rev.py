# -*- coding: ascii -*-
import os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_rev"
inp = os.path.join(WORK, "rev_D080.inp")
out = os.path.join(WORK, "rev_d080.out")
args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "rev_d080", "-dir", WORK, "-np", "1"]
t0 = time.time()
p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-300:])
