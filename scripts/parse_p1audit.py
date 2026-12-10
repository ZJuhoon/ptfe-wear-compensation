# -*- coding: utf-8 -*-
# P1: ownership-correct body displacement audit for baseline D080 (two-pass topology).
import io, csv, collections

WB = r"E:\r56_work\r56_p1audit"
DUMP = r"E:\r56_work\r56_passive\passive_dump.txt"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_P1_body_disp_ownership_D080.csv"

meta = {}
for line in io.open(WB + r"\elmeta.txt", encoding="utf-8", errors="ignore"):
    p = line.split()
    if len(p) < 4: continue
    try:
        en = int(float(p[0])); mat = int(float(p[1]))
        cx = float(p[2]); cy = float(p[3])
    except ValueError:
        continue
    meta[en] = (mat, cx, cy)

nodes = {}
for line in io.open(WB + r"\elnodes.txt", encoding="utf-8", errors="ignore"):
    p = line.split()
    if len(p) < 9: continue
    try:
        en = int(float(p[0])); ns = [int(float(p[1+k])) for k in range(8)]
    except ValueError:
        continue
    nodes[en] = ns

elems = {en: (meta[en][0], meta[en][1], meta[en][2], nodes[en])
         for en in meta if en in nodes}
print("solid elements:", len(elems))

def body_of(cx, cy):
    if cx < 11.001: return "shaft_A5"
    if cx > 15.999: return "housing_A6"
    if cy > -3.133: return "gland_A4"
    if cy >= -8.45 - 1e-6: return "ring_R3"
    if cy >= -13.45 - 1e-6: return "ring_R2"
    return "ring_R1"

node_body = collections.defaultdict(set)
body_elems = collections.Counter()
for en, (mat, cx, cy, ns) in elems.items():
    b = body_of(cx, cy)
    body_elems[b] += 1
    for n in ns:
        if n > 0:
            node_body[n].add(b)
print("elements per body:", dict(sorted(body_elems.items())))

disp = {}
for line in io.open(DUMP, encoding="utf-8", errors="ignore"):
    p = line.split()
    if len(p) < 5: continue
    try:
        n = int(float(p[0].rstrip('.')))
        x = float(p[1]); y = float(p[2]); ux = float(p[3]); uy = float(p[4])
    except ValueError:
        continue
    disp[n] = (x, y, ux, uy)

rows = []
summary = collections.defaultdict(list)
shared = 0
for n, (x, y, ux, uy) in sorted(disp.items()):
    bs = node_body.get(n, set())
    if len(bs) > 1: shared += 1
    b = "/".join(sorted(bs)) if bs else "UNMESHED"
    rows.append([b, n, round(x, 4), round(y, 4), ux, uy])
    for one in bs:
        summary[one].append((ux, uy))
    if not bs:
        summary["UNMESHED"].append((ux, uy))

with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["body", "node", "x_mm", "y_mm", "ux_mm", "uy_mm"])
    w.writerows(rows)

print("shared/ambiguous nodes:", shared)
for b in sorted(summary):
    v = summary[b]
    ux = [r[0] for r in v]; uy = [r[1] for r in v]
    drift = [r for r in v if abs(r[1]) > 1.0]
    print("%-12s n=%4d UX[%9.4f,%9.4f] UY[%11.3f,%11.3f] drift>1mm=%d" %
          (b, len(v), min(ux), max(ux), min(uy), max(uy), len(drift)))

for area, tag, fn in ((5, "shaft_A5", "rf_area5_shaft"), (6, "housing_A6", "rf_area6_housing")):
    fx = fy = 0.0; n = 0
    for line in io.open(WB + "\\" + fn + ".txt", encoding="utf-8", errors="ignore"):
        p = line.split()
        if len(p) < 3: continue
        try:
            fx += float(p[1]); fy += float(p[2]); n += 1
        except ValueError:
            pass
    print("RF %s: nodes=%d sumFX=%.4e sumFY=%.4e" % (tag, n, fx, fy))
print("csv ->", OUT)
