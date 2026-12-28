#!/usr/bin/env python3
"""Actual three targeted corrected f82 source actors: exact original
old petiole vs composed new actual petiole tube polygons, all selected
active raw wood faces both fans. Candidate lamina attachment checked.
New body/rib contact and native/wind separate; source clock unchanged."""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_juvenile_leaf_actor_composed_source_dec28_v1 import compose,tube_faces
from cercis_juvenile_actual_leaf_material_petiole_extension_dec28_v1 import frame,p0,fold_value
from audit_redbud_f82_actual_juvenile_leaf_actor_lamina_contacts_dec28_v1 import oldshape
from audit_fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 import tube
from cercis_fruit_roll_invariant_axial_radial_clearance_dec28_v2 import triangulate
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();A=HERE/'REDBUD-F82-ACTUAL-JUVENILE-LEAF-HOSTS-V1-DEC28.json';D=HERE/'CERCIS-ACTUAL-F82-TARGET-PETIOLE-EXTENSION-V1-DEC28.json';SAT=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(not a.out.exists() and H(a.npz)=='abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880' and H(A)=='fd2d27d6aca8e5c0d51403771798c68b8deb564fe772c542ef9411a4990c7020' and H(D)=='731ccfc79ed5cc375603fa01c6b077a12eb646bf9285f345f81ff78ce0c040ec' and H(SAT)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','actual exact source pins');exact=onlyfn(SAT,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as z:ids=z['original_source_ids'];wood=z['original_raw_xyz'];fids=z['original_active_face_ids'];off=z['original_active_polygon_offsets'];flat=z['original_active_polygon_vertices']
 actor={ (r['group'],r['originalGroupRowIndex']):r for r in json.loads(A.read_text())['actualAllActorOriginalRowsAndHostMeasurements']};oldp=p0();mid=oldshape(oldp)(.001,0.,1.);rad=np.array([oldp['L']*.013,oldp['L']*.011,oldp['L']*.0075]);oldlocal=tube(np.asarray([oldp['R'],oldp['R']+.56*(mid-oldp['R'])+oldp['v']*.001,mid]),rad,5)
 geoms={};rows=[]
 for r in json.loads(D.read_text())['actualSourceActorRows']:
  i=tuple(r['actor']);q=actor[i];sc=q['actualOriginalSceneScaleF82'];P=np.array(q['actualPhysicalHostSeatXYZ']);R=frame(q);shift=r['actualLocalDonorExtensionXYZ'];O,C,Faces,names,blocks=compose(q,shift);u=fold_value(q,82)
  V=((1-u)*O.astype(float)+u*C.astype(float))*sc@R.T+P;old=oldlocal*sc@R.T+P;lo,hi=blocks['petiole'];petfaces=[tuple(k-lo for k in f) for f,name in zip(Faces,names) if name=='petiole'];bladefaces=[f for f,name in zip(Faces,names) if name=='blade'];need(len(petfaces)==12 and hi-lo==15,'original exact 3-ring/5-side source petiole topology')
  geoms[i]=(old,V[lo:hi],petfaces,V,bladefaces)
  rows.append({'actor':list(i),'actualLocalAgeFold':u,'actualNewOpenVertexSHA256':F(O,'<f4'),'actualNewFoldedVertexSHA256':F(C,'<f4'),'actualWholeNewDonorVertices':len(O),'actualWholeNewDonorFaces':len(Faces),'actualWholeNativeGeometryNotClaimed':True,'actualFans':[]})
 def contact(A,B):
  lo=A.min(1);hi=A.max(1);ll=B.min(1);hh=B.max(1);x,y=np.nonzero(((lo[:,None]<=hh[None]+1e-9)&(hi[:,None]>=ll[None]-1e-9)).all(2));need(len(x)<4_000_000,'unchanged exact pair cap')
  hits=[]
  for k in range(0,len(x),4096):
   u,v=x[k:k+4096],y[k:k+4096];ok=exact(A[u],B[v]);hits.extend(zip(u[ok].tolist(),v[ok].tolist()))
  return hits,len(x)
 for fan in (0,1):
  T=[];face=[]
  for f,l,h in zip(fids,off[:-1],off[1:]):
   v=flat[l:h];v=v if fan==0 else np.roll(v,-1)
   for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));face.append(int(f))
  W=wood[np.searchsorted(ids,np.asarray(T,int))].astype(float);face=np.asarray(face,int);wl=W.min(1);wh=W.max(1)
  for rr in rows:
   k=tuple(rr['actor']);old,new,PF,V,BF=geoms[k];r0=[];nt=None
   for G in (old,new):
    t=triangulate(PF,fan);A0=G[t];lo=A0.min((0,1));hi=A0.max((0,1));near=np.flatnonzero(((wl<=hi+1e-9)&(wh>=lo-1e-9)).all(1));h,c=contact(A0,W[near]);r0.append(sorted({int(face[near[j]]) for _,j in h}));nt=A0
   b=V[triangulate(BF,fan)];h,c=contact(nt,b)
   rr['actualFans'].append({'fan':fan,'actualOriginalPetioleWoodFaceContacts':r0[0],'actualCandidatePetioleWoodFaceContacts':r0[1],'actualNewPetioleWoodFaceContacts':sorted(set(r0[1])-set(r0[0])),'actualRemovedPetioleWoodFaceContacts':sorted(set(r0[0])-set(r0[1])),'actualCandidatePetioleOwnBladeStrictTriangleContacts':len(h)})
   print('CERCIS_ACTUAL_PETIOLE_SOURCE',fan,k,r0,len(h),flush=True)
 report={'kind':'Actual three existing target actors composed donor source; exact original and candidate petiole tube face contacts with computed original active wood and own candidate lamina, preserved source clock','actualSourceRows':rows,'actualRibWoodAndAllPeersNotChecked':True,'actualNativeAttitudeAndWindNotChecked':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_TARGET_PETIOLE_COMPOSED',H(a.out),flush=True)
if __name__=='__main__':main()
