"""V2 cambial skeleton. Additive successor to the preserved V1g1/V1f trees.
Real arc-station parent seats, smooth axes, radius allocation at the actual
parent seat, soil-level roots, and a monotonic developmental clock.
"""
import bisect,math,random,json,sys
from legacy_plant_graph import SPECIES,Axis,graph as legacy_graph,add,sub,mul,norm,unit,lerp,smooth,TAU,PI

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
class ArcPath:
 def __init__(self,points,radii=None):
  self.points=list(points);self.radii=radii;self.ds=[0.]
  for a,b in zip(points,points[1:]):self.ds.append(self.ds[-1]+norm(sub(b,a)))
  self.length=self.ds[-1];self.us=[x/self.length for x in self.ds]
  assert self.length>0 and all(b>a for a,b in zip(self.ds,self.ds[1:]))
  self.tangents=[unit(sub(points[min(i+1,len(points)-1)],points[max(i-1,0)])) for i in range(len(points))]
 def at(self,u):
  u=max(0.,min(1.,u));i=max(0,min(len(self.us)-2,bisect.bisect_right(self.us,u)-1));t=(u-self.us[i])/(self.us[i+1]-self.us[i])
  q=lerp(self.points[i],self.points[i+1],t);tan=unit(lerp(self.tangents[i],self.tangents[i+1],t))
  r=0 if self.radii is None else self.radii[i]*(1-t)+self.radii[i+1]*t
  return q,tan,r
 def station_of(self,p):
  best=(float('inf'),0.)
  for i,(a,b) in enumerate(zip(self.points,self.points[1:])):
   d=sub(b,a);t=max(0,min(1,dot(sub(p,a),d)/dot(d,d)));q=lerp(a,b,t);e=norm(sub(p,q));u=self.us[i]+(self.us[i+1]-self.us[i])*t
   if e<best[0]:best=e,u
  return best[1]

def along(points,t):return ArcPath(points).at(t)[:2]

def eased(rows,f):
 if f<=rows[0][0]:return rows[0][1]
 for (a,va),(b,vb) in zip(rows,rows[1:]):
  if f<=b:return va+(vb-va)*smooth((f-a)/(b-a))
 return rows[-1][1]

def length_fraction(a,f):
 # Initial 11–13 cm rooted leader, then several establishment/extension waves.
 if a.kind=='trunk':return eased(((1,.017),(36,.048),(85,.185),(140,.465),(205,.795),(a.end,1.)),f)
 if a.kind=='root':return eased(((1,.035),(26,.18),(min(65,a.end-8),.63),(a.end,1.)),f)
 if f<a.birth:return 0.
 return .001+(1-.001)*smooth((f-a.birth)/(a.end-a.birth))

def reach_frame(a,u):
 lo=1;hi=a.end
 while lo<hi:
  m=(lo+hi)//2
  if length_fraction(a,m)>=u:hi=m
  else:lo=m+1
 return lo

def depth_fraction(a,f):
 # Radial growth is independent of elongation and ages rather than stretching the whole tree.
 if a.kind=='trunk':return eased(((1,.026),(35,.052),(85,.15),(140,.33),(205,.62),(a.end,.81),(365,.965),(720,1.)),f)
 if a.kind=='root':return eased(((1,.075),(35,.17),(a.end,.54),(365,.965),(720,1.)),f)
 return eased(((1,.025),(max(2,a.birth-1),.025),(a.birth,.065),(a.end,.66),(max(a.end+30,365),.96),(720,1.)),f)

def smooth_path(P,subdivisions=3):
 """Interpolating Catmull–Rom with endpoint tangents, exact original stations.
 Parent seats are subsequently recomputed on this revised measured arc.
 """
 Q=[]
 for i in range(len(P)-1):
  a=P[i];b=P[i+1];prev=P[i-1] if i else sub(mul(a,2),b);nxt=P[i+2] if i+2<len(P) else sub(mul(b,2),a)
  m0=mul(sub(b,prev),.45);m1=mul(sub(nxt,a),.45)
  for k in range(subdivisions):
   t=k/subdivisions;t2=t*t;t3=t2*t
   Q.append(add(add(mul(a,2*t3-3*t2+1),mul(b,-2*t3+3*t2)),add(mul(m0,t3-2*t2+t),mul(m1,t3-t2))))
 Q.append(P[-1]);return Q

def make_radii(P,r0,r1,kind,order,phase,rho):
 path=ArcPath(P);rad=[]
 for u in path.us:
  if kind=='trunk':
   taper=r1+(r0-r1)*(1-u)**.92
   # Smooth cambial transition from a moderately flared, elliptical butt into stem.
   v=taper*(1+(0.24 if rho else .18)*math.exp(-u*39))
  elif kind=='root':
   v=r1+(r0-r1)*(1-u)**1.31
   v*=1+.11*math.exp(-u*8)
  else:
   v=r1+(r0-r1)*(1-u)**1.24
   # Low basal cambial collar, not a separate torus. The flare wanes over its own axis.
   v*=1+(.21 if order<=2 else .11)*math.exp(-u*15)
  v*=1+.027*math.sin(PI*u)*math.sin(11*u+phase)
  rad.append(v)
 return rad

def graph(slug):
 cfg,old,old_sites=legacy_graph(slug);cfg=dict(cfg);rho=slug.startswith('rhodo');base=cfg['base_radius'];rng=random.Random(cfg['seed']+772801)
 new=[];paths=[];legacy_paths=[ArcPath(a.points,a.radii) for a in old]
 for a in old:
  if a.kind=='trunk':
   P=smooth_path(a.points,3);b=1;e=263 if rho else 258
   # A gentle irregular trunk with its basal seat still submerged by the actual soil.
   station=0.;r0=base;r1=a.radii[-1]
  elif a.kind=='root':
   # Separate staggered, shallow woody buttresses. Camellia keeps a lower,
   # less pronounced flare than the larger tree rhododendron. The taproot/terminal
   # portions disappear below the soil rather than sitting above it like spokes.
   end=a.points[-1];ang=math.atan2(end[1],end[0]);radial=(math.cos(ang),math.sin(ang),0.);L=base*rng.uniform(2.9,4.7) if rho else base*rng.uniform(2.4,3.7)
   z0=base*(.39+.10*math.sin(ang*3+.7));station=z0/paths[0].length
   q,_,pr=paths[0].at(station)
   def rootp(distance,z):return (q[0]+radial[0]*distance,q[1]+radial[1]*distance,z)
   P=smooth_path([q,rootp(base*.64,base*.39 if rho else base*.28),rootp(base*1.15,base*.13),rootp(L*.73,-base*.055),rootp(L,-base*.53)],3)
   b=1;e=102+a.id*5;r0=min(pr*.36,base*(.40 if rho else .33));r1=base*.036
  else:
   par=new[a.parent];path=paths[a.parent];station=a.station;q,pt,pr=path.at(station)
   # Source structure remains, but its curved axes are no longer visible polygonal kinks.
   delta=sub(q,a.points[0]);P=smooth_path([add(p,delta) for p in a.points],2)
   # Root-point anchored branch. Adult child size is allocated at the specific
   # parent seat, avoiding a large socket on an almost-thin distal parent.
   max_ratio=(.45 if rho else .41) if a.order==1 else (.46 if a.order==2 else .43)
   r0=min(a.radii[0],pr*max_ratio);r1=max(min(.0007,r0*.21),min(a.radii[-1],r0*.17));r1=min(r1,r0*.39)
   b=reach_frame(par,station)+3;e=b+max(12,round((a.end-a.birth)*1.15))
  rad=make_radii(P,r0,r1,a.kind,a.order,rng.random()*TAU,rho)
  n=Axis(a.id,a.parent,station,a.order,P,rad,b,e,a.terminal,a.kind);new.append(n);paths.append(ArcPath(P,rad))
 sites=[]
 for s in old_sites:
  s=dict(s);a=new[s['axis']];path=paths[a.id]
  if s.get('interim'):u=s['station']
  elif s.get('juvenile'):u=legacy_paths[a.id].station_of(s['point'])
  else:u=1.
  p,t,_=path.at(u);b=reach_frame(a,u)+3 if u<1 else a.end+3
  s.update(point=p,tangent=t,station=u,birth=b)
  if s.get('interim'):
   fs=max(b+48,a.end+30);s.update(fade_start=fs,fade_end=fs+31)
  sites.append(s)
 return cfg,new,sites

def validate(slug):
 cfg,axes,sites=graph(slug);paths=[ArcPath(a.points,a.radii) for a in axes];rates=[];max_seat_error=0.
 for a in axes:
  assert a.end>a.birth and all(r>0 for r in a.radii) and len(a.points)==len(a.radii)
  if a.parent>=0:
   q,_,r=paths[a.parent].at(a.station);err=norm(sub(a.points[0],q));max_seat_error=max(max_seat_error,err);assert err<1e-10
   if a.order>=1:
    assert length_fraction(axes[a.parent],a.birth)>=a.station and a.radii[0]<r*.57
    rates.append(a.radii[0]/r)
   else:assert a.points[-1][2]<-.05*cfg['base_radius']
  fractions=[length_fraction(a,f) for f in range(1,721)];assert all(y>=x-1e-12 for x,y in zip(fractions,fractions[1:]));assert fractions[-1]==1.
  thick=[depth_fraction(a,f) for f in range(1,721)];assert all(y>=x-1e-12 for x,y in zip(thick,thick[1:]));assert abs(thick[-1]-1)<1e-12
 for s in sites:
  q,t,_=paths[s['axis']].at(s['station']);assert norm(sub(q,s['point']))<1e-10 and s['birth']>=reach_frame(axes[s['axis']],s['station'])
 return dict(species=cfg['taxon'],axes=len(axes),sites=len(sites),flower_sites=sum(s['flower'] for s in sites),woody_leafy_spurs=sum(a.kind in ('leafy-spur','inner-leafy-spur') for a in axes),inner_leafy_spurs=sum(a.kind=='inner-leafy-spur' for a in axes),pioneer_sites=sum(s.get('interim',False) for s in sites),root_axes=sum(a.kind=='root' for a in axes),height_m=cfg['adult_height_m'],maximum_child_base_parent_radius_ratio=max(rates),maximum_seat_error_m=max_seat_error,maximum_wood_end=max(a.end for a in axes),maximum_site_birth=max(s['birth'] for s in sites),first_leader_height_m=paths[0].at(length_fraction(axes[0],1))[0][2],root_tips_below_soil=sum(a.kind=='root' and a.points[-1][2]<0 for a in axes),monotone_metric_extension_and_secondary_growth=True,evergreen=True)
if __name__=='__main__':print(json.dumps(validate(sys.argv[1]),indent=2))
