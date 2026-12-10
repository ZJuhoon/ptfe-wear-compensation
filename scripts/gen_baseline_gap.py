# -*- coding: utf-8 -*-
# Read-only post1: dump baseline radial contact elements STAT/PRES/CAREA/PENE/IGAP/GGAP/CNF.
import io, os, subprocess, time

BASE = r"E:\r56_work\r56_base"
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
CASES = {"D050": "rb_d050", "D080": "rb_d080", "D120": "rb_d120"}
RAD_T = [8, 10, 12, 14, 16, 18]

for case, job in CASES.items():
    inp = os.path.join(BASE, "basgap_%s.inp" % case.lower())
    out = os.path.join(BASE, "basgap_%s.out" % case.lower())
    txt = os.path.join(BASE, "basgap_%s.txt" % case.lower())
    lines = ["/batch", "/post1", "resume,'%s','db'" % job, "file,'%s','rst'" % job,
             "set,last", "allsel,all",
             "*cfopen,%s/basgap_%s,txt" % (BASE.replace("\\", "/"), case.lower())]
    for tp in RAD_T:
        lines += ["esel,s,type,,%d" % tp,
                  "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
                  "*do,en,mn,mx",
                  "*get,real,ELEM,en,ATTR,REAL",
                  "*get,stat,ELEM,en,NMISC,19",
                  "*get,pres,ELEM,en,SMISC,5",
                  "*get,carea,ELEM,en,NMISC,27",
                  "*get,pene,ELEM,en,NMISC,5",
                  "*get,igap,ELEM,en,NMISC,17",
                  "*get,ggap,ELEM,en,NMISC,75",
                  "*get,cnfx,ELEM,en,NMISC,21",
                  "*get,cnfy,ELEM,en,NMISC,22",
                  "*vwrite,en,real,stat,pres,carea,pene,igap,ggap,cnfx,cnfy",
                  "(F10.0,9E16.7)", "*enddo", "allsel,all"]
    lines += ["*cfclos", "finish"]
    io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "basgap_%s" % case.lower(),
            "-dir", BASE, "-np", "1"]
    t0 = time.time()
    p = subprocess.run(args, cwd=BASE, capture_output=True, text=True, timeout=300)
    print(case, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
    if p.stderr:
        print(p.stderr[-200:])
