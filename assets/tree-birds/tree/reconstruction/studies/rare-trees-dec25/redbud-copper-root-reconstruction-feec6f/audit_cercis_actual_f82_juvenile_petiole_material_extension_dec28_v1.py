#!/usr/bin/env python3
"""Actual three held original actor placements, same actual f82 source
wood and all existing leaf peers. Real local age unfolding plus measured
host outward plane-based extension for the original two mature held
actors. Strict local contacts all active source faces and all living
lamina peers, not only previously held faces. No actor clocks changed."""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_juvenile_actual_leaf_material_petiole_extension_dec28_v1 import donor,frame,measure_translation
HERE=Path(__file__).resolve().parent
TARGET=(('juvenile leaf',1),('juvenile node leaf',15),('juvenile node leaf',73))
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();A=HERE/'REDBUD-F82-ACTUAL-JUVENILE-LEAF-HOSTS-V1-DEC28.json';D=HERE/'REDBUD-F82-ACTUAL-JUVENILE-LEAF-HOST-LAMINA-CONTACTS-V1-DEC28.json';M=HERE/'CERCIS-PALMATE-CONTINUOUS-FACET-SUPPORT-V2-DEC28.json';SAT=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(not a.out.exists() and H(a.npz)=='abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880' and H(A)=='fd2d27d6aca8e5c0d51403771798c68b8deb564fe772c542ef9411a4990c7020' and H(D)=='06780743c69b5d76b009b90cf2d242ec6e08d352b65868004268a56b1f1832da' and H(M)=='be479175b7c4bad1b4b2bd99c7d1e7d44270a0cb6db06325931e7c5576cb0770' and H(SAT)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact actual source pins');exact=onlyfn(SAT,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as z:ids=z['original_source_ids'];wood=z['original_raw_xyz'];fids=z['original_active_face_ids'];off=z['original_active_polygon_offsets'];flat=z['original_active_polygon_vertices']
 actors=json.loads(A.read_text())['actualAllActorOriginalRowsAndHostMeasurements'];actors={ (r['group'],r['originalGroupRowIndex']):r for r in actors if r['actualOriginalSceneScaleF82']>0};need(len(actors)==40,'actual original40 positive scale rows')
 oldhold=json.loads(D.read_text())['actualStrictContactRows'][0]['actualNewWoodActorFaceContacts'];need({tuple(r['actor']) for r in oldhold}==set(TARGET),'exact prior four hold actor identities')
 worlds={};meta=[]
 for k,r in actors.items():
  P=np.asarray(r['actualPhysicalHostSeatXYZ']);Q=frame(r);sc=r['actualOriginalSceneScaleF82'];V,T,pet,rad,u=donor(r);world=V*sc@Q.T+P;shift=np.zeros(3);bound={}
  if k in TARGET[:2]:
   ff=[x['originalWoodFaceID'] for x in oldhold if tuple(x['actor'])==k];verts=[]
   for f in ff:
    i=np.searchsorted(fids,f);need(fids[i]==f,'actual old held face');verts.extend(wood[np.searchsorted(ids,flat[off[i]:off[i+1]])])
   shift,bound=measure_translation(r,world,np.asarray(verts));V,T,pet,rad,u=donor(r,shift);world=V*sc@Q.T+P
  worlds[k]=(world,T)
  if k in TARGET:
   root=pet[0];need(np.linalg.norm(root)<1e-12,'original actual leaf root unchanged')
   old=donor(r)[2];oldlen=float(np.linalg.norm(np.diff(old,axis=0),axis=1).sum()*sc);newlen=float(np.linalg.norm(np.diff(pet,axis=0),axis=1).sum()*sc)
   meta.append({'actor':list(k),'actualRootSeatXYZ':P.tolist(),'actualOriginalScale':sc,'actualOriginalBirth':r['originalActor']['birth'],'actualOriginalOpenSpan':r['actualOriginalOpenSpan'],'actualAgeFoldF82':u,'actualOriginalPetioleLengthM':oldlen,'actualNewPetioleLengthM':newlen,'actualLocalDonorExtensionXYZ':shift.tolist(),'actualMaterialPlaneBound':bound,'actualNativeBodyPoseAndClockUnchanged':True})
 def sat_pairs(A,B,cap):
  lo=A.min(1);hi=A.max(1);ll=B.min(1);hh=B.max(1);out=set();cnt=0
  for i in range(0,len(A),24):
   x,y=np.nonzero(((lo[i:i+24,None]<=hh[None]+1e-9)&(hi[i:i+24,None]>=ll[None]-1e-9)).all(2));x=x+i;cnt+=len(x);need(cnt<=cap,'unchanged local broadphase cap')
   for j in range(0,len(x),4096):
    u,v=x[j:j+4096],y[j:j+4096];yes=exact(A[u],B[v]);out.update(zip(u[yes].tolist(),v[yes].tolist()))
  return out,cnt
 rows=[]
 for fan in (0,1):
  T=[];face=[]
  for f,l,h in zip(fids,off[:-1],off[1:]):
   v=flat[l:h];v=v if fan==0 else np.roll(v,-1)
   for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));face.append(int(f))
  W=wood[np.searchsorted(ids,np.asarray(T,int))].astype(float);face=np.asarray(face,int);wl=W.min(1);wh=W.max(1);alltri={k:P[np.roll(T,-fan,axis=1)] for k,(P,T) in worlds.items()}
  for k in TARGET:
   L=alltri[k];lo=L.min((0,1));hi=L.max((0,1));near=np.flatnonzero(((wl<=hi+1e-9)&(wh>=lo-1e-9)).all(1));cnt=0
   h,c=sat_pairs(L,W[near],4_000_000);cnt+=c;faces=sorted({int(face[near[j]]) for _,j in h});peers=[]
   for kk,W0 in alltri.items():
    if k==kk:continue
    a0,b0=W0.min((0,1)),W0.max((0,1))
    if not ((lo<=b0+1e-9)&(hi>=a0-1e-9)).all():continue
    h,c=sat_pairs(L,W0,4_000_000-cnt);cnt+=c
    if h:peers.append(list(kk))
   prev=[x['originalWoodFaceID'] for x in oldhold if tuple(x['actor'])==k]
   rows.append({'fan':fan,'actor':list(k),'actualAllActiveWoodTriangles':len(W),'actualTargetWoodFaceContacts':faces,'actualPriorIntroducedHeldFaces':prev,'actualPriorHeldFacesStillPresent':sorted(set(prev)&set(faces)),'actualTargetLeafPeerContacts':peers,'actualExactBroadphaseCount':cnt})
   print('CERCIS_MATERIAL_LEAF_TARGET',fan,k,faces,peers,flush=True)
 report={'kind':'Actual original three targeted held f82 actor source composition with original clock local folding and measured material outward extension at two mature leaf actors; strict body contacts vs full raw original active wood/40 living peers, no native','actualSourceActorRows':meta,'actualStrictRows':rows,'actualOriginalAllOtherActorsHostAndClockUnchanged':True,'actualAllOtherActorsNewLocalAgeFoldCandidate':True,'actualPetioleTubeAndVeinContactsNotChecked':True,'actualNonTargetWoodContactsNotChecked':True,'actualFullChronologyAndNativeNotChecked':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_TARGET_PETIOLE_EXTENSION',H(a.out),flush=True)
if __name__=='__main__':main()
