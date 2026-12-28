#!/usr/bin/env python3
"""Exact f166 raw 38430 active source polygons, selected actual newborn
branch material correction, unchanged strict SAT and old normal criteria
both fans. No full new geometry generation or native.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_f166_actual_new_distal_branch_material_emergence_dec29_v1 import make,OWNER
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.npz)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3','exact guarded f166 raw source')
 Q=json.loads(a.receipt.read_text());records={r['owner']:r for r in Q['originalBranchesAndMaterialApertureRows']};need(Q['frame']==166 and Q['species']=='rising-sun-redbud','exact age/species')
 oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','original unchanged strict predicates')
 scan=onlyfn(oldscan,'pairscan');exact=onlyfn(sat,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 faces=[flat[l:r] for l,r in zip(off[:-1],off[1:])];y,rec=make(raw,ids,faces,records);ix=np.full(99506,-1,int);ix[ids]=np.arange(len(ids));moved=ids[np.any(raw!=y,axis=1)];rows=[]
 for fan in (0,1):
  T=[];ident=[]
  for k,v in zip(fids,faces):
   v=v if fan==0 else np.roll(v,-1)
   for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));ident.append((int(k),j-1))
  T=np.asarray(T,int);local=ix[T];need((local>=0).all(),'all active source rows exact')
  loc=np.flatnonzero(np.isin(T,moved).any(1));P=raw[local[loc]].astype(float);Q0=y[local[loc]].astype(float);pn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);qn=np.cross(Q0[:,1]-Q0[:,0],Q0[:,2]-Q0[:,0]);pl=np.linalg.norm(pn,axis=1);ql=np.linalg.norm(qn,axis=1);ok=pl>1e-14;dot=np.sum(pn[ok]*qn[ok],axis=1)/np.maximum(1e-30,pl[ok]*ql[ok]);ratio=ql[ok]/pl[ok];bad=(dot<=0)|(ratio<=0)
  def run(z):
   h,b=scan(local,np.ones(len(T),bool),loc,z,exact);return {tuple(sorted((ident[i],ident[j]))) for i,j in h},int(b)
  o,b0=run(raw);n,b1=run(y)
  rows.append({'fan':fan,'activeTriangles':len(T),'changedTriangles':len(loc),'oldStrictPairs':len(o),'newStrictPairs':len(n),'newIntroducedPairs':[[list(i),list(j)] for i,j in sorted(n-o)],'oldNormalHeldFaceIDs':[list(ident[i]) for i in loc[ok][bad]],'minimumNormalDot':float(dot.min()),'minimumAreaRatio':float(ratio.min()),'broadphase':[b0,b1]})
  print('REDBUD_F166_NEW_BRANCH',fan,len(n-o),int(bad.sum()),flush=True)
 actors=[r for r in Q['actualAttachedLeafRows'] if r['originalRow']['owner']==OWNER]
 report={'kind':'Actual raw second-stage newborn Redbud arm/03/00/00 source material aperture and connected shaft correction; no chronology shift','originalReceiptSHA256':H(a.receipt),'originalBundleSHA256':H(a.npz),'actualMaterialCorrection':rec,'candidateXYZSHA256':F(y,'<f4'),'actualRows':rows,'actualOriginalChildAttachedActorRows':actors,'held':any(r['newIntroducedPairs'] or r['oldNormalHeldFaceIDs'] for r in rows),'fullAcrossAgeAndActorContactsPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_NEW_BRANCH_SOURCE',H(a.out),report['held'])
if __name__=='__main__':main()
