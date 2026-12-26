"""Measured real deformed source host attachments; no bpy or changed branch shape.
The original source curved cambial collar shifts a parent's actual ring centre.
Old analytic descendants did not inherit this. Propagate exact measured child
base translations and original indexed welds coherently, and derive every
living station from the actual corrected physical ring surface.
"""
from collections import defaultdict
import numpy as np
from cambial_wood import mapped

class TrueHostSeats:
 def __init__(self,a,L,meta):
  self.a=a;self.L=L;self.keys=tuple(a);self.ord={k:i for i,k in enumerate(self.keys)}
  self.base=np.asarray([L[k][0] for k in self.keys],int)
  self.side=np.asarray([L[k][1] for k in self.keys],int)
  self.nring=np.asarray([len(L[k][2]) for k in self.keys],int)
  self.params=[np.asarray(L[k][2],float) for k in self.keys]
  self.tpad=np.full((len(a),int(self.nring.max())),2.,dtype=float)
  for i,v in enumerate(self.params):self.tpad[i,:len(v)]=v
  self.parents=np.asarray([-1 if a[k]['host'] is None else self.ord[a[k]['host']] for k in self.keys],int)
  self.seat=np.asarray([float(a[k].get('seat',0.)) for k in self.keys],float)
  self.welded=np.asarray([k in L.sockets for k in self.keys],bool)
  self.root=np.asarray([a[k]['root'] or k=='stem' for k in self.keys],bool)
  self.scaffold=np.asarray([a[k]['root'] or k=='stem' or a[k]['level']==1 for k in self.keys],bool)
  self.owner=np.asarray([self.ord[x[0]] for x in meta],int)
  self.protected=self.scaffold[self.owner]
  assert np.all((self.parents<0)|(self.parents<np.arange(len(a)))), 'chronological parent precedes child'
 @staticmethod
 def rigid_rotation(axis,theta):
  u=np.asarray(axis,float);u/=max(np.linalg.norm(u),1e-18);x,y,z=u;K=np.array(((0.,-z,y),(z,0.,-x),(-y,x,0.)));return np.eye(3)+np.sin(theta)*K+(1.-np.cos(theta))*(K@K)
 def wood_pose(self,old,st,seat_policy=None,selected=None,rotation_policy=None):
  # Whole tube and its transition rings move rigidly. A welded child
  # inherits its host translation, so every shared vertex keeps one world
  # position and exact existing topology; stem, roots, scaffold stay.
  r=np.asarray([st.reach[k] for k in self.keys],float)
  centers=[];rings=[];self.last_core={}
  for b,n,t in zip(self.base,self.side,self.nring):
   tube=np.asarray(old[b:b+n*t],float).reshape(t,n,3);rings.append(tube);centers.append(tube.mean(axis=1))
  delta=np.zeros((len(self.keys),3),float);rot=np.repeat(np.eye(3)[None,:,:],len(self.keys),axis=0)
  for i,p in enumerate(self.parents):
   if p<0 or self.root[i]:continue
   if self.welded[i] or (selected is not None and self.keys[i] not in selected):
    delta[i]=delta[p];rot[i]=rot[p];continue
   u=min(self.seat[i],r[p]);v=mapped(self.params[p],r[p])
   j=int(np.clip(np.searchsorted(v,u,side='right')-1,0,len(v)-2));t=float(np.clip((u-v[j])/max(v[j+1]-v[j],1e-15),0,1))
   section=(1-t)*rings[p][j]+t*rings[p][j+1];C=section.mean(axis=0);R=section-C
   axis=np.cross(R[0],R[max(1,len(R)//4)]);axis/=max(np.linalg.norm(axis),1e-18)
   planar=R-axis[None,:]*np.sum(R*axis,axis=1)[:,None]
   E=np.roll(planar,-1,axis=0)-planar;vv=np.clip(-np.sum(planar*E,axis=1)/np.maximum(np.sum(E*E,axis=1),1e-30),0,1)
   inner=float(np.min(np.linalg.norm(planar+vv[:,None]*E,axis=1)))
   child=rings[i][0]-centers[i][0];childproj=child-axis[None,:]*np.sum(child*axis,axis=1)[:,None];cr=float(np.max(np.linalg.norm(child,axis=1)))
   allowed=max(0.,inner*.975-cr)
   before=centers[i][0]-C;proj=before-axis*np.dot(before,axis);norm=float(np.linalg.norm(proj))
   # Closest admissible embedded pivot in the actual parent ring's
   # conservative inscribed polygon core. This keeps healthy seats
   # closer to their original location than forcing every cap to the
   # centre. The branch's real shape, full rigid descendants and actual
   # measured host axial seat remain; the core guarantees a physical
   # centred/embedded base instead of an above-surface arbitrary offset.
   shift=proj*min(1.,allowed/max(norm,1e-18))
   X=planar[0]/max(np.linalg.norm(planar[0]),1e-18);Y=np.cross(axis,X)
   if seat_policy and self.keys[i] in seat_policy:
    angle,fraction=seat_policy[self.keys[i]]
    # Deterministic local alternatives are admissible measured physical
    # seats, not random offsets outside the parent surface.
    shift=allowed*float(fraction)*(np.cos(angle)*X+np.sin(angle)*Y)
   # Optional collision-driven tiny rigid branch deflection (fixed in
   # the original anatomical frame across all developmental poses).
   # Shared welded children inherit it exactly, and every selected
   # descendant and organ azimuth follows the same actual rotation.
   loc=np.eye(3)
   if rotation_policy and self.keys[i] in rotation_policy:
    v=rotation_policy[self.keys[i]];loc=self.rigid_rotation(v[:3],v[3])
   rot[i]=rot[p]@loc;pivot=rot[p]@(C+shift)+delta[p];delta[i]=pivot-rot[i]@centers[i][0]
   self.last_core[i]=(inner,cr,allowed,float(np.linalg.norm(shift)),float(np.linalg.norm(axis)),rot[p]@C+delta[p],rot[p]@axis,rot[p]@X,rot[p]@Y,rot[p]@shift,pivot)
  assert np.max(np.abs(delta[self.scaffold]))<1e-12,'existing root/trunk/scaffold cannot move'
  assert all(np.array_equal(delta[i],delta[p]) and np.array_equal(rot[i],rot[p]) for i,p in enumerate(self.parents) if self.welded[i]),'one rigid transform on each existing indexed weld'
  self.rotations=rot;self.transforms=delta
  out=np.asarray(old,np.float32).copy();active=(np.any(delta!=0.,axis=1)|np.any(rot!=np.eye(3),axis=(1,2)))[self.owner]
  out[active]=(np.einsum('nij,nj->ni',rot[self.owner[active]],old[active].astype(float))+delta[self.owner[active]]).astype(np.float32)
  assert np.array_equal(out[self.protected],np.asarray(old,np.float32)[self.protected]),'original root/trunk/scaffold source coordinates byte exact'
  return out,delta
 def rotated_axis(self,row):
  return self.rotations[self.ord[row['owner']]]@np.asarray(row['axis'],float)
 def organ_plan(self,rows):
  names=[];owner=[];seats=[];normals=[];span={};early={};start=0
  for g,r in rows.items():
   names.append(g);end=start+len(r);span[g]=slice(start,end);early[g]=min(q['birth'] for q in r)<282.
   owner.extend(self.ord[q['owner']] for q in r);seats.extend(q['seat'] for q in r);normals.extend(q['normal'] for q in r);start=end
  return names,span,early,np.asarray(owner,int),np.asarray(seats,float),np.asarray(normals,float)
 def station_points(self,xyz,st,owner,seat,normal,chunk=8192):
  # Invert the author's exact mapped ring parameter and interpolate
  # neighbouring real stored polygon rings. The original station normal
  # supplies the azimuth; actual ring plane is measured from its own
  # real geometry. Intersect the radial ray with its polygon perimeter,
  # then seat the existing petiole/fascicle base slightly inside (97%).
  # This is an actual measured host surface, not radius guess or nearest
  # unrelated branch. IDs, donor size/orientation, and clocks are untouched.
  out=np.empty((len(owner),3),float)
  state_r=np.asarray([st.reach[k] for k in self.keys],float)
  for start in range(0,len(owner),chunk):
   stop=min(start+chunk,len(owner));own=owner[start:stop];u=np.minimum(seat[start:stop],state_r[own]);r=np.maximum(state_r[own],.00018);c=.89*r
   v=np.where(u<=c,u,c+(u-c)*(1-c)/np.maximum(r-c,1e-15));v=np.clip(v,0.,1.)
   tv=self.tpad[own];j=np.minimum(self.nring[own]-2,np.maximum(0,np.sum(tv<=v[:,None],axis=1)-1))
   t0=tv[np.arange(len(own)),j];t1=tv[np.arange(len(own)),j+1]
   p0=np.where(t0<=c,t0,c+(r-c)*(t0-c)/(1-c));p1=np.where(t1<=c,t1,c+(r-c)*(t1-c)/(1-c));tau=np.clip((u-p0)/np.maximum(p1-p0,1e-15),0.,1.)
   for n in np.unique(self.side[own]):
    ix=np.flatnonzero(self.side[own]==n);ids=self.base[own[ix]]+j[ix]*n;offset=np.arange(n,dtype=int)
    a0=xyz[ids[:,None]+offset[None,:]].astype(float);a1=xyz[ids[:,None]+n+offset[None,:]].astype(float)
    ring=(1-tau[ix,None,None])*a0+tau[ix,None,None]*a1;C=ring.mean(axis=1);rv=ring-C[:,None,:]
    src=np.einsum('nij,nj->ni',self.rotations[own[ix]],normal[start:stop][ix]);nn=np.linalg.norm(src,axis=1)
    zero=nn<1e-9;answer=C.copy()
    if (~zero).any():
     z=np.flatnonzero(~zero);v0=rv[z,0];v1=rv[z,max(1,n//4)]
     A=np.cross(v0,v1);la=np.linalg.norm(A,axis=1)
     assert np.min(la)>1e-18,'actual finite old nonzero wood ring required'
     A/=la[:,None];N=src[z]-A*np.sum(src[z]*A,axis=1)[:,None];ln=np.linalg.norm(N,axis=1)
     assert np.min(ln)>1e-8,'source radial direction must project onto the actual host ring plane'
     N/=ln[:,None];V=np.cross(A,N)
     X=np.sum(rv[z]*N[:,None,:],axis=2);Y=np.sum(rv[z]*V[:,None,:],axis=2)
     Y2=np.roll(Y,-1,axis=1);X2=np.roll(X,-1,axis=1);den=Y2-Y
     t=np.divide(-Y,den,out=np.full_like(Y,-1.),where=np.abs(den)>1e-18);hit=X+t*(X2-X)
     valid=(t>=-1e-7)&(t<=1+1e-7)&(hit>1e-12)
     if not np.all(valid.any(axis=1)):
      raise ValueError('actual source host ring radial intersection missing')
     k=np.argmin(np.where(valid,hit,np.inf),axis=1);w=np.clip(t[np.arange(len(z)),k],0.,1.)
     R=rv[z,k]*(1-w[:,None])+rv[z,(k+1)%n]*w[:,None]
     answer[z]=C[z]+.97*R
    out[start+ix]=answer
  assert np.isfinite(out).all(),'actual finite corrected attached point source'
  return out
 def corrected_decks(self,rows,frames,rootposes,wood_poses):
  names,span,early,owner,seat,normal=self.organ_plan(rows)
  m=self.station_points(wood_poses[frames[-1]],rootposes[frames[-1]],owner,seat,normal)
  indices=np.concatenate([np.arange(span[g].start,span[g].stop) for g in names if early[g]]) if any(early.values()) else np.empty(0,int)
  epos={g:[] for g in names if early[g]};slices={};n=0
  for g in names:
   if early[g]:
    nn=span[g].stop-span[g].start;slices[g]=slice(n,n+nn);n+=nn
  for f in frames[:-1]:
   x=self.station_points(wood_poses[f],rootposes[f],owner[indices],seat[indices],normal[indices])
   for g in epos:epos[g].append(x[slices[g]])
  return {g:(epos[g]+[m[span[g]]] if early[g] else [m[span[g]]]*len(frames)) for g in names}
