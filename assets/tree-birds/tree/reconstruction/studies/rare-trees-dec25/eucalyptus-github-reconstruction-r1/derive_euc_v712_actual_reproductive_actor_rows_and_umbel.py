import numpy as np,math,random
def reproductive_actor_rows(D,A,at):
 rng=random.Random(D['source_ledger']['seed']+111)
 for a in A:
  if not a['foliage']:continue
  assert a['foliage']in('euc','eucjuvenile');L=np.linalg.norm(np.diff(np.array(a['points']),axis=0),axis=1).sum();num=max(3,min(14,int(L/.106)))
  for i in range(2*num):
   rng.uniform(-.13,.15);rng.uniform(-.20,.36);rng.uniform(.047,.097)if a['foliage']=='eucjuvenile'else rng.uniform(.077,.146);rng.uniform(0,.12);rng.uniform(.34,.89)
 rows=[]
 for a in[b for b in A if b['cluster']and b['birth']>8][::2]:
  k=a['id'];phase=(k%17)*2.8
  for h,t in enumerate((.74,.86,.98)):
   center=at(k,t);az=a['azimuth']+h*2.399
   for i in range(3+h%2):
    phi=az+i*math.tau/(3+h%2);p=center+np.array([.009*math.cos(phi),.009*math.sin(phi),.004+.005*(h==1)]);ang=(.19*math.sin(phi),.18*math.cos(phi),phi)
    scales=[rng.uniform(.004,.006),rng.uniform(.0056,.0103),rng.uniform(.0032,.0054)]
    rows.append(dict(id=f'{k:04d}-{h}-{i}',host=k,group=h,station=t,original_seat=p.tolist(),angles=ang,scales=scales,age_gate=max(9.,a['birth']+1.3),age_ramp=.7,phase=phase,days=((132+phase,11,220+phase,19),(197+phase,11,253+phase,14),(242+phase,18,355+phase*.24,22))))
 return rows
def ray(T,O,d):
 p=T[:,0];a=T[:,1]-p;b=T[:,2]-p;h=np.cross(d,b);k=np.einsum('ij,ij->i',a,h);valid=np.abs(k)>1e-15;iv=np.zeros(len(k));iv[valid]=1/k[valid];s=O-p;u=iv*np.einsum('ij,ij->i',s,h);q=np.cross(s,a);v=iv*(q@d);t=iv*np.einsum('ij,ij->i',b,q);m=valid&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>1e-7)
 if not np.any(m):return None
 ids=np.flatnonzero(m);i=ids[np.argmin(t[ids])];return float(t[i]),unit(np.cross(a[i],b[i]))
def actual_umbel(k,rr,age):
 assert len(rr)in(3,4)
 V,F=shoot(k,age);ring=V.reshape(6,4,3);cent=ring.mean(1);t=rr[0]['station'];z=t*5;j=min(4,int(z));u=z-j;C=cent[j]*(1-u)+cent[j+1]*u;axis=unit(cent[j+1]-cent[j]);up=np.array([0,0,1.]);d=unit(up-axis*(up@axis))if abs(up@axis)<.95 else unit(np.cross(axis,[0,1,0]))
 hits=[ray(V[tri(F,e)],C,d)for e in(0,1)];assert all(x is not None for x in hits);dist=min(x[0]for x in hits);assert min(float(x[1]@d)for x in hits)>.1
 base=C+d*(dist-.00010);end=base+d*.0065
 p0=np.array(rr[0]['original_seat'])-at(k,t);p0[2]=0;h=p0-d*(p0@d);h=unit(h)if np.linalg.norm(h)>1e-6 else unit(np.cross(d,axis));v=unit(np.cross(d,h))
 Q=np.array([base+(end-base)*s for s in np.linspace(0,1,5)]);K={(-1,'rachis'):tube(Q,np.linspace(.00026,.00022,5))};out=[]
 for i,r in enumerate(rr):
  theta=i*math.tau/len(rr);side=h*math.cos(theta)+v*math.sin(theta);root=end-d*.00018+side*.00013
  seat=end+side*.0046+d*.0018;m1=end+side*.0016+d*.0013;m2=seat-side*.0015-d*.0004
  x=np.linspace(0,1,9)[:,None];Q=(1-x)**3*root+3*(1-x)**2*x*m1+3*(1-x)*x*x*m2+x**3*seat
  K[i,'pedicel']=tube(Q,np.linspace(.00017,.00012,9));direction=unit(Q[-1]-Q[-2]);L=float(np.linalg.norm(np.diff(Q,axis=0),axis=1).sum());assert .004<=L<=.006
  out.append((r['id'],seat,direction,L))
 J,why=join(K,k,.7,.2)
 if J is None:return None,why
 return(V,F,J,out,base,dist,hits),None
def transform(v,seat,d,scale):
 a=unit(np.cross(d,[0,0,1.]if abs(d[2])<.89 else [0,1,0.]));b=np.cross(d,a);M=np.stack([a,b,d],axis=1)
 return seat-d*.00006+(v+np.array([0,0,.22]))@M.T*scale
