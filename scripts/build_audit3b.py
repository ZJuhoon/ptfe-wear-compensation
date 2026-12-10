# -*- coding: utf-8 -*-
# Join ISOLID ownership, geometric right-normal, and post1 contact results.
import io, os, csv, math

PREP = r"E:\r56_work\r56_audit3b\audit3b_prep.txt"
POST = r"E:\r56_work\r56_audit3b\audit3b_post.txt"
SOL = r"E:\r56_work\r56_solmat\solmat.txt"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_isolid_normal_audit.csv"

sol = {}
for l in io.open(SOL, encoding="utf-8", errors="replace"):
    if not l.strip(): continue
    en, mat, sx, sy = [float(v) for v in l.split()]
    sol[int(en)] = (int(mat), sx, sy)

post = {}
for l in io.open(POST, encoding="utf-8", errors="replace"):
    if not l.strip(): continue
    en, ptyp, stat, iseg, pres, carea, cnfx, cnfy = [float(v) for v in l.split()]
    post[int(en)] = dict(stat=stat, iseg=iseg, pres=pres, carea=carea,
                         cnfx=cnfx, cnfy=cnfy)

# type -> (pair real, label, role, expected normal nx,ny)
TYP = {
    8:  (4, "R3_inner_shaft",  "CONTACT", -1.0, 0.0),
    10: (5, "R2_inner_shaft",  "CONTACT", -1.0, 0.0),
    12: (6, "R1_inner_shaft",  "CONTACT", -1.0, 0.0),
    14: (7, "R3_outer_housing","CONTACT",  1.0, 0.0),
    16: (8, "R2_outer_housing","CONTACT",  1.0, 0.0),
    18: (9, "R1_outer_housing","CONTACT",  1.0, 0.0),
    9:  (4, "R3_inner_shaft",  "TARGET",   1.0, 0.0),
    11: (5, "R2_inner_shaft",  "TARGET",   1.0, 0.0),
    13: (6, "R1_inner_shaft",  "TARGET",   1.0, 0.0),
    15: (7, "R3_outer_housing","TARGET",  -1.0, 0.0),
    17: (8, "R2_outer_housing","TARGET",  -1.0, 0.0),
    19: (9, "R1_outer_housing","TARGET",  -1.0, 0.0),
}
# ring y bands for ownership sanity
def ring_band(y):
    if -8.45 - 1e-6 <= y <= -1.45 + 1e-6: return "R3"
    if -13.45 - 1e-6 <= y <= -3.45 + 1e-6: return "R2"
    if -18.45 - 1e-6 <= y <= -8.45 + 1e-6: return "R1"
    return "?"

rows = []
for l in io.open(PREP, encoding="utf-8", errors="replace"):
    if not l.strip(): continue
    en, etyp, real, mat, n1, n2, n3, x1, y1, x2, y2, isl, _ = [float(v) for v in l.split()]
    en, etyp, real, mat = int(en), int(etyp), int(real), int(mat)
    n1, n2, n3, isl = int(n1), int(n2), int(n3), int(isl)
    pr, label, role, enx, eny = TYP[etyp]
    ismat, isx, isy = sol.get(isl, (0, 0.0, 0.0))
    # geometric right normal of I->J edge
    tx, ty = x2 - x1, y2 - y1
    L = math.hypot(tx, ty) or 1.0
    nx, ny = ty / L, -tx / L
    # expected side match: dot(right normal, expected) > 0.5
    match = "YES" if (nx * enx + ny * eny) > 0.5 else "NO"
    band = ring_band((y1 + y2) / 2)
    if role == "CONTACT":
        own = "PTFE_RING" if ismat == 2 else "MISMATCH"
    else:
        own = "STEEL_TARGET" if ismat == 1 else "MISMATCH"
    p = post.get(en, {})
    rows.append([pr, label, role, etyp, real, mat, en, n1, n2, n3,
                 round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4),
                 isl, ismat, band, own,
                 round(nx, 4), round(ny, 4), round(enx, 1), match,
                 p.get("stat", ""), p.get("iseg", ""), p.get("pres", ""),
                 p.get("carea", ""), p.get("cnfx", ""), p.get("cnfy", "")])

header = ["pair_real", "label", "role", "type", "real", "contact_mat", "elem",
          "node_I", "node_J", "node_K", "xI", "yI", "xJ", "yJ",
          "isolid", "isolid_mat", "edge_band", "ownership_check",
          "geom_right_nx", "geom_right_ny", "expected_nx", "normal_order_match",
          "stat", "iseg", "pres", "carea", "cnfx", "cnfy"]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(rows)

# summary
from collections import Counter
own = Counter((r[2], r[17]) for r in rows)
norm = Counter((r[1], r[2], r[21]) for r in rows)
print("rows:", len(rows))
for k, v in own.items(): print("OWN", k, v)
bad = [r for r in rows if r[17] == "MISMATCH"]
print("ownership mismatch:", len(bad))
nbad = [r for r in rows if r[21] == "NO"]
print("normal order NO:", len(nbad))
for k, v in norm.items(): print("NORM", k, v)
