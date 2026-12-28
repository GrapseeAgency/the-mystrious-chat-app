#!/usr/bin/env python3
"""Bounded source-contact screen of 16 actual Ginkgo juvenile leaf candidates.
Uses exact G V3 real woody keys, all actual wood source faces in the local
AABB, both original quad diagonals, complete actual lamina donor triangles,
all original nearby born source leaves. Static midsummer rest with actual
source growth scale only; no native/wind/continuous acceptance. Only exact
own seat incident faces and 2.5 mm proximal point contact permitted, never
whole host or full petiole exclusion. Preserve all negative evidence.
"""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from derive_ginkgo_dec28_juvenile_radial_leaf_display_source import CACHE,AGES,sha,need
from derive_ginkgo_dec28_juvenile_leaf_minimal_3d_rest_candidate import matrix
R=Path(__file__).resolve().parent.parent;STOCK=R/'autumn-gold-ginkgo-v51-cambial-crown';sys.path.insert(0,str(STOCK))
from botanical_geometry import lamina
STOCK_SHA='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4'
SPIN='a19d5a81b2f3e7ddb8a9746eef7cea99d2f512ebb8d400e1f0d7044edcfd0123'
MIN3='5ba0035291733ff455e9b44820d86dc8e49d7a2172835fe16c204ddae4e9e8ae'
EPS=1.e-9
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def triangulate(f,d):
 if len(f)==4 and d:return [(f[0],f[1],f[3]),(f[1],f[2],f[3])]
 return [(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
def seg_hits(A,B,T):
 """Strict transverse Moller–Trumbore segment/triangle contact, excluding
 exact tangencies just as earlier source strict crossing predicates."""
 e=B-A;d1=T[:,1]-T[:,0];d2=T[:,2]-T[:,0];h=np.cross(e,d2);det=np.einsum('ij,ij->i',d1,h);nz=np.abs(det)>1e-15;inv=np.divide(1.,det,out=np.zeros_like(det),where=nz);s=A-T[:,0];u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,d1);v=np.einsum('ij,ij->i',e,q)*inv;t=np.einsum('ij,ij->i',d2,q)*inv
 hit=nz&(u>EPS)&(v>EPS)&(u+v<1-EPS)&(t>EPS)&(t<1-EPS)
 return hit,A+e*t[:,None]
def contacts(A,B,seat=None,own=None,roles=None):
 alo=A.min(1);ahi=A.max(1);blo=B.min(1);bhi=B.max(1);strict=allowed=checks=0
 for start in range(0,len(A),32):
  aa=A[start:start+32];lo=alo[start:start+32];hi=ahi[start:start+32]
  for stop in range(0,len(B),512):
   bb=B[stop:stop+512];i,j=np.nonzero(np.all((lo[:,None,:]<=bhi[None,stop:stop+512,:]+EPS)&(hi[:,None,:]>=blo[None,stop:stop+512,:]-EPS),axis=2));checks+=len(i)
   if not len(i):continue
   x=aa[i];y=bb[j];hit=np.zeros(len(i),bool);bad=np.zeros(len(i),bool)
   permit=(own[j+stop] & (roles[i+start]==1)) if own is not None else np.zeros(len(i),bool)
   for k in range(3):
    for t,u in ((x,y),(y,x)):
     h,P=seg_hits(t[:,k],t[:,(k+1)%3],u);hit|=h
     ok=permit & (np.linalg.norm(P-seat[None,:],axis=1)<=.0025) if seat is not None else permit
     bad|=h&~ok
   strict+=int(bad.sum());allowed+=int((hit&~bad).sum())
 return strict,allowed,checks
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','spin','minimal3','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists() and sha(a.spin)==SPIN and sha(a.minimal3)==MIN3 and sha(STOCK/'botanical_geometry.py')==STOCK_SHA,'exact source candidate and actual original lamina generator')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact complete original source cache');doc=json.loads(cm.read_bytes())
 def member(n):
  f=a.cache/n;rec=doc['members'][n];need(f.is_file() and not f.is_symlink() and f.stat().st_size==rec['bytes'] and sha(f)==rec['sha256'],'actual source cache member '+n);return f
 leaf,repro=json.loads(member('Original-Organ-Rows.json').read_bytes());nv=doc['expected_source_counts'][0];off=np.memmap(member('Face-Offsets.i32le'),dtype='<i4',mode='r');flat=np.memmap(member('Face-Indices.i32le'),dtype='<i4',mode='r')
 spin=json.loads(a.spin.read_bytes());three=json.loads(a.minimal3.read_bytes());patch={}
 for q in spin['candidate_rows']:
  if q['candidate_spin']!=q['original_spin']:patch[q['index']]=[q['original_tilt'],q['original_roll'],q['candidate_spin']]
 for q in three['new_3d_candidates']:patch[q['index']]=q['candidate_angles']
 need(len(patch)==16 and not three['remaining_held'],'exact complete candidate roster')
 roster={q['index']:q for q in leaf};need(all(k in roster for k in patch),'original stable source actors')
 donors={}
 for i in range(4):
  V,F,M=lamina('ginkgo',i);F0=[t for f in F for t in triangulate(f,0)];roles=np.asarray([m for f,m in zip(F,M) for t in triangulate(f,0)],int);donors[i]=(np.asarray(V,float),np.asarray(F0,np.int32),roles)
 rows=[];holds=[]
 for age in AGES:
  V=np.memmap(member('Wood-Age-'+format(age,'.3f').replace('.','p')+'.f32le'),dtype='<f4',mode='r',shape=(nv,3))
  # Candidate local AABB preselection, no truncation of original wood or
  # original neighboring leaf hosts. All original face bounds are reduced
  # from every actual original vertex; narrow queries restricted to local
  # region only.
  faceLo=np.minimum.reduceat(V[flat],off[:-1],axis=0);faceHi=np.maximum.reduceat(V[flat],off[:-1],axis=0)
  born=[q for q in leaf if q['age']<=age];seat=np.asarray([V[q['host']] for q in born]);z=seat[:,2];fac=np.array([q['scale'] for q in born])*np.where(np.array([q['spur']==-1 for q in born]),1-sm(.30,.50,age),sm(np.array([q['age'] for q in born]),np.array([q['age']+.071 for q in born]),age)*sm(.055,.175,z));active=fac>.018;born=[q for q,k in zip(born,active) if k];seat=seat[active];fac=fac[active]
  idx={q['index']:i for i,q in enumerate(born)}
  def actual(i,new):
   q=born[i];angles=patch.get(q['index'],[q['tilt'],q['roll'],q['spin']]) if new else [q['tilt'],q['roll'],q['spin']]
   pts,tri,roles=donors[q['variant']];return (seat[i]+fac[i]*(pts@matrix(*angles).T))[tri],roles
  for lid in patch:
   if lid not in idx:continue
   i=idx[lid];q=born[i];p0,roles=actual(i,False);p1,_=actual(i,True);L=np.minimum(p0.min((0,1)),p1.min((0,1)));H=np.maximum(p0.max((0,1)),p1.max((0,1)))
   ids=np.flatnonzero(np.all((faceLo<=H+EPS)&(faceHi>=L-EPS),axis=1));F=[flat[off[k]:off[k+1]].tolist() for k in ids];wo=[];wn=[];ac=[];bc=[]
   for d in (0,1):
    t=[x for f in F for x in triangulate(f,d)];T=V[np.asarray(t,np.int32)].astype(float);own=np.asarray([q['host'] in f for f in F for t in triangulate(f,d)],bool)
    aa=contacts(p0,T,seat[i],own,roles);bb=contacts(p1,T,seat[i],own,roles);wo.append(aa[0]);wn.append(bb[0]);ac.append(aa[1]);bc.append(bb[1])
   # Full donor bounding sphere for every nearby live leaf, not only 30.
   reach=np.array([np.max(np.linalg.norm(donors[q2['variant']][0],axis=1)) for q2 in born])*fac
   near=np.flatnonzero(np.all((seat-reach[:,None]<=H+EPS)&(seat+reach[:,None]>=L-EPS),axis=1));po=pn=0;witness=[]
   for j in near:
    if i==j:continue
    Q0,_=actual(j,False);Q1,_=actual(j,True);ca=contacts(p0,Q0)[0];cb=contacts(p1,Q1)[0];po+=ca;pn+=cb
    if cb>ca:witness.append({'other_stable_id':born[j]['index'],'old':ca,'new':cb})
   row={'age':age,'stable_leaf_id':lid,'actual_original_host':q['host'],'actual_local_wood_faces':len(ids),'actual_born_nearby_leaf_count':len(near)-1,'old_strict_wood_crossing_pairs':wo,'new_strict_wood_crossing_pairs':wn,'old_intentional_own_seat_pairs':ac,'new_intentional_own_seat_pairs':bc,'old_strict_other_leaf_pairs':po,'new_strict_other_leaf_pairs':pn,'new_increased_leaf_contact_witnesses':witness}
   rows.append(row)
   if any(b>a for a,b in zip(wo,wn)) or witness:holds.append(row)
  print(age,len(rows),len(holds),flush=True)
 j={'schema':'anuxeve.ginkgo.dec28-actual-juvenile-source-static-physical-contact-screen','exact_original_source_cache_sha256':CACHE,'exact_spin_source_sha256':SPIN,'exact_3d_source_sha256':MIN3,'actual_changed_leaf_count':len(patch),'actual_source_date_rows':rows,'held':holds,'scope':'All actual nearby original G V3 wood faces both diagonals, actual four original lamina donors, every actual nearby born summer-rest leaf, actual source age scale under fully open summer. Native evaluated clock/wind and continuous geometry remain held. New candidate must not increase strict physical contacts at each old actual source pose; inherited contacts are not misreported as clear.'}
 a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(rows),len(holds),flush=True)
 if holds:raise SystemExit(3)
if __name__=='__main__':main()
