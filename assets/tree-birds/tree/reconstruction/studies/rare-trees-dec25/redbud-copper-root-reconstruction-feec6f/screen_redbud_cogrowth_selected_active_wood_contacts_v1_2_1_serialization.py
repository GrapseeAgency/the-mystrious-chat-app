#!/usr/bin/env python3
"""Bounded two-date source contact gate for substantial co-growth. Same
original nonadjacent triangle predicate as earlier Redbud source; exact
active face switches, original-vs-new rest/wind contact pair IDs, actual
triangulated grade. Not a chronology, actor, or native optical pass.
Do not run concurrently with other substantial source scans."""
import argparse,collections,hashlib,json,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from audit_redbud_new_tip_actual_saved_host_donor_v1 import H,F,J,need
from recompute_reconstructed_redbud_leaf_transfer import unpack
from build_root_clear_near_groundcover_source_v3 import read_keys
from redbud_juvenile_primary_co_growth_material_subtree_v1_2_monotone_age import CoGrowth
def pairscan(T,active,loc,points,exact_sat):
 """One sampled physical pose; strict source predicate, exact pair IDs.
 Unique pair set per pose. Any source cap overflow is held, not skipped."""
 P=points[T].astype(float);lo=P.min(1);hi=P.max(1);near=np.flatnonzero(active);loc=loc[active[loc]]
 if not len(loc):return np.empty((0,2),int),0
 regionlo=lo[loc].min(0);regionhi=hi[loc].max(0);near=near[((lo[near]<=regionhi)&(hi[near]>=regionlo)).all(1)]
 result=set();broad=0
 for i in range(0,len(loc),24):
  L=loc[i:i+24];u,v=np.nonzero(((lo[L,None]<=hi[near][None]+1e-9)&(hi[L,None]>=lo[near][None]-1e-9)).all(2));uu=L[u];vv=near[v]
  keep=~np.any(T[uu,:,None]==T[vv,None,:],axis=(1,2));uu=uu[keep];vv=vv[keep];broad+=len(uu)
  if broad>4_000_000:raise RuntimeError('bounded exact one-pose broadphase cap exceeded; source held')
  for j in range(0,len(uu),4096):
   a=uu[j:j+4096];b=vv[j:j+4096];ok=exact_sat(P[a],P[b])
   result.update(tuple(z) for z in np.sort(np.stack((a[ok],b[ok]),1),axis=1))
  if len(result)>200_000:raise RuntimeError('bounded actual contact identity cap exceeded; source held')
 return np.asarray(sorted(result),int).reshape(-1,2),broad
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','candidate','age-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--frames',choices=('82','106','both'),default='both');p.add_argument('--modes',choices=('rest','wind','both'),default='both');a=p.parse_args();need(np.__version__=='1.24.3' and a.out.is_absolute() and not a.out.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.candidate)=='5b4544f678556ac9e889c1b8680200134ff95f441457ce03a51d4b005e28282c' and H(a.age_proof)=='122aa304dff990c02390c42d1d34a89b4fcdc319f85fe34139aeec656d450fbb','actual original independently reopened source, exact two-date source candidate and actual exact age beta proof')
 st=J(a.stock);q=J(a.candidate);ap=J(a.age_proof);need(not q['held'] and ap['actualSelectedMeasuredSourceArcProxyMonotonic'] and len(ap['actualAllFiveSubstantiveTwoDateOriginalAgeBetaExact'])==5,'actual substantive two-date source arithmetic and same age beta')
 dates=(82,106) if a.frames=='both' else (int(a.frames),);modes=('rest','wind') if a.modes=='both' else (a.modes,);expected={r['frame']:r for r in q['actualTwoDateSourceArithmetic']}
 with tempfile.TemporaryDirectory(prefix='actual-redbud-cogrowth-contact-',dir=a.out.parent) as tmp:
  raw=Path(tmp)/'exact.raw.blend';rh,rs=unpack(a.master,raw);need(rh=='0eadb7f5bf2ea730129180346178e433df356bad7f54b9ef69995ab96be6ae75','exact actual saved native source raw')
  deck=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)] for f in dates},99506)
 S=a.root/'rising-sun-redbud';src=S/'revision-c3-9-true-root-collar-continuity/src';mats=S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1';rdir=S/'revision-c3-10-1-aperture-root-crest/src'
 sys.path.insert(0,str(src));sys.path.insert(0,str(mats));sys.path.insert(0,str(rdir));import cambial_wood as cw;from primary_attachment_material import material_seat,ring;from root_collar_fairing import exact_sat;from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,redbud_wind_offsets
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);shape=CoGrowth(tree,L,meta,cw,material_seat,ring);v,ff,rr=exact_terrain_grid();ground=ActualPolarGround(v,ff,rr)
 T=[];TF=[]
 for i,z in enumerate(faces):
  f=z[:-1]
  for j in range(1,len(f)-1):T.append((f[0],f[j],f[j+1]));TF.append(i)
 T=np.asarray(T,int);TF=np.asarray(TF,int);starts=np.asarray(L.face_start)[TF];ends=np.asarray(L.face_end)[TF]
 owner=np.asarray([meta[int(z[0])][0] for z in T],object);recs=[];held=[]
 for f,x in deck.items():
  y,_,_=shape.apply(x,f);need(F(x)==expected[f]['actualOriginalGeometrySHA256'] and F(y)==expected[f]['actualCandidateGeometrySHA256'],'actual V1.2 old/new candidate same exact V1.1 selected source shapes')
  active=(starts<=f)&(ends>f);changed=np.flatnonzero(np.any(x!=y,axis=1));loc=np.flatnonzero(np.isin(T,changed).any(1));use=np.unique(T[loc[active[loc]]].ravel());visible=np.intersect1d(use,changed)
  for mode in modes:
   a0=x if mode=='rest' else x+redbud_wind_offsets(x,f,sp['H']);a1=y if mode=='rest' else y+redbud_wind_offsets(y,f,sp['H'])
   try:
    old,b0=pairscan(T,active,loc,a0,exact_sat);new,b1=pairscan(T,active,loc,a1,exact_sat)
   except RuntimeError as e:
    held.append({'frame':f,'mode':mode,'specificBoundedFailure':str(e)});break
   os0={tuple(z) for z in old};ns0={tuple(z) for z in new};add=[(int(i),int(j)) for i,j in sorted(ns0-os0)];rem=[(int(i),int(j)) for i,j in sorted(os0-ns0)];owners=collections.Counter(tuple(sorted((str(owner[i]),str(owner[j])))) for i,j in add)
   oldgrade=a0[visible,2]-ground(a0[visible,0],a0[visible,1]);newgrade=a1[visible,2]-ground(a1[visible,0],a1[visible,1]);gids=visible[(oldgrade>=0)!=(newgrade>=0)]
   rec={'frame':f,'mode':mode,'actualOriginalCandidateWoodShapeSHA256':F(x),'actualNewCandidateWoodShapeSHA256':F(y),'actualActiveAffectedTriangleCount':int(np.count_nonzero(active[loc])),'actualOriginalBroadphasePairs':b0,'actualNewBroadphasePairs':b1,'actualOriginalExactContacts':len(old),'actualNewExactContacts':len(new),'actualNewlyIntroducedContactCount':len(add),'actualRemovedOriginalContactCount':len(rem),'actualNewContactPairIDsSHA256':hashlib.sha256(np.asarray(add,dtype='<i4').reshape(-1,2).tobytes()).hexdigest(),'actualNewContactPairIDs':add if len(add)<=20000 else add[:128],'actualNewPairRosterTruncated':len(add)>20000,'actualNewContactOwnerPairCounts':[[list(k),v] for k,v in owners.most_common()],'actualVisibleAffectedGradeSignChanges':gids.tolist()}
   recs.append(rec)
   if add or len(gids):held.append({'frame':f,'mode':mode,'actualNewContacts':len(add),'actualVisibleGradeSignChanges':len(gids)})
   print('ACTUAL_COGROWTH_SELECTED_WOOD_CONTACT',f,mode,len(old),len(new),len(add),len(gids),flush=True);print('ACTUAL_COGROWTH_OWNER_PAIR_WITNESS',f,mode,json.dumps([[list(k),v] for k,v in owners.most_common()][:24]),flush=True)
 q={'kind':'Actual selected two-date strict source active original indexed wood contacts rest/wind and actual grade. No new pair exemptions, original contacts separately retained. Not full chronology/actor/native proof.','actualOldParentMasterSHA256':H(a.master),'actualOriginalTwoDateCandidateSHA256':H(a.candidate),'actualMonotoneSourceAgeEnvelopeProofSHA256':H(a.age_proof),'actualOriginalFullContactPredicate':'exact_sat, nonadjacent only, original pair identities, no tolerance relaxation','actualSelectedSourcePoseRecords':recs,'actualHeldSampleRecords':held,'actualRequestedFrames':list(dates),'actualRequestedModes':list(modes),'held':bool(held) or len(recs)!=len(modes)*len(dates),'actualNativeActorContactsAndChronologyPending':True,'nativeStarted':False,'artAccepted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(a.out),q['held'],flush=True)
if __name__=='__main__':main()
