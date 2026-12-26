"""Pure exact-topology changed-triangle intersection comparison, efficient
candidate-only narrow phase. Does not declare existing old source
intersections fixed. No native execution or editing.
"""
import numpy as np
TOL=2.e-7
EPS=1.e-18
def faces(n,k):
 out=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i)for j in range(n-1)for i in range(k)]
 out.extend([tuple(range(k-1,-1,-1)),tuple((n-1)*k+i for i in range(k))]);return out
def indices(n,k,mode):
 out=[]
 for f in faces(n,k):
  q=f if mode==0 else f[1:]+f[:1]
  out.extend((q[0],q[i],q[i+1])for i in range(1,len(q)-1))
 return np.asarray(out,dtype='i4')
def sat(a,b):
 assert a.shape==b.shape and a.shape[1:]==(3,3)
 if len(a)==0:return np.zeros(0,dtype=bool)
 ea=np.roll(a,-1,axis=1)-a;eb=np.roll(b,-1,axis=1)-b;na=np.cross(ea[:,0],ea[:,1]);nb=np.cross(eb[:,0],eb[:,1])
 ax=np.concatenate([na[:,None],nb[:,None],np.cross(ea[:,:,None,:],eb[:,None,:,:]).reshape(-1,9,3),np.cross(na[:,None,:],ea),np.cross(nb[:,None,:],eb)],axis=1)
 norm=np.linalg.norm(ax,axis=-1);valid=norm>EPS;ax/=np.where(valid,norm,1.)[:,:,None]
 pa=np.einsum('ptj,paj->pat',a,ax);pb=np.einsum('ptj,paj->pat',b,ax)
 sep=(pa.max(2)<pb.min(2)-TOL)|(pb.max(2)<pa.min(2)-TOL)
 return ~np.any(valid&sep,axis=1)
class Mesh:
 def __init__(self,old,new,top,changed):
  assert old.shape==new.shape
  self.old=np.ascontiguousarray(old.reshape(-1,3),dtype='f8');self.new=np.ascontiguousarray(new.reshape(-1,3),dtype='f8')
  self.top=top;self.changed=np.any(changed.reshape(-1)[top],axis=1)
  self.tri=self.new[top];self.lo=self.tri.min(1);self.hi=self.tri.max(1)
  self.valid=np.linalg.norm(np.cross(self.tri[:,1]-self.tri[:,0],self.tri[:,2]-self.tri[:,0]),axis=1)>EPS
  self.bound=(self.new.min(0),self.new.max(0))
  if self.changed.any():self.changed_bound=(self.lo[self.changed].min(0),self.hi[self.changed].max(0))
  else:self.changed_bound=None
def overlaps(a,b):
 if a is None or b is None:return False
 return bool(np.all(a[0]<=b[1]+TOL)&np.all(b[0]<=a[1]+TOL))
def changed_broad(a,b):return overlaps(a.changed_bound,b.bound)or overlaps(b.changed_bound,a.bound)
def new_pairs(A,B,same=False,exclude_proximal_below=None):
 if not changed_broad(A,B):return np.empty((0,2),dtype='i4'),0
 cand=np.all((A.lo[:,None,:]<=B.hi[None,:,:]+TOL)&(B.lo[None,:,:]<=A.hi[:,None,:]+TOL),axis=2)
 cand&=A.valid[:,None]&B.valid[None,:]
 cand&=A.changed[:,None]|B.changed[None,:]
 if exclude_proximal_below is not None:
  k=exclude_proximal_below
  cand&=np.min(B.top//k,axis=1)[None,:]>=2
 i,j=np.nonzero(cand)
 if same and len(i):
  keep=i<j;keep&=~np.any(A.top[i,:,None]==B.top[j,None,:],axis=(1,2));i=i[keep];j=j[keep]
 if not len(i):return np.empty((0,2),dtype='i4'),0
 new=sat(A.tri[i],B.tri[j]);i=i[new];j=j[new];n=len(i)
 if not n:return np.empty((0,2),dtype='i4'),0
 a=A.old[A.top[i]];b=B.old[B.top[j]]
 valid=(np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>EPS)&(np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)>EPS)
 old=np.zeros(len(i),dtype=bool);old[valid]=sat(a[valid],b[valid])
 return np.column_stack((i[~old],j[~old])).astype('i4'),n
def point_in_triangle(p,t):
 a=t[0];u=t[1]-a;v=t[2]-a;x=p-a
 uu=float(u@u);vv=float(v@v);uv=float(u@v);d=uu*vv-uv*uv
 if d<=1.e-28:return False
 q=float(x@u);z=float(x@v);r=(vv*q-uv*z)/d;s=(uu*z-uv*q)/d
 e=TOL/max(1.e-8,min(np.linalg.norm(u),np.linalg.norm(v)))
 return r>=-e and s>=-e and r+s<=1+e
def contact_points(a,b):
 out=[]
 for x,t in ((a,b),(b,a)):
  n=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(n)
  if l<=EPS:continue
  n/=l
  for j in range(3):
   u=x[j];v=x[(j+1)%3];d0=float((u-t[0])@n);d1=float((v-t[0])@n)
   if abs(d0)<=TOL and point_in_triangle(u,t):out.append(u.copy())
   if abs(d1)<=TOL and point_in_triangle(v,t):out.append(v.copy())
   den=d0-d1
   if abs(den)>1.e-14 and d0*d1<=0:
    w=u+(v-u)*(d0/den)
    if point_in_triangle(w,t):out.append(w)
 return np.asarray(out,dtype='f8').reshape(-1,3)
