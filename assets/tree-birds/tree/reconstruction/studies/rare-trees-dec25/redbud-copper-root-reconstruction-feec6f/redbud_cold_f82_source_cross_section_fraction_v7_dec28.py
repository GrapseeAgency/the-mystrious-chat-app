"""Restore actual original material cross-plane edge fractions for the two
V6 residual contacts while keeping the real aperture and shaft fixed.
The fixed shaft endpoint's original signed distance cannot be restored by
moving transition tissue alone. Preserve the original zero-plane crossing
fraction on each physical shaft-joining edge instead, using the exact
current host face and fixed endpoint distance. One geometric correction.
"""
import numpy as np
from redbud_cold_f82_fixed_face_material_distance_v6_dec28 import normal
def restore_original_cross_fraction(raw,current,original_ids,T,triids,station,pairs):
 a=np.asarray(raw,dtype='<f4');x=np.asarray(current,dtype='<f4');ix=np.full(99506,-1,int);ix[original_ids]=np.arange(len(original_ids))
 m=set(station[16:48].tolist());shaft=set(station[48:].tolist());seen=set();records=[];y=x.copy()
 if [list(p) for p in pairs]!=[[18176,32042],[32007,32056]]:raise ValueError('only two actual V6 original pair configurations')
 for p in pairs:
  Aids,Bids=T[np.searchsorted(triids,p)];A=a[ix[Aids]].astype(float);B=a[ix[Bids]].astype(float);C=x[ix[Aids]].astype(float);D=x[ix[Bids]].astype(float)
  if set(Aids)&seen or set(Aids)&set(Bids):raise RuntimeError('exact disjoint reference face required')
  fixed=[i for i,t in enumerate(Bids) if t in shaft];moving=[i for i,t in enumerate(Bids) if t in m]
  if len(fixed)!=1 or len(moving)!=2:raise RuntimeError('original shaft-joining triangle expected')
  j=fixed[0];n0=normal(A);n1=normal(C);old=(B-A[0])@n0;now=(D-C[0])@n1
  if old[j]*now[j]<=0 or min(old[moving])<=0 or old[j]>=0:raise RuntimeError('original material crossing direction changed')
  ratio=float(now[j]/old[j])
  updates=[]
  for i in moving:
   v=int(Bids[i]);target=float(old[i]*ratio);delta=target-float(now[i]);row=int(ix[v])
   if v in seen:raise RuntimeError('overlapping original correction rows')
   y[row]=(x[row].astype(float)+delta*n1).astype('<f4');seen.add(v)
   f0=float(old[i]/(old[i]-old[j]));actual=float((y[row].astype(float)-C[0])@n1)
   f1=float(actual/(actual-now[j]))
   if abs(f1-f0)>1e-5:raise RuntimeError('source fractional crossing arithmetic failed')
   updates.append({'originalTransitionVertexID':v,'originalMaterialCrossingFraction':f0,'actualCorrectedCrossingFraction':f1,'actualNormalShiftM':delta})
  records.append({'originalPair':list(p),'referenceFaceOriginalVertexIDs':Aids.tolist(),'fixedShaftEndpointOriginalVertexID':int(Bids[j]),'originalFixedShaftSignedDistanceM':float(old[j]),'actualFixedShaftSignedDistanceM':float(now[j]),'measuredScale':ratio,'actualTransitionChanges':updates})
 outside=~np.isin(original_ids,list(seen))
 if not np.array_equal(x[outside],y[outside]):raise RuntimeError('unselected actual source altered')
 return y,{'actualOriginalCrossFractionRecords':records,'actualRowsChanged':len(seen),'actualOutsideRowsExact':int(outside.sum()),'actualOriginalFixedApertureAndShaftExact':True}
