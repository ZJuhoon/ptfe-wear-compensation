# -*- coding: ascii -*-
# Single-factor copies: reverse target side only, and both sides, for radial pairs.
import io, os, subprocess, time
SRC = r"E:\r56_work\r56_base\rb_D080.inp"
WORK = r"E:\r56_work\r56_rev2"
os.makedirs(WORK, exist_ok=True)
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
lines = io.open(SRC, encoding="utf-8").read().splitlines()
bc = next(i for i, l in enumerate(lines) if "ux,0" in l.replace(" ", ""))

contact_t = [8, 10, 12, 14, 16, 18]
target_t = [9, 11, 13, 15, 17, 19]

def sel(types):
    s = "esel,s,type,,%d" % types[0]
    for t in types[1:]:
        s += "$esel,a,type,,%d" % t
    return s

def build(tag, rev_c, rev_t):
    reve = []
    if rev_c:
        reve += [sel(contact_t) + "$esurf,,reverse", "allsel,all"]
    if rev_t:
        reve += [sel(target_t) + "$esurf,,reverse", "allsel,all"]
    new = lines[:bc] + reve + lines[bc:]
    new = [l.replace("E:/r56_work/r56_base/", WORK.replace("\\", "/") + "/")
              .replace("D080_", "%s_D080_" % tag) for l in new]
    inp = os.path.join(WORK, "%s_D080.inp" % tag)
    io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(new) + "\n")
    return inp

for tag, rc, rt in [("REVT", 0, 1), ("REVB", 1, 1)]:
    inp = build(tag, rc, rt)
    out = os.path.join(WORK, "%s_d080.out" % tag.lower())
    args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "%s_d080" % tag.lower(),
            "-dir", WORK, "-np", "1"]
    t0 = time.time()
    p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
    print(tag, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
