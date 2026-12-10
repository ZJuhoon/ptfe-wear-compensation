# -*- coding: utf-8 -*-
import io, collections
WB = r"E:\r56_work\r56_f1shaft"
meta = {}
for l in io.open(WB + r"\f1_meta.txt", encoding="utf-8", errors="ignore"):
    p = l.split()
    if len(p) < 10: continue
    try:
        en=int(float(p[0])); et=int(float(p[1])); real=int(float(p[2])); isl=int(float(p[3]))
        n1=int(float(p[4])); n2=int(float(p[5]))
        x1,y1,x2,y2=[float(v) for v in p[6:10]]
        if et==0: continue
        meta[en]=(et,real,isl,n1,n2,x1,y1,x2,y2)
    except ValueError: pass

t5=[(en,v) for en,v in meta.items() if v[0]==5]
pairs=collections.defaultdict(list)
for en,v in t5:
    pairs[tuple(sorted((v[3],v[4])))] .append(en)
print("type5 total", len(t5))
for k,ens in pairs.items():
    v=meta[ens[0]]
    tag="DUP x%d"%len(ens) if len(ens)>1 else ""
    print("pair",k,"n=",len(ens),"isl",v[2],"coord",round(v[5],3),round(v[6],3),round(v[7],3),round(v[8],3),tag,ens)
