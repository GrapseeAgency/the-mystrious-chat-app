"""Distinct actual f166 Cercis newborn branch derivative.
Old source allocates a 199mm parent hole for a 1.56mm child. Do NOT
compress outer original host vertices; instead fill old hole with true
sampled parent skin and an appended small rounded inner material seat.
Keep old parent/source IDs and exterior geometry exact. Rewire only
actual existing first bridge polygon boundary IDs to new inner ring;
new skin closes outer aperture around it. Original branch clock and
shaft dimensions unchanged. Local topology prototype, strict gates pending.
"""
import numpy as np
from copper_fagus_cold_f111_arm01_measured_stem_material_aperture_dec28_v1 import unit
from redbud_f166_actual_new_distal_branch_material_emergence_dec29_v1 import make as rigid_candidate
OWNER='arm/03/00/00';PARENT='arm/03/00'
def make(raw,ids,faces,records):
 X=np.asarray(raw,dtype='<f4');ix=np.full(99506,-1,int);ix[ids]=np.arange(len(ids));q=records[OWNER];h=records[PARENT]
 bd=np.asarray(q['originalBoundaryIDs'],int);tr=np.asarray(q['originalTransitionIDs'],int);shaft=np.asarray(q['originalFirstShaftIDs'],int);b=h['originalFirstShaftIDs'][0];n=len(h['originalFirstShaftIDs'])
 if len(bd)!=12 or tr.shape!=(2,12) or len(shaft)!=6 or set((bd-b)//n)!={3,4,5} or set((bd-b)%n)!={11,0,1,2,3}:raise RuntimeError('exact original local material topology')
 g=X[ix[np.arange(b,b+8*n)]].reshape(8,n,3).astype(float);C=g.mean(1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];d=C[1:]-C[:-1];s=X[ix[shaft]].astype(float);sc=s.mean(0);rad=float(np.mean(np.linalg.norm(s-sc,axis=1)));half=1.35*rad
 u=np.clip(np.sum((sc-C[:-1])*d,axis=1)/np.sum(d*d,axis=1),0,1);proj=C[:-1]+u[:,None]*d;idx=int(np.argmin(np.linalg.norm(sc-proj,axis=1)));seat=float(arc[idx]+u[idx]*(arc[idx+1]-arc[idx]));rs=np.arange(3,6);js=np.arange(11,16);mid=(js[0]+js[-1])*.5
 if not arc[rs[0]]<seat-half<seat+half<arc[rs[-1]]:raise RuntimeError('actual source child seat not inside original hole')
 row=(1-u[idx])*g[idx]+u[idx]*g[idx+1];angular=float(np.linalg.norm(np.diff(row[js%n],axis=0),axis=1).sum());jhalf=(js[-1]-js[0])*.5*2*half/angular
 def sample(U,J):
  i=int(np.clip(np.searchsorted(arc,U,side='right')-1,0,len(arc)-2));a0=float((U-arc[i])/(arc[i+1]-arc[i]));k=int(np.floor(J));v=float(J-k);A=g[i,k%n];B=g[i,(k+1)%n];D=g[i+1,k%n];E=g[i+1,(k+1)%n]
  return A*(1-v)+B*(v-a0)+E*a0 if v>=a0 else A*(1-a0)+E*v+D*(a0-v)
 outer=np.asarray([(arc[(i-b)//n],float((i-b)%n if (i-b)%n>=11 else (i-b)%n+n)) for i in bd]);inner=[]
 for U,J in outer:
  a0=2*(U-arc[rs[0]])/(arc[rs[-1]]-arc[rs[0]])-1;v0=2*(J-js[0])/(js[-1]-js[0])-1
  inner.append((seat+a0*np.sqrt(1-v0*v0/2)*half,mid+v0*np.sqrt(1-a0*a0/2)*jhalf))
 inner=np.asarray(inner)
 # Explicit additional radial band: material coordinates are continuous
 # between old hole boundary and small rounded seat; physically same old
 # host surface triangles. No unrelated parent source points are moved.
 newpoints=[];newrings=[]
 for w in (.5,1.):
  pars=(1-w)*outer+w*inner;v=np.asarray([sample(U,J) for U,J in pars],dtype='<f4');start=99506+len(newpoints);newpoints.extend(v);newrings.append(np.arange(start,start+len(bd),dtype=int))
 Y,old=rigid_candidate(X,ids,faces,records);Y[ix[np.asarray(old['actualMaterialHostRows'])]]=X[ix[np.asarray(old['actualMaterialHostRows'])]]
 # New inner rim uses exact old candidate tiny rounded parent material
 # sampled with same source arithmetic; same original bridge/shaft geometry.
 need=np.array_equal(np.asarray(newpoints[-len(bd):],dtype='<f4'),rigid_candidate(X,ids,faces,records)[0][ix[bd]])
 if not need:raise RuntimeError('actual source inner ring mismatch')
 innerids=newrings[-1];mapping=dict(zip(map(int,bd),map(int,innerids)));tr0=set(map(int,tr[0]));bdset=set(map(int,bd));skin=[];replaced=[]
 # Original adjacent bridge faces have edge orientation opposite parent
 # outer skin. Preserve existing face winding and only remap its bd rows.
 for i,poly in enumerate(faces):
  v=set(map(int,poly))
  if v.intersection(tr0) and v.intersection(bdset):
   if not v<=tr0|bdset:raise RuntimeError('unexpected original first bridge face')
   replaced.append((i,tuple(mapping.get(int(k),int(k)) for k in poly)))
 if len(replaced)!=len(bd):raise RuntimeError('actual first bridge face count')
 # Find original bridge boundary direction. New filling polygons use
 # exactly same directed outer edge as original bridge (old parent face opposite).
 direction={}
 for i,_ in replaced:
  poly=list(map(int,faces[i]))
  for u0,v0 in zip(poly,poly[1:]+poly[:1]):
   if u0 in bdset and v0 in bdset:direction[tuple(sorted((u0,v0)))]=(u0,v0)
 if len(direction)!=len(bd):raise RuntimeError('actual outer bridge cyclic edge closure')
 rings=[bd,*newrings]
 for A,B in zip(rings[:-1],rings[1:]):
  for j in range(len(bd)):
   k=(j+1)%len(bd);f=(int(A[j]),int(A[k]),int(B[k]),int(B[j]))
   if direction[tuple(sorted((int(bd[j]),int(bd[k]))))]!=(int(bd[j]),int(bd[k])):f=tuple(reversed(f))
   skin.append(f)
 outside=~np.isin(ids,np.r_[np.asarray(old['actualOriginalChildRows']),tr.ravel()])
 if not np.array_equal(Y[outside],X[outside]):raise RuntimeError('original exterior rows changed')
 return Y,np.asarray(newpoints,dtype='<f4'),skin,replaced,{'actualOwner':OWNER,'actualOriginalBirth':166,'actualOldOuterBoundaryIDs':bd.tolist(),'newMaterialInnerIDs':innerids.tolist(),'outsideOriginalSourceRowsExact':int(outside.sum()),'actualOriginalChildShiftM':old['actualRigidChildShiftM'],'actualOriginalChildRows':old['actualOriginalChildRows'],'actualInnerTargetRadiusM':half,'actualOriginalOuterMaterialParameter':outer.tolist(),'actualInnerMaterialParameter':inner.tolist()}
