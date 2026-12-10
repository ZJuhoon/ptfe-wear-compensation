# -*- coding: utf-8 -*-
import io, os, csv, collections
SRC = r"E:\r56_work\r56_c2\audit_c2_post.txt"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_C2_roleswap_radial_audit.csv"
rows=[]
for line in io.open(SRC, encoding="utf-8", errors="ignore"):
    p=line.split()
    if len(p)<9: continue
    try:
        en=int(float(p[0])); typ=int(float(p[1])); real=int(float(p[2]))
        stat=float(p[3]); iseg=float(p[4]); pres=float(p[5])
        carea=float(p[6]); cnfx=float(p[7]); cnfy=float(p[8])
    except ValueError: continue
    rows.append((en,typ,real,stat,iseg,pres,carea,cnfx,cnfy))

# contact types are even 8..18; target odd 9..19
ct=[r for r in rows if r[1] in (8,10,12,14,16,18)]
tt=[r for r in rows if r[1] in (9,11,13,15,17,19)]
print("contact rows:",len(ct),"target rows:",len(tt))
by=collections.defaultdict(list)
for r in ct: by[r[2]].append(r)
with io.open(OUT,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["real","elem","type","stat","iseg","pres_mpa","carea_mm2","cnfx_N","cnfy_N"])
    for real in sorted(by):
        for r in by[real]:
            w.writerow([real,r[0],r[1],r[3],r[4],r[5],r[6],r[7],r[8]])
        nz=[r for r in by[real] if abs(r[3])>1e-20 or abs(r[5])>1e-20]
        ps=sum(abs(r[7]) for r in by[real])
        print("real",real,"n=",len(by[real]),"nonzero stat/pres:",len(nz),"sum|CNFX|=%.3e"%ps)
print("csv ->",OUT)
