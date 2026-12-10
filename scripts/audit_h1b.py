# -*- coding: utf-8 -*-
import io, os, subprocess, time
WORK = r"E:\r56_work\r56_h1b"
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
types = [("real1_gland_R3", 2), ("real2_R3_R2", 4), ("real3_R2_R1", 6)]
lines = ["/batch", "/post1", "resume,'h1b_d080','db'", "file,'h1b_d080','rst'", "set,last",
         "*cfopen,E:/r56_work/r56_h1b/D080_axial,txt"]
for lab, tp in types:
    lines += ["esel,s,type,,%d" % tp,
              "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
              "*vwrite,%d,%d" % (tp, 0), "(2I10)"]
    lines += ["*do,en,mn,mx",
              "*get,stat,ELEM,en,NMISC,19",
              "*get,pres,ELEM,en,SMISC,5",
              "*get,cnfy,ELEM,en,NMISC,22",
              "*vwrite,en,stat,pres,cnfy", "(4E16.7)", "*enddo", "allsel,all"]
lines.append("*cfclos")
# gland and rear reaction check
lines += ["cmsel,s,N_glnd,node", "prrsol", "allsel,all",
          "cmsel,s,N_rear,node", "prrsol", "allsel,all", "finish"]
inp = os.path.join(WORK, "audit_h1b.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
out = os.path.join(WORK, "audit_h1b.out")
args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "audit_h1b", "-dir", WORK, "-np", "1"]
t0 = time.time()
p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr:
    print(p.stderr[-300:])
