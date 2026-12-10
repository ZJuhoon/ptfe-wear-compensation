# -*- coding: ascii -*-
# Single-factor diagnostic copy: reverse radial contact element normals only.
# Independent copy; baseline rb_D080.inp untouched. D080 preload only.
import io, os
SRC = r"E:\r56_work\r56_base\rb_D080.inp"
OUT = r"E:\r56_work\r56_rev"
os.makedirs(OUT, exist_ok=True)
lines = io.open(SRC, encoding="utf-8").read().splitlines()

# locate radial BC line (shaft/housing UX=0) -> insert normal reverse after contact esurf blocks
bc = next(i for i, l in enumerate(lines) if "ux,0" in l.replace(" ", ""))
radial_types = [8, 10, 12, 14, 16, 18]
sel = "esel,s,type,,%d" % radial_types[0]
for t in radial_types[1:]:
    sel += "$esel,a,type,,%d" % t
reve = [sel + "$esurf,,reverse", "allsel,all"]

new = lines[:bc] + reve + lines[bc:]
# redirect post1 result txts to the rev diagnostic workdir; rename tag
new = [l.replace("E:/r56_work/r56_base/", "E:/r56_work/r56_rev/").replace("D080_", "REV_D080_") for l in new]
io.open(os.path.join(OUT, "rev_D080.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(new) + "\n")
print("reverse diagnostic deck written, BC insert at", bc)
