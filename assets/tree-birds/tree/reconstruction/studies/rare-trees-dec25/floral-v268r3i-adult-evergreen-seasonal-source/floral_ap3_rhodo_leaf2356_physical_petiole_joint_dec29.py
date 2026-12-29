"""Leaf2356 actual flexible petiole joint moves intact third lamina.
Basal 6-vertex seat fixed exactly, both original petiole segment
lengths/section radii and full rigid blade/vein shape preserved."""
import math,json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import unit,rotate
D=Path(__file__).resolve().parent
def apply(P,starts):
 receipt=json.load(open(D/'floral-ap3-rhodo-leaf2356-cross-member-dec29-proof.json'));assert all(len(q['roles'])==1 and q['roles'][0]['member']==2 and q['roles'][0]['axis']==10 and q['roles'][0]['part']=='nonneck'for q in receipt['rows'])
 q=json.load(open(D/'floral-ap3-rhodo-axis2779-contact-source-dec29-proof.json'));ob=np.asarray(q['10']['centres']);rr=np.asarray(q['10']['radii'])
 lo=starts[2];rings=P[lo:lo+18].reshape(3,6,3);centres=rings.mean(1);X=unit(centres[-1]-centres[0]);samples=sorted({v for row in receipt['rows']for role in row['roles']for _,_,vs in role['sample']for v in vs});contact=P[samples].mean(0);obstacle=np.mean([r['roles'][0]['obstacle_mean_m']for r in receipt['rows']],axis=0);away=contact-obstacle;away=unit(away-X*(away@X));axis=unit(np.cross(X,away));L=np.linalg.norm(np.diff(centres,axis=0),axis=1)
 def gap(Y):
  values=[]
  for j,(A,B)in enumerate(zip(ob,ob[1:])):
   d=B-A;t=np.clip(((Y-A)@d)/(d@d),0,1);dist=np.linalg.norm(Y-(A+t[:,None]*d),axis=1);rad=rr[j]*(1-t)+rr[j+1]*t;values.append(dist-rad)
  return float(np.min(values))
 def bend(angle):
  Q=P.copy();newc=[centres[0]]
  for j in range(2):
   newc.append(newc[-1]+rotate(axis,angle*(j+.5)/2)@(centres[j+1]-centres[j]))
  for j in (1,2):Q[lo+6*j:lo+6*(j+1)]=(rings[j]-centres[j])@rotate(axis,angle*j/2).T+newc[j]
  Q[lo+18:]=(P[lo+18:]-centres[-1])@rotate(axis,angle).T+newc[-1]
  return Q,np.asarray(newc)
 oldgap=gap(P[lo+18:]);assert oldgap<0;target=.0003;loang=0.;hi=math.radians(42);assert gap(bend(hi)[0][lo+18:])>=target,'actual living petiole joint 42-degree range cannot clear source wood'
 for _ in range(40):
  mid=(loang+hi)/2
  if gap(bend(mid)[0][lo+18:])>=target:hi=mid
  else:loang=mid
 Q,nc=bend(hi);assert np.array_equal(P[:lo+6],Q[:lo+6])
 le=float(np.max(np.abs(np.linalg.norm(np.diff(nc,axis=0),axis=1)-L)));re=float(np.max(np.abs(np.linalg.norm(Q[lo:lo+18].reshape(3,6,3)-nc[:,None],axis=2)-np.linalg.norm(rings-centres[:,None],axis=2))));be=float(np.max(np.abs(np.linalg.norm(Q[lo+18:]-nc[-1],axis=1)-np.linalg.norm(P[lo+18:]-centres[-1],axis=1))));assert max(le,re,be)<1e-12
 return Q,dict(actual_site=2356,actual_member=2,actual_neighbor_axis=10,actual_original_basal_seat_exact=True,actual_original_petiole_segment_lengths_m=L.tolist(),actual_petiole_segment_length_error_m=le,actual_petiole_section_radius_error_m=re,actual_rigid_blade_radius_error_m=be,actual_contact_clearance_before_m=oldgap,actual_contact_clearance_after_m=gap(Q[lo+18:]),actual_petiole_flex_degrees=math.degrees(hi),actual_max_displacement_m=float(np.linalg.norm(Q-P,axis=1).max()))
