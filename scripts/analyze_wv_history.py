# -*- coding: utf-8 -*-
# T5a: substep-history Archard integration vs ANSYS cumulative wear (single-step model).
import io, os, csv, math

WORK = r"E:\r56_work\wear_validate"
K_S = 1.0e-3          # mm^3/(N*m)
SLIP_TOTAL_MM = 50.0

rows = []
with io.open(os.path.join(WORK, "wv_history.txt"), encoding="utf-8") as f:
    for line in f:
        v = line.split()
        if len(v) >= 11:
            rows.append([float(x) for x in v])

# group by substep
subs = {}
for r in rows:
    is_, en, stat, pres, carea, cnfx, slide, wxI, wyI, wxJ, wyJ = r
    subs.setdefault(int(is_), []).append(r)

history = []
for is_ in sorted(subs):
    es = subs[is_]
    closed = [e for e in es if int(e[2]) == 2]
    src = closed if closed else es
    p_avg = sum(e[3] for e in src)/len(src)
    F_N = -sum(e[5] for e in src)
    A = sum(e[4] for e in src)
    slip = sum(abs(e[6]) for e in src)/len(src)
    dh_wx = sum((abs(e[7])+abs(e[9]))/2 for e in src)/len(src)
    history.append(dict(ls=is_, p=p_avg, F=F_N, A=A, slip=slip, dh=dh_wx))

# incremental Archard integration (aggregate, unit thickness)
dh_integ = 0.0
V_integ = 0.0
prev_slip = 0.0
for h in history:
    ds_mm = max(0.0, h["slip"] - prev_slip)
    ds_m = ds_mm/1000.0
    dh_integ += K_S*h["p"]*ds_m
    V_integ += K_S*h["F"]*ds_m
    prev_slip = h["slip"]

last = history[-1]
dh_naive = K_S*last["p"]*(SLIP_TOTAL_MM/1000.0)
V_naive = K_S*last["F"]*(SLIP_TOTAL_MM/1000.0)
dh_ansys = last["dh"]
V_ansys = dh_ansys*last["A"]

print("substeps:", len(history))
print("final p=%.4f MPa  F=%.4f N  A=%.4f mm2  slip=%.3f mm"
      % (last["p"], last["F"], last["A"], last["slip"]))
print("dh ANSYS      = %.6e mm" % dh_ansys)
print("dh integrated = %.6e mm  (ratio ANSYS/integ=%.3f)" % (dh_integ, dh_ansys/dh_integ))
print("dh naive(pf*s)= %.6e mm  (ratio ANSYS/naive=%.3f)" % (dh_naive, dh_ansys/dh_naive))
print("V ANSYS       = %.6e mm3" % V_ansys)
print("V integrated  = %.6e mm3  (ratio=%.3f)" % (V_integ, V_ansys/V_integ))
print("V naive       = %.6e mm3  (ratio=%.3f)" % (V_naive, V_ansys/V_naive))

# write history csv
with io.open(os.path.join(WORK, "wv_history_summary.csv"), "w", encoding="utf-8-sig", newline="") as f:
    c = csv.writer(f)
    c.writerow(["substep", "p_avg_MPa", "F_N_N", "A_mm2", "slip_mm", "dh_ansys_mm"])
    for h in history:
        c.writerow([h["ls"], "%.5f" % h["p"], "%.5f" % h["F"], "%.5f" % h["A"],
                    "%.4f" % h["slip"], "%.6e" % h["dh"]])

with io.open(os.path.join(WORK, "wv_integration_compare.txt"), "w", encoding="utf-8") as f:
    f.write("single-step model substep-history Archard integration\n")
    f.write("k_s=%.4e mm3/(N*m)  slip_total=%.2f m\n\n" % (K_S, SLIP_TOTAL_MM/1000.0))
    f.write("final p_avg=%.4f MPa  F_N=%.4f N  A=%.4f mm2\n\n" % (last["p"], last["F"], last["A"]))
    f.write("depth:\n")
    f.write("  dh ANSYS cumulative      = %.6e mm\n" % dh_ansys)
    f.write("  dh Archard integrated    = %.6e mm  ANSYS/integ=%.3f\n" % (dh_integ, dh_ansys/dh_integ))
    f.write("  dh Archard naive pf*s    = %.6e mm  ANSYS/naive=%.3f\n\n" % (dh_naive, dh_ansys/dh_naive))
    f.write("volume (unit thickness):\n")
    f.write("  V ANSYS                 = %.6e mm3\n" % V_ansys)
    f.write("  V Archard integrated     = %.6e mm3  ANSYS/integ=%.3f\n" % (V_integ, V_ansys/V_integ))
    f.write("  V Archard naive          = %.6e mm3  ANSYS/naive=%.3f\n" % (V_naive, V_ansys/V_naive))
