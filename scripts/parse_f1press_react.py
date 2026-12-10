# -*- coding: utf-8 -*-
# Parse PRRSOL TOTAL VALUES blocks from f1p_react3.out into reaction CSV.
import io, os, csv, re

WORK = r"E:\r56_work\r56_f1press"
out = os.path.join(WORK, "f1p_react3.out")
lines = io.open(out, encoding="utf-8", errors="replace").read().splitlines()

comps = ["GLND", "REAR", "SHAF"]
blocks = []
cur = None
for ln in lines:
    m = re.search(r"===MARKER (GLND|REAR|SHAF) LS===", ln)
    if m:
        cur = m.group(1); continue
    if cur and "TOTAL VALUES" in ln:
        blocks.append(cur); cur = None

# total values line follows the TOTAL VALUES header
totals = []
for i, ln in enumerate(lines):
    if "TOTAL VALUES" in ln:
        nxt = lines[i+1].split()
        # VALUE FX FY
        fx, fy = float(nxt[1]), float(nxt[2])
        totals.append((fx, fy))

assert len(blocks) == len(totals) == 12, (len(blocks), len(totals))
rows = []
for k, (comp, (fx, fy)) in enumerate(zip(blocks, totals)):
    ls = k // 3 + 1
    rows.append(dict(ls=ls, comp=comp, fx=fx, fy=fy))

fp = os.path.join(WORK, "f1p_reaction_summary.csv")
with io.open(fp, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["ls", "comp", "fx", "fy"])
    w.writeheader(); w.writerows(rows)

for r in rows:
    print("LS%d %-5s FX=%12.4f FY=%12.4f" % (r["ls"], r["comp"], r["fx"], r["fy"]))
print("written", fp)
