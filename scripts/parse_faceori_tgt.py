# -*- coding: utf-8 -*-
import io, os, csv, math

WORK = r"E:\r56_work\r56_faceori"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_target_solid_side_audit.csv"
INNER = {4, 5, 6}  # shaft target: solid interior r < 11

nodes = {}
for line in io.open(os.path.join(WORK, "tgt_nodes.txt"), encoding="utf-8"):
    p = line.split()
    if len(p) < 14: continue
    v = [float(x) for x in p]
    nodes[int(v[0])] = dict(real=int(v[1]), typ=int(v[2]), i=int(v[3]), j=int(v[4]),
        xi=v[5], yi=v[6], xj=v[7], yj=v[8], isl=int(v[9]),
        k1=int(v[10]), k2=int(v[11]), k3=int(v[12]), k4=int(v[13]))

coords = {}
for line in io.open(os.path.join(WORK, "tgt_coord.txt"), encoding="utf-8"):
    p = line.split()
    if len(p) < 10: continue
    v = [float(x) for x in p]
    coords[int(v[0])] = dict(x1=v[2], y1=v[3], x2=v[4], y2=v[5], x3=v[6], y3=v[7], x4=v[8], y4=v[9])

rows = []
for en, d in nodes.items():
    c = coords[en]
    sx = [c["x1"], c["x2"], c["x3"], c["x4"]]
    sy = [c["y1"], c["y2"], c["y3"], c["y4"]]
    cx = sum(sx) / 4.0; cy = sum(sy) / 4.0
    xi, yi, xj, yj = d["xi"], d["yi"], d["xj"], d["yj"]
    dx = xj - xi; dy = yj - yi
    cross = dx * (cy - yi) - dy * (cx - xi)
    if d["real"] in INNER:
        interior = "shaft_interior_ok" if cx < xi - 1e-6 else "shaft_interior_check"
    else:
        interior = "housing_interior_ok" if cx > xi + 1e-6 else "housing_interior_check"
    rows.append(dict(elem=en, real=d["real"], ttype=d["typ"], isolid=d["isl"],
        node_i=d["i"], node_j=d["j"], xi=round(xi, 4), yi=round(yi, 4),
        xj=round(xj, 4), yj=round(yj, 4), solid_cx=round(cx, 4), solid_cy=round(cy, 4),
        interior_check=interior, cross=round(cross, 5)))

rows.sort(key=lambda r: (r["real"], r["elem"]))
by = {}
for r in rows:
    g = by.setdefault(r["real"], dict(n=0, ok=0))
    g["n"] += 1
    g["ok"] += r["interior_check"].endswith("ok")

with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

for real in sorted(by):
    g = by[real]
    print(f"real{real}: n={g['n']} interior_ok={g['ok']}")
print("CSV ->", OUT)
