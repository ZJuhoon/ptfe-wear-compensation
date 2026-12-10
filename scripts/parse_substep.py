# -*- coding: utf-8 -*-
import io, collections
d = collections.defaultdict(list)
for line in io.open(r"E:\r56_work\r56_p1audit\substep_drift.txt", encoding="utf-8", errors="ignore"):
    a = line.split()
    if len(a) < 4: continue
    try:
        isb = int(float(a[0])); area = int(float(a[1])); uy = float(a[3])
    except ValueError:
        continue
    d[(isb, area)].append(uy)
for k in sorted(d):
    v = d[k]
    print("sub %d area %d n=%d UY[%.3f,%.3f]" % (k[0], k[1], len(v), min(v), max(v)))
