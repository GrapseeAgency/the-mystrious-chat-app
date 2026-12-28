"""Actual f166 one-frame-old Fagus arm/00/02/03. Its original aperture major width
642mm versus 4.75mm shaft diameter, first shaft embedded in its parent.
Reparameterize only real existing parent aperture material onto exact
old fan triangles using measured child seat and radius, then provide
minimum genuine outward child clearance and original two-ring bridge.
Original outside axes, clocks/roots, child shaft cross-section and length
retained. Actual source predicates still required.
"""
import numpy as np
from copper_fagus_cold_f111_arm01_measured_stem_material_aperture_dec28_v1 import unit
OWNER='arm/00/02/03';PARENT='arm/00/02'
def make(raw,ids,active_faces,records):
 ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));x=np.asarray(raw,dtype='<f4');y=x.copy()
 q=records[OWNER];parent=records[PARENT];bd=np.asarray(q['originalBoundaryIDs'],int);tr=np.asarray(q['originalTransitionIDs'],int);shaft=np.asarray(q['originalFirstShaftIDs'],int);b=parent['originalFirstShaftIDs'][0];n=len(parent['originalFirstShaftIDs']);r=(bd-b)//n;j=(bd-b)%n
 if not np.array_equal(np.unique(r),[9,10,11]) or set(j)!={4,5,6,7,8,9} or len(shaft)!=6 or tr.shape!=(2,14):raise RuntimeError('actual f166 material identities changed')
 rs=np.arange(9,12);js=np.arange(4,10)
 g=x[ix[np.arange(b,b+14*n)]].reshape(14,n,3).astype(float);C=g.mean(1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
 d=C[1:]-C[:-1];s=x[ix[shaft]].astype(float);sc=s.mean(0);rad=float(np.mean(np.linalg.norm(s-sc,axis=1)));half=1.35*rad
 u=np.clip(np.sum((sc-C[:-1])*d,axis=1)/np.sum(d*d,axis=1),0,1);proj=C[:-1]+u[:,None]*d;idx=int(np.argmin(np.linalg.norm(sc-proj,axis=1)));seat=float(arc[idx]+u[idx]*(arc[idx+1]-arc[idx]));mid=(js[0]+js[-1])*.5
 if not arc[rs[0]]<seat-half<seat+half<arc[rs[-1]]:raise RuntimeError('true child seat outside original aperture material')
 row=(1-u[idx])*g[idx]+u[idx]*g[idx+1];angular=float(np.linalg.norm(np.diff(row[js%n],axis=0),axis=1).sum());jhalf=(js[-1]-js[0])*.5*2*half/angular
 if not 0<jhalf<(js[-1]-js[0])*.5:raise RuntimeError('true material angular contraction invalid')
 def sample(U,J):
  i=int(np.clip(np.searchsorted(arc,U,side='right')-1,0,len(arc)-2));a0=float((U-arc[i])/(arc[i+1]-arc[i]));k=int(np.floor(J));v=float(J-k);A=g[i,k%n];B=g[i,(k+1)%n];D=g[i+1,k%n];E=g[i+1,(k+1)%n]
  return A*(1-v)+B*(v-a0)+E*a0 if v>=a0 else A*(1-a0)+E*v+D*(a0-v)
 host=[]
 for i in rs:
  a0=2*float((arc[i]-arc[rs[0]])/(arc[rs[-1]]-arc[rs[0]]))-1
  for k in js:
   v0=2*float((k-js[0])/(js[-1]-js[0]))-1
   aa=a0*np.sqrt(1-v0*v0/2);vv=v0*np.sqrt(1-a0*a0/2)
   z=int(b+i*n+k%n);y[ix[z]]=sample(seat+aa*half,mid+vv*jhalf).astype('<f4');host.append(z)
 # Exact actual child shaft chain, no guessed ring count. Each consecutive
 # ring pair has an actual original active shaft face crossing both rings.
 fset={tuple(sorted(map(int,f))) for f in active_faces};start=int(shaft[0]);m=len(shaft);end=start+m
 while True:
  j0=end-m; j1=end
  if j1+m>len(ix) or (ix[j1:j1+m]<0).any():break
  if not all(tuple(sorted((j0+k,j0+(k+1)%m,j1+k,j1+(k+1)%m))) in fset for k in range(m)):break
  end+=m
 child=np.arange(start,end);need=len(child)>m and np.all(ix[child]>=0)
 if not need:raise RuntimeError('actual child shaft chain needs real source faces')
 b0=y[ix[bd]].astype(float);bc=b0.mean(0);ht=unit(d[idx]);hc=proj[idx];N=unit(bc-hc-ht*((bc-hc)@ht))
 old=(s-bc)@N;wall=(b0-bc)@N;shift=max(0.,float(wall.max()-old.min())+.5*rad)*N
 y[ix[child]]=(x[ix[child]].astype(float)+shift).astype('<f4')
 s=y[ix[shaft]].astype(float);nexts=y[ix[shaft+m]].astype(float);axis=unit(nexts.mean(0)-s.mean(0));t=np.arange(len(b0))*len(s)/len(b0);i=np.floor(t).astype(int);f=(t-i)[:,None];endp=s[i]*(1-f)+s[(i+1)%len(s)]*f
 delta=endp-b0;norm=b0-hc;norm-=ht[None,:]*np.sum(norm*ht,axis=1)[:,None];norm=unit(norm);tan=delta-norm*np.sum(delta*norm,axis=1)[:,None]
 c0=b0+.37*tan+.025*rad*norm;c1=endp-axis[None,:]*(.31*np.linalg.norm(delta,axis=1)[:,None])
 for t,rr in zip((1/3,2/3),tr):y[ix[rr]]=(((1-t)**3*b0+3*(1-t)**2*t*c0+3*(1-t)*t*t*c1+t**3*endp)).astype('<f4')
 outside=~np.isin(ids,np.r_[host,child,tr.ravel()]);assert np.array_equal(y[outside],x[outside])
 rigid=np.max(np.linalg.norm(y[ix[child]].astype(float)-x[ix[child]].astype(float)-shift,axis=1))
 return y,{'owner':OWNER,'parent':PARENT,'originalBirthFrame':165,'actualShaftRadiusM':rad,'actualOriginalMajorApertureM':q['actualApertureFullSpanM'][0],'actualRoundedTargetRadiusM':half,'actualOriginalChildRows':child.tolist(),'actualMaterialHostRows':host,'actualTransitionRows':tr.ravel().tolist(),'actualRigidChildShiftM':shift.tolist(),'actualRigidChildResidualM':float(rigid),'actualOutsideSourceRowsExact':int(outside.sum()),'actualOriginalClockUnchanged':True}
