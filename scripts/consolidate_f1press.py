# -*- coding: utf-8 -*-
# Consolidate F1-P per-LS radial pair stats from f1p_radial_ls*.txt
import io, os, csv, glob, re

WORK = r"E:\r56_work\r56_f1press"
P = {1: 0.0, 2: 0.5, 3: 1.0, 4: 2.0}
rows = []
for ls in (1, 2, 3, 4):
    fp = os.path.join(WORK, "f1p_radial_ls%d.txt" % ls)
    n = 0; stat = {}; pres_max = 0.0; carea = 0.0
    cnfx = 0.0; cnfy = 0.0; ggaps = []; penes = []
    with io.open(fp, encoding="utf-8", errors="replace") as f:
        for line in f:
            v = line.split()
            if len(v) < 10: continue
            en, st, iseg, pres, care, pene, igap, ggap, fx, fy = [float(x) for x in v[:10]]
            n += 1
            stat[int(st)] = stat.get(int(st), 0) + 1
            pres_max = max(pres_max, pres)
            carea += care
            cnfx += fx; cnfy += fy
            ggaps.append(ggap); penes.append(pene)
    rows.append(dict(ls=ls, p_mpa=P[ls], n=n,
        n_open_n=int(stat.get(0,0)), n_open_near=int(stat.get(1,0)),
        n_slide=int(stat.get(2,0)), n_stick=int(stat.get(3,0)),
        pres_max=pres_max, carea_sum=carea, cnfx_sum=cnfx, cnfy_sum=cnfy,
        ggap_min=min(ggaps), ggap_max=max(ggaps),
        pene_min=min(penes), pene_max=max(penes)))

out = os.path.join(WORK, "f1p_radial_summary.csv")
with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

for r in rows:
    print("LS%d p=%.1f n=%d stat=%s pres_max=%.3e carea=%.3f cnfx=%.3e cnfy=%.3e ggap[%.4f,%.4f] mm pene[%.3e,%.3e]" % (
        r["ls"], r["p_mpa"], r["n"],
        " ".join("%s:%d" % (k,v) for k,v in sorted(
            {k:v for k,v in r.items() if k.startswith("n_")}.items())),
        r["pres_max"], r["carea_sum"], r["cnfx_sum"], r["cnfy_sum"],
        r["ggap_min"], r["ggap_max"], r["pene_min"], r["pene_max"]))
print("written", out)
