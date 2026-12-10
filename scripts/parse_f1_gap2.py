# -*- coding: utf-8 -*-
import io, collections
WB = r"E:\r56_work\r56_f1shaft"
# target segments type5 real4 from meta
tgt = {}
for l in io.open(WB+r"\f1_meta.txt", encoding="utf-8", errors="ignore"):
    p=l.split()
    if len(p)<10: continue
    try:
        en=int(float(p[0])); et=int(float(p[1])); real=int(float(p[2]))
        if et!=5 or real!=4: continue
        n1,n2=int(float(p[4])),int(float(p[5]))
        x1,y1,x2,y2=[float(v) for v in p[6:10]]
        ym=(y1+y2)/2
        tgt[en]=(n1,n2,x1,y1,x2,y2,ym)
    except ValueError: pass

rows=[l.split() for l in io.open(WB+r"\f1_inner_nodes.txt",encoding="utf-8",errors="ignore") if l.strip()]
print("contact elements:",len(rows),"target segments:",len(tgt))
print("%5s %4s %7s %7s %7s | %7s %7s | %7s %7s" %
      ("en","stat","g0I_um","gI_um","gJ_um","ux1_um","ux2_um","tx1","ty1"))
g0=[]; gD=[]
for r in rows:
    f=[float(v) for v in r]
    en=int(f[0]); n1,n2=int(f[1]),int(f[2])
    x1,y1,u1,v1,x2,y2,u2,v2=f[3:11]
    ym=(y1+y2)/2
    # nearest target by y midpoint
    te=min(tgt, key=lambda e: abs(tgt[e][6]-ym))
    tn1,tn2,tx1,ty1,tx2,ty2,tym=tgt[te]
    g0I=x1-tx1; g0J=x2-tx2
    gI=(x1+u1)-tx1; gJ=(x2+u2)-tx2
    g0 += [g0I,g0J]; gD += [gI,gJ]
    print("%5d %4.0f %7.3f %7.3f %7.3f | %7.3f %7.3f | %7.3f %7.3f" %
          (en,1,g0I*1000,gI*1000,gJ*1000,u1*1000,u2*1000,tx1,ty1))
print("\ncoord-derived gap um: initial min/max %.3f / %.3f ; deformed min/max %.3f / %.3f" %
      (min(g0)*1000,max(g0)*1000,min(gD)*1000,max(gD)*1000))
print("positive = opening (lip at larger r, away from shaft); negative = penetration")
