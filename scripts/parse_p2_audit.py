# -*- coding: utf-8 -*-
import io, math, collections
WB = r"E:\r56_work\r56_p2a_audit"
meta, nodes, coord = {}, {}, {}
for l in io.open(WB + r"\elmeta.txt", encoding="utf-8", errors="ignore"):
    p = l.split()
    if len(p) < 4: continue
    try:
        en = int(float(p[0])); meta[en] = (int(float(p[1])), int(float(p[2])), int(float(p[3])))
    except ValueError: pass
for l in io.open(WB + r"\elnodes.txt", encoding="utf-8", errors="ignore"):
    p = l.split()
    if len(p) < 4: continue
    try:
        en = int(float(p[0])); nodes[en] = (int(float(p[1])), int(float(p[2])), int(float(p[3])))
    except ValueError: pass
for l in io.open(WB + r"\elcoord.txt", encoding="utf-8", errors="ignore"):
    p = l.split()
    if len(p) < 5: continue
    try:
        en = int(float(p[0])); coord[en] = tuple(float(v) for v in p[1:5])
    except ValueError: pass

by = collections.defaultdict(list)
for en, (et, real, isl) in meta.items():
    if et not in (14, 15): continue
    x1, y1, x2, y2 = coord.get(en, (0, 0, 0, 0))
    tx, ty = x2 - x1, y2 - y1
    L = math.hypot(tx, ty) or 1.0
    nx, ny = ty / L, -tx / L
    role = "CONTACT" if et == 14 else "TARGET"
    by[role].append((en, real, isl, x1, y1, x2, y2, round(nx, 3), round(ny, 3)))

for role in ("CONTACT", "TARGET"):
    print("=== %s n=%d ===" % (role, len(by[role])))
    for r in by[role][:6]:
        print(r)
    nx = [r[7] for r in by[role]]
    print("nx range:", min(nx), max(nx))
