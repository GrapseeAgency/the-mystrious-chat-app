"""A genuine fixed-end cambial bridge correction for cold Redbud arm00/00.

The existing protected-aperture co-growth source leaves 66 newly introduced
nonadjacent local pairs. This is a new, *unqualified* physical correction
to the actual two transition rings only. It changes neither the co-grown
host opening, child shaft and every distal child tip, nor roots, clocks,
topology or unrelated source rows. The unchanged exact strict contact
predicate must qualify the result before any native use.
"""
from __future__ import annotations
import numpy as np

def _unit(x):
    n=np.linalg.norm(x,axis=1)[:,None]
    if np.min(n)<=1e-14:raise ValueError('nonzero actual local source tangent required')
    return x/n

def fixed_shaft_saddle(tree,L,G,x,k,frame):
    if k!='arm/00/00' or frame!=82:
        raise ValueError('only the actual held selected f82 source child')
    a=np.asarray(x,dtype='<f4')
    if not np.isfinite(a).all():raise ValueError('finite actual source geometry required')
    if k not in L.sockets:raise ValueError('exact actual indexed collar required')
    s=L.sockets[k]
    if float(s['switch'])>frame or tree[k]['host']!='arm/00':
        raise ValueError('selected original active parent/child required')
    bd=np.asarray(s['boundary'],int);r1,r2=map(lambda q:np.asarray(q,int),s['transitionRings'])
    if len(bd)!=len(r1) or len(r1)!=len(r2):raise ValueError('actual welded two-ring correspondence required')
    # The original geometry class initially lists basal roots only.
    # Derive a local indexed aerial roster from its existing active face
    # incidence, without changing source topology or the root roster.
    b0,n,_=L[k];shaft=np.arange(b0,b0+n);moved=np.r_[r1,r2]
    host_edges=[tuple(sorted(map(int,ed))) for ed in zip(bd,np.roll(bd,-1))]
    local_faces=sorted({j for i in moved for j in G.vf[int(i)]})
    inherited=G.roster.get(k)
    G.roster[k]={'boundary':bd,'first':r1,'second':r2,'shaft':shaft,
                 'shaftNext':shaft+n,'moved':moved,
                 'localFaces':local_faces,'rootface':set(local_faces),'hostEdges':host_edges}
    try:
        b,old1,old2,end,T,N,child,dist,edge=G.derive(k,a,frame)
    finally:
        if inherited is None:del G.roster[k]
        else:G.roster[k]=inherited
    if not np.array_equal(b,a[bd].astype(float)):raise ValueError('exact original shared opening required')
    d=_unit(end-b);D=np.asarray(dist,float)
    # Endpoint derivative follows true active parent edge and true first
    # child shaft tangent. Clamp only its signed chord travel as a cubic
    # with positive ordered longitudinal controls, keeping measured
    # transverse tangents. This removes local backtracking even for the
    # unusually shallow, asymmetric side of the existing welded socket.
    def handle(tangent,budget):
        axial=np.sum(tangent*d,axis=1)[:,None]
        side=.28*D*(tangent-axial*d)
        side_len=np.linalg.norm(side,axis=1)[:,None]
        side=side*np.minimum(1.,budget/np.maximum(side_len,1e-20))
        return side+np.clip(.28*axial,.08,.34)*D*d
    # Real host face edge measure and endpoint travel bound the transverse
    # flare; no synthetic circumferential swell or disconnected collar.
    transverse=np.minimum(.18*D,.5*edge)
    c0=b+handle(T,transverse)
    c1=end-handle(child,transverse)
    # Strictly increasing control-point station along each exact indexed
    # boundary-to-shaft chord is a sufficient monotone cubic condition.
    stations=np.stack([np.sum((z-b)*d,axis=1)/D[:,0] for z in (b,c0,c1,end)],axis=1)
    if np.any(np.diff(stations,axis=1)<=0.):
        raise RuntimeError('source edge controls backtrack')
    def cubic(t):
        return ((1-t)**3*b+3*(1-t)**2*t*c0+3*(1-t)*t*t*c1+t*t*t*end).astype('<f4')
    y=a.copy();y[r1]=cubic(1/3);y[r2]=cubic(2/3)
    selected=np.r_[r1,r2];outside=np.ones(len(y),bool);outside[selected]=False
    if len(np.unique(selected))!=len(selected) or not np.array_equal(a[outside],y[outside]):
        raise RuntimeError('unselected source rows changed')
    if not np.array_equal(y[bd],a[bd]):
        raise RuntimeError('source parent cambial opening changed')
    return y,{'actualSelectedChild':k,'actualFrame':frame,
              'actualTouchedOriginalTransitionRows':int(np.count_nonzero(np.any(y[selected]!=a[selected],axis=1))),
              'actualOriginalTransitionRows':int(len(selected)),
              'actualOutsideRowsExact':int(np.count_nonzero(outside)),
              'actualOriginalOpeningRowsExact':int(len(bd)),
              'minimumNormalizedLongitudinalControlSpacing':float(np.min(np.diff(stations,axis=1))),
              'maximumOriginalTransitionDisplacementM':float(np.max(np.linalg.norm(y[selected].astype(float)-a[selected],axis=1))),
              'actualOriginalChildShaftAndDistalTipsExact':True,
              'actualRootAndClockUnchanged':True,
              'actualStrictContactStillRequired':True,'nativeStarted':False}
