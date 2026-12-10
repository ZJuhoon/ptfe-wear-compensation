# -*- coding: utf-8 -*-
import io, os, csv, math

WORK = r"E:\r56_work\r56_faceori"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_solid_face_orientation_audit.csv"
INNER = {4, 5, 6}

nodes = {}
for line in io.open(os.path.join(WORK, "faceori_nodes.txt"), encoding="utf-8"):
    p = line.split()
    if len(p) < 17: continue
    v = [float(x) for x in p]
    nodes[int(v[0])] = dict(real=int(v[1]), typ=int(v[2]), i=int(v[3]), j=int(v[4]),
        m=int(v[5]), xi=v[6], yi=v[7], xj=v[8], yj=v[9], xm=v[10], ym=v[11],
        isl=int(v[12]), k1=int(v[13]), k2=int(v[14]), k3=int(v[15]), k4=int(v[16]))

coords = {}
for line in io.open(os.path.join(WORK, "faceori_coord.txt"), encoding="utf-8"):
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
    nLx, nLy = -dy, dx
    nRx, nRy = dy, -dx
    ln = math.hypot(nLx, nLy) or 1.0
    mLx, mLy = nLx / ln, nLy / ln
    mRx, mRy = nRx / ln, nRy / ln
    cross = dx * (cy - yi) - dy * (cx - xi)
    if cross > 0:
        outx, outy, side = mRx, mRy, "right"
    elif cross < 0:
        outx, outy, side = mLx, mLy, "left"
    else:
        outx, outy, side = 0.0, 0.0, "on_edge"
    exp_nx = -1.0 if d["real"] in INNER else 1.0
    align = "YES" if abs(outx - exp_nx) < 0.1 else "NO"
    interior = "inner_ok" if (d["real"] in INNER and cx > xi + 1e-6) else (
        "outer_ok" if (d["real"] not in INNER and cx < xi - 1e-6) else "interior_check")
    rows.append(dict(elem=en, real=d["real"], ctype=d["typ"], isolid=d["isl"],
        node_i=d["i"], node_j=d["j"], node_m=d["m"],
        xi=round(xi, 4), yi=round(yi, 4), xj=round(xj, 4), yj=round(yj, 4),
        solid_cx=round(cx, 4), solid_cy=round(cy, 4), edge_side=side,
        out_nx=round(outx, 4), out_ny=round(outy, 4), exp_nx=int(exp_nx),
        normal_match=align, interior_check=interior, cross=round(cross, 5)))

rows.sort(key=lambda r: (r["real"], r["elem"]))
by = {}
for r in rows:
    g = by.setdefault(r["real"], dict(n=0, match=0, interior_ok=0))
    g["n"] += 1
    g["match"] += r["normal_match"] == "YES"
    g["interior_ok"] += r["interior_check"].endswith("ok")

with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

for real in sorted(by):
    g = by[real]
    print(f"real{real}: n={g['n']} normal_match={g['match']} interior_ok={g['interior_ok']}")
print("CSV ->", OUT)
