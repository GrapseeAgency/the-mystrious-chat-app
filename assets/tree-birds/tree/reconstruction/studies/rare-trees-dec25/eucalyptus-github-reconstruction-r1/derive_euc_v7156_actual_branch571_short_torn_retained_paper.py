import numpy as np
k=571;age=27.5;d=A[k];assert d['birth']<age<d['retirement']and d['role']=='lateral scaffold'
b=B[str(k)];P=body(k,age);S=b['sides'];N=b['rings'];Q=P.reshape(N,S,3);C=Q.mean(1);phase=(np.array(b['phase']).reshape(N,S)+203/365)%1;assert np.all(phase[9:14,5:8]>.82)
def pnt(y,x,diag):
 j=min(N-2,int(y));k0=int(x)%S;s=y-j;t=x-int(x);a,b,c,d=Q[j,k0],Q[j,(k0+1)%S],Q[j+1,(k0+1)%S],Q[j+1,k0]
 if diag==0:return a*(1-t)+b*(t-s)+c*s if t>=s else a*(1-s)+c*t+d*(s-t)
 return a*(1-t-s)+b*t+d*s if t+s<=1 else b*(1-s)+c*(t+s-1)+d*(1-t)
def clip(poly,n,b):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  fp=float(p@n-b);fq=float(q@n-b);ip=fp<=1e-10;iq=fq<=1e-10
  if ip:out.append(p)
  if ip!=iq:out.append(p+(q-p)*fp/(fp-fq))
 return out
def area(q):return sum(float(p[0]*r[1]-r[0]*p[1])for p,r in zip(q,q[1:]+q[:1]))*.5
ys=np.unique(np.r_[np.linspace(9.15,12.65,15),10.,11.,11.65]);ys=ys[ys<=11.65];width=[]
for y in ys:
 t=(y-9.15)/(12.65-9.15);p0=float(np.interp(y,np.arange(N),phase[:,7]));p1=float(np.interp(y,np.arange(N),phase[:,5]))
 width.append((1.48+.32*np.clip((p0-p1+.08)/.16,0,1))*(.28+.72*float(sm(min(1,t/.16))*sm(min(1,(11.65-y)/.56)))))
coords=[];idx={};FF=[]
def add(p):
 key=tuple(round(float(x),10)for x in p)
 if key not in idx:idx[key]=len(coords);coords.append(key)
 return idx[key]
for j in range(9,13):
 for k0 in range(5,7):
  for T in[[(j,k0),(j,k0+1),(j+1,k0+1)],[(j,k0),(j+1,k0+1),(j+1,k0)]]:
   P0=[np.array(p,'f8')for p in T]
   for i,(a,b0)in enumerate(zip(ys,ys[1:])):
    if b0<j or a>j+1:continue
    Q0=clip(P0,np.array([-1.,0]),-a);Q0=clip(Q0,np.array([1.,0]),b0)
    if not Q0:continue
    slope=(width[i+1]-width[i])/(b0-a);Q0=clip(Q0,np.array([-slope,1.]),5+width[i]-slope*a)
    if len(Q0)<3 or abs(area(Q0))<1e-10:continue
    seq=[]
    for q in Q0:
     z=add(q)
     if not seq or seq[-1]!=z:seq.append(z)
    if len(seq)>2 and seq[0]==seq[-1]:seq.pop()
    for i0 in range(1,len(seq)-1):
     f=[seq[0],seq[i0],seq[i0+1]]
     if abs(area([np.array(coords[z])for z in f]))>1e-10:FF.append(f)
bottom=[];top=[];ref=[];attach=[];params=[]
for y,x in coords:
 t=(y-9.15)/(12.65-9.15);w=float(np.interp(y,ys,width));u=float(np.clip((x-5)/w,0,1))
 v0=pnt(y,x,0);v1=pnt(y,x,1);z=int(y);cy=C[z]*(1-(y-z))+C[z+1]*(y-z);n=unit(v0-cy)
 lift=(.00018*float(sm(u/.18))+.0034*float(sm(u))**2*float(sm(min(1,t/.18))*sm(min(1,(11.65-y)/.63))))
 gap=np.linalg.norm(v1-v0)*float(sm(u/.12))+lift;a=v0+n*gap;bb=a+n*.00018
 bottom.append(a);top.append(bb);ref.append(v0);params.append((y,x,gap))
 if abs(x-5)<1e-9:attach.append((y,v0))
attach=[p for y,p in sorted(attach,key=lambda x:x[0])];nn=len(bottom);V=np.array(bottom+top);F=[f[::-1]for f in FF]+[tuple(x+nn for x in f)for f in FF]
E={}
for f in FF:
 for a,b in zip(f,f[1:]+f[:1]):E.setdefault(tuple(sorted((a,b))),[]).append((a,b))
boundary=[v[0]for v in E.values()if len(v)==1];assert all(len(v)==1 or(len(v)==2 and v[0]==v[1][::-1])for v in E.values())
for a,b in boundary:F.append((a,b,b+nn,a+nn))
E={}
for f in F:
 for a,b in zip(f,f[1:]+f[:1]):E.setdefault(tuple(sorted((a,b))),[]).append((a,b))
assert all(len(e)==2 and e[0]==e[1][::-1]for e in E.values())and len(V)-len(E)+len(F)==2
