# -*- coding: ascii -*-
# Generate R56 radial-contact audit decks (attribute PREP7-only; initial-state CNCHECK,POST).
# Source baseline prep7 is read from rb_D080.inp; no formal model modified.
import io, os, re

BASE = r"E:\r56_work\r56_base\rb_D080.inp"
OUT = r"E:\r56_work\r56_audit2"
os.makedirs(OUT, exist_ok=True)

src = io.open(BASE, encoding="utf-8").read().splitlines()
# split at /solu
cut = next(i for i, l in enumerate(src) if l.strip().lower() == "/solu")
prep = src[:cut]

# identify gland displacement line (line 177: lsel,line,,52 ... d,all,uy,-0.0800)
def is_gland_disp(l):
    return "uy,-0.0800" in l.replace(" ", "")

gland_idx = next(i for i, l in enumerate(prep) if is_gland_disp(l))

# ---- Deck A: attribute audit, PREP7 only, no solve ----
deckA = list(prep)
deckA += [
    "allsel,all",
    "/title,R56 radial pair attribute audit (PREP7 only, no solve)",
    "etlist,all",
    "rlist,all",
    "nlist,all",
    "elist,all,all",
    "cncheck,detail",
    "cncheck,summary",
    "finish",
]
io.open(os.path.join(OUT, "attr_audit.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(deckA) + "\n")

# ---- Deck B: CNCHECK,POST initial contact configuration (one substep, zero preload) ----
deckB = []
for i, l in enumerate(prep):
    if i == gland_idx:
        # hold gland at nominal position (UY=0), do NOT apply -0.080 preload
        deckB.append("lsel,s,line,,52$nsll,s,1$cm,N_glnd,node$d,all,uy,0")
    else:
        deckB.append(l)
deckB += [
    "allsel,all",
    "/solu",
    "antype,static",
    "nlgeom,on",
    "nsubst,1,1,1",
    "cncheck,post,,,,1",
    "finish",
    "/post1",
    "FILE,rb_post,RCN",
    "set,first",
]
# radial contact types: 8,10,12 inner; 14,16,18 outer
radial = {8: "R3_inner_shaft", 10: "R2_inner_shaft", 12: "R1_inner_shaft",
          14: "R3_outer_housing", 16: "R2_outer_housing", 18: "R1_outer_housing"}
for t, lab in radial.items():
    deckB += [
        "allsel,all",
        "/com ===POSTPAIR type=%d label=%s===" % (t, lab),
        "esel,s,type,,%d" % t,
        "etable,stat,CONT,STAT",
        "etable,gap,CONT,GAP",
        "etable,pres,CONT,PRES",
        "pretab,stat,gap,pres",
    ]
deckB += [
    "allsel,all",
    "finish",
]
io.open(os.path.join(OUT, "post_audit.inp"), "w", encoding="utf-8", newline="\n").write("\n".join(deckB) + "\n")
print("decks written:", os.listdir(OUT))
print("gland disp line:", gland_idx + 1, prep[gland_idx].strip())
