# -*- coding: ascii -*-
import io, os, subprocess
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\wear_twostep"
w = WORK.replace("\\", "/")
inp = os.path.join(WORK, "wv2_ls_probe.inp")
o = ["/post1", "file,'wv2_step30','rst','%s'" % w,
     "set,1,last", "esel,s,type,,2",
     "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
     "*cfopen,%s/wv2_ls_probe,txt" % w,
     "*do,ls,1,2", "*if,ls,eq,1,then", "set,1,last", "*else", "set,2,last", "*endif",
     "*do,en,mn,mx",
     "*get,stat,ELEM,en,NMISC,19", "*get,pres,ELEM,en,SMISC,5",
     "*get,slide,ELEM,en,NMISC,9", "*get,wxI,ELEM,en,NMISC,85",
     "*vwrite,ls,en,stat,pres,slide,wxI", "(I2,F10.0,4E16.7)", "*enddo", "*enddo",
     "*cfclos", "finish"]
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o)+"\n")
p = subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"wv2_ls_probe.out"),
    "-j","wv2probe","-dir",WORK,"-np","1"], cwd=WORK, capture_output=True, text=True, timeout=300)
print("rc=", p.returncode)
print(io.open(os.path.join(WORK,"wv2_ls_probe.txt"),encoding="utf-8").read())
