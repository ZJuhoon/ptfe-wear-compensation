# -*- coding: utf-8 -*-
import io
p = r"E:\r56_work\r56_audit\audit.out"
lines = io.open(p, encoding="utf-8", errors="replace").read().splitlines()
for i in range(10888, 10912):
    print(i+1, repr(lines[i]))
