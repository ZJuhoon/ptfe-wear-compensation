# -*- coding: ascii -*-
# Post-only re-extraction from f1press.rst (last substep per LS, set,ls,0).
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1press"
w = WORK.replace("\\", "/")

o = ["/batch", "/post1", "resume,'f1press','db'", "file,'f1press','rst'", "*do,ls,1,4",
 "set,ls,0", "allsel,all",
 "esel,s,type,,4",
 "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
 "*cfopen,%s/f1p_radial_ls%%ls%%,txt" % w,
 "*do,en,mn,mx",
 "*get,stat,ELEM,en,NMISC,19", "*get,iseg,ELEM,en,NMISC,23",
 "*get,pres,ELEM,en,SMISC,5", "*get,carea,ELEM,en,NMISC,27",
 "*get,pene,ELEM,en,NMISC,5", "*get,igap,ELEM,en,NMISC,17",
 "*get,ggap,ELEM,en,NMISC,75",
 "*get,cnfx,ELEM,en,NMISC,21", "*get,cnfy,ELEM,en,NMISC,22",
 "*vwrite,en,stat,iseg,pres,carea,pene,igap,ggap,cnfx,cnfy",
 "(F10.0,9E16.7)", "*enddo", "*cfclos", "allsel,all",
 # axial real1 contact force FY sum (NMISC22)
 "esel,s,type,,2",
 "*get,amn,ELEM,0,NUM,MIN", "*get,amx,ELEM,0,NUM,MAX",
 "*cfopen,%s/f1p_axial_ls%%ls%%,txt" % w,
 "*do,en,amn,amx", "*get,fy,ELEM,en,NMISC,22", "*get,fx,ELEM,en,NMISC,21",
 "*vwrite,en,fx,fy", "(F10.0,2E16.7)", "*enddo", "*cfclos", "allsel,all",
 # ring extrema
 "asel,s,area,,1$nsla,s,1",
 "nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
 "nsort,uy,,1$*GET,uymin,SORT,0,MIN$*GET,uymax,SORT,0,MAX", "allsel,all",
 "*cfopen,%s/f1p_summary_ls%%ls%%,txt" % w,
 "*vwrite,ls,uxmin,uxmax,uymin,uymax", "(F6.0,4E16.7)", "*cfclos",
 "*enddo", "finish"]

inp = os.path.join(WORK, "f1p_post.inp")
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "f1p_post.out"),
    "-j", "f1p_post", "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print(p.stderr[-300:])
