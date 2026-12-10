# -*- coding: ascii -*-
# P2: single R3 ring + original deformable housing rectangle, isolated target diagnostic.
# P2a: housing UX=0 only (replicates baseline passive support: UY free).
# P2b: housing UX=0 + bottom edge UY=0 (EXPLICIT diagnostic restraint, not an
#       installation BC; recorded separately).
# Keeps C1a geometry/material/load/contact defaults. Baseline & C1a untouched.
import io, os, subprocess, time, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ANSYS = r"D:\Program Files\ANSYS Inc25\v252\ANSYS\bin\winx64\ANSYS252.exe"
BASE = [(11.00,-8.45),(11.00,-5.95),(11.00,-3.45),(11.62,-2.95),(12.25,-2.45),
        (12.87,-1.95),(13.50,-1.45),(14.13,-1.95),(14.75,-2.45),(15.38,-2.95),
        (16.00,-3.45),(16.00,-5.95),(16.00,-8.45),(14.75,-7.45),(13.50,-6.45),
        (12.25,-7.45)]

def build(variant, disp):
    # variant: "p2a" UX-only passive; "p2b" UX + bottom UY diagnostic
    w = ("P2a R3 ring + deformable housing UX-only passive" if variant == "p2a"
         else "P2b R3 ring + deformable housing UX+bottomUY DIAGNOSTIC restraint")
    o = ["/batch", "/config,noeldb,1",
         "/title,%s D080 disp=%.3f diagnostic copy" % (w, disp),
         "/prep7", "et,1,183", "keyopt,1,3,1",
         "mp,ex,1,206000$mp,prxy,1,0.30$mp,dens,1,7.85e-9",
         "mp,ex,2,420$mp,prxy,2,0.40$mp,dens,2,2.21e-9",
         "mp,mu,1,0.08"]
    for i, (r, z) in enumerate(BASE):
        o.append("k,%d,%.3f,%.3f" % (101 + i, r, z))
    for i in range(16):
        o.append("l,%d,%d" % (101 + i, 101 + (i + 1) % 16))
    # gland wedge (deformable steel, axial load path)
    o += ["k,501,11.20,-3.133$k,502,13.50,-1.400$k,503,15.80,-3.133$k,504,15.80,0.000$k,505,11.20,0.000",
          "l,501,502$l,502,503$l,503,504$l,504,505$l,505,501"]
    # deformable housing rectangle (baseline area6 geometry): r 16.00-16.20, y -18.45..-1.45
    o += ["k,611,16.000,-18.450$k,612,16.200,-18.450$k,613,16.200,-1.450$k,614,16.000,-1.450",
          "l,611,612$l,612,613$l,613,614$l,614,611"]
    o += ["lsel,s,line,,1,16$al,all",
          "lsel,s,line,,17,21$al,all",
          "lsel,s,line,,22,25$al,all",
          "allsel,all", "esize,0.25",
          "asel,s,area,,1$mat,2$amesh,1",
          "asel,s,area,,2$mat,1$amesh,2",
          "asel,s,area,,3$mat,1$amesh,3",
          "allsel,all"]
    o += ["et,2,172$et,3,169$et,14,172$et,15,169"]
    # axial gland-R3 V pair real1 (same as baseline/C1a)
    o += ["lsel,s,line,,3,10$nsll,s,1$type,2$real,1$esurf", "allsel,all",
          "lsel,s,line,,17,18$nsll,s,1$type,3$real,1$esurf", "allsel,all"]
    # radial outer pair real7: contact ring outer lines 11,12; target housing line25 r=16
    o += ["lsel,s,line,,11,12$nsll,s,1$type,14$real,7$esurf", "allsel,all",
          "lsel,s,line,,25$nsll,s,1$type,15$real,7$esurf", "allsel,all"]
    # BC: assumed rigid rear seat R3 rear V; gland top displacement
    o += ["lsel,s,line,,13,16$nsll,s,1$cm,N_rear,node$d,all,uy,0", "allsel,all",
          "lsel,s,line,,20$nsll,s,1$cm,N_glnd,node$d,all,uy,%.4f" % disp, "allsel,all"]
    # housing passive BC
    o += ["asel,s,area,,3$nsla,s,1$d,all,ux,0", "allsel,all"]
    if variant == "p2b":
        # DIAGNOSTIC restraint: housing bottom edge UY=0 only; flagged, not installation BC
        o += ["lsel,s,line,,22$nsll,s,1$cm,N_hbot,node$d,all,uy,0", "allsel,all"]
    o += ["cncheck,detail", "cncheck,summary"]
    o += ["/solu", "antype,static", "nlgeom,on",
          "nsubst,20,60,5", "nropt,full", "outres,all,all", "solve", "finish"]
    wpath = WORKMAP[variant].replace("\\", "/")
    o += ["/post1", "set,last",
          "esel,s,type,,14",
          "*get,mn,ELEM,0,NUM,MIN", "*get,mx,ELEM,0,NUM,MAX",
          "*cfopen,%s/%s_D080_radial,txt" % (wpath, variant),
          "*do,en,mn,mx",
          "*get,stat,ELEM,en,NMISC,19",
          "*get,iseg,ELEM,en,NMISC,23",
          "*get,pres,ELEM,en,SMISC,5",
          "*get,carea,ELEM,en,NMISC,27",
          "*get,cnfx,ELEM,en,NMISC,21",
          "*get,cnfy,ELEM,en,NMISC,22",
          "*vwrite,en,stat,iseg,pres,carea,cnfx,cnfy",
          "(7E16.7)", "*enddo", "*cfclos",
          "esel,s,type,,2$etable,prs,CONT,PRES$ssum$*GET,axp,SSUM,0,ITEM,PRS",
          "cmsel,s,N_glnd,node$prrsol",
          "cmsel,s,N_rear,node$prrsol",
          "allsel,all",
          "asel,s,area,,1$nsla,s,1$nsort,ux,,1$*GET,uxmin,SORT,0,MIN$*GET,uxmax,SORT,0,MAX",
          "nsort,uy,,1$*GET,uymin,SORT,0,MIN$*GET,uymax,SORT,0,MAX",
          "*cfopen,%s/%s_D080_ring,txt" % (wpath, variant),
          "*vwrite,uxmin,uxmax,uymin,uymax,axp", "(5E16.7)", "*cfclos",
          "allsel,all",
          "asel,s,area,,3$nsla,s,1$nsort,ux,,1$*GET,huxmin,SORT,0,MIN$*GET,huxmax,SORT,0,MAX",
          "nsort,uy,,1$*GET,huymin,SORT,0,MIN$*GET,huymax,SORT,0,MAX",
          "*cfopen,%s/%s_D080_housing,txt" % (wpath, variant),
          "*vwrite,huxmin,huxmax,huymin,huymax", "(4E16.7)", "*cfclos",
          "finish"]
    return "\n".join(o) + "\n"

WORKMAP = {"p2a": r"E:\r56_work\r56_p2a", "p2b": r"E:\r56_work\r56_p2b"}
for variant in ("p2a", "p2b"):
    WORK = WORKMAP[variant]
    os.makedirs(WORK, exist_ok=True)
    inp = os.path.join(WORK, "%s_D080.inp" % variant)
    io.open(inp, "w", encoding="utf-8", newline="\n").write(build(variant, -0.080))
    out = os.path.join(WORK, "%s_d080.out" % variant)
    t0 = time.time()
    p = subprocess.run([ANSYS, "-b", "-i", inp, "-o", out, "-j", "%s_d080" % variant,
        "-dir", WORK, "-np", "1"], cwd=WORK, capture_output=True, text=True, timeout=300)
    print(variant, "rc=", p.returncode, "sec=", round(time.time()-t0, 1))
    if p.stderr:
        print(p.stderr[-200:])
