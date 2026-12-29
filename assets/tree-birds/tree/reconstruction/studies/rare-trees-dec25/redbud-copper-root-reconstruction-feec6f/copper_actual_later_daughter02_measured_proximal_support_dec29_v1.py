"""Actual mature Copper daughter arm/00/02/03/02 original base cap is
outside true parent surface and has no material intersection. Add a short
proximal material shaft extension from original closed cap ring to measured
parent surface along actual parent normal. Old leaf/fruit station rows and
all original wood vertices retained. This is a candidate capped overlap
support only, not a welded aperture; external clearance must qualify.
"""
import numpy as np
def ray(P,D,T):
    A,B,C=T;v=B-A;w=C-A;n=np.cross(v,w);den=float(n@D)
    if abs(den)<1e-16:return None
    t=float(n@(A-P)/den)
    if t<0:return None
    Q=P+t*D;u=Q-A;vv=v@v;ww=w@w;vw=v@w;z=vv*ww-vw*vw
    if z<=1e-30:return None
    x=(ww*(v@u)-vw*(w@u))/z;y=(vv*(w@u)-vw*(v@u))/z
    if min(x,y,1-x-y)<-1e-9:return None
    return t,Q,(1-x-y,x,y)
def make(P,host,normal):
    P=np.asarray(P,float);N=np.asarray(normal,float);N/=np.linalg.norm(N);c=P.mean(0);rad=float(np.linalg.norm(P-c,axis=1).mean());D=-N;hits=[];emb=[]
    for x in P:
        hits0=[(h,i) for i,T in enumerate(host) if (h:=ray(x,D,T)) is not None]
        if not hits0:raise ValueError('actual source branch ring has no inward host material ray')
        h,i=min(hits0,key=lambda q:q[0][0]);t,Q,b=h;inside=Q+rad*D
        hits.append((i,t,Q,b));emb.append(inside)
    E=np.asarray(emb)
    # One original actual cross-section radius embeds root end in host.
    # Original shaft ring, cap order, original distal faces not deformed.
    return E,hits,rad
