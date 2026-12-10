# -*- coding: utf-8 -*-
"""R56 STEP v4: transform-aware global bbox.
Applies ITEM_DEFINED_TRANSFORMATION along rep chain: global = local + (local.origin - target.origin)
(identity-rotation placements flagged). Whitelist shell closure, no cross-body leakage.
"""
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

def _vec(pat, b):
    mm = re.search(pat, b)
    return tuple(float(x) for x in mm.groups()) if mm else None
place = {}
for i, b in ent.items():
    if b.startswith("AXIS2_PLACEMENT_3D"):
        r = refs(b)
        origin = _vec(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*\)", ent.get(r[0],"")) if r else None
        axis = _vec(r"DIRECTION\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*\)", ent.get(r[1],"")) if len(r)>1 else None
        ref = _vec(r"DIRECTION\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*\)", ent.get(r[2],"")) if len(r)>2 else None
        ident = (axis is not None and abs(axis[2]-1)<1e-6 and ref is not None and abs(ref[0]-1)<1e-6)
        place[i] = {"origin": origin, "axis": axis, "ref": ref, "ident": ident}
itr = {}
for i, b in ent.items():
    if b.startswith("ITEM_DEFINED_TRANSFORMATION"):
        r = refs(b); itr[i] = (r[0], r[1])

# rep graph
edges = defaultdict(list)
for i, b in ent.items():
    if b.startswith("SHAPE_REPRESENTATION_RELATIONSHIP"):
        r = refs(b)
        if len(r) >= 2:
            edges[r[0]].append((r[1], None, i)); edges[r[1]].append((r[0], None, i))
for i, b in ent.items():
    if "REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION" in b:
        rm = re.search(r"REPRESENTATION_RELATIONSHIP\s*\(\s*'[^']*'\s*,\s*'[^']*'\s*,\s*#(\d+)\s*,\s*#(\d+)", b)
        tm = re.search(r"REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION\s*\(\s*#(\d+)", b)
        if rm and tm:
            a, c, it = rm.group(1), rm.group(2), tm.group(1)
            edges[a].append((c, it, i)); edges[c].append((a, it, i))

products, rep_name = {}, {}
for i, b in ent.items():
    if b.startswith("PRODUCT "):
        mm = re.search(r"PRODUCT\s*\(\s*'([^']*)'", b)
        if mm: products[i] = mm.group(1)
    elif b.startswith("SHAPE_REPRESENTATION"):
        mm = re.search(r"SHAPE_REPRESENTATION\s*\(\s*'([^']*)'", b)
        if mm: rep_name[i] = mm.group(1)
pd_prod, pd_pds, pds_rep, rep_pair, adv_breps = {}, {}, {}, {}, {}
for i, b in ent.items():
    if b.startswith("PRODUCT_DEFINITION "):
        r = refs(b)
        if r: pd_prod[i] = r[0]
    elif b.startswith("PRODUCT_DEFINITION_SHAPE "):
        r = refs(b)
        if r: pd_pds.setdefault(r[0], []).append(i)
    elif b.startswith("SHAPE_DEFINITION_REPRESENTATION "):
        r = refs(b)
        if len(r) >= 2: pds_rep[r[0]] = r[1]
    elif b.startswith("SHAPE_REPRESENTATION_RELATIONSHIP "):
        r = refs(b)
        if len(r) >= 2: rep_pair[r[0]] = r[1]; rep_pair[r[1]] = r[0]
    elif b.startswith("ADVANCED_BREP_SHAPE_REPRESENTATION"):
        adv_breps[i] = [x for x in refs(b) if ent.get(x,"").startswith("MANIFOLD_SOLID_BREP")]
brep_adv = {br: adv for adv, brs in adv_breps.items() for br in brs}

def rep_to_product(rep):
    for pds, r in pds_rep.items():
        if r == rep:
            for pd, pdslist in pd_pds.items():
                if pds in pdslist: return products.get(pd_prod.get(pd, ""))
    return None
def brep_product(bid):
    adv = brep_adv.get(bid)
    if not adv: return None
    other = rep_pair.get(adv)
    if other:
        if rep_name.get(other): return rep_name[other]
        p = rep_to_product(other)
        if p: return p
    return rep_to_product(adv)

# net translation from adv rep up to root (identity rotation assumed; flag otherwise)
def net_transform(adv):
    parent = {adv: None}; q = deque([adv])
    while q:
        u = q.popleft()
        for v, it, eid in edges[u]:
            if v not in parent:
                parent[v] = (u, it, eid); q.append(v)
    # farthest = root
    farthest, dmax = adv, 0
    for v in parent:
        d, c = 0, v
        while parent[c] is not None: c = parent[c][0]; d += 1
        if d > dmax: dmax, farthest = d, v
    t = [0.0, 0.0, 0.0]; rot_flag = False
    c = farthest
    while parent[c] is not None:
        u, it, eid = parent[c]
        if it:
            lp, tp = itr[it]
            lo, to = place[lp]["origin"], place[tp]["origin"]
            if not place[lp]["ident"] or not place[tp]["ident"]: rot_flag = True
            for k in range(3): t[k] += lo[k] - to[k]
        c = u
    return tuple(round(x, 4) for x in t), rot_flag

points = {}
for i, b in ent.items():
    if b.startswith("CARTESIAN_POINT"):
        mm = re.search(r"\(\s*'[^']*'\s*,\s*\(\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*,\s*([-\d.E+]+)\s*\)", b)
        if mm: points[i] = tuple(float(x) for x in mm.groups())
ALLOWED = {"MANIFOLD_SOLID_BREP","CLOSED_SHELL","ADVANCED_FACE","EDGE_LOOP",
           "FACE_OUTER_BOUND","FACE_BOUND","ORIENTED_EDGE","EDGE_CURVE","VERTEX_POINT"}
def closure_points(bid):
    seen=set(); frontier=[bid]; pts=[]
    for _ in range(10):
        nxt=[]
        for e in frontier:
            if e in seen: continue
            seen.add(e); b=ent.get(e)
            if b is None: continue
            if e in points: pts.append(points[e]); continue
            if head(b) in ALLOWED:
                for r in refs(b):
                    if r not in seen: nxt.append(r)
        frontier=nxt
        if not frontier: break
    return pts

breps=[i for i,b in ent.items() if b.startswith("MANIFOLD_SOLID_BREP")]
rows=[]
for bid in sorted(breps, key=int):
    adv = brep_adv.get(bid)
    dT, rot = net_transform(adv) if adv else ((0,0,0), False)
    pname = brep_product(bid) or ""
    pts = closure_points(bid)
    if pts:
        gp = [(p[0]+dT[0], p[1]+dT[1], p[2]+dT[2]) for p in pts]
        rs=[math.hypot(x[0],x[1]) for x in gp]; zs=[x[2] for x in gp]
        row={"brep":bid,"product":pname,"npts":len(pts),
             "dTx":dT[0],"dTy":dT[1],"dTz":dT[2],"rot_flag":int(rot),
             "rmin":round(min(rs),3),"rmax":round(max(rs),3),
             "zmin":round(min(zs),3),"zmax":round(max(zs),3)}
    else:
        row={"brep":bid,"product":pname,"npts":0,"dTx":dT[0],"dTy":dT[1],"dTz":dT[2],"rot_flag":int(rot)}
    rows.append(row)

os.makedirs(OUT, exist_ok=True)
cols=["brep","product","npts","dTx","dTy","dTz","rot_flag","rmin","rmax","zmin","zmax"]
with io.open(os.path.join(OUT,"r56_brep_mapping_v4_global.csv"),"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(rows)

print("=== seal cluster global (rmax<20) ===")
for r in rows:
    if r.get("rmax",99)<20:
        print(f"{r['brep']:>6} n={r['npts']:3} dTz={r['dTz']:7.3f} rot={r['rot_flag']} r[{r['rmin']:6.2f},{r['rmax']:6.2f}] z[{r['zmin']:8.2f},{r['zmax']:8.2f}]  {r['product']}")
print("\n=== gland / shaft / housing ===")
for r in rows:
    if re.search(r"MOVING_GLAND|SHAFT|A22-04|A22-23|A22-20|A22-21|A22-01", r["product"]):
        print(f"{r['brep']:>6} n={r['npts']:3} dTz={r['dTz']:7.3f} r[{r.get('rmin',0):6.2f},{r.get('rmax',0):6.2f}] z[{r.get('zmin',0):8.2f},{r.get('zmax',0):8.2f}]  {r['product']}")
rot_bodies=[r["brep"] for r in rows if r["rot_flag"]]
print("\nrot_flag bodies:", rot_bodies)
