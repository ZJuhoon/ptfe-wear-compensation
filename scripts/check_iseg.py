# -*- coding: utf-8 -*-
import io, os, csv
prep = r"E:\r56_work\r56_audit3b\audit3b_prep.txt"
post = r"E:\r56_work\r56_audit3b\audit3b_post.txt"
real = {}
for line in io.open(prep, encoding="utf-8"):
    p = line.split()
    if len(p) < 13: continue
    real[int(float(p[0]))] = int(float(p[2]))
rows = {}
for line in io.open(post, encoding="utf-8"):
    p = line.split()
    if len(p) < 8: continue
    en = int(float(p[0])); rt = real.get(en, -1)
    g = rows.setdefault(rt, dict(n=0, iseg=0, stat=0, pres=0.0, carea=0.0, cnfx=0.0))
    g["n"] += 1
    iseg = float(p[3]); stat = float(p[2]); pres = float(p[4])
    carea = float(p[5]); cnfx = float(p[6])
    if abs(iseg) > 1e-6: g["iseg"] += 1
    if abs(stat) > 1e-6: g["stat"] += 1
    g["pres"] += pres; g["carea"] += carea; g["cnfx"] += cnfx
for rt in sorted(rows):
    g = rows[rt]
    print(f"real{rt}: n={g['n']} iseg_nonzero={g['iseg']} stat_nonzero={g['stat']} "
          f"pres_sum={g['pres']:.3e} carea_sum={g['carea']:.3e} cnfx_sum={g['cnfx']:.3e}")
