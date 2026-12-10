# -*- coding: utf-8 -*-
import io, csv, collections
SRC = r"E:\r56_work\r56_passive\passive_dump.txt"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_baseline_passive_body_disp_rst.csv"
shaft, housing = [], []
for line in io.open(SRC, encoding="utf-8", errors="ignore"):
    p = line.split()
    if len(p) < 5: continue
    try:
        n = int(float(p[0])); x = float(p[1]); y = float(p[2])
        ux = float(p[3]); uy = float(p[4])
    except ValueError: continue
    if 10.79 < x < 11.01: shaft.append((n, x, y, ux, uy))
    elif 15.99 < x < 16.21: housing.append((n, x, y, ux, uy))

def rep(rows, label):
    uy = [r[4] for r in rows]; ux = [r[3] for r in rows]
    drift = [r for r in rows if abs(r[4]) > 1.0]
    print(label, "n=", len(rows), "UX[%.4f,%.4f]" % (min(ux), max(ux)),
          "UY[%.3f,%.3f]" % (min(uy), max(uy)), "drift>1mm:", len(drift))

rep(shaft, "shaft(area5)")
rep(housing, "housing(area6)")

with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["body", "node", "x_mm", "y_mm", "ux_mm", "uy_mm"])
    for r in shaft: w.writerow(["shaft", *r])
    for r in housing: w.writerow(["housing", *r])
print("csv ->", OUT)
