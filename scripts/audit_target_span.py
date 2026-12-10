# -*- coding: utf-8 -*-
import io, os, csv, collections
SRC = r"E:\r56_work\r56_audit3b\audit3b_prep.txt"
OUTDIR = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志"
rows = []
for line in io.open(SRC, encoding="utf-8", errors="ignore"):
    p = line.split()
    if len(p) < 12: continue
    try:
        en=int(float(p[0])); et=int(float(p[1])); real=int(float(p[2])); mat=int(float(p[3]))
        n1=int(float(p[4])); n2=int(float(p[5])); n3=int(float(p[6]))
        x1=float(p[7]); y1=float(p[8]); x2=float(p[9]); y2=float(p[10])
    except ValueError:
        continue
    rows.append(dict(en=en,et=et,real=real,mat=mat,n1=n1,n2=n2,n3=n3,x1=x1,y1=y1,x2=x2,y2=y2))

contact_types={8:"R3_inner",10:"R2_inner",12:"R1_inner",14:"R3_outer",16:"R2_outer",18:"R1_outer"}
target_types={9:"R3_inner",11:"R2_inner",13:"R1_inner",15:"R3_outer",17:"R2_outer",19:"R1_outer"}

def span(rs):
    ys=[r["y1"] for r in rs]+[r["y2"] for r in rs]
    xs=[r["x1"] for r in rs]+[r["x2"] for r in rs]
    return min(ys),max(ys),min(xs),max(xs),len(rs)

by_pair=collections.defaultdict(lambda:{"c":[],"t":[]})
for r in rows:
    if r["et"] in contact_types: by_pair[contact_types[r["et"]]]["c"].append(r)
    elif r["et"] in target_types: by_pair[target_types[r["et"]]]["t"].append(r)

out=io.open(os.path.join(OUTDIR,"R56_radial_target_segment_span_audit.csv"),"w",encoding="utf-8-sig",newline="")
w=csv.writer(out)
w.writerow(["pair","side","n_elem","y_min_mm","y_max_mm","y_span_mm","x_min_mm","x_max_mm","note"])
for k in ["R3_inner","R2_inner","R1_inner","R3_outer","R2_outer","R1_outer"]:
    d=by_pair[k]
    for side,key,exp_x in [("contact","c",11.0 if "inner" in k else 16.0),("target","t",11.0 if "inner" in k else 16.0)]:
        if not d[key]:
            w.writerow([k,side,0,"","","","","","NO ELEMENTS"]); continue
        ymin,ymax,xmin,xmax,n=span(d[key])
        note=""
        if side=="target":
            note=f"target x expected {exp_x:.3f}"
        w.writerow([k,side,n,round(ymin,4),round(ymax,4),round(ymax-ymin,4),round(xmin,4),round(xmax,4),note])
    # coverage check
    if d["c"] and d["t"]:
        cy0,cy1,_,_=span(d["c"])[:4]
        ty0,ty1,_,_=span(d["t"])[:4]
        cov = "COVERED" if ty0<=cy0+1e-6 and ty1>=cy1-1e-6 else f"PARTIAL target[{ty0:.3f},{ty1:.3f}] contact[{cy0:.3f},{cy1:.3f}]"
        w.writerow([k,"coverage","","","","","","",cov])
out.close()
print(io.open(os.path.join(OUTDIR,"R56_radial_target_segment_span_audit.csv"),encoding="utf-8-sig").read())
