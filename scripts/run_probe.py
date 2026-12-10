# -*- coding: ascii -*-
import os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_probe"
for tag in ["D050", "D080", "D120"]:
    job = "probe_" + tag
    inp = os.path.join(WORK, job + ".inp")
    out = os.path.join(WORK, job + ".out")
    args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", job, "-dir", WORK, "-np", "1"]
    t0 = time.time()
    p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
    print(tag, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
    if p.stderr: print(p.stderr[-200:])
print("probe done")
