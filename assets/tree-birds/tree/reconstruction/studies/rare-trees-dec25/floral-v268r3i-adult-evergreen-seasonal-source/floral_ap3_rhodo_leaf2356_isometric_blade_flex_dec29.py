"""Actual pioneer member2 lamina flex, original fixed petiole and first
12% blade, biological continuous circular midrib arc not shrink/removal."""
import math,json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import unit,rotate
D=Path(__file__).resolve().parent
def apply(P,starts):
 receipt=json.load(open(D/'floral-ap3-rhodo-leaf2356-cross-member-dec29-proof.json'));assert all(len(q['roles'])==1 and q['roles'][0]['member']==2 and q['roles'][0]['axis']==10 and q['roles'][0]['part']=='nonneck'for q in receipt['rows'])
 q=json.load(open(D/'floral-ap3-rhodo-axis2779-contact-source-dec29-proof.json'));ob=np.asarray(q['10']['centres']);rr=np.asarray(q['10']['radii'])
 lo=starts[2];root=P[lo:lo+6].mean(0);pivot=P[lo+12:lo+18].mean(0);X=unit(pivot-root);V=P[lo+18:];x=(V-pivot)@X;L=float(max(x));assert L>0
 samples=sorted({v for row in receipt['rows']for role in row['roles']for _,_,vs in role['sample']for v in vs});contact=P[samples].mean(0);obstacle=np.mean([r['roles'][0]['obstacle_mean_m']for r in receipt['rows']],axis=0);away=contact-obstacle;away=unit(away-X*(away@X));normal=unit(np.cross(X,away));start=.12*L
 def gap(Y):
  values=[]
  for j,(A,B)in enumerate(zip(ob,ob[1:])):
   d=B-A;t=np.clip(((Y-A)@d)/(d@d),0,1);dist=np.linalg.norm(Y-(A+t[:,None]*d),axis=1);rad=rr[j]*(1-t)+rr[j+1]*t;values.append(dist-rad)
  return float(np.min(values))
 def bend(angle):
  k=angle/(L-start);W=V.copy()
  for j,s0 in enumerate(x):
   if s0<=start:continue
   s=s0-start;a=k*s;centre=pivot+start*X+math.sin(a)/k*X+(1-math.cos(a))/k*away;trans=V[j]-pivot-X*s0;W[j]=centre+rotate(normal,a)@trans
  return W
 oldgap=gap(V);assert oldgap<0
 target=.0003;loang=0.;hi=math.radians(55);assert gap(bend(hi))>=target,'actual leaf flex beyond living 55 degree limit'; 
 for _ in range(40):
  mid=(loang+hi)/2
  if gap(bend(mid))>=target:hi=mid
  else:loang=mid
 W=bend(hi);out=P.copy();out[lo+18:]=W;assert np.array_equal(P[:lo+18],out[:lo+18])and np.array_equal(P[lo+18:][x<=start],W[x<=start])
 # Exact longitudinal midrib parameter s retained along circular arc;
 # transverse cross-sections rigidly transported with no scale change.
 k=hi/(L-start);section_error=0.
 for j,s0 in enumerate(x):
  if s0<=start:continue
  s=s0-start;a=k*s;centre=pivot+start*X+math.sin(a)/k*X+(1-math.cos(a))/k*away
  section_error=max(section_error,abs(np.linalg.norm(W[j]-centre)-np.linalg.norm(V[j]-pivot-X*s0)))
 assert section_error<1e-12
 return out,dict(actual_site=2356,actual_member=2,actual_neighbor_axis=10,actual_original_petiole_vertices_exact=True,actual_original_proximal_blade_exact=True,actual_midrib_arc_length_m=L,actual_section_radius_error_m=section_error,actual_contact_clearance_before_m=oldgap,actual_contact_clearance_after_m=gap(W),actual_blade_flex_degrees=math.degrees(hi),actual_max_displacement_m=float(np.linalg.norm(W-V,axis=1).max()))
