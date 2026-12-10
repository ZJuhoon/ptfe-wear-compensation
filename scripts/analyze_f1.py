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

print("elements:", len(meta))
print("by type/real:", collections.Counter((v[0],v[1]) for v in meta.values()))

for tp,label in ((2,"contact real1"),(3,"target real1"),(4,"contact real4"),(5,"target real4")):
    rows=[(en,v) for en,v in meta.items() if v[0]==tp]
    print("\n== type%d %s n=%d ==" % (tp,label,len(rows)))
    pairs=collections.Counter(tuple(sorted((v[3],v[4]))) for _,v in rows)
    dup={k:c for k,c in pairs.items() if c>1}
    print("unique pairs:",len(pairs),"dups:",dup)
    for en,v in sorted(rows)[:25]:
        print("  en",en,"real",v[1],"isl",v[2],"nodes",v[3],v[4],
              "coord",round(v[5],3),round(v[6],3),round(v[7],3),round(v[8],3))
