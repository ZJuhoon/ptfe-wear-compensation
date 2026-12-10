# -*- coding: utf-8 -*-
# Build R56 radial contact attribute audit CSV and normal/node-order audit CSV
# from MAPDL attr_audit.out (elist/nlist/CNCHECK detail+summary). No solve here.
import io, os, re, csv

OUT = r"E:\r56_work\r56_audit2"
SRC = os.path.join(OUT, "attr_audit.out")
lines = io.open(SRC, encoding="utf-8", errors="replace").read().splitlines()

# ---------- parse nlist ----------
nodes = {}
for ln in lines:
    m = re.match(r"\s*(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", ln)
    if m and "THXY" not in ln:
        n = int(m.group(1))
        # nlist rows: NODE X Y Z THXY THYZ THZX
        try:
            x, y = float(m.group(2)), float(m.group(3))
            if n not in nodes:
                nodes[n] = (x, y)
        except ValueError:
            pass

# ---------- parse elist ----------
# elem mat type real esys sec [PARA] n1 n2 n3
el = {}
row_re = re.compile(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s+\d+\s+(?:PARA\s+)?(\d+)\s+(\d+)(?:\s+(\d+))?")
for ln in lines:
    m = row_re.match(ln)
    if m:
        elem, mat, typ, real = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        ns = [int(g) for g in m.group(5, 6, 7) if g]
        el[elem] = {"mat": mat, "type": typ, "real": real, "nodes": ns}

# ---------- pair map ----------
# real: (label, side, ctype, ttype, contact_geom, target_geom, expected contact order, expected target order)
PAIRS = {
 1: ("gland_R3_frontV", "axial_V", 2, 3, "gland V face r11.20-15.80 z-3.133..-1.40", "R3 front V", "n/a", "n/a"),
 2: ("R3_rearV_R2_frontV", "axial_V", 4, 5, "R3 rear V", "R2 front V", "n/a", "n/a"),
 3: ("R2_rearV_R1_frontV", "axial_V", 6, 7, "R2 rear V", "R1 front V", "n/a", "n/a"),
 4: ("R3_inner_shaft", "radial_inner", 8, 9, "R3 inner lip r=11.000 z[-8.45,-3.575]", "shaft target r=11.000", "highY->lowY", "lowY->highY"),
 5: ("R2_inner_shaft", "radial_inner", 10, 11, "R2 inner lip r=11.000 z[-13.45,-8.575]", "shaft target r=11.000", "highY->lowY", "lowY->highY"),
 6: ("R1_inner_shaft", "radial_inner", 12, 13, "R1 inner lip r=11.000 z[-18.45,-13.575]", "shaft target r=11.000", "highY->lowY", "lowY->highY"),
 7: ("R3_outer_housing", "radial_outer", 14, 15, "R3 outer circle r=16.000 z[-8.325,-3.450]", "housing target r=16.000", "lowY->highY", "highY->lowY"),
 8: ("R2_outer_housing", "radial_outer", 16, 17, "R2 outer circle r=16.000 z[-13.325,-8.450]", "housing target r=16.000", "lowY->highY", "highY->lowY"),
 9: ("R1_outer_housing", "radial_outer", 18, 19, "R1 outer circle r=16.000 z[-18.325,-13.450]", "housing target r=16.000", "lowY->highY", "highY->lowY"),
}

# ---------- parse CNCHECK detail per real ----------
detail = {r: {} for r in PAIRS}
cur = None
for ln in lines:
    m = re.search(r"real constant set\s+(\d+)", ln)
    if m and "contact pair" in ln:
        cur = int(m.group(1))
    if cur is None:
        continue
    for key, pat in [("FKN", r"stiffness factor FKN\s+([\d.E+-]+)"),
                     ("FTOLN", r"tolerance factor FTOLN\s+([\d.E+-]+)"),
                     ("MU", r"friction coefficient MU\s+([\d.E+-]+)"),
                     ("PINB_factor", r"pinball region factor PINB\s+([\d.E+-]+)"),
                     ("pinball_mm", r"resulting pinball region\s+([\d.E+-]+)"),
                     ("depth", r"contact pair depth\s+([\d.E+-]+)")]:
        mm = re.search(pat, ln)
        if mm:
            detail[cur][key] = mm.group(1)
    mg = re.search(r"Min\.\s+Initial gap\s+([-\d.E]+)", ln)
    if mg:
        detail[cur]["init_gap"] = mg.group(1)
    mp = re.search(r"Max\.\s+Initial penetration\s+([-\d.E]+)", ln)
    if mp:
        detail[cur]["init_pen"] = mp.group(1)

# summary open/closed
status = {}
for ln in lines:
    m = re.search(r"REAL ID =\s+(\d+)\s+IS INITIALLY (\w+)", ln)
    if m:
        status[int(m.group(1))] = m.group(2)

# ---------- attribute CSV ----------
attr_rows = []
for real, (lab, side, ct, tt, cg, tg, co, to) in PAIRS.items():
    celems = [e for e, d in el.items() if d["type"] == ct]
    telems = [e for e, d in el.items() if d["type"] == tt]
    cmat = el[celems[0]]["mat"] if celems else ""
    tmat = el[telems[0]]["mat"] if telems else ""
    d = detail[real]
    attr_rows.append({
        "pair_id": real, "label": lab, "side": side,
        "contact_type": ct, "target_type": tt,
        "contact_elem_count": len(celems),
        "contact_elem_range": "%d-%d" % (min(celems), max(celems)) if celems else "",
        "target_elem_count": len(telems),
        "target_elem_range": "%d-%d" % (min(telems), max(telems)) if telems else "",
        "real_id": real, "real_id_gt0": "YES" if real > 0 else "NO",
        "real_pair_match": "YES" if celems and telems and el[celems[0]]["real"] == real and el[telems[0]]["real"] == real else "NO",
        "contact_mat": cmat, "target_mat": tmat,
        "mu_contact_mat": d.get("MU", "0.08 (mp,mu,1)"),
        "keyopt_1_18": "all 0 (MAPDL defaults)",
        "FKN": d.get("FKN", "default 1.0"),
        "FTOLN": d.get("FTOLN", "default 0.1"),
        "ICONT": "0 (default)",
        "PINB": "factor " + d.get("PINB_factor", "1.0") + ", region " + d.get("pinball_mm", "auto") + " mm",
        "CNOF": "0 (default)",
        "contact_geometry": cg, "target_geometry": tg,
        "target_association": "correct" if side != "axial_V" else "axial V",
        "cncheck_initial": status.get(real, ""),
        "init_gap_mm": d.get("init_gap", "-"),
        "init_penetration_mm": d.get("init_pen", "-"),
    })

attr_path = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_pair_attribute_audit.csv"
with io.open(attr_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(attr_rows[0].keys()))
    w.writeheader(); w.writerows(attr_rows)
print("attribute CSV ->", attr_path)

# ---------- normal / node-order CSV (radial pairs only) ----------
def order(y_i, y_j):
    if abs(y_i - y_j) < 1e-9:
        return "flat"
    return "lowY->highY" if y_j > y_i else "highY->lowY"

norm_rows = []
for real, (lab, side, ct, tt, cg, tg, co, to) in PAIRS.items():
    if side == "axial_V":
        continue
    for etype, role, exp in [(ct, "CONTACT", co), (tt, "TARGET", to)]:
        for e, d in sorted(el.items()):
            if d["type"] != etype:
                continue
            ns = d["nodes"]
            i, j = ns[0], ns[1]
            xi, yi = nodes.get(i, (None, None))
            xj, yj = nodes.get(j, (None, None))
            od = order(yi, yj) if yi is not None else "?"
            # candidate right-side normal for directed edge I->J
            if yi is not None:
                tx, ty = xj - xi, yj - yi
                L = (tx*tx + ty*ty) ** 0.5 or 1.0
                # right-hand normal (clockwise rotation) = (ty/L, -tx/L)
                nr_x, nr_y = ty / L, -tx / L
                match = "YES" if od == exp else "NO"
            else:
                nr_x = nr_y = None; match = "?"
            norm_rows.append({
                "pair_id": real, "label": lab, "side": side, "role": role,
                "element": e, "type": etype, "real": d["real"], "mat": d["mat"],
                "node_I": i, "x_I": xi, "y_I": yi, "node_J": j, "x_J": xj, "y_J": yj,
                "node_order": od, "expected_order": exp, "order_match": match,
                "right_normal_x": round(nr_x, 4) if nr_x is not None else "",
                "right_normal_y": round(nr_y, 4) if nr_y is not None else "",
                "target_side": "-X shaft" if side == "radial_inner" else "+X housing",
            })

norm_path = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_normal_audit.csv"
with io.open(norm_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(norm_rows[0].keys()))
    w.writeheader(); w.writerows(norm_rows)
print("normal CSV ->", norm_path, "rows=", len(norm_rows))

# summary print
for r in attr_rows:
    print(r["pair_id"], r["label"], r["side"], "C", r["contact_type"], "T", r["target_type"],
          "real", r["real_id"], "match", r["real_pair_match"], r["cncheck_initial"],
          "gap", r["init_gap_mm"], "pen", r["init_penetration_mm"])
