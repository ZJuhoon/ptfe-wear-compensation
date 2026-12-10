# -*- coding: ascii -*-
# Post-only probe: extract per-substep contact history from existing wear_validate.rst.
import io, os, subprocess
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\wear_validate"
w = WORK.replace("\\", "/")

o = ["/batch", "/config,noeldb,1", "/title,probe wear history substeps",
     "/post1", "file,'wear_validate','rst','%s'" % w,
     "set,1,1", "esel,s,type,,2",
     "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
     "nset=13",
     "*cfopen,%s/wv_history,txt" % w,
     "*do,is,1,nset",
     "set,1,is",
     "*do,en,mn,mx",
     "*get,stat,ELEM,en,NMISC,19", "*get,pres,ELEM,en,SMISC,5",
     "*get,carea,ELEM,en,NMISC,27", "*get,cnfx,ELEM,en,NMISC,21",
     "*get,slide,ELEM,en,NMISC,9",
     "*get,wxI,ELEM,en,NMISC,85", "*get,wyI,ELEM,en,NMISC,87",
     "*get,wxJ,ELEM,en,NMISC,86", "*get,wyJ,ELEM,en,NMISC,88",
     "*vwrite,is,en,stat,pres,carea,cnfx,slide,wxI,wyI,wxJ,wyJ",
     "(F8.0,F8.0,9E16.7)", "*enddo", "*enddo", "*cfclos",
     "*vwrite,nset", "(F8.0)", "finish"]

inp = os.path.join(WORK, "wv_history_probe.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "wv_history_probe.out"),
    "-j", "wvhist", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode)
if p.stderr: print(p.stderr[-300:])
