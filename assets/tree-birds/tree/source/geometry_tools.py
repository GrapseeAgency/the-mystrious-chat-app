import bpy, numpy as np, math, random, hashlib
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector,Quaternion,Matrix
def bind_data(o,path,times,values,action,interp='LINEAR',tol=1e-6):
 v=np.asarray(values,dtype=float);tt=np.array(times,float)
 if v.ndim==1:v=v.reshape(-1,1)
 for ix in range(v.shape[1]):
  vv=v[:,ix]; ind=np.arange(len(vv))
  # Retain endpoints and every point where an affine segment actually changes direction or rate.
  if len(vv)>2:
   dd=np.diff(vv)/np.maximum(1e-8,np.diff(tt));change=np.abs(dd[1:]-dd[:-1])>tol;ind=np.r_[0,np.where(change)[0]+1,len(vv)-1]
  if len(ind)>2 and np.max(np.abs(vv-vv[0]))<tol:ind=ind[[0,-1]]
  fc=action.fcurves.new(data_path=path,index=ix);fc.keyframe_points.add(len(ind));fc.keyframe_points.foreach_set('co',np.c_[tt[ind],vv[ind]].astype('f').ravel())
  for k in fc.keyframe_points:k.interpolation=interp
  fc.update()
def action(o,label):
 a=bpy.data.actions.new(label);o.animation_data_create();o.animation_data.action=a;return a
leafProto={};LEAF_RINGS=5; nAngular=105;nv=(1+LEAF_RINGS*nAngular)
def template(ix):
 rng=random.Random(691+ix*1709);hand=rng.choice((-1.,1.));w=rng.uniform(.78,.98);stipe=rng.uniform(.28,.44)
 angles=np.array([-2.54,-1.97,-1.45,-.77,.02,.77,1.45,1.97,2.54]);rads=np.array([.065,.52,.78,.91,1.02,.925,.776,.53,.065]);angles+=np.array([0]+[rng.uniform(-.065,.065) for i in range(7)]+[0]);rads*=np.array([1]+[rng.uniform(.91,1.05) for i in range(7)]+[1])
 # Seven unequal lobes with broad shoulders and finite serrated membranes, joined at a single petiole-to-palm transition.
 T=[];R=[]
 for j in range(nAngular):
  t=-pi+2*pi*j/nAngular; mids=(angles[:-1]+angles[1:])/2
  if t<angles[0] or t>angles[-1]:rd=.047+.012*cos(t*3)
  else:
   i=int(min(len(angles)-2,max(0,np.searchsorted(angles,t)-1)));q=(t-angles[i])/(angles[i+1]-angles[i])
   a,b=rads[i:i+2];bottom=(.60*min(a,b) if 0<i<7 else .5*min(a,b));rd=bottom+(a-bottom)*(1-2*q)**.65 if q<=.5 else bottom+(b-bottom)*(2*q-1)**.65
  rd*=1+(.013*cos(j*2.29+ix)+.009*sin(j*.98))*(.55+.45*cos(t));T.append(t);R.append(rd)
 P=[[0,stipe,.06]]; C=[[0,0,0]];F=[]; mat=[];tag=[]
 def face(poly,m):F.append(poly);mat.append(m)
 for ring,f in enumerate([.18,.38,.60,.81,1.]):
  for j,(t,rad) in enumerate(zip(T,R)):
   r=rad*f;x=w*r*sin(t)*(1+.045*hand*sin(t));y=r*cos(t);palm=.060+(.045+.06*f)*x*x-.14*max(0.,y)**1.65+.036*sin(t*3+.7*ix)*r**1.65-.045*hand*x*y
   P.append([x,stipe+y,palm]);C.append([x,y,r]);q=1+ring*nAngular+j;n=1+ring*nAngular+(j+1)%nAngular
   if ring==0:face((0,n,q),0)
   else:face((q-nAngular,n-nAngular,n,q),0)
 # Actual inclined petiole with taper and physical base; the socket is never a moving texture.
 start=len(P);S=8
 for i in range(7):
  t=i/6;cy=stipe*t;cz=.060*t+.080*sin(pi*t);rr=.012*(1-.57*t)
  for j in range(S):
   th=2*pi*j/S;P.append([cos(th)*rr,cy,cz+sin(th)*rr]);C.append([0,0,0]);a=start+i*S+j;b=start+i*S+(j+1)%S
   if i<6:face((a,b,b+S,a+S),1)
 # Gently raised, tapered primary veins radiating to the lobes, thin enough not to read as outlines.
 for k,t in enumerate(angles[1:-1]):
  j=min(range(len(T)),key=lambda i:abs(T[i]-t));start=len(P)
  for i in range(8):
   u=.18+.68*i/7;r=R[j]*u;x=w*r*sin(t)*(1+.045*hand*sin(t));y=r*cos(t);z=.060+(.045+.06*u)*x*x-.14*max(0.,y)**1.65+.036*sin(t*3+.7*ix)*r**1.65-.045*hand*x*y+.0025
   a0=.0037*(1-.78*i/7)
   for lr in [-1,1]:P.append([x+lr*a0*cos(t),stipe+y-lr*a0*sin(t),z]);C.append([x,y,r])
   if i>0:nn=start+2*i;face((nn-2,nn-1,nn+1,nn),2)
 A=np.array(P,float);C=np.array(C,float); x,y,g=C.T
 isblade=np.ones(len(A));isblade[nv:nv+7*S]=0; pg=np.ones(len(A));pg[nv:nv+7*S]=np.repeat((np.arange(7)/6)**1.65,S)
 fold=A.copy();fold[:,0]-=x*.65;fold[:,2]+=.36*np.abs(x)*isblade+.10*g*isblade
 curl=A.copy();curl[:,2]+=(.24*x*x-.14*y**2-.065*g+ .040*np.sin(x*6+ix)*g)*isblade;curl[:,0]-=.10*x*isblade
 gust=A.copy();gust[:,2]+=-.12*np.maximum(0,y)**1.5*isblade+(.143*x*(.25+np.maximum(0,y))+.038*np.sin(3*np.arctan2(x,y)+ix)*g*g)*isblade+.026*pg
 margin=A.copy();margin[:,2]+=(.088*np.sin(3.8*np.arctan2(x,y)+ix)+.040*np.sin(6.7*np.arctan2(x,y)-ix))*g**1.55*isblade
 for arr in (fold,curl,gust,margin):arr[nv:nv+S]=A[nv:nv+S]
 return A,F,np.array(mat,np.int32),C,(fold,curl,gust,margin),stipe
for ix in range(19):leafProto[ix]=template(ix)
