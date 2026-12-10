# -*- coding: utf-8 -*-
import io, collections
WB = r"E:\r56_work\r56_p2a_audit"
meta, nodes, coord = {}, {}, {}
for l in io.open(WB + r"\elmeta.txt", encoding="utf-8", errors="ignore"):
    p = l.split()
    if len(p) < 4: continue
    try: meta[int(float(p[0]))] = (int(float(p[1])), int(float(p[2])), int(float(p[3])))
    except ValueError: pass
for l in io.open(WB + r"\elnodes.txt", encoding="utf-8", errors="ignore"):
    p = l.split()
    if len(p) < 4: continue
    try: nodes[int(float(p[0]))] = tuple(int(float(x)) for x in p[1:4])
    except ValueError: pass
for l in io.open(WB + r"\elcoord.txt", encoding="utf-8", errors="ignore"):
    p = l.split()
    if len(p) < 5: continue
    try: coord[int(float(p[0]))] = tuple(float(x) for x in p[1:5])
    except ValueError: pass

byisl = collections.defaultdict(list)
for en, (et, r, isl) in meta.items():
    if et == 15: byisl[isl].append(en)
print("targets per isolid:", collections.Counter(len(v) for v in byisl.values()))
for isl, ens in list(byisl.items())[:3]:
    print("isolid", isl, "n=", len(ens))
    for en in ens[:8]:
        print("  ", en, nodes[en], tuple(round(v, 3) for v in coord[en]))
# duplicate node pairs
pairs = collections.Counter()
for en, (et, r, isl) in meta.items():
    if et == 15:
        n = nodes[en]
        pairs[tuple(sorted((n[0], n[1])))] += 1
dup = {k: v for k, v in pairs.items() if v > 1}
print("unique target node pairs:", len(pairs), "duplicated pairs:", len(dup),
      "max repeat:", max(pairs.values()))
