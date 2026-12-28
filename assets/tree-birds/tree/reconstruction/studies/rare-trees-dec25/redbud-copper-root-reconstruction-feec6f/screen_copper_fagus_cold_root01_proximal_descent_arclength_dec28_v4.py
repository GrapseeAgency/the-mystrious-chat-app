#!/usr/bin/env python3
"""Cached exact f18/f28 root source only. Match earlier halfdate normal/area
predicate unchanged, both diagonals; cap grade unchanged by exact equality
on every real original cap vertex, no terrain/factory/native execution."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4 import proximal_descent
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def need(c,s):
 if not c:raise RuntimeError(s)
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists(),'new receipt')
 need(H(a.npz)=='2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4' and H(a.prior)=='017ab68299d09ec831fc94da01bf067193e9ba9ae3663dea1363db42cdb9417d','exact compact prior source/witness')
 q=json.loads(a.prior.read_text())
 with np.load(a.npz,allow_pickle=False) as data:
  ids=data['original_source_ids'];X0=data['original_raw_f18'];X1=data['original_raw_f28'];Y0=data['original_v2_f18'];Y1=data['original_v2_f28'];fans=data['original_fan_vertex_ids'];faceid=data['original_fan_face_ids'];starts=data['original_fan_start'];ends=data['original_fan_end'];capids=data['original_cap_vertex_ids'];aperture=data['original_aperture_vertex_ids']
 ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));local=ix[fans];need(len(ids)==15986 and (local>=0).all(),'original cached source finite scope')
 Z0,r0=proximal_descent(X0,Y0,ids);Z1,r1=proximal_descent(X1,Y1,ids);records=[];held=[];priorHeld=[]
 for f in np.arange(18.,28.5,.5):
  t=float((f-18.)/10.);x=((1-t)*X0+t*X1).astype('<f4');old=((1-t)*Y0+t*Y1).astype('<f4');new=((1-t)*Z0+t*Z1).astype('<f4')
  # Exact same entire six cap coordinates, absolute grade, all XY and
  # original aperture at every tested original linear half-date.
  need(np.array_equal(old[ix[capids]],new[ix[capids]]) and np.array_equal(x[ix[aperture]],new[ix[aperture]]) and np.array_equal(x[:,:2],new[:,:2]),'actual cap/aperture/XY changed')
  def scan(y):
   faults=[];total=0;nd=1.;ar=1.
   for d in (0,1):
    sel=np.flatnonzero((starts[d]<=f)&(f<ends[d]));p=x[local[d,sel]].astype(float);q0=y[local[d,sel]].astype(float);pn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);qn=np.cross(q0[:,1]-q0[:,0],q0[:,2]-q0[:,0]);pl=np.linalg.norm(pn,axis=1);ql=np.linalg.norm(qn,axis=1);ok=pl>1e-14
    dot=np.sum(pn[ok]*qn[ok],axis=1)/np.maximum(1e-30,pl[ok]*ql[ok]);ratio=ql[ok]/pl[ok];bad=(dot<=0)|(ratio<=0)
    total+=len(sel);nd=min(nd,float(dot.min()));ar=min(ar,float(ratio.min()))
    for j,dd,rr in zip(sel[ok][bad],dot[bad],ratio[bad]):faults.append({'fan':d,'originalFaceID':int(faceid[d,j]),'originalVertexIDs':fans[d,j].tolist(),'normalDot':float(dd),'areaRatio':float(rr)})
   return faults,total,nd,ar
  previous,_,_,_=scan(old);now,total,nd,ar=scan(new)
  expected=next(k for k in q['actualHalfDates'] if k['frame']==f);need(not expected['badCapGrade'],'prior cap grade already held')
  key=lambda v:(v['fan'],v['originalFaceID'],*v['originalVertexIDs'])
  need({key(v) for v in previous}=={key(v) for v in expected['orientationFaults']},'actual exact prior held triangle identities failed')
  rec={'frame':float(f),'actualOriginalTriangleCount':total,'priorFaults':len(previous),'newFaults':now,'actualMinNormalDot':nd,'actualMinAreaRatio':ar,'actualAllSixCapXYZAndGradeExactV2':True}
  records.append(rec)
  if f<28. and previous:priorHeld.append(f)
  if now:held.append(rec)
 report={'kind':'Actual exact cached root01 proximal arclength descent on original f18/f28 source endpoints; unchanged grade and two-fan orientation predicate','priorFullReceiptSHA256':H(a.prior),'npzSHA256':H(a.npz),'sourceSHA256':H(HERE/'copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4.py'),'actualEndpointSource':[r0,r1],'actualEndpointGeometrySHA256':[F(Z0),F(Z1)],'actualPrevious16HeldReproduced':len(priorHeld)==16,'actualNewHeldPriorSpanCount':len([v for v in held if v['frame']<28.]),'actualAllHalfdates':records,'actualF28Held':bool(records[-1]['newFaults']),'actualFullOriginalApertureAndCapGradePreserved':True,'actualNewHeld':held,'fullOriginalRowParityPending':True,'wholeTreeSweptContactsNotChecked':True,'nativeStarted':False,'visualAcceptance':False,'held':bool(held)}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n');print('ACTUAL_COPPER_PROXIMAL_GRADE',H(a.out),len(held),flush=True)
if __name__=='__main__':main()
