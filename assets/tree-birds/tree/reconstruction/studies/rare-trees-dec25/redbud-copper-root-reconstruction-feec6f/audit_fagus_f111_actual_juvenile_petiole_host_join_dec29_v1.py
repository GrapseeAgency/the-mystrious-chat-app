#!/usr/bin/env python3
"""Actual 51 positive-scale Copper f111 original measured host rows.
Strict original and actual local-age candidate petiole tube vs all
original active wood in both fans; own blade physical contact checked.
Full donor rib/hair composed source ready but strict wall/peer/age
proof not asserted (prior full tube check held)."""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from fagus_juvenile_composed_lamina_petioles_ribs_dec29_v1 import compose
from audit_fagus_juvenile_lamina_vein_aligned_surface_dec28_v1 import oldshape
from fagus_juvenile_lamina_vein_aligned_surface_dec28_v1_1 import params
from audit_fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 import tube
from copper_juvenile_actor_local_open_senesce_clock_dec28_v1 import fold_value
from cercis_fruit_roll_invariant_axial_radial_clearance_dec28_v2 import triangulate
HERE=Path(__file__).resolve().parent
def unit(a):return a/np.linalg.norm(a)
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();A=HERE/'COPPER-F111-ACTUAL-JUVENILE-LEAF-HOSTS-V1-DEC28.json';D=HERE/'COPPER-F111-ACTUAL-LOCAL-AGE-LAMINA-CLOCK-CONTACTS-V1-DEC28.json';SAT=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(not a.out.exists() and H(a.npz)=='1024c5d6832baaef1ac7715fc29f551e4d2edc4f6c5f8fcd92297c7f0a3f1544' and H(A)=='769bc91eb8981158d4ab68a587bdb4181589b3cea37ca0bc6f075d628bf3ccac' and H(D)=='3dae1413306d75f719491590410b67b91a9550299c8ea7b3ec43e382d4e97bb5' and H(SAT)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact original and prior source pins');exact=onlyfn(SAT,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as z:ids=z['original_row_ids'];wood=z['source_xyz'];fids=z['source_active_face_ids'];off=z['source_polygon_offsets'];flat=z['source_original_polygon_vertices']
 O,C,Faces,N,blocks=compose();lo,hi=blocks['petiole'];PF=[tuple(k-lo for k in q) for q,n in zip(Faces,N) if n=='petiole'];BF=[q for q,n in zip(Faces,N) if n=='blade'];need(hi-lo==15 and len(PF)==12,'same original 3-ring tube')
 p0=params(1);L=p0['L'];mid=oldshape(p0)(.001,0.,1.);root=p0['R'];old=tube(np.asarray([root,root+.56*(mid-root)+p0['v']*.001,mid]),np.asarray([L*.013,L*.011,L*.0075]),5)
 actors=[r for r in json.loads(A.read_text())['actualAllActorOriginalRowsAndHostMeasurements'] if r['actualOriginalSceneScaleF111']>0];need(len(actors)==51,'actual original positive source rows')
 result=[]
 def contact(A,B):
  l=A.min(1);h=A.max(1);ll=B.min(1);hh=B.max(1);x,y=np.nonzero(((l[:,None]<=hh[None]+1e-9)&(h[:,None]>=ll[None]-1e-9)).all(2));need(len(x)<4_000_000,'source exact pair cap');hits=[]
  for k in range(0,len(x),4096):
   u,v=x[k:k+4096],y[k:k+4096];ok=exact(A[u],B[v]);hits.extend(zip(u[ok].tolist(),v[ok].tolist()))
  return hits
 for fan in (0,1):
  T=[];face=[]
  for f,l,h in zip(fids,off[:-1],off[1:]):
   v=flat[l:h];v=v if fan==0 else np.roll(v,-1)
   for k in range(1,len(v)-1):T.append((v[0],v[k],v[k+1]));face.append(int(f))
  W=wood[np.searchsorted(ids,np.asarray(T,int))].astype(float);face=np.asarray(face,int);wl=W.min(1);wh=W.max(1);pt=triangulate(PF,fan);bt=triangulate(BF,fan)
  for a0 in actors:
   r=a0['originalActor'];P=np.array(a0['actualPhysicalHostSeatXYZ']);Q=unit(np.asarray(r['axis'],float));X=unit(np.cross(Q,[0.,0.,1.]));Z=unit(np.cross(X,Q));M=np.stack([X,Q,Z],axis=1);s=a0['actualOriginalSceneScaleF111'];u=fold_value(r,a0['actualOriginalOpenSpan'],a0['actualOriginalExitSpan'],111)
   V=((1-u)*O.astype(float)+u*C.astype(float))*s@M.T+P;G=old*s@M.T+P
   hits=[]
   for XX in (G,V[lo:hi]):
    T0=XX[pt];l=T0.min((0,1));h=T0.max((0,1));near=np.flatnonzero(((wl<=h+1e-9)&(wh>=l-1e-9)).all(1));z=contact(T0,W[near]);hits.append({int(face[near[j]]) for _,j in z})
   a1,b1=hits;own=contact(V[lo:hi][pt],V[bt])
   result.append({'actor':[a0['group'],a0['originalGroupRowIndex']],'fan':fan,'actualOriginalSourceLocalFold':u,'actualOriginalPetioleWoodFaces':sorted(a1),'actualCandidatePetioleWoodFaces':sorted(b1),'actualIntroducedWoodFaces':sorted(b1-a1),'actualRemovedWoodFaces':sorted(a1-b1),'actualCandidateOwnBladeStrictTriangleContacts':len(own)})
  print('FAGUS_PETIOLE_F111',fan,sum(bool(r['actualIntroducedWoodFaces']) for r in result if r['fan']==fan),flush=True)
 report={'kind':'Actual 51 existing juvenile Copper source host petiole tube strict contacts, candidate original local-age morphology with exact original anchor and scale; full composed donor source endpoint hashes, no native/whole rib proof','actualOriginalSourceActorCount':len(actors),'actualComposedDonorOpenSHA256':F(O,'<f4'),'actualComposedDonorFoldSHA256':F(C,'<f4'),'actualComposedDonorVertices':len(O),'actualComposedDonorFaces':len(Faces),'actualRows':result,'actualNoNewPetioleWoodContacts':not any(r['actualIntroducedWoodFaces'] for r in result),'actualAllOwnBladePetioleContact':all(r['actualCandidateOwnBladeStrictTriangleContacts'] for r in result),'actualPreviousRibTubeStrictHoldMaintained':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('FAGUS_ACTUAL_PETIOLE_JOIN',H(a.out),report['actualNoNewPetioleWoodContacts'],report['actualAllOwnBladePetioleContact'],flush=True)
if __name__=='__main__':main()
