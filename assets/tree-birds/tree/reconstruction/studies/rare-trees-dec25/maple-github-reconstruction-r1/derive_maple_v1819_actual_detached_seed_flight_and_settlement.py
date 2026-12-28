import numpy as np,math
from scipy.spatial.transform import Rotation
g=9.81;vt=1.2;omega=130.9;cone=math.radians(22);pitch=math.radians(1.5);tau=.18
def axisrot(a,b):
 a=unit(a);b=unit(b);c=np.cross(a,b);sn=np.linalg.norm(c);cs=np.clip(a@b,-1,1)
 if sn<1e-12:return Rotation.identity()if cs>0 else Rotation.from_rotvec(math.pi*unit(np.cross(a,[0,1,0]if abs(a[1])<.9 else [1,0,0])))
 return Rotation.from_rotvec(c/sn*math.atan2(sn,cs))
def center_mass(v,f):
 o=v.mean(0);T=v[tri(f,0)]-o;w=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2]))/6;assert abs(w.sum())>1e-12
 return o+np.sum(w[:,None]*T.sum(1)/4,axis=0)/w.sum()
def flight(v,f,T,U):
 com=center_mass(v,f);x=v-com;Rmax=float(np.linalg.norm(x,axis=1).max());horizontal=T.copy();horizontal[2]=0
 if np.linalg.norm(horizontal)<1e-12:horizontal=np.array([1.,0.,0.])
 horizontal=unit(horizontal);target=horizontal*math.cos(cone)+np.array([0.,0.,math.sin(cone)])
 align=axisrot(T,target);aim=(Rotation.from_rotvec(target*pitch)*align).as_rotvec()
 span=max(np.linalg.norm(v[np.array(f0)]-v[np.array(f0)][0],axis=1).max()for f0 in f);bound=2.5*span**2/2
 def p(t):
  if t==0:return v.copy(),Rotation.identity()
  turn=omega*(t-tau*(-math.expm1(-t/tau)));tilt=Rotation.from_rotvec(aim*float(smooth(min(1,t/.22))));R=Rotation.from_rotvec(np.array([0,0,turn]))*tilt
  fall=vt*vt/g*math.log(math.cosh(g*t/vt))
  return R.apply(x)+com-np.array([0.,0.,fall]),R
 def gap(P):return float(np.min(P[:,2]-grade(P[:,:2])))-bound
 dt=1/480;ts=np.arange(0,4+dt,dt);prev=0.;impact=None;flight_rows=[]
 for t in ts:
  P,R=p(float(t));q=gap(P)
  if q<=0:
   lo=prev;hi=float(t)
   for _ in range(45):
    mid=(lo+hi)/2
    if gap(p(mid)[0])<0:hi=mid
    else:lo=mid
   impact=lo;break
  flight_rows.append((float(t),P));prev=float(t)
 assert impact is not None
 P0,R0=p(impact);flight_rows.append((impact,P0))
 current=R0.apply(unit(np.cross(T,U)));center=P0.mean(0);xy=center[:2];eps=1e-5
 G=np.array([float(grade(xy+[eps,0])-grade(xy-[eps,0]))/(2*eps),float(grade(xy+[0,eps])-grade(xy-[0,eps]))/(2*eps)])
 n=unit(np.r_[-G,1.]);n=n if current@n>=0 else -n;settler=axisrot(current,n).as_rotvec();C=center_mass(P0,f);Y=P0-C;settle_rows=[]
 for t in np.linspace(0,.16,33):
  if t==0:W=P0.copy()
  else:
   Q=Rotation.from_rotvec(settler*float(smooth(t/.16))).apply(Y)+C;Q[:,2]+=bound-float((Q[:,2]-grade(Q[:,:2])).min());W=Q
  assert gap(W)>=-1e-10;settle_rows.append((impact+float(t),W))
 assert np.array_equal(flight_rows[0][1],v)and np.array_equal(settle_rows[0][1],P0)
 E=np.array(sorted({tuple(sorted((a,b)))for face in f for a,b in zip(face,face[1:]+face[:1])}));length=np.linalg.norm(v[E[:,0]]-v[E[:,1]],axis=1)
 err=max(float(np.abs(np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)-length).max())for t,P in flight_rows+settle_rows)
 return flight_rows,settle_rows,dict(impact=impact,flight_samples=len(flight_rows),settle_samples=len(settle_rows),bound=bound,root_com=com.tolist(),maxradius=Rmax,edge_error=err,final_max_clearance=float((settle_rows[-1][1][:,2]-grade(settle_rows[-1][1][:,:2])).max()),terminal_v=vt*math.tanh(g*impact/vt))
