# -*- coding: utf-8 -*-
# C3 offline: K-node (underlying PLANE183 interior) side vs contact edge expected outward normal.
import io, csv, collections
PREP = r"E:\r56_work\r56_audit3b\audit3b_prep.txt"
NOD  = r"E:\r56_work\r56_audit3b\gapdump.txt"
OUT  = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志\R56_contact_Knode_side_audit.csv"

nodes={}
for line in io.open(NOD, encoding="utf-8", errors="ignore"):
    p=line.split()
    if len(p)<3: continue
    try:
        n=int(float(p[0])); x=float(p[1]); y=float(p[2])
        nodes[n]=(x,y)
    except ValueError: continue

rows=[]
for line in io.open(PREP, encoding="utf-8", errors="ignore"):
    p=line.split()
    if len(p)<12: continue
    try:
        en=int(float(p[0])); et=int(float(p[1])); real=int(float(p[2]))
        n1=int(float(p[4])); n2=int(float(p[5])); n3=int(float(p[6]))
        x1=float(p[7]); y1=float(p[8]); x2=float(p[9]); y2=float(p[10])
    except ValueError: continue
    if et not in (8,10,12,14,16,18): continue
    rows.append((en,et,real,n1,n2,n3,x1,y1,x2,y2))

labels={4:"R3_inner",5:"R2_inner",6:"R1_inner",7:"R3_outer",8:"R2_outer",9:"R1_outer"}
out_rows=[]
for en,et,real,n1,n2,n3,x1,y1,x2,y2 in rows:
    inner = real in (4,5,6)
    expected_nx = -1.0 if inner else +1.0
    k = nodes.get(n3)
    if k is None:
        out_rows.append([real,labels[real],en,et,n3,"","","K node missing"]); continue
    x3,y3=k
    dx=x2-x1; dy=y2-y1
    cross = dx*(y3-y1) - dy*(x3-x1)
    # NOTE: CONTA172 n3 is the edge midside node (lies on the contact edge, cross~0),
    # NOT the underlying PLANE183 interior node. Interior-side/face-orientation check
    # cannot be derived from this dump; deferred to a solid-element node-order dump.
    out_rows.append([real,labels[real],en,et,n3,round(x3,4),round(y3,4),
                     round(cross,6),"MIDSIDE_ON_EDGE_N/A"])

with io.open(OUT,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["real","label","elem","type","midside_node","midside_x","midside_y","cross_IJK","note"])
    w.writerows(out_rows)

print("contact elements:",len(rows),"; n3=edge midside node, interior-side check N/A")
print("csv ->",OUT)
