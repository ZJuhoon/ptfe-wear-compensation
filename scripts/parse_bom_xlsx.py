# -*- coding: utf-8 -*-
import zipfile, re, io, sys
p = r"E:\SealFEA_Workspace\feedback\零件材料.xlsx"
z = zipfile.ZipFile(p)
print([n for n in z.namelist() if n.endswith('.xml')][:20])
ss = []
if "xl/sharedStrings.xml" in z.namelist():
    x = z.read("xl/sharedStrings.xml").decode("utf-8", errors="replace")
    ss = re.findall(r"<t[^>]*>(.*?)</t>", x, re.S)
    ss = [re.sub(r"<[^>]+>", "", s) for s in ss]
for name in z.namelist():
    if re.match(r"xl/worksheets/sheet\d+\.xml", name):
        x = z.read(name).decode("utf-8", errors="replace")
        rows = re.findall(r"<row[^>]*>(.*?)</row>", x, re.S)
        print("====", name, "rows=", len(rows))
        for r in rows:
            cells = re.findall(r"<c[^>]*?(?:\st=\"(\w)\")?[^>]*>(?:<v>(.*?)</v>)?", r)
            vals = []
            for t, v in re.findall(r"<c[^>]*?(?:\st=\"(\w)\")?[^>]*?>(?:<v>(.*?)</v>)?", r):
                if v == "":
                    vals.append("")
                elif t == "s":
                    vals.append(ss[int(v)])
                else:
                    vals.append(v)
            line = " | ".join(vals)
            if line.strip(" |"):
                print(line)
