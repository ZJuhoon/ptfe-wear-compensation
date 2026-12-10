# -*- coding: utf-8 -*-
import os, subprocess, time, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_passive"
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", os.path.join(WORK, "passive_dump.inp"),
  "-o", os.path.join(WORK, "passive_dump.out"), "-j", "passive_dump", "-dir", WORK, "-np", "1"],
  cwd=WORK, capture_output=True, text=True, timeout=180)
print("rc=", p.returncode, "sec=", round(time.time() - t0, 1))
print((p.stderr or "")[-300:])
