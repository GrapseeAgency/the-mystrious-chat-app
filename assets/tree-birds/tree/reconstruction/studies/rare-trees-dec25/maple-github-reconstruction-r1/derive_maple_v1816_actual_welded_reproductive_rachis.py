import numpy as np
from collections import Counter
from scipy.spatial import ConvexHull
def join(C,host,rootfrac=.7,pedfrac=.2):
 vr,fr=C[-1,'rachis'];Q=vr.reshape(5,10,3);tr=Q[3]+rootfrac*(Q[4]-Q[3])
 rings=[tr];chains=[np.concatenate([Q[:4],tr[None]],axis=0)]
 ids=sorted({k[0]for k in C if k[1]=='pedicel'})
 for id in ids:
  q=C[id,'pedicel'][0].reshape(9,10,3);r=q[0]+pedfrac*(q[1]-q[0]);rings.append(r);chains.append(np.concatenate([r[None],q[1:]],axis=0))
 X=np.concatenate(rings);H=ConvexHull(X);faces=[];caps=[0]*5
 if len(H.vertices)!=len(X):return None,'not all boundary vertices on hull'
 for f,eq in zip(H.simplices,H.equations):
  f=tuple(map(int,f));a,b,c=X[list(f)]
  if np.dot(np.cross(b-a,c-a),eq[:3])<0:f=f[::-1]
  rr={x//10 for x in f}
  if len(rr)==1:caps[next(iter(rr))]+=1
  else:faces.append(f)
 if caps!=[8]*5:return None,('caps',caps)
 V=[];F=[];mapidx=[]
 for j,Q in enumerate(chains):
  base=len(V);V.extend(Q.reshape(-1,3));N=len(Q);boundary=base+(N-1)*10 if j==0 else base
  mapidx.extend(boundary+k for k in range(10))
  for i in range(N-1):
   for k in range(10):F.append((base+i*10+k,base+i*10+(k+1)%10,base+(i+1)*10+(k+1)%10,base+(i+1)*10+k))
  if j==0:F.append(tuple(base+k for k in range(9,-1,-1)))
  else:F.append(tuple(base+(N-1)*10+k for k in range(10)))
 F.extend(tuple(mapidx[k]for k in f)for f in faces)
 V=np.array(V);E=Counter(tuple(sorted((a,b)))for q in F for a,b in zip(q,q[1:]+q[:1]))
 if not all(x==2 for x in E.values())or len(V)-len(E)+len(F)!=2:return None,'topology'
 adj={}
 for i,q in enumerate(F):
  for a,b in zip(q,q[1:]+q[:1]):
   e=tuple(sorted((a,b)));adj.setdefault(e,[]).append((i,a,b))
 seen={0:1};todo=[0]
 while todo:
  i=todo.pop();q=F[i]
  for a,b in zip(q,q[1:]+q[:1]):
   p=next(x for x in adj[tuple(sorted((a,b)))]if x[0]!=i);j,u,v=p;sign=seen[i]*(-1 if (u,v)==(a,b)else 1)
   if j in seen:assert seen[j]==sign
   else:seen[j]=sign;todo.append(j)
 assert len(seen)==len(F)
 F=[q if seen[i]==1 else q[::-1]for i,q in enumerate(F)];V,F,volume=oriented(V,F,V.mean(0))
 return (V,F,float(H.volume),float(np.linalg.norm(X-X.mean(0),axis=1).max()),volume),None
