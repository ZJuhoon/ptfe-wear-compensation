# -*- coding: utf-8 -*-
import io, csv, os, collections
P=r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_isolid_normal_audit.csv"
rows=list(csv.DictReader(io.open(P,encoding="utf-8-sig")))
out=[]
agg=collections.defaultdict(lambda:[0,0,1e9,-1e9,1e9,-1e9])
for r in rows:
    if r["role"].upper()!="CONTACT": continue
    x1=float(r["xI"]); y1=float(r["yI"]); x2=float(r["xJ"]); y2=float(r["yJ"])
    dx=abs(x2-x1); dy=abs(y2-y1)
    vertical = dx < 1e-6
    k=r["label"]
    a=agg[k]
    a[0]+=1; a[1]+= 1 if vertical else 0
    a[2]=min(a[2],x1,x2); a[3]=max(a[3],x1,x2)
    a[4]=min(a[4],y1,y2); a[5]=max(a[5],y1,y2)
    out.append((k,r["elem"],round(x1,4),round(y1,4),round(x2,4),round(y2,4),"VERT" if vertical else "SLANT"))
OP=r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_radial_contact_edge_shape_audit.csv"
w=csv.writer(io.open(OP,"w",encoding="utf-8-sig",newline=""))
w.writerow(["pair","elem","xI","yI","xJ","yJ","edge_shape"])
w.writerows(out)
for k,a in agg.items():
    print(k, f"n={a[0]} vertical={a[1]} x=[{a[2]:.3f},{a[3]:.3f}] y=[{a[4]:.3f},{a[5]:.3f}]")
