# -*- coding: utf-8 -*-
"""解析 12_ 诊断算例：反力取 OUT 的 prrsol TOTAL VALUES；W1 接触取 w1_elems 转储。"""
import io, os, re, csv, glob

WORK = r"E:\r56_work\12_meshfix"
OUTDIR = r"E:\R56_PTFE_WEAR_ANALYSIS\12_工程参数与网格验证\01_网格收敛诊断"
os.makedirs(OUTDIR, exist_ok=True)

ROW = None
VAL = re.compile(r"VALUE\s+([-\d.E+]+)\s+([-\d.E+]+)")
PIV = re.compile(r"minimum pivot(?: in absolute value)?=\s*([-\d.E+]+) at node\s*(\d+)\s*(\w+)")

def reactions(out_path):
    blocks = []
    if os.path.exists(out_path):
        lines = io.open(out_path, encoding="utf-8", errors="replace").readlines()
        for i, ln in enumerate(lines):
            if "TOTAL VALUES" in ln:
                for j in range(i+1, min(i+4, len(lines))):
                    m = VAL.search(lines[j])
                    if m:
                        blocks.append((float(m.group(1)), float(m.group(2))))
                        break
    glnd = rear = shaft = (0.0, 0.0)
    if len(blocks) >= 3:
        glnd, rear, shaft = blocks[0], blocks[1], blocks[2]
    return glnd, rear, shaft

def w1(w1_path):
    band = []
    if not os.path.exists(w1_path):
        return dict(n_closed=0, pmax=0.0, area=0.0, FN_pA=0.0, FN_cnfx=0.0, zlo=0.0, zhi=0.0)
    for ln in io.open(w1_path, encoding="utf-8", errors="replace"):
        s = ln.split()
        if len(s) < 7: continue
        try:
            d = dict(z=float(s[2]), p=float(s[3]), stat=float(s[4]),
                     A=float(s[5]), cnfx=float(s[6]))
        except ValueError:
            continue
        if d["stat"] >= 2:
            band.append(d)
    n = len(band)
    area = sum(e["A"] for e in band)
    fpa = sum(e["p"] * e["A"] for e in band)
    fcn = sum(abs(e["cnfx"]) for e in band)
    pmax = max((e["p"] for e in band), default=0.0)
    zlo = min((e["z"] for e in band), default=0.0)
    zhi = max((e["z"] for e in band), default=0.0)
    return dict(n_closed=n, pmax=pmax, area=area, FN_pA=fpa, FN_cnfx=fcn, zlo=zlo, zhi=zhi)

def contact_pair(ct_path):
    per = {}
    if not os.path.exists(ct_path): return per
    for ln in io.open(ct_path, encoding="utf-8", errors="replace"):
        s = ln.split()
        if len(s) >= 6:
            try:
                real = int(float(s[1])); stat = float(s[2]); pr = float(s[3])
                d = per.setdefault(real, dict(n=0, closed=0, p=0.0))
                d["n"] += 1
                if stat >= 2:
                    d["closed"] += 1; d["p"] += pr
            except ValueError:
                pass
    return per

rows = []
for w1f in sorted(glob.glob(os.path.join(WORK, "w1_elems_m12_*.txt"))):
    tag = os.path.basename(w1f)[len("w1_elems_"):-len(".txt")]
    outf = os.path.join(WORK, "assumed_%s.out" % tag)
    glnd, rear, shaft = reactions(outf)
    c = w1(w1f)
    ct = contact_pair(os.path.join(WORK, "asm4_contact_%s.txt" % tag))
    ringf = os.path.join(WORK, "asm4_ring_%s.txt" % tag)
    ring = ""
    if os.path.exists(ringf):
        ring = open(ringf, encoding="utf-8").read().strip().replace("\n", " | ")
    err = warn = 0; conv = False; piv = ""
    n_el = n_nd = 0
    if os.path.exists(outf):
        txt = io.open(outf, encoding="utf-8", errors="replace").read()
        conv = "SOLUTION CONVERGED" in txt
        me = re.search(r"NUMBER OF ERROR\s+MESSAGES ENCOUNTERED=\s*(\d+)", txt)
        if me: err = int(me.group(1))
        mw = re.search(r"NUMBER OF WARNING\s+MESSAGES ENCOUNTERED=\s*(\d+)", txt)
        if mw: warn = int(mw.group(1))
        pe = PIV.search(txt)
        if pe: piv = "%s@node%s %s" % (pe.group(1), pe.group(2), pe.group(3))
        me2 = re.search(r"NUMBER OF ELEMENTS\s+=\s*(\d+)", txt)
        if me2: n_el = int(me2.group(1))
        mn2 = re.search(r"NUMBER OF NODES\s+=\s*(\d+)", txt)
        if mn2: n_nd = int(mn2.group(1))
    parts = tag.split("_")
    bc = parts[1]; esize = parts[2][1:]
    rows.append(dict(tag=tag, bc=bc, esize=esize, converged=("yes" if conv else "NO"),
        errors=err, warnings=warn, n_nodes=n_nd, n_elem=n_el,
        n_closed=c["n_closed"], pmax=round(c["pmax"], 4), area=round(c["area"], 3),
        FN_pA=round(c["FN_pA"], 2), FN_cnfx=round(c["FN_cnfx"], 2),
        band_z="%.3f..%.3f" % (c["zlo"], c["zhi"]),
        RFX=round(shaft[0], 2), shaft_FY=round(shaft[1], 2),
        gland_FY=round(glnd[1], 2), rear_FY=round(rear[1], 2),
        axial_res=round(glnd[1] + rear[1], 2),
        w1_closed=ct.get(1, {}).get("closed", ""),
        w2_closed=ct.get(2, {}).get("closed", ""),
        w3_closed=ct.get(3, {}).get("closed", ""),
        min_pivot=piv, ring_disp=ring))

out_csv = os.path.join(OUTDIR, "meshfix_results.csv")
fields = list(rows[0].keys()) if rows else []
with io.open(out_csv, "w", encoding="utf-8-sig", newline="") as fp:
    w = csv.DictWriter(fp, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
for r in rows:
    print("%-34s %-8s e=%-5s conv=%-3s n=%2d pmax=%.3f FNpA=%7.2f RFX=%7.2f glnd=%8.1f bal=%s"
          % (r["tag"], r["bc"], r["esize"], r["converged"], r["n_closed"], r["pmax"],
             r["FN_pA"], r["RFX"], r["gland_FY"], r["axial_res"]))
print("written:", out_csv)
