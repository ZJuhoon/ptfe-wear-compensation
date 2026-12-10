# -*- coding: ascii -*-
# R56 baseline runner: solve precheck-passed decks, collect convergence/reactions/contact sums.
import os, json, subprocess, time, re, io, sys, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_base"
only = sys.argv[1:] if len(sys.argv) > 1 else None

man = json.load(io.open(os.path.join(WORK, "precheck_manifest.json"), encoding="utf-8"))
prev = {}
sp = os.path.join(WORK, "run_status.json")
if os.path.exists(sp):
    try:
        for r in json.load(io.open(sp, encoding="utf-8")):
            prev[r["tag"]] = r
    except Exception:
        prev = {}
summary = []
for c in man:
    tag = c["tag"]
    if only and tag not in only:
        summary.append(prev.get(tag, {"tag": tag, "skipped": "filtered"})); continue
    if not c["pass"]:
        summary.append(prev.get(tag, {"tag": tag, "skipped": "precheck blocked"})); continue
    inp = os.path.join(WORK, "rb_%s.inp" % tag)
    out = os.path.join(WORK, "rb_%s.out" % tag.lower())
    args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "rb_%s" % tag.lower(),
            "-dir", WORK, "-np", "1"]
    t0 = time.time()
    try:
        p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
        rc = p.returncode; err = (p.stderr or "")[-200:]
    except Exception as e:
        rc, err = -999, repr(e)
    sec = round(time.time()-t0, 1)
    rec = {"tag": tag, "rc": rc, "sec": sec, "out_exists": os.path.exists(out)}
    if os.path.exists(out):
        txt = io.open(out, encoding="utf-8", errors="replace").read()
        rec["completed"] = "RUN COMPLETED" in txt
        rec["converged"] = ("<<< CONVERGED" in txt) and ("NOT CONVERGED" not in txt.split("<<< CONVERGED")[0][-2000:])
        rec["n_warn"] = len(re.findall(r"\*\*\* WARNING \*\*\*", txt))
        # reaction totals: two prrsol blocks, grab TOTAL VALUES FY
        totals = re.findall(r"TOTAL VALUES\s*\n?\s*VALUE\s+([-\d.E]+)\s+([-\d.E]+)", txt)
        rec["react_fy"] = [float(v) for _, v in totals]
        # per-pair contact txt
        pairs = {}
        for f in glob.glob(os.path.join(WORK, "%s_*.txt" % tag)):
            lab = os.path.basename(f).split("_", 1)[1].rsplit(".", 1)[0]
            v = io.open(f, encoding="utf-8", errors="replace").read().split()
            if len(v) >= 3:
                pairs[lab] = {"pres_sum": float(v[0]), "stat_sum": float(v[1]), "gap_sum": float(v[2])}
        rec["pairs"] = pairs
    else:
        rec["stderr_tail"] = err
    summary.append(rec)
    print(tag, "rc=%s" % rc, "%.1fs" % sec, "completed=%s" % rec.get("completed"),
          "converged=%s" % rec.get("converged"), "reactFY=%s" % rec.get("react_fy"))

with io.open(os.path.join(WORK, "run_status.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=1, ensure_ascii=False)
print("runner done")
