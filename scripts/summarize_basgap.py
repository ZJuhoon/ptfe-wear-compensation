# -*- coding: utf-8 -*-
import io, os, csv
BASE = r"E:\r56_work\r56_base"
OUTDIR = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志"
LABEL = {4:"R3_inner",5:"R2_inner",6:"R1_inner",7:"R3_outer",8:"R2_outer",9:"R1_outer"}
for case in ["D050","D080","D120"]:
    txt = os.path.join(BASE, "basgap_%s.txt" % case.lower())
    rows = []
    for line in io.open(txt, encoding="utf-8"):
        p = line.split()
        if len(p) < 10: continue
        try:
            en=int(float(p[0])); real=int(float(p[1])); stat=float(p[2]); pres=float(p[3])
            carea=float(p[4]); pene=float(p[5]); igap=float(p[6]); ggap=float(p[7])
            cnfx=float(p[8]); cnfy=float(p[9])
        except ValueError: continue
        rows.append((real,stat,pres,carea,pene,igap,ggap,cnfx,cnfy))
    print("==",case,"n=",len(rows))
    by={}
    for r in rows:
        by.setdefault(r[0],[]).append(r)
    for real in sorted(by):
        rs=by[real]
        stats=[x[1] for x in rs]; pres=[x[2] for x in rs]; pene=[x[4] for x in rs]
        igap=[x[5] for x in rs]; ggap=[x[6] for x in rs]; cnfx=[abs(x[7]) for x in rs]
        print("  %s n=%d STAT=%s PRESmax=%.3e PENE[%.3e,%.3e] IGAP[%.3e,%.3e] GGAP[%.3e,%.3e] sum|CNFX|=%.3e" % (
            LABEL[real], len(rs), sorted(set(stats)), max(pres), min(pene), max(pene),
            min(igap), max(igap), min(ggap), max(ggap), sum(cnfx)))
