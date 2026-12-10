# -*- coding: utf-8 -*-
# T5b: compare two-step ANSYS wear against closed-form Archard at held final pressure.
import io, os, glob, csv, sys

WORK = r"E:\r56_work\wear_twostep"
K_S = 1.0e-3
SLIP_M = 0.050
TAGS = ["step10", "step20", "step30"]

def parse(tag):
    f = os.path.join(WORK, "wv2_contact_%s.txt" % tag)
    if not os.path.exists(f): return None
    rows = []
    with io.open(f, encoding="utf-8") as fh:
        for line in fh:
            v = line.split()
            if len(v) >= 11:
                rows.append([float(x) for x in v])
    closed = [r for r in rows if int(r[1]) == 2]
    src = closed or rows
    p = sum(r[2] for r in src)/len(src)
    F = -sum(r[4] for r in src)
    A = sum(r[3] for r in src)
    dh = sum((abs(r[7])+abs(r[9]))/2 for r in src)/len(src)
    V = dh*A
    dh_an = K_S*p*SLIP_M
    V_an = K_S*F*SLIP_M
    return dict(tag=tag, n=len(src), p=p, F=F, A=A, dh=dh, V=V,
                dh_an=dh_an, V_an=V_an, r_dh=dh/dh_an, r_V=V/V_an)

res = [r for r in (parse(t) for t in TAGS) if r]
for r in res:
    print("%s  n=%d  p=%.4f MPa  F=%.4f N  A=%.4f" % (r["tag"], r["n"], r["p"], r["F"], r["A"]))
    print("   dh ANSYS=%.6e  analytic=%.6e  ratio=%.3f" % (r["dh"], r["dh_an"], r["r_dh"]))
    print("   V  ANSYS=%.6e  analytic=%.6e  ratio=%.3f" % (r["V"], r["V_an"], r["r_V"]))

with io.open(os.path.join(WORK, "wv2_compare.txt"), "w", encoding="utf-8") as f:
    f.write("two-load-step validation: LS1 contact zero slip, LS2 slip at held approach\n")
    f.write("k_s=%.4e mm3/(N*m), slip=%.3f m\n\n" % (K_S, SLIP_M))
    for r in res:
        f.write("[%s] closed elements=%d, p_avg=%.4f MPa, F_N=%.4f N, A=%.4f mm2\n"
                % (r["tag"], r["n"], r["p"], r["F"], r["A"]))
        f.write("  dh ANSYS=%.6e mm, dh analytic=%.6e mm, ANSYS/analytic=%.3f\n"
                % (r["dh"], r["dh_an"], r["r_dh"]))
        f.write("  V  ANSYS=%.6e mm3, V  analytic=%.6e mm3, ANSYS/analytic=%.3f\n\n"
                % (r["V"], r["V_an"], r["r_V"]))

with io.open(os.path.join(WORK, "wv2_compare.csv"), "w", encoding="utf-8-sig", newline="") as f:
    c = csv.writer(f)
    c.writerow(["tag", "n_closed", "p_avg_MPa", "F_N_N", "A_mm2", "dh_ansys", "dh_analytic",
                "ratio_dh", "V_ansys", "V_analytic", "ratio_V"])
    for r in res:
        c.writerow([r["tag"], r["n"], "%.4f" % r["p"], "%.4f" % r["F"], "%.4f" % r["A"],
                    "%.6e" % r["dh"], "%.6e" % r["dh_an"], "%.3f" % r["r_dh"],
                    "%.6e" % r["V"], "%.6e" % r["V_an"], "%.3f" % r["r_V"]])
