# -*- coding: ascii -*-
import io, os, subprocess, time
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\r56_f1shaft"
w = WORK.replace("\\", "/")
lines = ["/batch", "/post1", "resume,'f1shaft_d080','db'", "file,'f1shaft_d080','rst'",
 "set,last", "allsel,all", "esel,s,type,,4",
 "etable,gap,CONT,GAP", "etable,pene,CONT,PENE",
 "etable,nm75,NMISC,75", "etable,nm5,NMISC,5",
 "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
 "*cfopen,%s/f1_g4_etab,txt" % w,
 "*do,en,mn,mx",
 "*get,a,ELEM,en,ETAB,gap", "*get,b,ELEM,en,ETAB,pene",
 "*get,c,ELEM,en,ETAB,nm75", "*get,d,ELEM,en,ETAB,nm5",
 "*vwrite,en,a,b,c,d", "(F10.0,4E16.7)",
 "*enddo", "*cfclos", "finish"]
inp=os.path.join(WORK,"f1_g4.inp")
io.open(inp,"w",encoding="utf-8",newline="\n").write("\n".join(lines)+"\n")
t0=time.time()
p=subprocess.run([ANSYS,"-b","-i",inp,"-o",os.path.join(WORK,"f1_g4.out"),
 "-j","f1_g4","-dir",WORK,"-np","1"],cwd=WORK,capture_output=True,text=True,timeout=300)
print("rc=",p.returncode,"sec=",round(time.time()-t0,1))
