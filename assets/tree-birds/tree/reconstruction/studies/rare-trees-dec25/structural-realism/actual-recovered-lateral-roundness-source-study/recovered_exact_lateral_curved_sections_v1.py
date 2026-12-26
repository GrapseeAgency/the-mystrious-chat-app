"""Source-only physical rounding of five archived, real lateral-root candidates.

The native parent, 143 original root vertices and their original absolute-key
identity were lost locally in the Dec 26 reset. They are NOT reconstructed here.
Use only the 56 actual stored appended vertices in the immutable Git source
and exact prior helper topology. Add the mixed 8→16 ring transition AFTER
the welded collar; preserve all 199 existing vertex IDs and key values.
The same original source dates and fully buried topology switch remain.
This module is deterministic, has no bpy, and produces only readable data
when explicitly called. A future native author must bind original parent
geometry and re-prove full wood/organ/soil contact before use.
"""
from pathlib import Path
from collections import Counter
import hashlib
import json
import math
import numpy as np

OLD=143
N=7
SIDES=8
NEW_START=OLD+N*SIDES
CASES=("original","separate_crest_and_cap_source")
SOURCE_BRANCH_COMMIT="feec6fed69040ee585a6f072eb1e638821e55fb1"
SOURCE_PINS={
("jac",1,"original"):"c58680f5228ade9e017226260fe51ba16697a2bc75d85de7841968f81247d3f6",
("jac",1,"separate_crest_and_cap_source"):"dcff01b8a1c3f716c5799bcf56c41de760956f52467df519e9ac25d4f00c64ed",
("jac",2,"original"):"0f86312a3cc1a678ac69cf06ee8d4d66ec3121c5bef5e8880865f30ec1c6e018",
("jac",2,"separate_crest_and_cap_source"):"979d2b8865f112a0a78c0201bbbc0f9efcc016aab61dc2d4550eae495100a5cc",
("jac",5,"original"):"ce8a1f3591e1e8aec8030956e011a1b9bd34d030fdcf787a5a61a84d06df0b55",
("jac",5,"separate_crest_and_cap_source"):"36b7c9e5090ee346f4206d2f354bba99138ddd4115aaa5d0e6696694563f9e33",
("jac",6,"original"):"21a503a3158276bda9732e3ea30a70b2bc6e187fae771ac1d41e1f8de51981f8",
("jac",6,"separate_crest_and_cap_source"):"0326004fef21e49d431222d923529813b40f874d8d035768eb3a7c52467c13c9",
("silk",3,"original"):"f08c39cdc73175dcdc55160706384c4ee2c9381d7cecbd6c443928f77a077328",
("silk",3,"separate_crest_and_cap_source"):"b5c0af82b5bc3a2187e663714336b481aea93287413a243fe18036d7b46e7bcf"}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def hasharray(v): return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def source_path(base,sp,axis,case):
    return base/"actual-welded-lateral-root-emergence-source-study"/f"{sp}-focal-root-lateral-editable-native-key-source-attempt1"/f"root-{axis:02d}-{case}-focal-native-source-keys.json"
def read_source(base,sp,axis,case):
    p=source_path(base,sp,axis,case)
    assert digest(p)==SOURCE_PINS[sp,axis,case]
    a=json.loads(p.read_bytes())
    assert (a["species_slug"],a["actual_existing_owner_axis"],a["source_upstream_root_geometry_case"])==(sp,axis,case)
    assert a["actual_prior_root_vertex_count"]==OLD and a["actual_native_author_held"]
    raw=np.asarray(a["actual_new_only_local_native_source_absolute_key_xyz_m"],dtype="<f4")
    assert raw.shape==(55,N*SIDES,3)
    assert hasharray(raw)==a["exact_new_only_native_source_absolute_key_payload_sha256"]
    return a,raw
def mid(i,k):
    assert 1<=i<N
    return NEW_START+(i-1)*SIDES+k%SIDES
def old(i,k): return OLD+i*SIDES+k%SIDES

def body_8():
    return [(old(j,k),old(j,k+1),old(j+1,k+1),old(j+1,k)) for j in range(N-1) for k in range(SIDES)]+[tuple(old(N-1,k) for k in range(SIDES))]

def body_16():
    # A fixed 8-sided source collar stays exactly as published. Three triangles
    # carry each first existing body panel to the independently rounded next ring.
    f=[]
    for k in range(SIDES):
        a,b=old(0,k),old(0,k+1); u,v,m=old(1,k),old(1,k+1),mid(1,k)
        f.extend([(a,b,m),(a,m,u),(b,v,m)])
    for j in range(1,N-1):
        for k in range(SIDES):
            a,b=old(j,k),old(j,k+1);u,v=old(j+1,k),old(j+1,k+1)
            m,n=mid(j,k),mid(j+1,k)
            f.extend([(a,m,n,u),(m,b,v,n)])
    f.append(tuple(x for k in range(SIDES) for x in (old(N-1,k),mid(N-1,k))))
    return f

def topology(doc):
    stock=[tuple(x) for x in doc["actual_native_exact_root_helper_face_lists"]]
    oldbody=body_8()
    assert stock[-len(oldbody):]==oldbody
    candidate=stock[:-len(oldbody)]+body_16()
    # Exact original retained wood and all old welded collar faces survive.
    assert candidate[:len(stock)-len(oldbody)]==stock[:-len(oldbody)]
    edge=Counter(tuple(sorted((a,b))) for f in candidate for a,b in zip(f,f[1:]+f[:1]))
    directed=Counter((a,b) for f in candidate for a,b in zip(f,f[1:]+f[:1]))
    nv=NEW_START+(N-1)*SIDES
    assert set(x for f in candidate for x in f)==set(range(nv))
    assert all(v==2 for v in edge.values()) and all(directed[a,b]==directed[b,a]==1 for a,b in edge)
    assert nv-len(edge)+len(candidate)==2
    return candidate

def circle_midpoints(r):
    """Compute new physical, curved perimeter centres from a genuine 8-point ring.
    Least-squares circle centre in the actual ring plane. Use the existing
    radii at both endpoints (no generic radius or root-axis substitution).
    Exact collapsed dormant points are copied; source float32 points retained.
    """
    r=np.asarray(r,dtype="f8")
    centre0=r.mean(0)
    if np.max(np.linalg.norm(r-centre0,axis=1))<1e-10:
        assert np.max(np.linalg.norm(r-r[0],axis=1))<1e-10
        return np.repeat(r[:1],SIDES,axis=0)
    # Source ring is planar, derived from curl/tangent. The least-squares
    # fit removes apparent centroid skew when source azimuths are uneven.
    _,sing,vt=np.linalg.svd(r-centre0,full_matrices=False)
    # Use relative numbers; no large global xyz in fitting.
    q=(r-centre0)@vt[:2].T
    co=np.linalg.lstsq(np.column_stack([2*q,np.ones(SIDES)]),np.sum(q*q,axis=1),rcond=None)[0][:2]
    c=centre0+co@vt[:2]
    v=r-c
    radius=np.linalg.norm(v,axis=1)
    assert radius.min()>1.e-10 and radius.max()/radius.min()<1.15
    direction=v/radius[:,None]
    d=direction+np.roll(direction,-1,axis=0)
    d/=np.linalg.norm(d,axis=1)[:,None]
    target=c+d*((radius+np.roll(radius,-1))*.5)[:,None]
    # Preserve an exact radial curved midpoint, not linear midpoint subdivision.
    # Limit radius relief to the measured chord sagitta as a geometric check.
    chord=(r+np.roll(r,-1,axis=0))*.5
    assert float(np.linalg.norm(target-chord,axis=1).max())<=float(radius.max())*.40
    return target

def candidate(raw):
    oldr=raw.reshape(len(raw),N,SIDES,3)
    extra=np.stack([[circle_midpoints(row[j]) for j in range(1,N)] for row in oldr]).reshape(len(raw),(N-1)*SIDES,3).astype("<f4")
    out=np.concatenate([raw,extra],axis=1)
    assert np.array_equal(out[:,:N*SIDES],raw)
    return out

def interp(d,v,h):
    d=np.asarray(d);h=np.asarray(h,dtype="f8")
    i=np.clip(np.searchsorted(d,h,side="right")-1,0,len(d)-2)
    t=((h-d[i])/(d[i+1]-d[i])).reshape(-1,1,1)
    return v[i]*(1-t)+v[i+1]*t

def tri(faces,fan):
    out=[]
    for f in faces:
        q=f if fan==0 else f[1:]+f[:1]
        out.extend((q[0]-OLD,q[i]-OLD,q[i+1]-OLD) for i in range(1,len(q)-1))
    return np.asarray(out,dtype="i4")

def local_angles(r,faces):
    """Adjacent circumferential panel normal angle on the physical
    longitudinal skin only, omitting root collar and buried end cap.
    """
    out=[]
    # Native quads in same material ring band. Compare panel normals with
    # neighboring panels sharing a longitudinal edge, not triangulation seams.
    for fs in faces:
        ids=np.asarray(fs)-OLD
        x=r[ids]
        n=np.cross(x[1]-x[0],x[2]-x[0])+np.cross(x[2]-x[0],x[3]-x[0])
        ln=np.linalg.norm(n)
        if ln<=1e-16: continue
        out.append(n/ln)
    n=np.asarray(out)
    assert len(n)==len(faces)
    return np.rad2deg(np.arccos(np.clip(np.sum(n*np.roll(n,-1,axis=0),axis=1),-1.,1.)))

def metric(a,r):
    # Compare same developed middle/tipward ring bands (1→6) where
    # physical 16-point body exists. The stock 8→16 transition and old collar
    # are deliberately excluded, as their geometry has a different purpose.
    oldbody=body_8()[SIDES:-1]
    newbody=body_16()[3*SIDES:-1]
    assert len(oldbody)==40 and len(newbody)==80
    old=np.concatenate([local_angles(a,oldbody[i:i+8]) for i in range(0,len(oldbody),8)])
    new=np.concatenate([local_angles(r,newbody[i:i+16]) for i in range(0,len(newbody),16)])
    return (float(np.percentile(old,90)),float(np.percentile(new,90)),float(old.max()),float(new.max()))
