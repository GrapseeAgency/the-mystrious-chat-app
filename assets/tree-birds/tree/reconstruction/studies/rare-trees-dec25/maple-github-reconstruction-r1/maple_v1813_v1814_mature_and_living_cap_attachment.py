import numpy as np,math,json,hashlib
HELD_HOSTS={259}
def corrected_pedicel(D,r,axis,sag,tube,unit):
 h=r['host_axis'];a=D['axis_records'][h];C=np.array(D['wood_vertices'])[a['mesh_rings'][-1]].mean(0);U=unit(np.array(a['source_U'][-1]));O=np.array(r['source_ovary']);d=O-C;side=unit(d-U*(d@U));c1=C+.007*U;root=c1-.00025*U+.00017*side
 m1=c1+.0022*U+.006*side+sag;m2=O-.005*axis+sag*.25
 t=np.linspace(0,1,9)[:,None];Q=(1-t)**3*root+3*(1-t)**2*t*m1+3*(1-t)*t*t*m2+t**3*O
 return tube(Q,np.linspace(.00020,.000115,9))
def actual_mature_candidate(D,rr,mature_group,tube,unit):
 h=rr[0]['host_axis'];assert h not in HELD_HOSTS
 C,meta=mature_group(D,rr)
 if h==91:
  r=next(x for x in rr if x['id']==10);a=D['axis_records'][h];U=unit(np.array(a['source_U'][-1]));V=unit(np.array(a['source_V'][-1]))
  C[10,'pedicel']=corrected_pedicel(D,r,U,.009*V,tube,unit)
  assert hashlib.sha256(C[10,'pedicel'][0].astype('<f8').tobytes()).hexdigest()=='99f3400eb05a825fe10f5ad922214f178e1299e2a7212827243edc615c5a3d2f'
 return C,meta
def cap_margin(v,C,U):
 p=v-C;p-=np.outer(p@U,U);w=np.roll(p,-1,axis=0)-p
 return float(np.min(np.linalg.norm(np.cross(p,w),axis=1)/np.linalg.norm(w,axis=1)))
def slice_margin(T,C,U,V,W):
 q=T-C;z=q@U;segments=[]
 for t,s in zip(q,z):
  if s.min()>1e-12 or s.max()<-1e-12:continue
  pp=[]
  for i in range(3):
   j=(i+1)%3
   if abs(s[i])<=1e-12:pp.append(t[i])
   if s[i]*s[j]<0:pp.append(t[i]+(t[j]-t[i])*(s[i]/(s[i]-s[j])))
  pp=np.unique(np.round(pp,12),axis=0)
  if len(pp)!=2:continue
  segments.append(pp@np.array([V,W]).T)
 assert len(segments)>4
 seg=np.array(segments);a=seg[:,0];b=seg[:,1];d=b-a
 ratio=np.clip(-np.sum(a*d,axis=1)/np.maximum(1e-30,np.sum(d*d,axis=1)),0,1)
 margin=float(np.linalg.norm(a+ratio[:,None]*d,axis=1).min())
 mask=(a[:,1]>0)!=(b[:,1]>0);a=a[mask];b=b[mask]
 crossing=a[:,0]+(b[:,0]-a[:,0])*(-a[:,1]/(b[:,1]-a[:,1]))
 assert int((crossing>0).sum())%2==1
 return margin
def living_cap_disk(D,V0,h,tri,unit):
 a=D['axis_records'][h];ix=a['mesh_rings'][-1];prev=a['mesh_rings'][-2];v=V0[ix];C=v.mean(0);U=unit(np.array(a['source_U'][-1]));V=unit(np.array(a['source_V'][-1]));W=unit(np.cross(U,V));V=unit(np.cross(W,U))
 p=V0[np.array(prev+ix)];n=len(ix);fs=[(j,(j+1)%n,n+(j+1)%n,n+j)for j in range(n)]
 root=C-.00025*U;cap=cap_margin(v,C,U);mins=[slice_margin(p[tri(fs,d)],root,U,V,W)for d in(0,1)]
 rad=min(.00034,.60*min(cap,*mins));assert min(cap,*mins)>rad>0
 return dict(center=C,root=root,axis=U,radius=rad,cap_margin=cap-rad,section_margin=min(mins)-rad,translation=C-np.array(D['wood_vertices'])[ix].mean(0))
