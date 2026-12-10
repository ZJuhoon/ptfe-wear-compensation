# -*- coding: utf-8 -*-
import io, collections, math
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

tgt = [en for en, (et, r, _) in meta.items() if et == 15]
con = [en for en, (et, r, _) in meta.items() if et == 14]
print("target type15:", len(tgt), "contact type14:", len(con))
yb = collections.Counter()
ys = []
for en in tgt:
    x1, y1, x2, y2 = coord[en]
    ym = (y1 + y2) / 2
    ys.append(ym)
    if ym >= -3.45 - 1e-6: yb["above_ring"] += 1
    elif ym >= -8.45 - 1e-6: yb["ring_band"] += 1
    else: yb["below_ring"] += 1
print("target y-band:", dict(yb))
print("target y range:", min(ys), max(ys))
# target x side
xs = [coord[en][0] for en in tgt] + [coord[en][2] for en in tgt]
print("target x range:", min(xs), max(xs))
# isolid distribution
isl = collections.Counter(meta[en][2] for en in tgt)
print("target isolid count:", len(isl), "min/max:", min(isl), max(isl))
# contact band
cy = [(coord[en][1] + coord[en][3]) / 2 for en in con]
print("contact y range:", min(cy), max(cy))
# target nodes in ring band
band_nodes = set()
for en in tgt:
    ym = (coord[en][1] + coord[en][3]) / 2
    if -8.45 - 1e-6 <= ym <= -3.45 + 1e-6:
        band_nodes.update(nodes[en][:2])
print("target segments in ring band:", yb["ring_band"], "nodes:", len(band_nodes))
