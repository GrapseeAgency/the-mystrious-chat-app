"""True root collar transition-surface candidates on the exact source indexed
shared host/shaft topology. Only the two existing transition rings move.
All trunk/stem/root-shaft/terminal vertices, every old graft index, every
organ-bearing real ring, owner, release, season and camera remain untouched.
No bpy. Candidate tangents are derived from actual adjacent host faces and
physical root shaft ring, not new geometry cylinders or shader smoothing.
"""
import numpy as np
from collections import defaultdict
def need(c,m):
 if not c:raise AssertionError(m)
def unit(v):
 n=np.linalg.norm(v,axis=-1,keepdims=True);return v/np.maximum(n,1e-25)
def normal(p):
 return unit(np.sum(np.cross(p,np.roll(p,-1,axis=0)),axis=0))
def stats(v):
 a=np.asarray(v,float);return {'median':float(np.median(a)),'max':float(a.max()),'mean':float(a.mean()),'over90':int(np.count_nonzero(a>90)),'over120':int(np.count_nonzero(a>120)),'n':len(a)}
def angle(n0,n1):return float(np.degrees(np.arccos(np.clip(np.dot(n0,n1),-1,1))))
def exact_sat(A,B,eps=1e-9):
 Ea=np.roll(A,-1,axis=1)-A;Eb=np.roll(B,-1,axis=1)-B
 na=np.cross(Ea[:,0],Ea[:,1]);nb=np.cross(Eb[:,0],Eb[:,1]);res=np.ones(len(A),bool)
 for x in [na,nb]+[np.cross(Ea[:,i],Eb[:,j]) for i in range(3) for j in range(3)]+[np.cross(na,Ea[:,i]) for i in range(3)]+[np.cross(nb,Eb[:,i]) for i in range(3)]:
  keep=np.flatnonzero(res)
  if not len(keep):break
  q=x[keep];n=np.linalg.norm(q,axis=1);ok=n>1e-20
  if not ok.any():continue
  keep=keep[ok];q=q[ok]/n[ok,None];pa=np.einsum('nki,ni->nk',A[keep],q);pb=np.einsum('nki,ni->nk',B[keep],q)
  sep=(pa.min(1)>pb.max(1)+eps)|(pb.min(1)>pa.max(1)+eps);res[keep[sep]]=False
 return res
class RootCollarGeometry:
 def __init__(self,a,L,faces):
  self.a=a;self.L=L;self.face=[np.asarray(x[:-1],int) for x in faces];self.start=np.asarray(L.face_start);self.end=np.asarray(L.face_end);self.edge=defaultdict(list);self.vf=defaultdict(list);T=[];TF=[]
  for i,v in enumerate(self.face):
   for u in v:self.vf[int(u)].append(i)
   for x,y in zip(v,np.roll(v,-1)):self.edge[tuple(sorted((int(x),int(y))))].append(i)
   for j in range(1,len(v)-1):T.append([int(v[0]),int(v[j]),int(v[j+1])]);TF.append(i)
  self.T=np.asarray(T,int);self.TF=np.asarray(TF,int)
  self.roots=[k for k,s in L.sockets.items() if a[k].get('c1_root_class')=='primary' and s['host']=='stem']
  need(self.roots,'actual original welded primary root collars')
  self.roster={}
  for k in self.roots:
   s=L.sockets[k];b=np.asarray(s['boundary'],int);r1,r2=map(lambda x:np.asarray(x,int),s['transitionRings']);b0,n,t=L[k];shaft=np.arange(b0,b0+n);shaft1=shaft+n;move=np.r_[r1,r2];movedset=set(map(int,move))
   local=sorted({f for i in move for f in self.vf[int(i)]});rootface=set(local)
   tiedges=[tuple(sorted((int(x),int(y)))) for x,y in zip(b,np.roll(b,-1))]
   shaftedges=[tuple(sorted((int(x),int(y)))) for x,y in zip(shaft,np.roll(shaft,-1))]
   localedges=sorted({tuple(sorted((int(i),int(j)))) for f in local for i,j in zip(self.face[f],np.roll(self.face[f],-1))})
   self.roster[k]={'boundary':b,'first':r1,'second':r2,'shaft':shaft,'shaftNext':shaft1,'moved':move,'localFaces':local,'rootface':rootface,'hostEdges':tiedges,'shaftEdges':shaftedges,'localEdges':localedges}
 def active(self,f):return (self.start<=f)&(f<self.end)
 def edgefaces(self,k,active):
  q=[v for v in self.edge[k] if active[v]];need(len(q)==2,'exact active shared collar topology')
  return q
 def derive(self,k,x,f):
  g=self.roster[k];active=self.active(f);b=x[g['boundary']].astype(float);r1=x[g['first']].astype(float);r2=x[g['second']].astype(float);shaft=x[g['shaft']].astype(float);n=len(shaft);m=len(b)
  tang=[];norm=[]
  for i,ed in enumerate(g['hostEdges']):
   fs=self.edgefaces(ed,active);host=[j for j in fs if j not in g['rootface']];need(len(host)==1,'actual adjacent unmodified host face')
   p=x[self.face[host[0]]].astype(float);normal0=normal(p);edge=unit(b[(i+1)%m]-b[i]);mid=(b[i]+b[(i+1)%m])*.5
   # Actual tangent into the missing parent patch across the shared edge,
   # derived from its exact adjacent active stem surface.
   inward=mid-p.mean(0);inward=inward-edge*np.dot(inward,edge)-normal0*np.dot(inward,normal0);tang.append(unit(inward));norm.append(normal0)
  T=np.array(tang);N=np.array(norm);T=unit(T+np.roll(T,1,axis=0));N=unit(N+np.roll(N,1,axis=0));T=unit(T-N*np.sum(T*N,axis=1)[:,None])
  u=np.arange(m)*n/m;j=u.astype(int);s=(u-j)[:,None];end=shaft[j]*(1-s)+shaft[(j+1)%n]*s;shaftn=x[g['shaftNext']].astype(float);endn=shaftn[j]*(1-s)+shaftn[(j+1)%n]*s;child=unit(endn-end)
  dist=np.linalg.norm(end-b,axis=1)[:,None];need(np.min(dist)>1e-12,'actual nonzero old collar travel')
  edg=.5*(np.linalg.norm(b-np.roll(b,1,axis=0),axis=1)+np.linalg.norm(np.roll(b,-1,axis=0)-b,axis=1))[:,None]
  return b,r1,r2,end,T,N,child,dist,edg
 def candidate(self,k,x,f,mode,h,c,blend):
  b,a1,a2,end,T,N,child,d,edg=self.derive(k,x,f)
  if mode=='cubic':
   step=np.minimum(h*d,np.maximum(.32*d,edg*1.15));c0=b+T*step+N*(.006*d);c1=end-child*(c*d)
   def cubic(t):return (1-t)**3*b+3*(1-t)**2*t*c0+3*(1-t)*t*t*c1+t**3*end
   p1,p2=cubic(1./3),cubic(2./3)
  elif mode=='two-ring':
   step=np.minimum(h*d,np.maximum(.12*d,edg*.68));p1=b+T*step+N*(.014*d)
   p2=end-child*(c*d)
  elif mode=='first-ring':
   step=np.minimum(h*d,np.maximum(.12*d,edg*.68));p1=b+T*step+N*(.010*d);p2=a2
  else:raise ValueError(mode)
  y=np.r_[(1-blend)*a1+blend*p1,(1-blend)*a2+blend*p2].astype('<f4')
  need(np.isfinite(y).all(),'actual finite local cambial transition candidate')
  return y
 def metrics(self,k,x,f):
  g=self.roster[k];act=self.active(f);keys=set(g['localFaces']);ns={}
  for ed in g['localEdges']:
   keys.update(self.edgefaces(ed,act))
  for i in keys:
   if act[i]:ns[i]=normal(x[self.face[i]].astype(float))
  def measure(edges):
   return [angle(ns[i],ns[j]) for ed in edges for i,j in (self.edgefaces(ed,act),)]
  vals=measure(g['hostEdges']);sh=measure(g['shaftEdges']);allv=measure(g['localEdges'])
  area=[]
  for i in g['localFaces']:
   p=x[self.face[i]].astype(float);area.append(float(np.linalg.norm(np.cross(p[1:-1]-p[0],p[2:]-p[0]),axis=1).sum()*.5))
  return {'sharedHostBoundaryDihedralDegrees':stats(vals),'shaftBoundaryDihedralDegrees':stats(sh),'allLocalSharedEdgeDihedralDegrees':stats(allv),'minimumRealLocalFaceAreaM2':min(area),'zeroLocalFaces':int(sum(v<=1e-20 for v in area))}
 def local_collision_context(self,k,x,f,allx):
  g=self.roster[k];active=self.active(f);mask=active[self.TF];tt=self.T[mask];fi=self.TF[mask];loc=np.isin(fi,g['localFaces']);T=tt[loc]
  # Conservative union of the exact old and candidate moving vertex bounds
  # in a single local volume before testing every nonadjacent actual fan
  # triangle. No direct-parent exception for welded transition surfaces.
  box=np.r_[x[np.unique(T)],allx[g['moved']]];lo=box.min(0);hi=box.max(0);W=x[tt].astype(float);u=W.min(1);v=W.max(1);keep=np.all((u<=hi+1e-9)&(v>=lo-1e-9),axis=1)
  return T,tt[keep]
 def exact_local_contacts(self,k,x,f,T,U):
  A=x[T].astype(float);B=x[U].astype(float);alo=A.min(1);ahi=A.max(1);blo=B.min(1);bhi=B.max(1);found=set()
  for c in range(0,len(T),64):
   ii,jj=np.nonzero(((alo[c:c+64,None]<=bhi[None]+1e-9)&(ahi[c:c+64,None]>=blo[None]-1e-9)).all(2));ii+=c
   valid=~np.any(T[ii,:,None]==U[jj,None,:],axis=(1,2));ii=ii[valid];jj=jj[valid]
   yes=exact_sat(A[ii],B[jj])
   for q,r in zip(T[ii[yes]],U[jj[yes]]):found.add(tuple(sorted((tuple(map(int,q)),tuple(map(int,r))))))
  return found
 def contacts_before_after(self,k,x,y,f):
  T,U=self.local_collision_context(k,x,f,y);old=self.exact_local_contacts(k,x,f,T,U)
  # Some changed triangles may now be inside the new local envelope; include
  # all current physical triangles as before. This checks same-index and
  # other-axis/root/collar nonadjacent intersections, including host.
  T2,U2=self.local_collision_context(k,y,f,x);new=self.exact_local_contacts(k,y,f,T2,U2)
  return old,new
