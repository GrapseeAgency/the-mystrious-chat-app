"""Fagus early root grade seating without folding its true basal collar.

V2 put the whole root01 depression into the 2-ring cambial bridge, which
created reversed original face fans at f20–28 although its cap was buried.
Preserve the original host, both original bridge rings and first shaft ring;
spread the same measured root descent over the actual first two shaft
intervals (the real long juvenile proximal transit), not a sharp cuff.
Distal root geometry/tip, original XY, other roots, foliage clocks, all
original face identities, and native grade remain unchanged.
"""
import numpy as np
ROOT01_ROWS=np.arange(6768,7584).reshape(34,24)
ROOT01_TRANSITIONS=np.arange(212780,212824).reshape(2,22)
def proximal_descent(raw,v2,original_ids):
 a=np.asarray(raw,dtype='<f4');x=np.asarray(v2,dtype='<f4');ix=np.full(221272,-1,int);ix[original_ids]=np.arange(len(original_ids))
 S=ix[ROOT01_ROWS];B=ix[ROOT01_TRANSITIONS]
 if (S<0).any() or (B<0).any():raise RuntimeError('exact original root01 roster required')
 if not np.array_equal(a[:,:2],x[:,:2]):raise RuntimeError('actual source was not vertical-only')
 c=a[S].astype(float).mean(1);arcs=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
 # On this genuine source age geometry the first two intervals form
 # the anatomically meaningful long proximal leg; subsequent rings
 # are short distal sample intervals. Complete all burial by ring 2.
 if arcs[2]<=0 or arcs[2]>arcs[-1] or np.max(np.diff(arcs)[2:])>=np.min(np.diff(arcs)[:2]):raise RuntimeError('actual measured proximal travel not distinct')
 depth=float(np.mean(a[S[-1],2].astype(float)-x[S[-1],2].astype(float)))
 if not depth>0 or np.max(np.abs((a[S,2].astype(float)-x[S,2].astype(float))-depth))>4e-8:raise RuntimeError('actual prior rigid descent required')
 u=np.clip(arcs[:3]/arcs[2],0.,1.);w=u*u*(3.-2.*u)
 y=x.copy();y[B]=a[B]
 for k in (0,1):y[S[k],2]=(a[S[k],2].astype(float)-depth*w[k]).astype('<f4')
 # Ring2 and every more distal physical source row stays exactly V2, as
 # do all six cap rings, child material rows and original aperture.
 touched=np.r_[B.ravel(),S[:2].ravel()];outside=np.ones(len(a),bool);outside[touched]=False
 if not np.array_equal(y[outside],x[outside]) or not np.array_equal(y[:,:2],x[:,:2]) or not np.array_equal(y[S[0]],a[S[0]]):raise RuntimeError('outside genuine proximal source changed')
 return y,{'actualOriginalRoot01DepthM':depth,'actualOriginalRoot01ProximalArclengthM':arcs[:3].tolist(),'actualOriginalRoot01ShaftTotalArclengthM':float(arcs[-1]),'actualProximalDescentWeights':w.tolist(),'actualOriginalBridgeAndFirstShaftExact':True,'actualOriginalDistalV2RowsExact':int(outside.sum()),'actualChangedRowsVersusPrior':int(np.count_nonzero(np.any(y!=x,axis=1))),'actualMaxProximalDeltaM':float(np.max(np.abs(y[touched,2].astype(float)-x[touched,2].astype(float))))}
