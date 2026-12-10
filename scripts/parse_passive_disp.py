# -*- coding: utf-8 -*-
import io, csv, math
SRC = r"E:\r56_work\r56_audit3b\gapdump.txt"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_baseline_passive_body_disp.csv"

shaft, housing = [], []
for line in io.open(SRC, encoding="utf-8", errors="ignore"):
    p = line.split()
    if len(p) < 5: continue
    try:
        n = int(float(p[0])); x = float(p[1]); y = float(p[2])
        ux = float(p[3]); uy = float(p[4])
    except ValueError: continue
    if 10.79 < x < 11.01:
        shaft.append((n, x, y, ux, uy))
    elif 15.99 < x < 16.21:
        housing.append((n, x, y, ux, uy))

def stats(rows, label):
    ux = [r[3] for r in rows]; uy = [r[4] for r in rows]
    print(label, "n=", len(rows),
          "UX[%.4f, %.4f]" % (min(ux), max(ux)),
          "UY[%.4f, %.4f]" % (min(uy), max(uy)))
    return rows

stats(shaft, "shaft(area5)")
stats(housing, "housing(area6)")

with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["body", "node", "x_mm", "y_mm", "ux_mm", "uy_mm"])
    for r in shaft: w.writerow(["shaft", *r])
    for r in housing: w.writerow(["housing", *r])
print("csv ->", OUT)
