#!/usr/bin/env python3
"""First unchanged old normal/area predicate on actual candidate f166
Copper material correction. A physical changed triangle gate, no strict
SAT or native if held. All exact original face/triangle identities.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from copper_f166_actual_distal_branch_material_emergence_dec29_v1 import make
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'COPPER-F166-ACTUAL-DISTAL-BRANCH-MATERIAL-ARITHMETIC-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.npz)=='9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc' and H(prior)=='19f326f0b1e486fe89a40e910eb1af4e869e6533b78b5a4ce6387513a295fd08','exact actual guarded Copper original and candidate')
 Q=json.loads(a.receipt.read_text());records={r['owner']:r for r in Q['originalBranchesAndMaterialApertureRows']}
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 faces=[flat[l:r] for l,r in zip(off[:-1],off[1:])];y,_=make(raw,ids,faces,records);need(F(y,'<f4')==json.loads(prior.read_text())['actualCandidateGeometrySHA256'],'actual candidate exact')
 ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));moved=ids[np.any(raw!=y,axis=1)];movedset=set(map(int,moved));rows=[]
 for fan in (0,1):
  T=[];ident=[]
  for k,v in zip(fids,faces):
   if not any(int(i) in movedset for i in v):continue
   v=v if fan==0 else np.roll(v,-1)
   for j in range(1,len(v)-1):
    t=(v[0],v[j],v[j+1])
    if any(int(i) in movedset for i in t):T.append(t);ident.append((int(k),j-1))
  T=np.asarray(T,int);local=ix[T];need((local>=0).all(),'all changed original source rows exact');P=raw[local].astype(float);Q0=y[local].astype(float);pn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);qn=np.cross(Q0[:,1]-Q0[:,0],Q0[:,2]-Q0[:,0]);pl=np.linalg.norm(pn,axis=1);ql=np.linalg.norm(qn,axis=1);ok=pl>1e-14;dot=np.sum(pn[ok]*qn[ok],axis=1)/np.maximum(1e-30,pl[ok]*ql[ok]);ratio=ql[ok]/pl[ok];bad=(dot<=0)|(ratio<=0)
  rows.append({'fan':fan,'actualChangedTriangles':len(T),'actualOldNormalFaults':[{'faceFan':list(ident[i]),'originalVertexIDs':T[i].tolist()} for i in np.flatnonzero(ok)[bad]],'actualMinimumNormalDot':float(dot.min()),'actualMinimumAreaRatio':float(ratio.min())})
 report={'kind':'First unchanged old source normal/area gate, actual f166 Copper prior candidate','priorCandidateReceiptSHA256':H(prior),'actualRows':rows,'held':any(r['actualOldNormalFaults'] for r in rows),'strictContactPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_F166_ACTUAL_ORIENTATION',H(a.out),[len(r['actualOldNormalFaults']) for r in rows],report['held'])
if __name__=='__main__':main()
