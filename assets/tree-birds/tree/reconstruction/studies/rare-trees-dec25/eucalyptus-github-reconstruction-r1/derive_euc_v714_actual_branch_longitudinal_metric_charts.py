import numpy as np,json,math,hashlib,pathlib
p=pathlib.Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-fresh-source-reconstruction-run1/caches/cache/source-expectations.json');D=json.loads(p.read_bytes());B=D['blueprint'];A=D['source_ledger']['genome_axes'];L=B['rings'][-1]['s']
assert hashlib.sha256(p.read_bytes()).hexdigest()=='89cab99c9e275e21aa06fce865107c757fd8229bc1d36f28fc801c52808e7d2a'
def area2(q):return float(np.cross(q[1]-q[0],q[2]-q[0]))
def charts(b,offset=0.):
 V=np.asarray(b['world'],'f8').reshape(b['rings'],b['sides'],3);S=b['sides'];R=b['rings'];C=V.mean(1);y=offset+np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
 edge=np.linalg.norm(np.roll(V,-1,axis=1)-V,axis=2);x=np.concatenate((np.zeros((R,1)),np.cumsum(edge,axis=1)),axis=1);assert np.min(edge)>1e-8
 loops=[];norm=[]
 for j in range(R-1):
  for k in range(S):
   loops.append([(x[j,k],y[j]),(x[j,k+1],y[j]),(x[j+1,k+1],y[j+1]),(x[j+1,k],y[j+1])])
   norm.append([(x[j,k]/x[j,-1],y[j]),(x[j,k+1]/x[j,-1],y[j]),(x[j+1,k+1]/x[j+1,-1],y[j+1]),(x[j+1,k]/x[j+1,-1],y[j+1])])
 return np.asarray(loops),np.asarray(norm),x,y
rows=[];m={}
for ks,b in sorted(D['branches'].items(),key=lambda kv:int(kv[0])):
 k=int(ks)
 if A[k]['role']=='root':continue
 parent=A[k]['parent'];offset=0.
 if parent in m:offset=m[parent][3][-1]
 C,N,x,y=charts(b,offset);m[k]=(C,N,x,y);uv=np.asarray(b['uv']);V=np.asarray(b['world']);F=b['faces'];S=b['sides'];R=b['rings'];assert len(C)==len(F)-2;old=[];new=[]
 for i,f in enumerate(F[:-2]):
  a=uv[f].copy()
  if np.ptp(a[:,0])>.5:a[a[:,0]<.5,0]+=1
  a=a*np.array([2*math.pi*b['parent_surface_radius'],L]);q=V[f]
  for t in[(0,1,2),(0,2,3),(0,1,3),(1,2,3)]:
   t=list(t);real=np.linalg.norm(np.cross(q[t[1]]-q[t[0]],q[t[2]]-q[t[0]]));assert real>1e-14
   old.append(area2(a[t])/real);new.append(area2(C[i,t])/real)
 old=np.array(old);new=np.array(new);assert np.all(new>0)
 row=(k,parent,len(old),int(np.sum(old<=0)),int(np.sum(np.abs(old)<.05)),float(np.min(np.abs(old))),float(np.max(np.abs(old))),float(np.min(new)),float(np.max(new)),float(np.mean(np.abs(np.log(np.clip(new,1e-12,None))))),hashlib.sha256(C.astype('<f8').tobytes()).hexdigest());rows.append(row)
pairs=[]
for k,(C,N,x,y)in m.items():
 parent=A[k]['parent']
 if parent not in m:continue
 P=m[parent];pairs.append((parent,k,float(np.max(np.abs(P[2][-1]-x[0]))),float(abs(P[3][-1]-y[0]))))
print(hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest(),hashlib.sha256(json.dumps(pairs,separators=(',',':')).encode()).hexdigest())
