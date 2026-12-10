# -*- coding: utf-8 -*-
# R56 12_ 网格诊断生成器：几何/材料/接触与 v4 切片模型完全一致，仅改变被动体轴向约束方式。
# BC_MODE:
#   v4free : 与 v4 原模型一致——主轴/壳体仅 UX=0，UY 自由（轴向刚体模态保留，作为对照）
#   pin    : 主轴/壳体各在自由端参考边约束 1 个节点 UY（轴承/安装面反力点），仅去除轴向刚体平移
#   edge   : 主轴/壳体自由端整边 UY=0（非优先方案，仅作人工约束对照，结果需报告偏差）
# 条件性研究 ASSUMED；无 CNOF/ICONT 人为偏置。
import io, os, subprocess, time, sys, csv, glob

ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
WORK = r"E:\r56_work\12_meshfix"
os.makedirs(WORK, exist_ok=True)
w = WORK.replace("\\", "/")

DISP   = float(sys.argv[1]) if len(sys.argv) > 1 else -0.12
ESIZE  = float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
BC     = sys.argv[3]       if len(sys.argv) > 3 else "v4free"
SUFFIX = sys.argv[4]       if len(sys.argv) > 4 else ""

E_PTFE, NU_PTFE, MU_PTFE = 500.0, 0.42, 0.085
TAIL = [(11.62,-2.95),(12.25,-2.45),(12.87,-1.95),(13.50,-1.45),(14.13,-1.95),
(14.75,-2.45),(15.38,-2.95),(16.00,-3.45),(16.00,-5.95),(16.00,-8.45),
(14.75,-7.45),(13.50,-6.45),(12.25,-7.45)]
R0 = 11.00 - 0.020
stations = [(-8.45, 0.0), (-5.95, 0.0), (-3.45, 0.0)]
stations.sort(key=lambda t: t[0])
Ni = len(stations)

TAG = "m12_%s_e%g%s" % (BC, ESIZE, ("_" + SUFFIX) if SUFFIX else "")

o = ["/batch", "/config,noeldb,1",
     "/title,R56 12meshfix slice v4-identical geometry BC=%s" % BC,
     "/prep7", "et,1,183", "keyopt,1,3,1",
     "mp,ex,1,215000$mp,prxy,1,0.30$mp,dens,1,7.85e-9$mp,mu,1,0.08",
     "mp,ex,2,%.1f$mp,prxy,2,%.2f$mp,dens,2,2.21e-9$mp,mu,2,%.3f" % (E_PTFE, NU_PTFE, MU_PTFE),
     "mp,ex,3,215000$mp,prxy,3,0.30$mp,dens,3,7.85e-9$mp,mu,3,0.0"]

inner_kp = []
for i,(z,dh) in enumerate(stations):
    kp = 200+i; inner_kp.append(kp)
    o.append("k,%d,%.4f,%.4f" % (kp, R0+dh, z))
tail_kp = []
for j,(r,z) in enumerate(TAIL):
    kp = 300+j; tail_kp.append(kp)
    o.append("k,%d,%.2f,%.2f" % (kp, r, z))

ring_lines = []
inner_lines, front_lines, outer_lines, rear_lines = [], [], [], []
for i in range(Ni-1):
    ln = 1+i
    o.append("l,%d,%d" % (inner_kp[i], inner_kp[i+1]))
    ring_lines.append(ln); inner_lines.append(ln)
ln = Ni
o.append("l,%d,%d" % (inner_kp[-1], tail_kp[0]))
ring_lines.append(ln); front_lines.append(ln)
for j in range(len(TAIL)-1):
    ln = Ni+1+j
    o.append("l,%d,%d" % (tail_kp[j], tail_kp[j+1]))
    ring_lines.append(ln)
    if j <= 6: front_lines.append(ln)
    elif j in (7, 8): outer_lines.append(ln)
    else: rear_lines.append(ln)
ln = Ni+len(TAIL)
o.append("l,%d,%d" % (tail_kp[-1], inner_kp[0]))
ring_lines.append(ln); rear_lines.append(ln)

o += ["k,601,10.80,-8.45$k,602,11.00,-8.45$k,603,11.00,-1.45$k,604,10.80,-1.45",
      "l,601,602$l,602,603$l,603,604$l,604,601",
      "k,701,16.00,-8.45$k,702,16.20,-8.45$k,703,16.20,-1.45$k,704,16.00,-1.45",
      "l,701,702$l,702,703$l,703,704$l,704,701",
      "k,501,11.20,-3.133$k,502,13.50,-1.400$k,503,15.80,-3.133",
      "k,504,15.80,0.000$k,505,11.20,0.000",
      "l,501,502$l,502,503$l,503,504$l,504,505$l,505,501"]

R = len(ring_lines)
sh_in = R + 2
hs_in = R + 8
gd_a, gd_b = R+9, R+10
gd_top = R + 12
o += ["lsel,s,line,,1,%d$al,all" % R,
      "lsel,s,line,,%d,%d$al,all" % (R+1, R+4),
      "lsel,s,line,,%d,%d$al,all" % (R+5, R+8),
      "lsel,s,line,,%d,%d$al,all" % (R+9, R+13),
      "allsel,all", "esize,%.3f" % ESIZE,
      "asel,s,area,,1$mat,2$amesh,1",
      "asel,s,area,,2$mat,1$amesh,2",
      "asel,s,area,,3$mat,1$amesh,3",
      "asel,s,area,,4$mat,1$amesh,4",
      "allsel,all"]

def lsel_cmds(lns):
    lns = sorted(set(lns))
    if not lns: return []
    runs, s, prev = [], lns[0], lns[0]
    for x in lns[1:]:
        if x == prev + 1: prev = x
        else: runs.append((s, prev)); s, prev = x, x
    runs.append((s, prev))
    cmds = ["lsel,s,line,,%d,%d" % runs[0]]
    for a, b in runs[1:]:
        cmds.append("lsel,a,line,,%d,%d" % (a, b))
    return cmds

def cm_lines(name, lns):
    if not lns: return []
    return lsel_cmds(lns) + ["cm,%s,line" % name, "allsel,all"]

o += cm_lines("L_inner", inner_lines) + cm_lines("L_front", front_lines) \
   + cm_lines("L_outer", outer_lines) + cm_lines("L_rear", rear_lines)

o += ["*get,nmin,node,0,NUM,MIN", "*get,nmax,node,0,NUM,MAX",
      "*cfopen,%s/inner_nodes_%s,txt" % (w, TAG),
      "*do,nd,nmin,nmax",
      "*get,nx,node,nd,loc,x$*get,ny,node,nd,loc,y",
      "*vwrite,nd,nx,ny", "(F8.0,2E14.5)", "*enddo", "*cfclos", "allsel,all"]

o += ["et,2,172$et,3,169$et,4,172$et,5,169$et,6,172$et,7,169",
      "keyopt,2,4,1$keyopt,4,4,1$keyopt,6,4,1"]
o += ["lsel,s,line,,%d$nsll,s,1$type,2$real,1$esurf" % sh_in, "allsel,all"] \
   + lsel_cmds(inner_lines) + ["nsll,s,1$type,3$real,1$esurf", "allsel,all"]
o += lsel_cmds(outer_lines) + ["nsll,s,1$type,4$real,2$esurf", "allsel,all",
      "esel,s,type,,4$emodif,all,mat,3$allsel,all",
      "lsel,s,line,,%d$nsll,s,1$type,5$real,2$esurf" % hs_in, "allsel,all"]
o += ["lsel,s,line,,%d,%d$nsll,s,1$type,6$real,3$esurf" % (gd_a, gd_b), "allsel,all"] \
   + lsel_cmds(front_lines) + ["nsll,s,1$type,7$real,3$esurf", "allsel,all"]

o += ["asel,s,area,,2$asel,a,area,,3$nsla,s,1$cm,N_shaft,node$d,all,ux,0", "allsel,all"]

if BC == "pin":
    o += ["nsel,s,loc,y,-8.451,-8.449$nsel,r,loc,x,10.80,11.00$*get,nsh,node,0,num,max$d,nsh,uy,0$nsel,all",
          "nsel,s,loc,y,-8.451,-8.449$nsel,r,loc,x,16.00,16.20$*get,nhs,node,0,num,max$d,nhs,uy,0$nsel,all"]
elif BC == "edge":
    o += ["nsel,s,loc,y,-8.451,-8.449$nsel,r,loc,x,10.80,11.00$d,all,uy,0$nsel,all",
          "nsel,s,loc,y,-8.451,-8.449$nsel,r,loc,x,16.00,16.20$d,all,uy,0$nsel,all"]

o += lsel_cmds(rear_lines) + ["nsll,s,1$cm,N_rear,node$d,all,uy,0", "allsel,all"]
o += ["lsel,s,line,,%d$nsll,s,1$cm,N_glnd,node$d,all,uy,%.4f" % (gd_top, DISP), "allsel,all",
      "cncheck,summary",
      "/solu", "antype,static", "nlgeom,on",
      "nsubst,20,60,5", "nropt,full", "outres,all,all",
      "solve", "finish", "/post1", "set,last"]

o += ["*cfopen,%s/asm4_contact_%s,txt" % (w, TAG),
      "*do,ct,2,6,2", "esel,s,type,,ct",
      "etable,prs,CONT,PRES", "etable,st,CONT,STAT",
      "etable,gap,CONT,GAP", "etable,sl,CONT,SLIDE",
      "pretab,prs,st,gap,sl",
      "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
      "*do,en,mn,mx",
      "*get,rl,ELEM,en,ATTR,REAL",
      "*vget,pr,elem,en,etab,prs", "*vget,st,elem,en,etab,st",
      "*vget,gap,elem,en,etab,gap", "*vget,sl,elem,en,etab,sl",
      "*vwrite,ct,rl,st,pr,gap,sl", "(2F8.0,4E16.7)",
      "*enddo", "allsel,all", "*enddo", "*cfclos"]

o += ["*cfopen,%s/asm4_react_%s,txt" % (w, TAG),
      "cmsel,s,N_glnd,node$*get,fy_g,node,0,rf,uy$*get,fx_g,node,0,rf,ux", "allsel,all",
      "cmsel,s,N_rear,node$*get,fy_r,node,0,rf,uy", "allsel,all",
      "cmsel,s,N_shaft,node$*get,fx_s,node,0,rf,ux$*get,fy_s,node,0,rf,uy", "allsel,all",
      "*vwrite,fx_g,fy_g,fy_r,fx_s,fy_s", "(5E16.7)", "*cfclos",
      "cmsel,s,N_glnd,node$prrsol$allsel,all",
      "cmsel,s,N_rear,node$prrsol$allsel,all",
      "cmsel,s,N_shaft,node$prrsol$allsel,all"]

o += ["asel,s,area,,1$nsla,s,1",
      "nsort,ux,,1$*get,uxmin,SORT,0,MIN$*get,uxmax,SORT,0,MAX",
      "nsort,uy,,1$*get,uymin,SORT,0,MIN$*get,uymax,SORT,0,MAX",
      "*cfopen,%s/asm4_ring_%s,txt" % (w, TAG),
      "*vwrite,uxmin,uxmax,uymin,uymax", "(4E14.5)", "*cfclos"]

o += ["esel,s,type,,2",
      "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
      "*cfopen,%s/w1_elems_%s,txt" % (w, TAG),
      "*do,en,mn,mx",
      "*get,stat,ELEM,en,NMISC,19", "*get,pres,ELEM,en,SMISC,5",
      "*get,carea,ELEM,en,NMISC,27",
      "*get,cnfx,ELEM,en,NMISC,21", "*get,cnfy,ELEM,en,NMISC,22",
      "*get,cx,ELEM,en,CENTROID,X", "*get,cy,ELEM,en,CENTROID,Y",
      "*vwrite,en,cx,cy,pres,stat,carea,cnfx,cnfy",
      "(F8.0,7E14.5)", "*enddo", "*cfclos", "allsel,all"]

o += ["*get,nmin,node,0,NUM,MIN", "*get,nmax,node,0,NUM,MAX",
      "*cfopen,%s/ring_nodes_%s,txt" % (w, TAG),
      "*do,nd,nmin,nmax",
      "*get,x0,node,nd,loc,x$*get,y0,node,nd,loc,y$*get,ux,node,nd,ux$*get,uy,node,nd,uy",
      "*vwrite,nd,x0,y0,ux,uy", "(F8.0,4E14.5)", "*enddo", "*cfclos", "allsel,all", "finish"]

for f in glob.glob(os.path.join(WORK, "*" + TAG + "*")):
    if not f.lower().endswith(".inp"):
        try: os.remove(f)
        except OSError: pass

inp = os.path.join(WORK, "assumed_%s.inp" % TAG)
io.open(inp, "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")
t0 = time.time()
p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", os.path.join(WORK, "assumed_%s.out" % TAG),
    "-j", "asm_%s" % TAG, "-dir", WORK, "-np", "1"],
    cwd=WORK, capture_output=True, text=True, timeout=300)
print("tag=", TAG, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
if p.stderr: print("stderr:", p.stderr[-300:])
