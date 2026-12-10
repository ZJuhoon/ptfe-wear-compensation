# -*- coding: ascii -*-
# Radial lip displacement probe decks: read existing baseline .RST (no new solve).
import io, os
BASE = r"E:\r56_work\r56_base"
OUT = r"E:\r56_work\r56_probe"
os.makedirs(OUT, exist_ok=True)

TAGS = ["D050", "D080", "D120"]
# label: (contact type, target type, side, r_ring, r_target)
PAIRS = [
 ("R3_inner_shaft", 8, 9, "inner", 11.000, 11.000),
 ("R2_inner_shaft", 10, 11, "inner", 11.000, 11.000),
 ("R1_inner_shaft", 12, 13, "inner", 11.000, 11.000),
 ("R3_outer_housing", 14, 15, "outer", 16.000, 16.000),
 ("R2_outer_housing", 16, 17, "outer", 16.000, 16.000),
 ("R1_outer_housing", 18, 19, "outer", 16.000, 16.000),
]

for tag in TAGS:
    src = io.open(os.path.join(BASE, "rb_%s.inp" % tag), encoding="utf-8").read().splitlines()
    cut = next(i for i, l in enumerate(src) if l.strip().lower() == "/solu")
    prep = src[:cut]
    low = tag.lower()
    t = list(prep)
    t += ["allsel,all", "/post1",
          "FILE,'E:/r56_work/r56_base/rb_%s',RST" % low,
          "set,last"]
    for lab, ct, tt, side, rr, rt in PAIRS:
        for role, et in [("ring", ct), ("target", tt)]:
            t += [
                "allsel,all",
                "esel,s,type,,%d" % et,
                "nsle,s,1",
                "*GET,nn,NODE,0,COUNT",
                "nsort,ux,,1",
                "*GET,uxmin,SORT,0,MIN",
                "*GET,uxmax,SORT,0,MAX",
                "*CFOPEN,E:/r56_work/r56_probe/%s_%s_%s,txt" % (tag, lab, role),
                "*VWRITE,nn,uxmin,uxmax",
                "(F8.0,2E16.8)",
                "*CFCLOS",
            ]
    t += ["allsel,all", "finish"]
    io.open(os.path.join(OUT, "probe_%s.inp" % tag), "w", encoding="utf-8", newline="\n").write("\n".join(t) + "\n")
print("probe decks:", os.listdir(OUT))
