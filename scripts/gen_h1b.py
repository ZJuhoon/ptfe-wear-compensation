# -*- coding: ascii -*-
# H1b: 3-ring baseline, passive shaft/housing rectangles retained with UX=0,
# radial target side replaced by rigid TARGE169 pilot bands (single factor: target def).
# Contact side, ring/gland geometry, mesh, axial pairs, BCs otherwise unchanged.
import io, os, subprocess, time

WORK = r"E:\r56_work\r56_h1b"
os.makedirs(WORK, exist_ok=True)
ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"

BASE = [(11.00,-8.45),(11.00,-5.95),(11.00,-3.45),(11.62,-2.95),(12.25,-2.45),
        (12.87,-1.95),(13.50,-1.45),(14.13,-1.95),(14.75,-2.45),(15.38,-2.95),
        (16.00,-3.45),(16.00,-5.95),(16.00,-8.45),(14.75,-7.45),(13.50,-6.45),
        (12.25,-7.45)]

HEAD = """/prep7
et,1,183
keyopt,1,3,1
mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9
mp,ex,2,420$mp,prxy,2,0.40$mp,dens,2,2.21e-9
mp,mu,1,0.08
"""

AX = [
 (1, 2, 3,  [3,10],   [49,50]),
 (2, 4, 5,  [13,16],  [19,26]),
 (3, 6, 7,  [29,32],  [35,42]),
]
# real, ct172, tt169, contact lines, pilot node, r, y1, y2, nseg, nodebase, label
RAD = [
 (4,  8,  9,  [1,2],    19001, 11.000, -8.450,  -3.450, 20, 41001, "R3_inner_shaft"),
 (5, 10, 11,  [17,18],  19002, 11.000, -13.450,  -8.450, 20, 41101, "R2_inner_shaft"),
 (6, 12, 13,  [33,34],  19003, 11.000, -18.450, -13.450, 20, 41201, "R1_inner_shaft"),
 (7, 14, 15,  [11,12],   19004, 16.000,  -3.450,  -8.450, 20, 41301, "R3_outer_housing"),
 (8, 16, 17,  [27,28],   19005, 16.000,  -8.450, -13.450, 20, 41401, "R2_outer_housing"),
 (9, 18, 19,  [43,44],   19006, 16.000, -13.450, -18.450, 20, 41501, "R1_outer_housing"),
]
PILOT_X = {4:10.4,5:10.4,6:10.4,7:16.6,8:16.6,9:16.6}
PILOT_Y = {4:-5.95,5:-10.95,6:-15.95,7:-5.95,8:-10.95,9:-15.95}

def ring_lines(base, dz):
    kk, ln = [], []
    for i,(r,z) in enumerate(BASE):
        kk.append("k,%d,%.3f,%.3f" % (base+i, r, round(z+dz,3)))
    for i in range(16):
        a = base+i; b = base+(i+1)%16
        ln.append("l,%d,%d" % (a,b))
    return "\n".join(kk), "\n".join(ln)

def build(tag, disp):
    r3k, r3l = ring_lines(101,  0.0)
    r2k, r2l = ring_lines(201, -5.0)
    r1k, r1l = ring_lines(301,-10.0)
    o = ["/batch", "/config,noeldb,1",
         "/title,H1b 3ring passive bodies kept, rigid pilot radial target %s disp=%.3f" % (tag, disp),
         HEAD, r3k, r3l, r2k, r2l, r1k, r1l]
    o += ["k,501,11.20,-3.133$k,502,13.50,-1.400$k,503,15.80,-3.133$k,504,15.80,0.000$k,505,11.20,0.000",
          "l,501,502$l,502,503$l,503,504$l,504,505$l,505,501"]
    # passive shaft rect (area5) and housing rect (area6), UX=0 retained, no contact elements
    o += ["k,601,10.80,-18.45$k,602,11.000,-18.45$k,603,11.000,-1.45$k,604,10.80,-1.45",
          "l,601,602$l,602,603$l,603,604$l,604,601"]
    o += ["k,611,16.00,-18.45$k,612,16.20,-18.45$k,613,16.20,-1.45$k,614,16.00,-1.45",
          "l,611,612$l,612,613$l,613,614$l,614,611"]
    for k,ct,tt,_,pid,r,y1,y2,ns,nb,lab in RAD:
        o.append("n,%d,%.3f,%.3f" % (pid, PILOT_X[k], PILOT_Y[k]))
    o += ["lsel,s,line,,1,16$al,all",
          "lsel,s,line,,17,32$al,all",
          "lsel,s,line,,33,48$al,all",
          "lsel,s,line,,49,53$al,all",
          "lsel,s,line,,54,57$al,all",
          "lsel,s,line,,58,61$al,all",
          "allsel,all", "esize,0.25"]
    o += ["asel,s,area,,1$mat,2$amesh,1",
          "asel,s,area,,2$mat,2$amesh,2",
          "asel,s,area,,3$mat,2$amesh,3",
          "asel,s,area,,4$mat,1$amesh,4",
          "asel,s,area,,5$mat,1$amesh,5",
          "asel,s,area,,6$mat,1$amesh,6",
          "allsel,all"]
    for k,ct,tt,c_lines,t_lines in AX:
        o.append("et,%d,172$et,%d,169" % (ct,tt))
    for k,ct,tt,_,pid,r,y1,y2,ns,nb,lab in RAD:
        o.append("et,%d,172$et,%d,169" % (ct,tt))
    # axial contacts + targets (baseline unchanged)
    for k,ct,tt,c_lines,t_lines in AX:
        o.append("lsel,s,line,,%d,%d$nsll,s,1$type,%d$real,%d$esurf" % (c_lines[0],c_lines[-1],ct,k))
        o.append("allsel,all")
        o.append("lsel,s,line,,%d,%d$nsll,s,1$type,%d$real,%d$esurf" % (t_lines[0],t_lines[-1],tt,k))
        o.append("allsel,all")
    # radial contacts unchanged; rigid pilot band targets built manually
    for k,ct,tt,c_lines,pid,r,y1,y2,ns,nb,lab in RAD:
        o.append("lsel,s,line,,%d,%d$nsll,s,1$type,%d$real,%d$esurf" % (c_lines[0],c_lines[-1],ct,k))
        o.append("allsel,all")
        o.append("type,%d$real,%d$tshap,line" % (tt,k))
        for i in range(ns+1):
            y = y1 + (y2-y1)*i/ns
            o.append("n,%d,%.3f,%.3f" % (nb+i, r, y))
        for i in range(ns):
            o.append("e,%d,%d" % (nb+i, nb+i+1))
        o.append("tshap,pilo$e,%d" % pid)
        o.append("allsel,all")
    # BCs: passive bodies UX=0 retained; rear UY=0; gland displacement
    o.append("asel,s,area,,5$asel,a,area,,6$nsla,s,1$d,all,ux,0")
    o.append("allsel,all")
    o.append("lsel,s,line,,45,48$nsll,s,1$cm,N_rear,node$d,all,uy,0")
    o.append("allsel,all")
    o.append("lsel,s,line,,52$nsll,s,1$cm,N_glnd,node$d,all,uy,%.4f" % disp)
    o.append("allsel,all")
    for k,ct,tt,_,pid,r,y1,y2,ns,nb,lab in RAD:
        o.append("d,%d,ux,0$d,%d,uy,0$d,%d,rotz,0" % (pid,pid,pid))
    o.append("cncheck,summary")
    o += ["/solu", "antype,static", "nlgeom,on",
          "nsubst,20,60,5", "nropt,full", "outres,all,all", "solve", "finish"]
    o += ["/post1", "set,last"]
    for k,ct,tt,c_lines,pid,r,y1,y2,ns,nb,lab in RAD:
        o += ["esel,s,type,,%d" % ct,
              "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
              "*cfopen,%s/%s_%s,txt" % (WORK.replace("\\","/"), tag, lab),
              "*do,en,mn,mx",
              "*get,stat,ELEM,en,NMISC,19",
              "*get,iseg,ELEM,en,NMISC,23",
              "*get,pres,ELEM,en,SMISC,5",
              "*get,carea,ELEM,en,NMISC,27",
              "*get,cnfx,ELEM,en,NMISC,21",
              "*get,cnfy,ELEM,en,NMISC,22",
              "*vwrite,en,stat,iseg,pres,carea,cnfx,cnfy",
              "(7E16.7)", "*enddo", "*cfclos", "allsel,all"]
    o += ["cmsel,s,N_glnd,node$prrsol", "allsel,all",
          "cmsel,s,N_rear,node$prrsol", "allsel,all"]
    for ai, rlab in [(1,"R3"),(2,"R2"),(3,"R1")]:
        o += ["asel,s,area,,%d$nsla,s,1" % ai,
              "nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
              "nsort,uy,,1$*GET,uymin,SORT,0,MIN$*GET,uymax,SORT,0,MAX",
              "*cfopen,%s/%s_body%s,txt" % (WORK.replace("\\","/"), tag, rlab),
              "*vwrite,uxmin,uxmax,uymin,uymax", "(4E16.7)", "*cfclos", "allsel,all"]
    o.append("finish")
    return "\n".join(o) + "\n"

import sys
tags = sys.argv[1:] or ["D080"]
DISP = {"D080": -0.080, "D120": -0.120}
for tag in tags:
    inp = os.path.join(WORK, "h1b_%s.inp" % tag)
    io.open(inp, "w", encoding="utf-8", newline="\n").write(build(tag, DISP[tag]))
    out = os.path.join(WORK, "h1b_%s.out" % tag.lower())
    args = [ANSYS, "-b", "-i", inp, "-o", out, "-j", "h1b_%s" % tag.lower(),
            "-dir", WORK, "-np", "1"]
    t0 = time.time()
    p = subprocess.run(args, cwd=WORK, capture_output=True, text=True, timeout=300)
    print(tag, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
    if p.stderr:
        print(p.stderr[-200:])
