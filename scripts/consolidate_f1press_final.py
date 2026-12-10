# -*- coding: utf-8 -*-
# Merge F1-P radial per-LS stats + reaction totals into one case summary CSV.
import io, os, csv

WORK = r"E:\r56_work\r56_f1press"
P = {1: 0.0, 2: 0.5, 3: 1.0, 4: 2.0}

# reactions
react = {}
with io.open(os.path.join(WORK, "f1p_reaction_summary.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        react.setdefault(int(r["ls"]), {})[r["comp"]] = (float(r["fx"]), float(r["fy"]))

rows = []
for ls in (1, 2, 3, 4):
    fp = os.path.join(WORK, "f1p_radial_ls%d.txt" % ls)
    n = 0; stat = {}; pres_max = 0.0; carea = 0.0; cnfx = 0.0; cnfy = 0.0
    ggaps = []; elems = []
    with io.open(fp, encoding="utf-8", errors="replace") as f:
        for line in f:
            v = line.split()
            if len(v) < 10: continue
            en, st, iseg, pres, care, pene, igap, ggap, fx, fy = [float(x) for x in v[:10]]
            n += 1; stat[int(st)] = stat.get(int(st), 0) + 1
            pres_max = max(pres_max, pres); carea += care; cnfx += fx; cnfy += fy
            ggaps.append(ggap)
            if int(st) in (2, 3): elems.append(int(en))
    g = react[ls]
    rows.append(dict(
        ls=ls, p_mpa=P[ls], n_elems=n,
        n_open_near=stat.get(1, 0), n_closed=stat.get(2, 0) + stat.get(3, 0),
        contact_elems=";".join(str(e) for e in elems),
        pres_max_MPa=round(pres_max, 4), carea_sum_mm2=round(carea, 4),
        cnfx_sum_N=round(cnfx, 4), cnfy_sum_N=round(cnfy, 4),
        ggap_min_um=round(min(ggaps) * 1000, 3), ggap_max_um=round(max(ggaps) * 1000, 3),
        glnd_FX_N=round(g["GLND"][0], 4), glnd_FY_N=round(g["GLND"][1], 4),
        rear_FX_N=round(g["REAR"][0], 4), rear_FY_N=round(g["REAR"][1], 4),
        shaf_FX_N=round(g["SHAF"][0], 4), shaf_FY_N=round(g["SHAF"][1], 4)))

out = os.path.join(WORK, "f1p_case_summary.csv")
with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

for r in rows:
    print("LS%d p=%.1f open=%d closed=%d elems=%s pres=%.3f carea=%.2f cnfx=%.2f gap[%.2f,%.2f]um glndFY=%.2f rearFY=%.2f shafFX=%.2f" % (
        r["ls"], r["p_mpa"], r["n_open_near"], r["n_closed"], r["contact_elems"] or "-",
        r["pres_max_MPa"], r["carea_sum_mm2"], r["cnfx_sum_N"],
        r["ggap_min_um"], r["ggap_max_um"], r["glnd_FY_N"], r["rear_FY_N"], r["shaf_FX_N"]))
print("written", out)
