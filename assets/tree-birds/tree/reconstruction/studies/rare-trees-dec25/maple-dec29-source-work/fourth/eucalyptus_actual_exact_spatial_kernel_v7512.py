"""Exact bounded broad-phase acceleration of original V702 native contact
kernel. Same closest triangle and candidate tie order; original numerical
closest/sat callback unchanged. No altered contact predicate or cap.
"""
import numpy as np

def closest_spatial(P,T,original):
    assert P.ndim==2 and T.ndim==3 and len(T)>0;lo=T.min(1);hi=T.max(1);vertices=T[:,0];X=[];N=[];I=[]
    # A real triangle vertex supplies a mathematically valid distance upper
    # bound. Box lower bound cannot exceed the closest point; leave a strictly
    # conservative numerical margin, never discard ties. Keep original order.
    for start in range(0,len(P),16):
        p=P[start:start+16];u=np.min(np.sum((p[:,None,:]-vertices)**2,axis=2),axis=1);delta=np.maximum(0,np.maximum(lo-p[:,None,:],p[:,None,:]-hi));lower=np.sum(delta*delta,axis=2);candidate=np.flatnonzero(np.any(lower<=u[:,None]+1e-12,axis=0));assert len(candidate)>0
        x,n,i=original(p,T[candidate]);X.append(x);N.append(n);I.append(candidate[i]);assert np.all(np.sum((x-p)**2,axis=1)<=u+1e-12)
    return np.concatenate(X),np.concatenate(N),np.concatenate(I)

def selfcontacts_spatial(V,I,moved,sat):
    T=V[I];lo=T.min(1);hi=T.max(1);touched=np.any(moved[I],axis=1);ids=np.flatnonzero(touched);total=hit=0
    # Literal same 1e-10 bounds, directed order, nonincident original face
    # vertex identity and original SAT. Batching saves per-face Python/SAT.
    for start in range(0,len(ids),32):
        i=ids[start:start+32];a,b=np.where(np.all(hi[None,:,:]>=lo[i,None,:]-1e-10,axis=2)&np.all(lo[None,:,:]<=hi[i,None,:]+1e-10,axis=2));a=i[a];k=(b>a)|~touched[b];a=a[k];b=b[k];k=~np.any(I[b,:,None]==I[a,None,:],axis=(1,2));a=a[k];b=b[k];total+=len(a);assert total<=150000
        if len(a):hit+=int(sat(T[a],T[b]).sum())
    return total,hit
