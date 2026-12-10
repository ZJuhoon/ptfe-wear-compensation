# -*- coding: utf-8 -*-
# C2 diagnostic: role swap on the six radial pairs only.
# Independent copy of baseline D080; axial pairs real1-3 and all BC unchanged.
# Radial: CONTA172 moved to steel shaft/housing face; TARGE169 moved to PTFE lip edge.
# Diagnostic only; NOT a corrected model. PTFE linear elastic; no wear/compensation.
import os, io, re, json, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

WORK = r"E:\r56_work\r56_c2"
os.makedirs(WORK, exist_ok=True)

BASE = [(11.00,-8.45),(11.00,-5.95),(11.00,-3.45),(11.62,-2.95),(12.25,-2.45),
        (12.87,-1.95),(13.50,-1.45),(14.13,-1.95),(14.75,-2.45),(15.38,-2.95),
        (16.00,-3.45),(16.00,-5.95),(16.00,-8.45),(14.75,-7.45),(13.50,-6.45),
        (12.25,-7.45)]

def ring_lines(base, dz):
    kk, ln = [], []
    for i,(r,z) in enumerate(BASE):
        kk.append("k,%d,%.3f,%.3f" % (base+i, r, round(z+dz,3)))
    for i in range(16):
        a = base+i; b = base+(i+1)%16
        ln.append("l,%d,%d" % (a,b))
    return "\n".join(kk), "\n".join(ln)

HEAD = """/prep7
et,1,183
keyopt,1,3,1
mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9
mp,ex,2,420$mp,prxy,2,0.40$mp,dens,2,2.21e-9
mp,mu,1,0.08
"""

# real, ct172, tt169, contact(ring) lines, target(steel) lines, label, swapped?
PAIRS = [
 (1,  2,  3,  [3,10],   [49,50], "gland_R3_frontV",        False),
 (2,  4,  5,  [13,16],  [19,26], "R3_rearV_R2_frontV",      False),
 (3,  6,  7,  [29,32],  [35,42], "R2_rearV_R1_frontV",      False),
 (4,  8,  9,  [1,2],    [55],    "R3_inner_shaft",          True),
 (5, 10, 11,  [17,18],  [55],    "R2_inner_shaft",          True),
 (6, 12, 13,  [33,34],  [55],    "R1_inner_shaft",          True),
 (7, 14, 15,  [11,12],  [61],    "R3_outer_housing",        True),
 (8, 16, 17,  [27,28],  [61],    "R2_outer_housing",        True),
 (9, 18, 19,  [43,44],  [61],    "R1_outer_housing",        True),
]

DISP = -0.0800

def build():
    r3k, r3l = ring_lines(101,  0.0)
    r2k, r2l = ring_lines(201, -5.0)
    r1k, r1l = ring_lines(301,-10.0)
    o = ["/batch", "/config,noeldb,1",
         "/title,R56 C2 role-swap D080 radial pairs diagnostic (axial unchanged)",
         HEAD, r3k, r3l, r2k, r2l, r1k, r1l]
    o += ["k,501,11.20,-3.133$k,502,13.50,-1.400$k,503,15.80,-3.133$k,504,15.80,0.000$k,505,11.20,0.000",
          "l,501,502$l,502,503$l,503,504$l,504,505$l,505,501"]
    o += ["k,601,10.80,-18.45$k,602,11.000,-18.45$k,603,11.000,-1.45$k,604,10.80,-1.45",
          "l,601,602$l,602,603$l,603,604$l,604,601"]
    o += ["k,611,16.00,-18.45$k,612,16.20,-18.45$k,613,16.20,-1.45$k,614,16.00,-1.45",
          "l,611,612$l,612,613$l,613,614$l,614,611"]
    o += ["lsel,s,line,,1,16$al,all", "lsel,s,line,,17,32$al,all",
          "lsel,s,line,,33,48$al,all", "lsel,s,line,,49,53$al,all",
          "lsel,s,line,,54,57$al,all", "lsel,s,line,,58,61$al,all",
          "allsel,all", "esize,0.25"]
    o += ["asel,s,area,,1$mat,2$amesh,1", "asel,s,area,,2$mat,2$amesh,2",
          "asel,s,area,,3$mat,2$amesh,3", "asel,s,area,,4$mat,1$amesh,4",
          "asel,s,area,,5$mat,1$amesh,5", "asel,s,area,,6$mat,1$amesh,6",
          "allsel,all"]
    for k,ct,tt,_,_,_,_ in PAIRS:
        o.append("et,%d,172$et,%d,169" % (ct,tt))
    for k,ct,tt,c_lines,t_lines,lab,swap in PAIRS:
        if not swap:
            o.append("lsel,s,line,,%d,%d$nsll,s,1$type,%d$real,%d$esurf" % (c_lines[0], c_lines[-1], ct, k))
            o.append("allsel,all")
            o.append("lsel,s,line,,%d,%d$nsll,s,1$type,%d$real,%d$esurf" % (t_lines[0], t_lines[-1], tt, k))
        else:
            # role swap: contact element on steel target line, target segment on ring lip
            o.append("lsel,s,line,,%d,%d$nsll,s,1$type,%d$real,%d$esurf" % (t_lines[0], t_lines[-1], ct, k))
            o.append("allsel,all")
            o.append("lsel,s,line,,%d,%d$nsll,s,1$type,%d$real,%d$esurf" % (c_lines[0], c_lines[-1], tt, k))
        o.append("allsel,all")
    o.append("cncheck,summary")
    o.append("asel,s,area,,5$asel,a,area,,6$nsla,s,1$d,all,ux,0")
    o.append("allsel,all")
    o.append("lsel,s,line,,45,48$nsll,s,1$cm,N_rear,node$d,all,uy,0")
    o.append("allsel,all")
    o.append("lsel,s,line,,52$nsll,s,1$cm,N_glnd,node$d,all,uy,%.4f" % DISP)
    o.append("allsel,all")
    o += ["/solu", "antype,static", "nlgeom,on",
          "nsubst,20,60,5", "nropt,full", "outres,all,all",
          "solve", "finish", "/post1", "set,last"]
    o += ["cmsel,s,N_glnd,node", "prrsol", "allsel,all",
          "cmsel,s,N_rear,node", "prrsol", "allsel,all"]
    for k,ct,tt,_,_,lab,_ in PAIRS:
        o.append("esel,s,type,,%d" % ct)
        o.append("etable,prs,CONT,PRES")
        o.append("etable,st,CONT,STAT")
        o.append("etable,gap,CONT,GAP")
        o.append("ssum")
        o.append("*GET,spr,SSUM,0,ITEM,PRS")
        o.append("*GET,sst,SSUM,0,ITEM,ST")
        o.append("*GET,sgp,SSUM,0,ITEM,GAP")
        o.append("*CFOPEN,%s/c2_D080_%s,txt" % (WORK.replace("\\","/"), lab))
        o.append("*VWRITE,spr,sst,sgp")
        o.append("(3E14.5)")
        o.append("*CFCLOS")
        o.append("allsel,all")
    for ai, rlab in [(1,"R3"),(2,"R2"),(3,"R1")]:
        o.append("asel,s,area,,%d$nsla,s,1" % ai)
        o.append("nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX")
        o.append("nsort,uy,,1$*GET,uymin,SORT,0,MIN$*GET,uymax,SORT,0,MAX")
        o.append("*CFOPEN,%s/c2_D080_ring%s,txt" % (WORK.replace("\\","/"), rlab))
        o.append("*VWRITE,uxmin,uxmax,uymin,uymax")
        o.append("(4E14.5)")
        o.append("*CFCLOS")
        o.append("allsel,all")
    o.append("finish")
    return "\n".join(o) + "\n"

text = build()
reasons = []
if "tb," in text.lower(): reasons.append("TB present")
if "mp,ex,2,420" not in text: reasons.append("PTFE EX missing")
if text.count("172") < 9: reasons.append("172 count low")
if text.count("169") < 9: reasons.append("169 count low")
if text.count("d,all,uy,0") != 1: reasons.append("rear UY BC count")
precheck = {"pass": len(reasons)==0, "reasons": reasons}
print("precheck", precheck)
if precheck["pass"]:
    io.open(os.path.join(WORK, "c2_d080.inp"), "w", encoding="utf-8", newline="\n").write(text)
    json.dump(precheck, io.open(os.path.join(WORK,"precheck.json"),"w",encoding="utf-8"), ensure_ascii=False)
    print("written ->", os.path.join(WORK,"c2_d080.inp"))
else:
    print("BLOCKED")
