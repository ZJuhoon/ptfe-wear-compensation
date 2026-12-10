# -*- coding: utf-8 -*-
# C4-2 single-factor: PINB factor 1.0 -> 2.0 on six radial real constants only.
# Baseline D080 copy; axial pairs, geometry, mesh, material, mu, BC, all other
# real constants and KEYOPT unchanged. Diagnostic copy; no forced contact.
import os, io, json, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SRC = r"E:\r56_work\r56_base\rb_D080.inp"
WORK = r"E:\r56_work\r56_c4pinb"
os.makedirs(WORK, exist_ok=True)

text = io.open(SRC, encoding="utf-8").read()
text = text.replace("E:/r56_work/r56_base", WORK.replace("\\", "/"))
text = text.replace("R56 baseline D080", "R56 C4-2 PINB factor 2.0 radial only D080 diagnostic")

# inject PINB factor=2.0 for radial reals 4..9 right before the shaft/housing UX BC
pinb = "$".join("r,%d,5,2.0" % k for k in range(4, 10))
marker = "asel,s,area,,5$asel,a,area,,6$nsla,s,1$d,all,ux,0"
assert marker in text, "BC marker not found"
text = text.replace(marker, pinb + "\n" + marker)

reasons = []
if "tb," in text.lower(): reasons.append("TB present")
for k in range(4, 10):
    if ("r,%d,5,2.0" % k) not in text: reasons.append("PINB real%d missing" % k)
if text.count("172") < 9: reasons.append("172 count low")
pre = {"pass": len(reasons) == 0, "reasons": reasons, "factor": "PINB=2.0 reals 4-9"}
print("precheck", pre)
if pre["pass"]:
    io.open(os.path.join(WORK, "c4pinb_d080.inp"), "w", encoding="utf-8", newline="\n").write(text)
    json.dump(pre, io.open(os.path.join(WORK, "precheck.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("written")
else:
    print("BLOCKED")
