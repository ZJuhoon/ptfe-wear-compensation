# -*- coding: utf-8 -*-
# Read-only post1 dump ALL nodes x,y,ux,uy for baseline D050 / D120 rst,
# then per-node geometric radial gap CSV with the audit3b_prep pair/node map.
import io, os, csv, subprocess, time

BASE = r"E:\r56_work\r56_base"
PREP = r"E:\r56_work\r56_audit3b\audit3b_prep.txt"
OUTDIR = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志"
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
CASES = {"D050": "rb_d050", "D120": "rb_d120"}

CONT_T = {8, 10, 12, 14, 16, 18}
TARG_T = {9, 11, 13, 15, 17, 19}
REAL_PAIR = {4: "R3_inner_shaft", 5: "R2_inner_shaft", 6: "R1_inner_shaft",
             7: "R3_outer_housing", 8: "R2_outer_housing", 9: "R1_outer_housing"}

def dump(case, job):
    work = BASE
    inp = os.path.join(work, "gapdump_%s.inp" % case.lower())
    out = os.path.join(work, "gapdump_%s.out" % case.lower())
    txt = os.path.join(work, "gapdump_%s.txt" % case.lower())
    lines = ["/batch", "/post1",
             "resume,'%s','db'" % job,
             "file,'%s','rst'" % job, "set,last", "allsel,all",
             "*get,mn,NODE,0,NUM,MIN", "*get,nn,NODE,0,NUM,MAX",
             "*cfopen,%s/gapdump_%s,txt" % (work.replace("\\", "/"), case.lower()),
             "*do,n,mn,nn", "*if,n,gt,0,then",
             "*get,x,node,n,loc,x", "*get,y,node,n,loc,y",
             "*get,ux,node,n,u,x", "*get,uy,node,n,u,y",
             "*vwrite,n,x,y,ux,uy", "(F10.0,4E16.7)", "*endif", "*enddo",
             "*cfclos", "allsel,all", "finish"]
    io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "gapdump_%s" % case.lower(),
            "-dir", work, "-np", "1"]
    t0 = time.time()
    p = subprocess.run(args, cwd=work, capture_output=True, text=True, timeout=300)
    print(case, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
    if p.stderr:
        print(p.stderr[-200:])
    return txt

def parse(case, dump_path):
    disp = {}
    for line in io.open(dump_path, encoding="utf-8"):
        p = line.split()
        if len(p) < 5:
            continue
        try:
            n = int(float(p[0])); x = float(p[1]); y = float(p[2])
            ux = float(p[3]); uy = float(p[4])
        except ValueError:
            continue
        disp.setdefault(n, (x, y, ux, uy))

    ring_nodes, targ_nodes = {}, {}
    for line in io.open(PREP, encoding="utf-8"):
        p = line.split()
        if len(p) < 13:
            continue
        try:
            en = int(float(p[0])); et = int(float(p[1])); real = int(float(p[2]))
            n1 = int(float(p[4])); n2 = int(float(p[5])); n3 = int(float(p[6]))
            x1 = float(p[7]); y1 = float(p[8]); x2 = float(p[9]); y2 = float(p[10])
        except ValueError:
            continue
        pair = REAL_PAIR.get(real)
        if not pair:
            continue
        bucket = ring_nodes if et in CONT_T else targ_nodes if et in TARG_T else None
        if bucket is None:
            continue
        d = bucket.setdefault(pair, {})
        for n, x, y in [(n1, x1, y1), (n2, x2, y2)]:
            d.setdefault(n, (x, y))

    rows, summary = [], []
    for pair in sorted(ring_nodes):
        side = "inner" if "inner" in pair else "outer"
        rb = ring_nodes[pair]
        tb = targ_nodes.get(pair, {})
        gs = []
        for rn, (rx, ry) in sorted(rb.items()):
            if rn not in disp:
                continue
            _, _, rux, _ = disp[rn]
            cand = [(abs(ty - ry), tn, disp[tn][2]) for tn, (tx, ty) in tb.items() if tn in disp]
            if not cand:
                continue
            cand.sort()
            _, tn, tux = cand[0]
            g = rux - tux if side == "inner" else tux - rux
            gs.append(g)
            rows.append([case, pair, side, rn, tn, round(ry, 4), round(rux, 7),
                         round(tux, 7), round(g, 7),
                         "g>0 open, g<0 interference; geometric radial gap, NOT MAPDL CONT:GAP"])
        if gs:
            summary.append([pair, len(gs), round(min(gs), 7), round(max(gs), 7),
                            round(sum(gs)/len(gs), 7)])

    OUT = os.path.join(OUTDIR, "R56_radial_gap_pernode_%s.csv" % case)
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "pair", "side", "ring_node", "target_node", "y_mm",
                    "ring_ux_mm", "target_ux_mm", "g_geom_mm", "note"])
        w.writerows(rows)
        w.writerow([])
        w.writerow(["pair", "n_paired", "g_min_mm", "g_max_mm", "g_mean_mm"])
        w.writerows(summary)
    print(case, "summary:")
    for s in summary:
        print(" ", s)
    print(" rows:", len(rows), "->", OUT)

for case, job in CASES.items():
    txt = dump(case, job)
    parse(case, txt)
