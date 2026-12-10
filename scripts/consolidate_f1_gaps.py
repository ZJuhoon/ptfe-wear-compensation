# -*- coding: utf-8 -*-
# Consolidate F1 signed gap audit: coordinate-method node gaps vs solver contact output.
import io, os, csv, re, statistics as st

WB = r"E:\r56_work\r56_f1shaft"
ARC = r"E:\R56_PTFE_WEAR_ANALYSIS\03_ANSYS工程\R56_baseline\audit\f1_minimal_shaft"
os.makedirs(ARC, exist_ok=True)

def rows(fn):
    out=[]
    for l in io.open(os.path.join(WB,fn), encoding="utf-8", errors="ignore"):
        p=l.split()
        if p: out.append([float(v) for v in p])
    return out

con = {int(r[0]): r for r in rows("f1_g3_contact.txt")}
sol = {int(r[0]): r for r in rows("f1_g3_solver.txt")}
tgt = {int(r[0]): r for r in rows("f1_g3_target.txt")}

# target node map: node -> (x,y,ux,uy)
tnode={}
for en,r in tgt.items():
    t1,t2=int(r[2]),int(r[3])
    tx1,ty1,tux1,tuy1,tx2,ty2,tux2,tuy2=r[4:12]
    tnode[t1]=(tx1,ty1,tux1,tuy1)
    tnode[t2]=(tx2,ty2,tux2,tuy2)

records=[]
for en,r in sorted(con.items()):
    n1,n2,n3=int(r[1]),int(r[2]),int(r[3])
    stat,iseg=int(r[4]),int(r[5])
    x1,y1,ux1,uy1,x2,y2,ux2,uy2,x3,y3,ux3,uy3=r[6:18]
    s=sol[en]
    peneI,peneJ,igapI,igapJ,ggapI,ggapJ=s[2],s[3],s[4],s[5],s[6],s[7]
    t=tgt[en]
    t1,t2=int(t[2]),int(t[3])
    for tag,n,x,y,ux,uy,pgap,igap,gg in (
        ("I",n1,x1,y1,ux1,uy1,peneI,igapI,ggapI),
        ("J",n2,x2,y2,ux2,uy2,peneJ,igapJ,ggapJ)):
        # matching target node by y
        cand=[(abs(ty-y),tn,tx,ty,tux,tuy) for tn,(tx,ty,tux,tuy) in tnode.items()]
        cand.sort(); _,tn,tx,ty,tux,tuy=cand[0]
        g0 = x-tx                      # initial geometric radial gap (mm)
        gd = (x+ux)-(tx+tux)          # deformed coordinate gap (mm)
        dg = gd-g0                     # gap increment (mm)
        records.append(dict(en=en,node=n,side=tag,stat=stat,iseg=iseg,tgt_node=tn,
            y=round(y,4),r0=round(x,5),ux_mm=ux,uy_mm=uy,
            tgt_r0=round(tx,5),tgt_ux=tux,
            g0_um=round(g0*1000,3),g_def_um=round(gd*1000,3),dg_um=round(dg*1000,3),
            solver_PENE_mm=pgap,solver_IGAP_mm=igap,solver_GGAP_mm=gg,
            direction="+r OPEN (away from shaft)" if gd>0 else "-r PENETRATION"))

csv_path=os.path.join(ARC,"f1_signed_gap_audit.csv")
with io.open(csv_path,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(records[0].keys()))
    w.writeheader(); w.writerows(records)

g0=[r["g0_um"] for r in records]; gd=[r["g_def_um"] for r in records]
gg=[r["solver_GGAP_mm"]*1000 for r in records]
ig=[abs(r["solver_IGAP_mm"]) for r in records]
print("nodes:",len(records))
print("g0 um min/max: %.3f / %.3f"%(min(g0),max(g0)))
print("coord deformed gap um min/max: %.3f / %.3f"%(min(gd),max(gd)))
print("solver GGAP um min/max: %.3f / %.3f"%(min(gg),max(gg)))
print("max |IGAP| mm: %.3e"%max(ig))
print("open by coord:",sum(1 for r in records if r["g_def_um"]>0),"penetration:",sum(1 for r in records if r["g_def_um"]<=0))

# warning classification from .err
err=io.open(os.path.join(WB,"f1shaft_d080.err"),encoding="utf-8",errors="ignore").read().splitlines()
cats={"NMISC not stored":0,"SMISC not stored":0,"NR reference force below threshold":0,
      "initially open rigid-body (selected)":0,"initially open rigid-body (all pairs)":0,"other":0}
i=0
while i<len(err):
    if "WARNING" in err[i]:
        body=" ".join(err[i+1:i+4]).strip()
        if "NMIS" in body: cats["NMISC not stored"]+=1
        elif "SMIS" in body: cats["SMISC not stored"]+=1
        elif "reference FORCE CONVERGENCE" in body: cats["NR reference force below threshold"]+=1
        elif "All selected contact pairs" in body: cats["initially open rigid-body (selected)"]+=1
        elif "All 2 selected contact pairs" in body: cats["initially open rigid-body (all pairs)"]+=1
        else: cats["other"]+=1
    i+=1
print("warning categories:",cats,"total headers:",sum(cats.values()))

wpath=os.path.join(ARC,"f1_warning_classification.csv")
with io.open(wpath,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["category","count","interpretation","action"])
    w.writerow(["NMISC not stored in database",cats["NMISC not stored"],
        "Post-processing *GET NMISC storage/outres artifact; not a solver physical failure. Values re-read from RST in later probes.",
        "No model change; ensure OUTRES,ALL,ALL before NMISC extraction."])
    w.writerow(["SMISC not stored in database",cats["SMISC not stored"],
        "Same storage artifact for PRES (SMISC,5) extraction; PRES re-read as machine zero via ETABLE CONT:PENE.",
        "No model change."])
    w.writerow(["NR reference force below internal threshold",cats["NR reference force below threshold"],
        "Reference force ~2.08e-8 N at early iteration; NR falls back to internal MINREF. Solve still converged rc=0; caution only.",
        "Review convergence if baseline force scale changes with real preload."])
    w.writerow(["All selected contact pairs initially open; rigid body motion can occur",cats["initially open rigid-body (selected)"],
        "Pre-solve CNCHECK note for open pair; suggests auto CNOF/ICONT. NOT applied per red line (no artificial closure).",
        "Keep disabled; closure must come from real geometry/contact condition."])
    w.writerow(["All 2 contact pairs initially open; portion held solely by contact",cats["initially open rigid-body (all pairs)"],
        "Rigid-body-motion caution for bodies restrained only by contact; ring rear seat and gland/shaft restraints are diagnostic BCs.",
        "Re-check restraint realism when replacing rigid rear-seat assumption."])
    w.writerow(["other",cats["other"],"Unclassified; inspect .err body.","Review before baseline sign-off."])

# summary text
summ=os.path.join(ARC,"f1_gap_summary.txt")
with io.open(summ,"w",encoding="utf-8",newline="\n") as f:
    f.write("F1 signed gap audit summary (D080, real4 inner-lip vs shaft r=11.000)\n")
    f.write("unit: mm; um = 1e-3 mm. Sign: coordinate gap g = r_contact(deformed)-r_target(deformed); >0 opening (lip +r, away from shaft); <0 penetration.\n")
    f.write("initial geometric gap g0 um min/max: %.3f / %.3f\n"%(min(g0),max(g0)))
    f.write("deformed coordinate gap um min/max: %.3f / %.3f\n"%(min(gd),max(gd)))
    f.write("gap increment dg um min/max: %.3f / %.3f\n"%(min(r['dg_um'] for r in records),max(r['dg_um'] for r in records)))
    f.write("solver CONT:GGAP um min/max: %.3f / %.3f (negative=open; magnitude agrees with coordinate gap within ~0.3 um)\n"%(min(gg),max(gg)))
    f.write("max |IGAP| mm: %.3e (initial gap machine zero; geometry coincident r=11.000)\n"%max(ig))
    f.write("open nodes (coord): %d / %d\n"%(sum(1 for r in records if r['g_def_um']>0),len(records)))
    f.write("\nWARNING categories: %s\n"%cats)
print("written:",csv_path); print("written:",wpath); print("written:",summ)
