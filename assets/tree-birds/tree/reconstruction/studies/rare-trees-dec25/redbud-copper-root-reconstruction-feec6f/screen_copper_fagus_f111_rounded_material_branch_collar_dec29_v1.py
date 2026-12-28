#!/usr/bin/env python3
"""Actual cached source f111 complete source-active finite geometry.
Original exact nonadjacent SAT, both diagonal fans, unchanged source
triangle orientation predicate. One material aperture change, no native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from copper_fagus_f111_rounded_material_branch_collar_dec29_v1 import make
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and H(a.npz)=='1024c5d6832baaef1ac7715fc29f551e4d2edc4f6c5f8fcd92297c7f0a3f1544' and H(a.prior)=='fbd585bf02b4e3b7f72c6466b44c9b9010b9c3fb672e1787ae74deced56c6376','actual cached cold source')
 oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','original strict source predicate')
 pairscan=onlyfn(oldscan,'pairscan');exact_sat=onlyfn(sat,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as d:
  ids=d['original_row_ids'];raw=d['source_xyz'];bd=d['arm01_boundary_ids'];tr=d['arm01_transition_ids'];shaft=d['arm01_first_shaft_ids'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 y,rec=make(raw,ids,bd,tr,shaft);ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));moved=ids[np.any(raw!=y,axis=1)];rows=[]
 for d in (0,1):
  T=[];ident=[]
  for k,l,r in zip(fids,off[:-1],off[1:]):
   v=flat[l:r];v=v if d==0 else np.roll(v,-1)
   for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));ident.append((int(k),j-1))
  T=np.asarray(T,int);local=ix[T];need((local>=0).all(),'all original active triangle rows present')
  loc=np.flatnonzero(np.isin(T,moved).any(1));P=raw[local[loc]].astype(float);Q=y[local[loc]].astype(float);pn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);qn=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);pl=np.linalg.norm(pn,axis=1);ql=np.linalg.norm(qn,axis=1);ok=pl>1e-14;dot=np.sum(pn[ok]*qn[ok],axis=1)/np.maximum(1e-30,pl[ok]*ql[ok]);ratio=ql[ok]/pl[ok];bad=(dot<=0)|(ratio<=0)
  def scan(g):
   h,b=pairscan(local,np.ones(len(T),bool),loc,g,exact_sat);return {tuple(sorted((ident[i],ident[j]))) for i,j in h},int(b)
  o,b0=scan(raw);n,b1=scan(y);intro=n-o
  rows.append({'fan':d,'actualActiveTriangles':len(T),'actualChangedTriangles':len(loc),'actualOriginalContacts':len(o),'actualCandidateContacts':len(n),'actualOriginalBroadphase':[b0,b1],'introducedPairs':[[list(p),list(q)] for p,q in sorted(intro)],'actualOrientationFaults':[{'originalFaceFan':list(ident[i]),'originalVertexIDs':T[i].tolist()} for i in loc[ok][bad]],'actualMinNormalDot':float(dot.min()),'actualMinAreaRatio':float(ratio.min())})
  print('COPPER_F111_ARM01_SOURCE',d,len(intro),int(bad.sum()),flush=True)
 q={'kind':'Actual original source f111 rounded material aperture on exact V2 connected child seat candidate; cold source, not native historical V11','priorSourceSHA256':H(a.prior),'npzSHA256':H(a.npz),'sourceSHA256':H(HERE/'copper_fagus_f111_rounded_material_branch_collar_dec29_v1.py'),'actualOriginalSourceRows':len(ids),'actualMaterialCorrection':rec,'candidateXYZSHA256':F(y,'<f4'),'actualFiniteAllActiveContactRows':rows,'held':any(r['introducedPairs'] or r['actualOrientationFaults'] for r in rows),'nativeStarted':False,'fullChronologyNotChecked':True,'artAccepted':False}
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print('ACTUAL_COPPER_F111_ROUNDED_MATERIAL',H(a.out),q['held'],flush=True)
if __name__=='__main__':main()
