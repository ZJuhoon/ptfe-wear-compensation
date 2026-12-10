# -*- coding: utf-8 -*-
# C5 diagnostic: passive shaft/housing bodies fixed UX+UY=0 (rigid reference).
# Baseline D080 copy; only area5/6 BC changed from UX=0 to UX+UY=0.
# Geometry, mesh, material, mu, contact definitions, gland travel unchanged.
# Diagnostic copy only; not a real assembly constraint.
import os, io, json, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SRC = r"E:\r56_work\r56_base\rb_D080.inp"
WORK = r"E:\r56_work\r56_c5fix"
os.makedirs(WORK, exist_ok=True)

text = io.open(SRC, encoding="utf-8").read()
text = text.replace("E:/r56_work/r56_base", WORK.replace("\\", "/"))
text = text.replace("R56 baseline D080", "R56 C5 passive bodies UX+UY fixed D080 diagnostic")

old = "asel,s,area,,5$asel,a,area,,6$nsla,s,1$d,all,ux,0"
new = "asel,s,area,,5$asel,a,area,,6$nsla,s,1$d,all,ux,0$d,all,uy,0"
assert old in text, "passive BC marker not found"
text = text.replace(old, new)

reasons = []
if "tb," in text.lower(): reasons.append("TB present")
if new not in text: reasons.append("UY fix missing")
if text.count("d,all,uy,0") < 2: reasons.append("uy BC count=%d" % text.count("d,all,uy,0"))
pre = {"pass": len(reasons) == 0, "reasons": reasons, "change": "area5/6 UX=0 -> UX+UY=0"}
print("precheck", pre)
if pre["pass"]:
    io.open(os.path.join(WORK, "c5fix_d080.inp"), "w", encoding="utf-8", newline="\n").write(text)
    json.dump(pre, io.open(os.path.join(WORK, "precheck.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("written")
else:
    print("BLOCKED")
