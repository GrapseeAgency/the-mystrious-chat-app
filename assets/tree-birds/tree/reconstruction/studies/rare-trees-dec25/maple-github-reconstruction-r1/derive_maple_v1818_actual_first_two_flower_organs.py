import numpy as np,math,collections
def loft(C,W,H,D,N=12):
 V=[];F=[]
 for i,c in enumerate(C):
  t=unit(C[min(i+1,len(C)-1)]-C[max(0,i-1)]);u=unit(D-t*(D@t));w=np.cross(t,u)
  for k in range(N):
   a=k*math.tau/N;V.append(c+W[i]*math.cos(a)*u+H[i]*math.sin(a)*w)
 for i in range(len(C)-1):
  for k in range(N):F.append((i*N+k,i*N+(k+1)%N,(i+1)*N+(k+1)%N,(i+1)*N+k))
 F.extend((tuple(range(N-1,-1,-1)),tuple((len(C)-1)*N+k for k in range(N))))
 V=np.array(V);E=collections.Counter((a,b)for f in F for a,b in zip(f,f[1:]+f[:1]));assert all(n==1 and E[b,a]==1 for(a,b),n in E.items());assert len(V)-len(E)//2+len(F)==2
 x=V[tri(F,0)]-C[0];volume=float(np.einsum('ij,ij->i',x[:,0],np.cross(x[:,1],x[:,2])).sum()/6)
 if volume<0:F=[f[::-1]for f in F];volume=-volume
 assert volume>1e-15
 return V,F
def flower(r):
 O=np.array(r['source_ovary']);tips=np.array(r['source_flower_small_petal_tips']);D=tips-O
 U=unit(np.cross(D[0],D[1]));V=unit(D[0]);W=unit(np.cross(U,V));res={}
 for k in range(5):
  radial=unit(D[k]);side=unit(np.cross(U,radial));tip=tips[k];root=O+radial*.00055+U*.00006
  C=np.array([root+(tip-root)*t+U*.00028*math.sin(math.pi*t)for t in np.linspace(0,1,7)])
  wid=np.array([.00011,.00024,.00040,.00045,.00038,.00024,.000035]);th=np.array([.00007,.000055,.000045,.00004,.00003,.000025,.000018])
  res['petal',k]=loft(C,wid,th,side);assert np.linalg.norm(res['petal',k][0][-12:].mean(0)-tip)<1e-12
  a=(k+.5)*math.tau/5;d=V*math.cos(a)+W*math.sin(a);side=unit(np.cross(U,d));root=O+d*.00062-U*.00012;tip=O+d*.003-U*.00042
  C=np.array([root+(tip-root)*t-U*.00020*math.sin(math.pi*t)for t in np.linspace(0,1,7)])
  res['sepal',k]=loft(C,[.00012,.00029,.00046,.00040,.00029,.00015,.000025],[.000065,.000075,.000065,.00005,.00004,.00003,.000018],side)
 for k in range(8):
  a=k*math.tau/8+.17;d=V*math.cos(a)+W*math.sin(a);side=unit(np.cross(U,d));root=O+d*.00045+U*.00016
  tip=O+d*(.00082+.00005*math.sin(k*1.4))+U*(.00245+.00016*math.cos(k*1.8))
  C=np.array([root+(tip-root)*t+d*.00018*math.sin(math.pi*t)for t in np.linspace(0,1,6)])
  res['filament',k]=loft(C,[.000065,.000055,.00005,.000047,.000043,.00004],[.000065,.000055,.00005,.000047,.000043,.00004],side,8)
  C=np.array([tip+U*z for z in[0,.00012,.00025,.00039,.0005]])
  res['anther',k]=loft(C,[.00006,.00014,.00016,.00012,.000025],[.00005,.00010,.000115,.000085,.000025],side,10)
 for k in(0,1):
  d=V if k==0 else -V;root=O+U*.00024+d*.00010;tip=O+U*.00145+d*.00036
  C=np.array([root+(tip-root)*t+U*.00010*math.sin(math.pi*t)for t in np.linspace(0,1,5)])
  res['style',k]=loft(C,[.000072,.000064,.000058,.00009,.00005],[.000072,.000064,.000058,.00008,.00004],W,8)
 return res
