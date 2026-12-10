# -*- coding: ascii -*-
# Prep7-only: verify which solid element/material owns radial contact nodes.
import io, os, subprocess, time
SRC = r"E:\r56_work\r56_base\rb_D080.inp"
WORK = r"E:\r56_work\r56_own"
os.makedirs(WORK, exist_ok=True)
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
lines = io.open(SRC, encoding="utf-8").read().splitlines()
cut = next(i for i, l in enumerate(lines) if l.strip().lower() == "/solu")
prep = lines[:cut]
# pick representative radial contact nodes: inner 1911 (22,40), outer pair real7 type14
prep += [
    "nsel,s,node,,22$nlist",
    "esln,s,0$elist,all,,1",
    "allsel,all",
    "finish"]
inp = os.path.join(WORK, "own_prep.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(prep) + "\n")
out = os.path.join(WORK, "own_prep.out")
args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "own_prep", "-dir", WORK, "-np", "1"]
t0 = time.time()
p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
