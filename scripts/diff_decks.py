# -*- coding: utf-8 -*-
import io, re, os

def cmds(path):
    out = []
    for line in io.open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("!"):
            continue
        for c in line.split("$"):
            c = c.strip()
            if c:
                out.append(c)
    return out

base = cmds(r"E:\r56_work\r56_base\rb_D080.inp")
h1b = cmds(r"E:\r56_work\r56_h1b\h1b_D080.inp")

import difflib
b = [re.sub(r"\s+", " ", x) for x in base]
h = [re.sub(r"\s+", " ", x) for x in h1b]
for line in difflib.unified_diff(b, h, lineterm="", n=1):
    print(line)
