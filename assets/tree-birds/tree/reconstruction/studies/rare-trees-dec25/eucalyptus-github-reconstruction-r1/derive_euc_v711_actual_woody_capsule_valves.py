import numpy as np,math,collections
from scipy.spatial.transform import Rotation
def closed(v,f):
 E=collections.Counter((a,b)for q in f for a,b in zip(q,q[1:]+q[:1]));assert all(n==1 and E[b,a]==1 for(a,b),n in E.items());assert len(v)-len(E)//2+len(f)==2
 q=v[tri(f,0)];vol=float(np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6)
 if vol<0:f=[q[::-1]for q in f];vol=-vol
 assert vol>1e-10
 return v,f,vol
def cup():
 profile=[(-.22,.10),(-.19,.20),(-.10,.29),(.04,.39),(.22,.45),(.42,.44),(.59,.40),(.69,.35),(.74,.33),(.74,.30),(.68,.29),(.57,.32),(.41,.35),(.23,.33),(.09,.26),(.02,.17),(-.01,.07)]
 V=[];F=[];N=40
 for j,(z,r)in enumerate(profile):
  for k in range(N):
   a=k*math.tau/N;rr=r*(1+.015*math.cos(4*a+.3)*math.sin(math.pi*j/(len(profile)-1)));V.append((rr*math.cos(a),rr*math.sin(a),z))
 for j in range(len(profile)-1):
  for k in range(N):F.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 F.extend((tuple(range(N-1,-1,-1)),tuple((len(profile)-1)*N+k for k in range(N))))
 return closed(np.array(V),F)
def valve(k,n,angle):
 a=k*math.tau/n;R=np.array([math.cos(a),math.sin(a),0]);S=np.array([-math.sin(a),math.cos(a),0]);Z=np.array([0.,0.,1.]);hinge=.315*R+.72*Z;V=[];F=[];N=7;M=5
 for side in(-1,1):
  for j in range(N):
   t=j/(N-1);d=.29*t;w=(.105*(1-t)**.85+.008)
   for i in range(M):
    q=2*i/(M-1)-1;V.append(hinge-R*d+Z*(.075*t+.018*(1-q*q)*math.sin(math.pi*t)+side*.010)+S*w*q)
 K=N*M
 for side in(0,1):
  for j in range(N-1):
   for i in range(M-1):
    q=(side*K+j*M+i,side*K+j*M+i+1,side*K+(j+1)*M+i+1,side*K+(j+1)*M+i);F.append(q if side==0 else q[::-1])
 rim=list(range(M))+[j*M+M-1 for j in range(1,N)]+[(N-1)*M+i for i in range(M-2,-1,-1)]+[j*M for j in range(N-2,0,-1)]
 for x,y in zip(rim,rim[1:]+rim[:1]):F.append((y,x,K+x,K+y))
 V=np.array(V);V=hinge+Rotation.from_rotvec(S*math.radians(angle)).apply(V-hinge)
 return closed(V,F)
