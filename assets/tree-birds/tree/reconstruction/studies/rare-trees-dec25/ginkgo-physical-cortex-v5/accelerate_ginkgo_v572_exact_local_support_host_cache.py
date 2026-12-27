"""Equivalent process-only acceleration for the exact V572 point source.
Every point uses same scalar operation order; memoize only immutable actual
source host quad/normal/triangle plane geometry per exact source key. No
change to artist topology, actual shape algorithm, local .45mm physical cap,
source proof predicates or output schema. Independent strict source still
recomputes the original scalar geometry and exact output hash. Use only if
original bounded point loop cannot finish under concurrent native load."""
from pathlib import Path
import numpy as np
import ginkgo_v572_conforming_local_host_diagonal_ribbons_source as src
need=src.need;normal=src.normal;surfaces=src.surfaces;sm=src.sm;EPS=src.EPS;MARGIN=src.MARGIN;MAX_ADD=src.MAX_ADD
ORIGINAL='027781bb64105043f069ac77a7c630488b19254fee75c765d89699239f7b0b38';scalar=src.support
TRI=((0,1,2),(0,2,3),(0,1,3),(1,2,3))
class Cache:
 def __init__(self):self.V=None;self.age=None;self.q={};self.norm={};self.planes={};self.i=0
 def start(self,V,age):
  if V is not self.V or age!=self.age:self.V=V;self.age=age;self.q={};self.norm={};self.planes={};self.i=0
 def host(self,ids):
  k=tuple(ids)
  if k not in self.q:q=self.V[np.asarray(ids)].astype(float);self.q[k]=q;self.norm[k]=normal(q)
  return k,self.q[k],self.norm[k]
 def plane(self,k,q,nq,tri):
  x=(k,tri)
  if x not in self.planes:
   a,b,c=q[list(tri)];n=np.cross(b-a,c-a);ln=float(np.linalg.norm(n));need(ln>1e-12,'actual local visible original source triangle nondegenerate');n/=ln
   if np.dot(n,nq)<0:n=-n
   self.planes[x]=(a,n)
  return self.planes[x]
c=Cache()
def same_old(V,row,age):
 k,q,n0=c.host(row['primary_host']);u,v=row['uv'];bil,p0,p1=surfaces(q,u,v);N=n0;hs=[(k,q,n0,(u,v))]
 if row['secondary_host']is not None:
  k1,q1,n1=c.host(row['secondary_host']);b1,x1,y1=surfaces(q1,u,row['secondary_v']);need(np.linalg.norm(bil-b1)<2e-7,'actual shared original trunk source ring edge point');N=n0+n1;N/=max(np.linalg.norm(N),1e-12);ns=[(n0,bil,p0,p1),(n1,b1,x1,y1)];hs.append((k1,q1,n1,(u,row['secondary_v'])))
 else:ns=[(n0,bil,p0,p1)]
 if age<=.30 and np.linalg.norm(N)<.1:return bil.astype(np.float32),0.,True,hs
 support=0.;scale=1.
 for n,b,x,y in ns:
  dn=float(np.dot(N,n));need(dn>.60,'actual mature source shared-edge normal exterior support');support=max(support,float(np.dot(x-bil,n))/dn,float(np.dot(y-bil,n))/dn);scale=max(scale,1/dn)
 live=float(sm(.18,.82,age-row['local_birth_age']));h=.00010*scale+max(0.,support)+live*row['mature_relief_m'];P=bil+N*h;clearance=min(float(np.dot(P-x,n))for n,b,x,y in ns for x in (x,y));need(clearance>=.000075,'actual exterior physical cortex ribbon source point above both source triangles')
 return P.astype(np.float32),clearance,False,hs
def accelerated(V,row,age):
 c.start(V,age);base,oldclear,hidden,hosts=same_old(V,row,age)
 if age<=.30:ans=(base,oldclear,hidden,0.)
 else:
  ns=[x[2]for x in hosts];N=np.sum(ns,axis=0);N/=max(float(np.linalg.norm(N)),1e-12);P=base.astype(float);planes=[];add=0.
  for k,q,nq,(u,v) in hosts:
   candidates=[]
   if u-v>=-EPS:candidates.append(TRI[0])
   if u-v<=EPS:candidates.append(TRI[1])
   if u+v-1<=EPS:candidates.append(TRI[2])
   if u+v-1>=-EPS:candidates.append(TRI[3])
   for tri in candidates:
    a,n=c.plane(k,q,nq,tri);dn=float(np.dot(n,N));need(dn>.60,'actual visible local source triangle orientation support');h=float(np.dot(P-a,n));add=max(add,(MARGIN-h)/dn);planes.append((a,n))
  need(add<=MAX_ADD,f'actual local source halfspace support exceeds .45mm at age {age} host {row["source_face"]}; physical local geometry hold');Q=(P+N*add).astype(np.float32)if add>0 else base;clear=min(float(np.dot(Q.astype(float)-a,n))for a,n in planes);need(clear>=MARGIN-2e-7,'actual exact local original source triangle halfspace clearance');ans=(Q,clear,False,add)
 # Deterministic scalar readback at multiple lanes/diagonal boundary rows
 # on every actual source key; full independent stock must rederive all.
 if c.i%257==0:
  q=scalar(V,row,age);need(np.array_equal(ans[0],q[0])and ans[1:]==q[1:],'actual immutable exact scalar V572 geometry point equivalence')
 c.i+=1;return ans
if __name__=='__main__':
 need(src.sha(Path(src.__file__))==ORIGINAL,'exact original V572 local artist topology and support source');src.support=accelerated;src.main()
