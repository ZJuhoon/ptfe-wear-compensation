# -*- coding: utf-8 -*-
# Per-node radial gap D080 baseline.
# Ring-side nodes = CONTA172 (types 8,10,12,14,16,18); target-side = TARGE169 (9,11,13,15,17,19)
# from audit3b_prep.txt; displacements joined from gapdump.txt by node id.
# inner: g = r_ring_inner - r_shaft_outer = ux_ring - ux_target (>0 open, <0 interference)
# outer: g = r_housing_inner - r_ring_outer = ux_target - ux_ring (>0 open, <0 interference)
import io, os, csv

PREP = r"E:\r56_work\r56_audit3b\audit3b_prep.txt"
DUMP = r"E:\r56_work\r56_audit3b\gapdump.txt"
OUTDIR = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志"
OUT = os.path.join(OUTDIR, "R56_radial_gap_pernode_D080.csv")

CONT_T = {8, 10, 12, 14, 16, 18}
TARG_T = {9, 11, 13, 15, 17, 19}
REAL_PAIR = {4: "R3_inner_shaft", 5: "R2_inner_shaft", 6: "R1_inner_shaft",
             7: "R3_outer_housing", 8: "R2_outer_housing", 9: "R1_outer_housing"}

# node -> (x, y, ux, uy)
disp = {}
for line in io.open(DUMP, encoding="utf-8"):
    p = line.split()
    if len(p) < 5:
        continue
    try:
        n = int(float(p[0])); x = float(p[1]); y = float(p[2])
        ux = float(p[3]); uy = float(p[4])
    except ValueError:
        continue
    disp.setdefault(n, (x, y, ux, uy))

ring_nodes = {}   # pair -> {node: (x,y)}
targ_nodes = {}
for line in io.open(PREP, encoding="utf-8"):
    p = line.split()
    if len(p) < 13:
        continue
    try:
        en = int(float(p[0])); et = int(float(p[1])); real = int(float(p[2]))
        n1 = int(float(p[4])); n2 = int(float(p[5])); n3 = int(float(p[6]))
        x1 = float(p[7]); y1 = float(p[8]); x2 = float(p[9]); y2 = float(p[10])
    except ValueError:
        continue
    pair = REAL_PAIR.get(real)
    if not pair:
        continue
    side = "inner" if "inner" in pair else "outer"
    bucket = ring_nodes if et in CONT_T else targ_nodes if et in TARG_T else None
    if bucket is None:
        continue
    d = bucket.setdefault(pair, {})
    for n, x, y in [(n1, x1, y1), (n2, x2, y2)]:
        d.setdefault(n, (x, y))

rows, summary = [], []
for pair in sorted(ring_nodes):
    side = "inner" if "inner" in pair else "outer"
    rb = ring_nodes[pair]
    tb = targ_nodes.get(pair, {})
    gs = []
    for rn, (rx, ry) in sorted(rb.items()):
        if rn not in disp:
            continue
        _, _, rux, _ = disp[rn]
        # nearest target node by y
        cand = [(abs(ty - ry), tn, disp[tn][2]) for tn, (tx, ty) in tb.items() if tn in disp]
        if not cand:
            continue
        cand.sort()
        _, tn, tux = cand[0]
        g = rux - tux if side == "inner" else tux - rux
        gs.append(g)
        rows.append(["D080", pair, side, rn, tn, round(ry, 4), round(rux, 7),
                     round(tux, 7), round(g, 7),
                     "g>0 open, g<0 interference; geometric radial gap, NOT MAPDL CONT:GAP"])
    if gs:
        summary.append([pair, len(gs), round(min(gs), 7), round(max(gs), 7),
                        round(sum(gs)/len(gs), 7)])

os.makedirs(OUTDIR, exist_ok=True)
with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["case", "pair", "side", "ring_node", "target_node", "y_mm",
                "ring_ux_mm", "target_ux_mm", "g_geom_mm", "note"])
    w.writerows(rows)
    w.writerow([])
    w.writerow(["pair", "n_paired", "g_min_mm", "g_max_mm", "g_mean_mm"])
    w.writerows(summary)

for s in summary:
    print(s)
print("rows:", len(rows), "->", OUT)
