"""Real adult spring extension of persistent former juvenile laterals."""
from plant_graph import Axis,ArcPath,add,sub,mul,unit,cross,dot,norm,depth_fraction,length_fraction,smooth,smooth_path
import math

def renewal_branch_plan(axes,sites,rho):
 out=[]
 for k,host in enumerate(axes[-4:]):
  hp=ArcPath(host.points,host.radii);q,t,r=hp.at(.975)
  # Start inside the last existing tapered tissue, not outside the old apex.
  side=unit(cross(t,(0.,0.,1.)));up=unit(cross(side,t))
  direction=unit(add(t,add(mul(side,(-1)**k*(.12+.04*k)),mul(up,.19 if rho else .09))))
  L=(.105+.012*k) if rho else (.073+.009*k)
  P=[q]
  for j in range(1,7):
   u=j/6.;P.append(add(q,add(mul(direction,L*u),add(mul(up,L*.065*math.sin(math.pi*u/2)),mul(side,L*.033*math.sin(math.pi*u))))))
  P=smooth_path(P,3);r0=min(r*.80,.0018 if rho else .0014)
  radii=[r0*(1.-.83*j/(len(P)-1)) for j in range(len(P))]
  # Start after the existing late-winter/early-spring bloom. Natural branch
  # timing differs among individual hosts but no old leaf is removed here.
  b=(430 if rho else 415)+k*5;end=b+34
  branch=Axis(len(axes)+k,host.id,.975,3,P,radii,b,end,True,'wood')
  path=ArcPath(P,radii);members=[]
  # Real alternate leaf stations, with denser terminal Rhodo leaf spacing.
  stations=(.34,.52,.66,.77) if rho else (.29,.45,.61,.76)
  for j,u in enumerate(stations):
   point,tangent,radius=path.at(u)
   birth=next(frame for frame in range(b,end+1) if length_fraction(branch,frame)>=u/.84)+1
   azimuth=(k*.80+j*2.399963229728653+.11*math.sin(k*3.2+j))%(2*math.pi)
   members.append(dict(station=u,point=point,tangent=tangent,radius=radius,birth=birth,azimuth=azimuth,variant=(k*3+j)%8,phase=((k*17+j*11)%41)/41))
  out.append((branch,members))
 return out

def leaf_scale_rows(s):
 b=s['birth'];return [(1,.00001),(b-1,.00001),(b,.045),(b+5,.39),(b+12,.81),(b+21,1.),(720,1.)]

def _tip_taper(u):
 profile=((0.,1.),(.60,1.),(.80,.95),(.90,.75),(.96,.42),(.985,.19),(1.,.085))
 for (a,x),(b,y) in zip(profile,profile[1:]):
  if u<=b:return x+(y-x)*max(0.,(u-a)/(b-a))
 return profile[-1][1]

def leaf_seat_rows(branch,member):
 rows=[]
 for f in range(1,721):
  front=length_fraction(branch,f);u=member['station'];radius=member['radius']
  r=radius*depth_fraction(branch,f)*_tip_taper(u/max(front,1e-9))
  # The true petiole begins just inside the bevel polygon on the old
  # branch-facing side of the local surface. No axial/off-host travel.
  rows.append((f,.82*r))
 return rows
