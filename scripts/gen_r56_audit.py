# -*- coding: ascii -*-
# Prep7-only contact topology audit deck: no solve. Read D080 deck, strip solve
# section, dump node coords + element connectivity for target/contact audit.
import io, os

SRC = r"E:\r56_work\r56_base\rb_D080.inp"
WORK = r"E:\r56_work\r56_audit"
os.makedirs(WORK, exist_ok=True)

text = io.open(SRC, encoding="utf-8").read()
idx = text.index("/solu")
head = text[:idx]
audit = head + "\nnlist,all\nelist,all,all\nfinish\n"
inp = os.path.join(WORK, "audit.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write(audit)
print("deck:", inp, "lines:", audit.count(chr(10)))
