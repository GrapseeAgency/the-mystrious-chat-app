"""Portable whole-stage evergreen source based on the recovered AP3 plant graph.

This additive source preserves AP3's original identities, clocks, positions,
organic welded trunk/root/scaffold and true foliage/reproductive schedules.
It prepares all active distal woody axes rather than cropping the crown to
an audited core. Distal sleeves use parallel-transport rings along the actual
developing arc; their inner base meets the original parent centreline.
Their external union/global contact and visual acceptance are NOT claimed.
No native launch, no dependency on old temporary .blend or typed packs.
"""
import argparse, hashlib, json, math, sys
from pathlib import Path
D=Path(__file__).resolve().parent
E=D/"ap3-integrated-engine-source"
sys.path.insert(0,str(E))
from plant_graph import graph, ArcPath, add, sub, mul, norm, unit, dot, cross, length_fraction, depth_fraction, living_mount_site, source_mounted_tracks
from vascular_skin_final import Skin
from animation_plan import (branch_rows,scale_rows,visibility_rows,pioneer_rows,
  upper_individual_leaf_rows,foliage_rows,renewal_rows,seasonal_renewal_site,
  flower_rows,flower_open_rows,foliage_turnover_rows,flower_senescence_rows,
  fruit_maturity_rows,capsule_dehiscence_rows,evaluated_scalar_rows,
  second_year_reproductive_plan)

SPECIES=("rhododendron-arboreum","camellia-japonica")
DATES=(1,37,85,115,188,330,390,406,540,620,700,720)
EPS=1e-10

def H(x):
    return hashlib.sha256(json.dumps(x,separators=(",",":"),sort_keys=True,allow_nan=False).encode()).hexdigest()

def normalized_value(rows,f):
    return float(evaluated_scalar_rows(scale_rows(rows),f))

def scalar(rows,f):
    return float(evaluated_scalar_rows(rows,f))

def active_scale(rows,f):
    r=scale_rows(rows);w=float(evaluated_scalar_rows(r,f))
    hide=next(v for k,v in reversed(visibility_rows(r)) if k<=f)
    return w if not hide and w>0.00001 else 0.

def reject(v,t):
    return sub(v,mul(t,dot(v,t)))

def start_normal(t):
    e=(0.,0.,1.) if abs(t[2])<.8 else (0.,1.,0.)
    return unit(reject(e,t))

def ring_normal(last_n,last_t,t):
    # Minimal-rotation transport (Rodrigues), not a discontinuous reference-axis switch.
    q=cross(last_t,t);s=norm(q);c=max(-1.,min(1.,dot(last_t,t)))
    if s<1e-10:
        x=last_n if c>0 else start_normal(t)
    else:
        a=mul(q,1/s)
        x=add(add(mul(last_n,c),mul(cross(a,last_n),s)),mul(a,dot(a,last_n)*(1-c)))
    x=reject(x,t)
    return unit(x) if norm(x)>EPS else start_normal(t)

def section_path(a,f):
    """Existing measured path sampled at the exact native growth fraction.
    Retain every original section between start and the real moving frontier.
    """
    l,d=branch_rows(a);front=scalar(l,f);dep=scalar(d,f)
    if front<=1e-6 or f<a.birth:return (),(),(),front,dep
    arc=ArcPath(a.points,a.radii)
    us=[u for u in arc.us if u<front-1e-10]+[front]
    if len(us)<2 or us[-1]-us[0]<=EPS:return (),(),(),front,dep
    P=[];T=[];R=[]
    for u in us:
        p,t,r=arc.at(u)
        P.append(tuple(p));T.append(tuple(t));R.append(float(r*dep))
    # Existing original taper and cambial depth; transient young growing
    # frontier has a rounded narrow meristem instead of an open flat pipe.
    if front<.999999:
        w=max(0.,min(1.,(front-.94)/.06))
        R[-1]*=.48+.52*w*w*(3-2*w)
    return tuple(P),tuple(T),tuple(R),front,dep

def distal_shell(a,f):
    P,T,R,front,dep=section_path(a,f)
    if not P:return None
    sides=10 if a.order<=3 else 8
    V=[];F=[];n=start_normal(T[0]);pt=T[0]
    for i,(p,t,r) in enumerate(zip(P,T,R)):
        if i:n=ring_normal(n,pt,t)
        b=unit(cross(t,n));pt=t
        # Smooth living ellipse, restrained nonperiodic bark-grain variation;
        # scale by actual width and do not inflate the original leaf donor.
        u=i/max(1,len(P)-1)
        phase=(a.id*.6180339887498948)%1*math.tau
        oval=.035*math.sin(phase+u*1.8)*math.sin(math.pi*u)
        for j in range(sides):
            z=math.tau*j/sides
            rr=r*(1+.018*math.sin(3*z+phase+u*2.1)*math.sin(math.pi*u))
            V.append(add(p,add(mul(n,rr*(1+oval)*math.cos(z)),mul(b,rr*(1-oval)*math.sin(z)))))
    for i in range(len(P)-1):
        k=i*sides
        for j in range(sides):
            l=(j+1)%sides
            F.append((k+j,k+l,k+sides+l,k+sides+j))
    F.append(tuple(reversed(range(sides))))
    F.append(tuple(range((len(P)-1)*sides,len(P)*sides)))
    return dict(axis=a.id,parent=a.parent,station=a.station,birth=a.birth,end=a.end,
                order=a.order,kind=a.kind,front=front,depth=dep,
                points=P,base_radius=R[0],tip_radius=R[-1],vertices=V,faces=F)

def site_tissues(s,rho,f):
    kind="upper" if s.get("individual_upper") else "pioneer" if s.get("interim") else "foliage"
    rows=upper_individual_leaf_rows(s) if kind=="upper" else pioneer_rows(s) if kind=="pioneer" else foliage_rows(s)
    out=[]
    w=active_scale(rows,f)
    if w:
        a=dict(kind=kind,scale=w,senescence=scalar(foliage_turnover_rows(s,rho),f) if kind=="foliage" and seasonal_renewal_site(s,rho) else 0.)
        out.append(a)
    if kind!="foliage":return out
    if seasonal_renewal_site(s,rho):
        w=active_scale(renewal_rows(s,rho),f)
        if w:out.append(dict(kind="renewal",scale=w))
    if s["flower"]:
        bud,flower,fruit,_=flower_rows(s,rho)
        for k,rr in (("bud",bud),("flower",flower),("fruit",fruit)):
            w=active_scale(rr,f)
            if not w:continue
            item=dict(kind=k,scale=w)
            if k=="flower":
                item.update(open=scalar(flower_open_rows(s,rho),f),senescence=scalar(flower_senescence_rows(s,rho),f))
            if k=="fruit":
                item.update(maturity=scalar(fruit_maturity_rows(s,rho),f),dehiscence=scalar(capsule_dehiscence_rows(s,rho),f))
            out.append(item)
    return out

def stage(slug,frame,with_core=True,with_distal=True):
    assert slug in SPECIES and 1<=int(frame)<=720
    frame=int(frame);cfg,axes,sites=graph(slug);rho=slug.startswith("rho")
    skin=Skin(cfg,axes,slug)
    core=skin.positions(frame) if with_core else ()
    tracks=source_mounted_tracks(skin,axes,sites,slug,[frame])
    distal=[]
    for a in axes:
        if a.id in skin.plans:continue
        row=distal_shell(a,frame)
        if row is not None:
            if not with_distal:
                row={k:v for k,v in row.items() if k not in ("vertices","faces")}
            distal.append(row)
    actors=[]
    for i,s in enumerate(sites):
        tissues=site_tissues(s,rho,frame)
        if not tissues:continue
        delta=dict(tracks[i])[frame] if i in tracks else (0.,0.,0.)
        r=dict(site=i,axis=s["axis"],birth=s["birth"],variant=s["variant"],
               phase=s["phase"],station=s.get("station",1.),point=add(s["point"],delta),
               tangent=s["tangent"],tissues=tissues)
        actors.append(r)
    return dict(species=slug,frame=frame,cfg=cfg,axes=axes,sites=sites,skin=skin,core=core,
                distal=distal,actors=actors,tracks=tracks)

def summary(p):
    from collections import Counter
    ax=p["axes"];ss=p["sites"];actors=p["actors"];d=p["distal"];core=p["core"]
    c=Counter(t["kind"] for a in actors for t in a["tissues"])
    return dict(species=p["species"],frame=p["frame"],actual_source_axis_count=len(ax),
        actual_source_site_count=len(ss),current_active_legacy_axis_count=len(d),
        actual_welded_core_points=len(core),actual_welded_core_faces=len(p["skin"].faces),
        actual_active_original_source_owners=len(actors),actual_tissues=dict(c),
        active_source_owner_and_clock_digest=H(actors),
        full_axis_clock_digest=H([(a.id,a.parent,a.station,a.birth,a.end)for a in ax]),
        actual_rooted_core_sha256=H(core) if core else None,
        actual_distal_axes_digest=H(d),scope="Whole original AP3 stage source; physical global distal junction/full donor contacts, native, art and lifecycle acceptance not claimed")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--species",required=True,choices=SPECIES)
    parser.add_argument("--frame",type=int,required=True);parser.add_argument("--receipt",type=Path,required=True)
    a=parser.parse_args();assert not a.receipt.exists()
    p=stage(a.species,a.frame);r=summary(p)
    a.receipt.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
    print(json.dumps(r,sort_keys=True),flush=True)
