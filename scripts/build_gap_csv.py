# -*- coding: utf-8 -*-
# Assemble R56_radial_gap_probe.csv: lip UX probes from baseline RST + contact STAT/PRES sums.
import io, os, csv, json, re

PROBE = r"E:\r56_work\r56_probe"
STATUS = r"E:\R56_PTFE_WEAR_ANALYSIS\03_ANSYS工程\R56_baseline\run_status.json"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_gap_probe.csv"

PAIRS = [
 ("R3_inner_shaft", "inner", 11.000, 11.000),
 ("R2_inner_shaft", "inner", 11.000, 11.000),
 ("R1_inner_shaft", "inner", 11.000, 11.000),
 ("R3_outer_housing", "outer", 16.000, 16.000),
 ("R2_outer_housing", "outer", 16.000, 16.000),
 ("R1_outer_housing", "outer", 16.000, 16.000),
]
TAGS = ["D050", "D080", "D120"]

def read_probe(tag, lab, role):
    p = os.path.join(PROBE, "%s_%s_%s.txt" % (tag, lab, role))
    v = io.open(p, encoding="utf-8").read().split()
    if len(v) < 3:
        return 0, None, None
    return int(float(v[0])), float(v[1]), float(v[2])

status = {r["tag"]: r for r in json.load(io.open(STATUS, encoding="utf-8"))}

rows = []
for tag in TAGS:
    st = status.get(tag, {})
    pairs = st.get("pairs", {})
    for lab, side, rr, rt in PAIRS:
        _, rmin, rmax = read_probe(tag, lab, "ring")
        _, tmin, tmax = read_probe(tag, lab, "target")
        if side == "inner":
            g_min = rmin - (tmax or 0.0)
            g_max = rmax - (tmin or 0.0)
        else:
            g_min = (tmax or 0.0) - rmax
            g_max = (tmin or 0.0) - rmin
        pr = pairs.get(lab, {})
        rows.append({
            "case": tag, "pair": lab, "side": side,
            "ring_r0_mm": rr, "target_r0_mm": rt,
            "ring_n_nodes": "", "ring_ux_min_mm": rmin, "ring_ux_max_mm": rmax,
            "target_ux_min_mm": tmin, "target_ux_max_mm": tmax,
            "gap_min_mm": g_min, "gap_max_mm": g_max,
            "gap_mean_approx_mm": (g_min + g_max) / 2.0,
            "contact_stat_sum": pr.get("stat_sum", ""),
            "contact_pres_sum_arith": pr.get("pres_sum", ""),
            "contact_gap_sum": pr.get("gap_sum", ""),
            "note": "target fixed UX=0 by BC; gap>0 open, gap<0 penetration; pres_sum is arithmetic element sum, NOT area-integrated contact force",
        })
    # fill node counts
    for lab, *_ in PAIRS:
        n, _, _ = read_probe(tag, lab, "ring")
        for r in rows:
            if r["case"] == tag and r["pair"] == lab:
                r["ring_n_nodes"] = n

fields = ["case", "pair", "side", "ring_r0_mm", "target_r0_mm", "ring_n_nodes",
          "ring_ux_min_mm", "ring_ux_max_mm", "target_ux_min_mm", "target_ux_max_mm",
          "gap_min_mm", "gap_max_mm", "gap_mean_approx_mm", "contact_stat_sum",
          "contact_pres_sum_arith", "contact_gap_sum", "note"]
with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)

for r in rows:
    print(r["case"], r["pair"], "UXring[%+.5f,%+.5f]" % (r["ring_ux_min_mm"], r["ring_ux_max_mm"]),
          "g[%+.5f,%+.5f]" % (r["gap_min_mm"], r["gap_max_mm"]),
          "STAT", r["contact_stat_sum"], "PRESsum", r["contact_pres_sum_arith"])
print("CSV ->", OUT)
