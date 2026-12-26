"""Native wind anchor route source and exact reference point geometry.
Actual source host ring fractions follow the same biological source ages.
A route's whole descendant wood and live organs share one coherent
corrective residual; no original shape, owner, wind clock or donor changes.
"""
import numpy as np
from cambial_wood import mapped
ROUTE_ATTR='Physical distal wind host route'
REFERENCE_NAME='Measured distal wind reference points'
STRIDE=19
def need(c,m):
 if not c:raise AssertionError(m)
class HostWindRoutes:
 def __init__(self,a,L,meta,targets):
  self.a=a;self.L=L;self.targets=tuple(sorted(targets));need(len(self.targets)==len(set(self.targets))==6,'exact six source proven age-key and mature wind-risk routes')
  self.by={k:i+1 for i,k in enumerate(self.targets)};self.routes={}
  for k,x in a.items():
   inherited=self.routes.get(x['host'],0)
   need(not(inherited and k in self.by),'no nested route ambiguity')
   self.routes[k]=self.by.get(k,inherited)
  self.wood_route=np.asarray([self.routes[q[0]] for q in meta],dtype='<f4')
 def organ_route(self,rr):return np.asarray([self.routes[q['owner']] for q in rr],dtype='<f4')
 def source_targets(self,st):
  out=[]
  for k in self.targets:
   x=self.a[k];h=x['host'];b,n,t=self.L[h];ch,nc,_=self.L[k];need(n==nc==6,'exact six side parent and child rings for this selected source')
   v=mapped(t,st.reach[h]);u=min(float(x['seat']),st.reach[h]);i=int(np.clip(np.searchsorted(v,u,side='right')-1,0,len(v)-2));frac=float(np.clip((u-v[i])/max(v[i+1]-v[i],1e-15),0.,1.));out.append({'axis':k,'parent':h,'parentBase':int(b+i*n),'parentSide':n,'parentSectionFraction':frac,'childBase':int(ch),'childSide':nc})
  return out
 def control(self,x,st):
  out=[]
  for q in self.source_targets(st):
   p=q['parentBase'];c=q['childBase'];f=q['parentSectionFraction'];out.extend(x[p:p+12]);out.extend(x[c:c+6]);out.append((f,0.,0.))
  v=np.asarray(out,dtype='<f4');need(v.shape==(STRIDE*len(self.targets),3) and np.isfinite(v).all(),'exact control mesh shared real host/child source coordinates')
  return v
def wind_offsets(v,f):
 F=np.float32;x,y,z=np.asarray(v,dtype='<f4').T;sec=F(f/24.);lift=np.power(np.clip(z/F(21.6),F(0),F(1)),F(1.52));sw=np.sin(F(sec*F(1.79))+(x*F(.73)+z*F(-.38)));yy=np.sin(F(sec*F(3.73))+y*F(1.12))
 dx=lift*(sw*F(.157)+yy*F(.047));dy=lift*(sw*F(.058)+yy*F(.014));dz=lift*(yy*F(.008))
 young=(F(1)-np.clip((F(f)-F(36))/F(55),F(0),F(1)))*np.power(np.clip(z/F(.34),F(0),F(1)),F(1.64))
 return np.stack((dx+young*(sw*F(.0068)),dy+young*(yy*F(.0032)),dz),1).astype('<f4')
def route_residual(control,f):
 v=np.asarray(control,dtype='<f4').reshape(-1,STRIDE,3);w=wind_offsets(v.reshape(-1,3),f).reshape(-1,STRIDE,3);s=v[:,18,0,None];F=np.float32
 def total(a):
  p=a[:,0].copy()
  for j in range(1,6):p=(p+a[:,j]).astype('<f4')
  return p
 w0=total(w[:,:6]);w1=total(w[:,6:12]);wc=total(w[:,12:18])
 # Same summation and vector-scale order explicitly used by native future GN.
 z=((w0*(F(1)-s)+w1*s)-wc)*F(1./6.)
 return np.vstack((np.zeros((1,3),dtype='<f4'),z.astype('<f4')))
def deformed(v,route,control,f):
 a=np.asarray(v,dtype='<f4');off=wind_offsets(a,f);z=route_residual(control,f);return (a+(off+z[np.asarray(route,int)])).astype('<f4')
