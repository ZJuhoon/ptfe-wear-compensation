# -*- coding: ascii -*-
import os, subprocess, time, sys, io
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_audit2"
jobs = [("attr_audit", "attr_audit.inp"), ("rb_post", "post_audit.inp")]
for job, inp in jobs:
    out = os.path.join(WORK, job + ".out")
    args = [ANSYS, "-b", "-i", os.path.join(WORK, inp), "-o", out,
            "-j", job, "-dir", WORK, "-np", "1"]
    t0 = time.time()
    p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
    sec = round(time.time() - t0, 1)
    print(job, "rc=", p.returncode, "sec=", sec, "out_exists=", os.path.exists(out))
    if p.stderr:
        print("stderr tail:", p.stderr[-300:])
print("audit runner done")
