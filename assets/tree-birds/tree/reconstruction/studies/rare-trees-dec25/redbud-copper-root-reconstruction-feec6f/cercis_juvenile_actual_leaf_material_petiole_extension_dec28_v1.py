"""Existing actual f82 held Cercis leaf actor correction, no new actor,
no global pose rotation. Individual source-age fold follows exact original
opening clock; two fully expanded actors' blade clearance moved along
measured actual host outward material normal by exact old obstacle
projection bound plus existing source petiole terminal radius. Petiole
root fixed, original blade attitude, shape, scale and clock retained.
Local source translation is normalized for same existing growth scale."""
import numpy as np
from cercis_juvenile_true_cordate_palmate_rib_surface_dec28_v1 import params,blade,mesh,actual_ribs
def unit(x):return x/np.linalg.norm(x)
def frame(a):
 Y=unit(np.asarray(a['originalActor']['axis'],float));X=unit(np.cross(Y,[0.,0.,1.]));Z=unit(np.cross(X,Y));return np.stack([X,Y,Z],axis=1)
def fold_value(a,f):
 u=np.clip((f-a['originalActor']['birth'])/a['actualOriginalOpenSpan'],0,1);return float(1-u*u*(3-2*u))
def measure_translation(a,body,obstacles):
 P=np.asarray(a['actualPhysicalHostSeatXYZ']);N=np.asarray(a['actualPhysicalHostOutward']);N=unit(N);q=frame(a);sc=a['actualOriginalSceneScaleF82']
 # Exact finite support separating plane normal = existing host radial.
 lo=float(((body-P)@N).min());hi=float(((obstacles-P)@N).max())
 r=p0()['L']*.0075*sc
 shift=max(0.,hi-lo+r)
 return q.T@N*(shift/sc),{'actualPreviousBodyMinOutwardM':lo,'actualHeldWoodMaxOutwardM':hi,'actualExistingPetioleTerminalRadiusM':r,'actualMeasuredExtensionM':shift}
def p0():return params(1)
def donor(a,shift_local=None,fold=None):
 p=p0();u=fold_value(a,82) if fold is None else float(fold);S,Q,O=blade(p,1.);_,_,C=blade(p,.51);O,T=mesh(S,Q,O);C,FT=mesh(S,Q,C);assert np.array_equal(T,FT)
 V=(1-u)*O.astype(float)+u*C.astype(float)
 sh=np.zeros(3) if shift_local is None else np.asarray(shift_local,float);V+=sh
 # Original actual root and radius taper. New midpoint distributes
 # measured outward material extension along existing petiole path.
 # Open/fold petiole anchors must themselves use exact native linear
 # morph, not an independent analytic fold interpolation.
 old={k:(p,r,side) for k,p,r,side,_ in actual_ribs(params(1),1.,True)}
 closed={k:(p,r,side) for k,p,r,side,_ in actual_ribs(params(1),.51,True)}
 O,R,_=old['petiole'];C,_,_=closed['petiole'];base=(1-u)*O+u*C;pet=base.copy();pet[1]+=.56*sh;pet[2]+=sh
 return V,T,pet,R,u
