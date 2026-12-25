"""V2.3 asymmetric load-bearing root ribs and continuous metric garden floor.
No change to the existing V2.1 crown, organs, developmental timings or identities.
Actual shallow woody roots have unequal courses and merge below living soil;
no decorative caps, spikes, hidden root objects, or exaggerated tropical flares.
"""
import math,random
from dataclasses import replace
from prior_plant_graph import ArcPath,smooth_path,TAU,PI,smooth

def refine_roots(cfg,axes,slug):
 rho=slug.startswith('rhodo');base=cfg['base_radius'];rng=random.Random(cfg['seed']+602129);path=ArcPath(axes[0].points,axes[0].radii)
 new=list(axes);roots=[a for a in axes if a.kind=='root'];n=len(roots)
 phases=list(range(n));rng.shuffle(phases)
 for j,a in enumerate(roots):
  rank=phases[j]/(n-1);support=rank**1.75
  old_ang=math.atan2(a.points[-1][1],a.points[-1][0]);ang=old_ang+rng.uniform(-.20,.20)
  # Strongly unequal supporting ribs rather than equally broad visible toes.
  # Multiple roots remain physically seated; the shortest are mainly buried.
  L=base*((2.65+3.10*support) if rho else (2.0+3.1*support))*rng.uniform(.97,1.035)
  width=base*((.225+.21*support) if rho else (.17+.235*support))*rng.uniform(.96,1.045)
  z0=base*((.30+.22*support) if rho else (.22+.18*support))+base*.028*math.sin(ang*2+.5)
  station=z0/path.length;q,_,pr=path.at(station);width=min(width,pr*.37)
  bend=rng.uniform(-.30,.30);kink=rng.uniform(-.14,.14)
  def rootp(u,z):
   distance=L*u;t=ang+bend*math.sin(u*PI*.84)+kink*u*u
   return (q[0]+distance*math.cos(t),q[1]+distance*math.sin(t),z*base)
  # Dominant roots continue as low shallow meandering surface ribs for longer,
  # then acquire a gradual longitudinal soil-facing descent. Minor supporting
  # roots transition below soil sooner. No uniform ring of short bulbous ends.
  zcrest=(.055+.215*support) if rho else (.025+.205*support)
  z29=(-.095+.245*support) if rho else (-.14+.255*support)
  z43=(-.225+.315*support) if rho else (-.26+.31*support)
  z57=(-.37+.378*support) if rho else (-.39+.36*support)
  z69=(-.53+.29*support) if rho else (-.55+.33*support)
  if not rho:
   # One subordinate surface seam, between dominant rib and embedded peers.
   shoulder=math.exp(-((support-.41)/.12)**2);z29+=.085*shoulder;z43+=.060*shoulder
  buried=-.91-.27*rng.random()
  pts=[q,rootp(.15,zcrest),rootp(.29,z29),rootp(.43,z43),rootp(.57,z57),rootp(.69,z69),rootp(.82,-.67-.05*(1-support)),rootp(1.,buried)]
  P=smooth_path(pts,3);U=ArcPath(P).us;end_radius=base*(.036+.024*support)
  rad=[]
  for u in U:
   # Wider load-bearing ribs taper faster near the contact zone, so the
   # visible strip narrows as it sinks into actual soil rather than forms a cap.
   ex=1.14+.40*support;r=end_radius+(width-end_radius)*(1-u)**ex
   r*=1+.018*math.sin(PI*u)*math.sin(7*u+ang*3)
   rad.append(r)
  new[a.id]=replace(a,station=station,points=P,radii=rad)
 return new

class RootTerrain:
 """One continuous terrain surface; locally finer grid and shallow soil relief.
 Undulations, root shoulders, adjacent micro-depressions, organic soil patches
 and local grade all in physical metres. No mound placed over the root collar.
 """
 def __init__(self,cfg,axes):
  self.H=cfg['adult_height_m'];self.b=cfg['base_radius'];self.paths=[]
  for a in axes:
   if a.kind!='root':continue
   # Moderate root-contact depression beside—not across—the structural root;
   # outer buried lengths create muted soil heave, not a visible planted spike.
   p=ArcPath(a.points,a.radii)
   for k in range(1,7):
    u=.15+k*.072;v,_,r=p.at(u);self.paths.append((v[0],v[1],max(r,.16*self.b),u))
 def root_influence(self,x,y):
  b=self.b
  if math.hypot(x,y)>b*4.0:return (0.,0.)
  mound=0.;side=0.
  for xx,yy,w,u in self.paths:
   dx=x-xx;dy=y-yy;d2=(dx*dx+dy*dy)/(w*w)
   if d2>12.:continue
   fade=smooth((u-.16)/.16)*(1-smooth((u-.53)/.2))
   mound=max(mound,fade*math.exp(-d2/1.8));side=max(side,fade*math.exp(-((math.sqrt(d2)-1.1)/.7)**2))
  return mound,side
 def height(self,x,y):
  H=self.H;b=self.b;r=math.hypot(x,y);d=r/H;t=smooth((d-.16)/.34)
  far=.004+t*(.017*H*math.sin(.69*x/H*TAU)*math.cos(.44*y/H*TAU)+.008*H*math.sin(.81*x/H*TAU+.66*y/H*TAU))
  near=(1-smooth((r/b-2.7)/1.6))*smooth((r/b-.24)/.76)
  # Slightly unequal topsoil around the contact region; broad organic
  # depressions linked to actual roots, no ring of cosmetic stones or mulch.
  m,side=self.root_influence(x,y);X=x/b;Y=y/b
  micro=b*(.023*math.sin(3.2*X+1.2*Y+.8)*math.cos(2.1*Y-.6*X)+.010*math.sin(8.3*X-5.2*Y)+.015*math.sin(2.1*X+3.6*Y+1.8))
  return far+near*(micro+b*(.050*m-.035*side))
 def grid(self):
  # One watertight shared-edge quad grid; finer soil sampling at the root
  # plate, coarser ground farther away. 129 nodes across, size stays bounded.
  extent=self.H*2.2;fine=self.b*3.9;inner=[-fine+2*fine*k/64 for k in range(65)]
  outer=[fine+(extent-fine)*k/32 for k in range(1,33)]
  return [-x for x in reversed(outer)]+inner+outer
 def undergrowth_mask(self,x,y):
  # Keep the actual buttress/soil interface legible without hiding vegetation.
  b=self.b;r=math.hypot(x,y);m,side=self.root_influence(x,y)
  return r>b*1.9 and m<.26 and .5+.27*math.sin(9*x/b*.18+3*y/b*.17)+.22*math.cos(4.0*x/b*.14-6.2*y/b*.14)>.34
