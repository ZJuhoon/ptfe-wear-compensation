# -*- coding: ascii -*-
# Generate batch PNG plot decks: inner lip-shaft / outer circle-housing contact edges.
import io, os
BASE = r"E:\r56_work\r56_base\rb_D080.inp"
OUT = r"E:\r56_work\r56_plots"
os.makedirs(OUT, exist_ok=True)
src = io.open(BASE, encoding="utf-8").read().splitlines()
cut = next(i for i, l in enumerate(src) if l.strip().lower() == "/solu")
prep = src[:cut]

def deck(job, title, types):
    t = list(prep)
    t += ["allsel,all", "/show,png", "/gfile,1200", "/title," + title,
          "/pnum,node,1", "/psymb,esys,1"]
    sel = "esel,s,type,,%d" % types[0]
    for ty in types[1:]:
        sel += "$esel,a,type,,%d" % ty
    t += [sel, "eplot", "/show,term", "finish"]
    io.open(os.path.join(OUT, job + ".inp"), "w", encoding="utf-8", newline="\n").write("\n".join(t) + "\n")

deck("plot_in", "R56 inner lip - shaft contact (types 8-13) node order audit", [8, 9, 10, 11, 12, 13])
deck("plot_out", "R56 outer circle - housing contact (types 14-19) node order audit", [14, 15, 16, 17, 18, 19])
print("plot decks:", os.listdir(OUT))
