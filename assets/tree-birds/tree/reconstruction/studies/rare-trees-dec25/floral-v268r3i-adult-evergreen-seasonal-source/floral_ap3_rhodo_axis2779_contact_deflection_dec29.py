"""Biological contact-avoidance bending of original f188 shoot2779.
Preserve first free ring/material attachment, each original ring radius,
every segment length and old growth clock. Earlier axis10 immutable."""
import numpy as np,math,json
from pathlib import Path
D=Path(__file__).resolve().parent
def unit(v):return v/np.linalg.norm(v)
def rotate(axis,a):
 x,y,z=axis;K=np.asarray(((0.,-z,y),(z,0.,-x),(-y,x,0.)));return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K)
def closest(A,B,C,D):
 U=B-A;V=D-C;candidates=[];M=np.column_stack((U,-V));s,t=np.linalg.lstsq(M,C-A,rcond=None)[0]
 if min(s,t,1-s,1-t)>=0:candidates.append((s,t))
 for s in(0.,1.):candidates.append((s,float(np.clip(((A+s*U-C)@V)/(V@V),0,1))))
 for t in(0.,1.):candidates.append((float(np.clip(((C+t*V-A)@U)/(U@U),0,1)),t))
 return min(((float(np.linalg.norm(A+s*U-C-t*V)),s,t,A+s*U,C+t*V)for s,t in candidates),key=lambda x:x[0])
def source_ring_plan(axes,meta):
 from plant_graph import ArcPath
 a=axes[meta['original_axis']];p=ArcPath(a.points,a.radii);distance=max(x[0]for x in meta['actual_ray_exits_m']);_,_,r=p.at(distance/p.length);u=(distance+1.5*r*meta['actual_depth'])/p.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];front=meta['actual_current_growth_front'];return [u]+[float(x/p.length)for x in arc if u<x/p.length<front-1e-10]+[front]
def apply(V,base,axes,meta):
 receipt=json.load(open(D/'floral-ap3-rhodo-axis2779-contact-source-dec29-proof.json'));old=np.asarray(receipt['2779']['centres']);obstacle=np.asarray(receipt['10']['centres']);obsrad=np.asarray(receipt['10']['radii'])
 shift=base
 for m in meta:
  uu=source_ring_plan(axes,m);n=len(uu)
  if m['original_axis']==2779:break
  shift+=16+16*n+1
 assert m['original_axis']==2779 and len(old)==n and m['original_clock']==receipt['2779']['original_clock']
 start=shift+16;R=V[start:start+16*n].reshape((n,16,3));assert np.max(np.abs(R.mean(1)-old))<1e-12
 rad=np.linalg.norm(R-old[:,None],axis=2).max(1);segments=np.diff(old,axis=0);length=np.linalg.norm(segments,axis=1);arc=np.r_[0.,np.cumsum(length)]
 def gap(P):
  rows=[]
  for i,(a,b)in enumerate(zip(P,P[1:])):
   for j,(c,d)in enumerate(zip(obstacle,obstacle[1:])):
    dist,s,t,X,Y=closest(a,b,c,d);nr=(1-s)*rad[i]+s*rad[i+1];orr=(1-t)*obsrad[j]+t*obsrad[j+1];rows.append((dist-nr-orr,i,j,s,t,X,Y))
  return min(rows,key=lambda x:x[0])
 before=gap(old);_,i,j,s,t,X,Y=before;assert before[0]<0
 away=unit(X-Y);tangent=unit(segments[i]);ax=unit(np.cross(tangent,away));critical=arc[i]+s*length[i];assert critical>0
 def ease(x):
  q=float(np.clip(x/max(critical,1e-9),0,1));return q*q*(3-2*q)
 def bend(angle):
  P=[old[0]]
  for k,d in enumerate(segments):P.append(P[-1]+rotate(ax,angle*ease(arc[k]+length[k]/2))@d)
  return np.asarray(P)
 # A conservative biological path centerline separation target; no
 # narrow triangle predicate changed. Determine angle from the actual
 # source radius gap before constructing candidate geometry.
 target=.0005;lo=0.;hi=math.radians(20);assert gap(bend(hi))[0]>=target,'physical contact avoidance needs larger bend than allowed'
 for _ in range(40):
  z=(lo+hi)/2
  if gap(bend(z))[0]>=target:hi=z
  else:lo=z
 Q=bend(hi);out=V.copy()
 for k in range(1,n):out[start+16*k:start+16*(k+1)]=(R[k]-old[k])@rotate(ax,hi*ease(arc[k])).T+Q[k]
 cap=start+16*n;assert np.linalg.norm(V[cap]-old[-1])<1e-12;out[cap]=Q[-1]
 assert np.array_equal(out[:start+16],V[:start+16])and np.array_equal(out[cap+1:],V[cap+1:]);lengtherr=float(np.max(np.abs(np.linalg.norm(np.diff(Q,axis=0),axis=1)-length)));raderr=float(np.max(np.abs(np.linalg.norm(out[start:cap].reshape(n,16,3)-Q[:,None],axis=2)-np.linalg.norm(R-old[:,None],axis=2))));assert lengtherr<1e-12 and raderr<1e-12
 after=gap(Q);return out,dict(actual_axis=2779,actual_older_axis10_preserved=True,original_clock=m['original_clock'],original_path_sha256=m['actual_original_path_sha256'],actual_original_front=m['actual_current_growth_front'],actual_start_free_ring=start,actual_segment_lengths_m=length.tolist(),actual_arc_length_m=float(sum(length)),actual_segment_length_error_m=lengtherr,actual_section_radius_error_m=raderr,actual_centerline_gap_before_m=float(before[0]),actual_centerline_gap_after_m=float(after[0]),actual_contact_bend_degrees=math.degrees(hi),actual_max_displacement_m=float(np.linalg.norm(Q-old,axis=1).max()),actual_original_tip_m=old[-1].tolist(),actual_contact_deflected_tip_m=Q[-1].tolist(),actual_source_centers_m=old.tolist(),actual_deflected_centers_m=Q.tolist())
