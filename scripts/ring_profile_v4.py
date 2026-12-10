# -*- coding: utf-8 -*-
"""v4 global meridian vertices: apply assembly ITR translation, write corrected profile CSV."""
import io, re, os, csv, math, sys
from collections import defaultdict, deque
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
STEP = r"E:\R56_PTFE_WEAR_ANALYSIS\01_原始模型备份\R56_backup.STEP"
OUT = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志"
text = io.open(STEP, encoding="utf-8", errors="replace").read()
ent = {}
for m in re.finditer(r"#(\d+)\s*=\s*(.*?);\s*(?=\n#|\nEND)", text, re.S):
    ent[m.group(1)] = m.group(2).strip()
def refs(b): return re.findall(r"#(\d+)", b)
def head(b): return b.split("(")[0].strip()
def _vec(pat,b):
    mm=re.search(pat,b); return tuple(float(x) for x in mm.groups()) if mm else None
place={}
for i,b in ent.items():
    if b.startswith("AXIS2_PLACEMENT_3D"):
        r=refs(b)
        o=_vec(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*\)",ent.get(r[0],"")) if r else None
        place[i]=o
itr={}
for i,b in ent.items():
    if b.startswith("ITEM_DEFINED_TRANSFORMATION"):
        r=refs(b); itr[i]=(r[0],r[1])
edges=defaultdict(list)
for i,b in ent.items():
    if b.startswith("SHAPE_REPRESENTATION_RELATIONSHIP"):
        r=refs(b)
        if len(r)>=2: edges[r[0]].append((r[1],None,i)); edges[r[1]].append((r[0],None,i))
for i,b in ent.items():
    if "REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION" in b:
        rm=re.search(r"REPRESENTATION_RELATIONSHIP\s*\(\s*'[^']*'\s*,\s*'[^']*'\s*,\s*#(\d+)\s*,\s*#(\d+)",b)
        tm=re.search(r"REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION\s*\(\s*#(\d+)",b)
        if rm and tm:
            a,c,it=rm.group(1),rm.group(2),tm.group(1)
            edges[a].append((c,it,i)); edges[c].append((a,it,i))
adv_breps={}
for i,b in ent.items():
    if b.startswith("ADVANCED_BREP_SHAPE_REPRESENTATION"):
        adv_breps[i]=[x for x in refs(b) if ent.get(x,"").startswith("MANIFOLD_SOLID_BREP")]
brep_adv={br:adv for adv,brs in adv_breps.items() for br in brs}
def net_t(adv):
    parent={adv:None}; q=deque([adv])
    while q:
        u=q.popleft()
        for v,it,eid in edges[u]:
            if v not in parent: parent[v]=(u,it,eid); q.append(v)
    far,dmax=adv,0
    for v in parent:
        d,c=0,v
        while parent[c] is not None: c=parent[c][0]; d+=1
        if d>dmax: dmax,far=d,v
    t=[0,0,0]; c=far
    while parent[c] is not None:
        u,it,eid=parent[c]
        if it:
            lp,tp=itr[it]
            for k in range(3): t[k]+=place[lp][k]-place[tp][k]
        c=u
    return tuple(t)
points={}
for i,b in ent.items():
    if b.startswith("CARTESIAN_POINT"):
        mm=re.search(r"\(\s*'[^']*'\s*,\s*\(\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*\)",b)
        if mm: points[i]=tuple(float(x) for x in mm.groups())
ALLOWED={"MANIFOLD_SOLID_BREP","CLOSED_SHELL","ADVANCED_FACE","EDGE_LOOP",
         "FACE_OUTER_BOUND","FACE_BOUND","ORIENTED_EDGE","EDGE_CURVE","VERTEX_POINT"}
def closure(bid):
    seen=set(); fr=[bid]; pts=[]
    for _ in range(10):
        nx=[]
        for e in fr:
            if e in seen: continue
            seen.add(e); b=ent.get(e)
            if b is None: continue
            if e in points: pts.append(points[e]); continue
            if head(b) in ALLOWED:
                for r in refs(b):
                    if r not in seen: nx.append(r)
        fr=nx
        if not fr: break
    return pts

RINGS={"6494":"P4-1 A22-02_1","45196":"P4-2 A22-02_2","44990":"P4-3 A22-02_3",
       "26923":"P5 A22-03","26628":"P5 A22-22"}
rows=[]
profile={}
for bid,lab in RINGS.items():
    adv=brep_adv[bid]; dT=net_t(adv)
    gp=[(p[0]+dT[0],p[1]+dT[1],p[2]+dT[2]) for p in closure(bid)]
    mz=sorted({(round(math.hypot(x[0],x[1]),3),round(x[2],3)) for x in gp})
    profile[lab]=(bid,dT,mz)
    print(f"\n=== {lab} brep {bid} dT={tuple(round(x,4) for x in dT)} ===")
    for r,z in mz: print(f"  r={r:7.3f}  z={z:8.3f}")
    for idx,(r,z) in enumerate(mz,1):
        rows.append([lab,bid,idx,r,z,"全局坐标(已施加装配变换)"])
with io.open(os.path.join(OUT,"r56_ring_profiles.csv"),"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["part","brep","vertex","r_mm","z_mm","note"]); w.writerows(rows)
print("\nrewrote r56_ring_profiles.csv with global coords")
