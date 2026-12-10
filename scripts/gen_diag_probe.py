# -*- coding: ascii -*-
# Diagnostic probe on existing rb_d080.rst: per-element STAT/ISEG/PENE/GAP/PRES/CNFX for radial pairs.
import io, os
SRC = r"E:\r56_work\r56_base\rb_D080.inp"
OUT = r"E:\r56_work\r56_diag"
os.makedirs(OUT, exist_ok=True)
src = io.open(SRC, encoding="utf-8").read().splitlines()
cut = next(i for i, l in enumerate(src) if l.strip().lower() == "/solu")
prep = src[:cut]
t = list(prep) + ["allsel,all", "/post1",
    "FILE,'E:/r56_work/r56_base/rb_d080',RST", "set,last"]
for ty, lab in [(8,"R3_inner"),(10,"R2_inner"),(12,"R1_inner"),
                (14,"R3_outer"),(16,"R2_outer"),(18,"R1_outer")]:
    t += ["allsel,all", "/com ===DIAG type=%d %s===" % (ty,lab),
        "esel,s,type,,%d" % ty,
        "etable,stat,NMISC,19",
        "etable,iseg,NMISC,23",
        "etable,pene,CONT,PENE",
        "etable,gap,CONT,GAP",
        "etable,pres,CONT,PRES",
        "etable,cnfx,NMISC,21",
        "pretab,stat,iseg,pene,gap,pres,cnfx"]
t += ["allsel,all","finish"]
io.open(os.path.join(OUT,"diag_d080.inp"),"w",encoding="utf-8",newline="\n").write("\n".join(t)+"\n")
print("diag deck written")
