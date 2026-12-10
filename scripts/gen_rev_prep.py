# -*- coding: ascii -*-
# Prep7-only: dump radial contact + target element node order, baseline vs reversed.
import io, os, subprocess, time
SRC = r"E:\r56_work\r56_base\rb_D080.inp"
WORK = r"E:\r56_work\r56_revprep"
os.makedirs(WORK, exist_ok=True)
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"

lines = io.open(SRC, encoding="utf-8").read().splitlines()
cut = next(i for i, l in enumerate(lines) if l.strip().lower() == "/solu")
prep = lines[:cut]

# baseline prep7 dump
base = prep + ["esel,s,type,,8$elist,all,,1", "allsel,all", "finish"]
io.open(os.path.join(WORK, "base_prep.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(base) + "\n")

bc = next(i for i, l in enumerate(lines) if "ux,0" in l.replace(" ", ""))
rt = [8, 10, 12, 14, 16, 18]
sel = "esel,s,type,,%d" % rt[0]
for t in rt[1:]:
    sel += "$esel,a,type,,%d" % t
reve = [sel + "$esurf,,reverse", "allsel,all"]
rev = lines[:bc] + reve + lines[bc:cut]
rev += ["esel,s,type,,8$elist,all,,1", "allsel,all", "finish"]
io.open(os.path.join(WORK, "rev_prep.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(rev) + "\n")

for tag in ["base", "rev"]:
    inp = os.path.join(WORK, tag + "_prep.inp")
    out = os.path.join(WORK, tag + "_prep.out")
    args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", tag + "_prep", "-dir", WORK, "-np", "1"]
    t0 = time.time()
    p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
    print(tag, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
