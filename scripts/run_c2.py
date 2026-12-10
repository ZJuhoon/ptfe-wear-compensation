# -*- coding: utf-8 -*-
import os, subprocess, time, re, json, io, glob, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_c2"
inp = os.path.join(WORK, "c2_d080.inp")
out = os.path.join(WORK, "c2_d080.out")

# guard: checked manually before launch (no MAPDL/python solver alive)
t0 = time.time()
args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "c2_d080", "-dir", WORK, "-np", "1"]
try:
    p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
    rc = p.returncode; err = (p.stderr or "")[-300:]
except Exception as e:
    rc, err = -999, repr(e)
sec = round(time.time()-t0, 1)

rec = {"tag": "C2_D080", "rc": rc, "sec": sec, "out_exists": os.path.exists(out)}
if os.path.exists(out):
    txt = io.open(out, encoding="utf-8", errors="replace").read()
    rec["completed"] = "RUN COMPLETED" in txt
    rec["converged"] = ("<<< CONVERGED" in txt) and ("NOT CONVERGED" not in txt.split("<<< CONVERGED")[0][-2000:])
    rec["n_warn"] = len(re.findall(r"\*\*\* WARNING \*\*\*", txt))
    rec["n_err"] = len(re.findall(r"\*\*\* ERROR \*\*\*", txt))
    totals = re.findall(r"TOTAL VALUES\s*\n?\s*VALUE\s+([-\d.E]+)\s+([-\d.E]+)", txt)
    rec["react_fy"] = [float(v) for _, v in totals]
    pairs = {}
    for f in glob.glob(os.path.join(WORK, "c2_D080_*.txt")):
        lab = os.path.basename(f).split("_", 1)[1].rsplit(".", 1)[0]
        v = io.open(f, encoding="utf-8", errors="replace").read().split()
        if len(v) >= 3:
            pairs[lab] = {"pres_sum": float(v[0]), "stat_sum": float(v[1]), "gap_sum": float(v[2])}
    rec["pairs"] = pairs
    # pivot / rigid body warnings
    rec["pivot_warn"] = len(re.findall(r"pivot|small pivot", txt, re.I))
else:
    rec["stderr_tail"] = err

json.dump(rec, io.open(os.path.join(WORK, "run_status.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)
print(json.dumps(rec, indent=1, ensure_ascii=False))
