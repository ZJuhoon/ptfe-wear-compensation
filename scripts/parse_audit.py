# -*- coding: utf-8 -*-
import io, re, json, math
OUT = r"E:\r56_work\r56_audit\audit.out"
txt = io.open(OUT, encoding="utf-8", errors="replace").read()
lines = txt.splitlines()

nodes = {}
in_n = False
for ln in lines:
    if re.match(r"\s*NODE\s+X\s+Y\s+Z", ln):
        in_n = True; continue
    if in_n:
        m = re.match(r"\s*(\d+)\s+([-\d.E]+)\s+([-\d.E]+)\s+([-\d.E]+)", ln)
        if m:
            nodes[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))
        elif nodes and re.match(r"\s*\S", ln) and not m:
            in_n = False

# elements: TYP -> list of (elem, [nodes])
elems = {}
in_e = False
for ln in lines:
    if "ELEM MAT TYP REL" in ln:
        in_e = True; continue
    if in_e:
        m = re.match(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s+\d+\s+(?:\d+\s+)?(?:PARA\s+)?(.*)", ln)
        if m:
            typ = int(m.group(3))
            ns = [int(x) for x in m.group(5).split() if x.isdigit()]
            elems.setdefault(typ, []).append((int(m.group(1)), ns))
        elif elems and ln.strip() == "":
            continue
        elif elems and not re.match(r"\s*\d+", ln):
            in_e = False

def rng(typ, label):
    rs, zs = [], []
    for _, ns in elems.get(typ, []):
        for n in ns:
            if n in nodes:
                rs.append(nodes[n][0]); zs.append(nodes[n][1])
    if not rs:
        print("%-22s type=%d  NO ELEMENTS" % (label, typ)); return
    print("%-22s type=%d n=%2d  r[%.3f, %.3f]  z[%.3f, %.3f]" % (
        label, typ, len(elems[typ]), min(rs), max(rs), min(zs), max(zs)))

# contact/target type map from deck
rng(3,  "T gland-R3 tgt")
rng(5,  "T R3-R2 tgt")
rng(7,  "T R2-R1 tgt")
rng(9,  "T R3 inner shaft")
rng(11, "T R2 inner shaft")
rng(13, "T R1 inner shaft")
rng(15, "T R3 outer housing")
rng(17, "T R2 outer housing")
rng(19, "T R1 outer housing")
rng(2,  "C gland-R3")
rng(8,  "C R3 inner")
rng(10, "C R2 inner")
rng(12, "C R1 inner")
rng(14, "C R3 outer")
rng(16, "C R2 outer")
rng(18, "C R1 outer")

# sanity: shaft guide block nodes should sit r=11.00; housing r=16.00
allr = sorted(set(round(v[0],3) for v in nodes.values()))
print("\ndistinct r values (sample):", allr[:12], "...", allr[-8:])
json.dump({str(k): v for k, v in nodes.items()},
          io.open(r"E:\r56_work\r56_audit\nodes.json", "w", encoding="utf-8"))
print("elements by type:", {k: len(v) for k, v in sorted(elems.items())})
