"""V247.3.1 coupled real collar support, monotone physically age-local coupled cambium on existing axial graph.

V247 raw conservative collar preservation caused unnatural constrictions;
V247.1 smoothed those but preserved too much large juvenile diameter.
This separate source candidate reduces recently developed *parent and
child* secondary growth together, preserving original mature topology and
all adult point states, real centerline paths, exact original source
length/branch/flower/fruit timing, lower roots and actual existing anatomy.

Parent/child radius fields use physical age since each station actually
emerged, not whole-tree adult fractional age everywhere. Early true
child attachment offset is recomputed from the same parent radial field
(instead of leaving newly thinned parent collar tied to its old larger
offset). Existing descendant actors that are exposed while their true
owner moves must follow the same exact body shape-key offset; separate
source evaluation will enumerate and prove these before native integration.
No hidden geometry, adult shaft scaling, new generic canopy, or native run.
"""
import math,bisect,collections
from apical_node_plan import plan_leader_nodes,surface_plan,sample_curve
from terminal_branch_leaf_nodes import make_candidate_plan
from animation_plan import scale_rows
from plant_graph import add,sub,mul,dot,unit,length_fraction,depth_fraction,reach_frame,smooth
from vascular_skin_final import basis
from sealed_cambial_skin_v246 import SealedSkinV246
TAU=math.tau
SPEC={
 'camellia-japonica':dict(transition=61.,recent_fraction=.18,tip_floor_factor=1.16),
 'rhododendron-arboreum':dict(transition=66.,recent_fraction=.26,tip_floor_factor=1.24),
}
def prior_radius(a,path,u,f,front=None,depth=None):
 if front is None:front=length_fraction(a,f)
 if depth is None:depth=depth_fraction(a,f)
 r=path.at(u)[2]
 if u>front+1e-9:return min(r*depth*.028,.00007)
 if front<.999999:
  w=max(.008,min(.10,3*a.radii[0]/path.length))
  return r*depth*(.09+.91*smooth((front-u)/w))
 return r*depth
def source_age_radius(a,path,u,f,slug,front=None,depth=None):
 front=length_fraction(a,f)if front is None else front;depth=depth_fraction(a,f)if depth is None else depth
 old=prior_radius(a,path,u,f,front,depth)
 if a.kind=='root' or f>=365 or u>front+1e-9 or (a.kind=='trunk' and u<=.18):return old
 b=reach_frame(a,u);age=max(0.,f-b);cfg=SPEC[slug]
 if age>=cfg['transition']:return old
 # Same actual source reach-time terminal calibre and independent later
 # secondary growth. Real current-year Rhododendron shoots remain stouter.
 base=path.at(u)[2]*depth_fraction(a,b)*.09*cfg['tip_floor_factor']
 frac=cfg['recent_fraction']+(1.-cfg['recent_fraction'])*smooth(age/cfg['transition'])
 new=max(min(base,old),old*frac)
 if a.kind=='trunk':
  q=smooth((u-.18)/.08);new=old-(old-new)*q
 if abs(old-new)<1e-15:new=old
 assert 0.<new<=old
 return new
class CoupledCollarAgeSkinV24731(SealedSkinV246):
 def __init__(self,cfg,axes,slug,sites):
  super().__init__(cfg,axes,slug);self.v2472_slug=slug
  # Exact previously authored leaf identity, dimensions, real node station
  # and birth/fall clocks. Their actual leaf donor bases impose physical
  # cambial radius before emergence; no new node or hidden leaf.
  planned,_=plan_leader_nodes(cfg,axes,sites,slug);main,omitted=surface_plan(self,planned)
  branch=make_candidate_plan(cfg,axes,sites,self,slug)['nodes'];self.v2473_support_nodes=main+branch
  needs=collections.defaultdict(list)
  for n in self.v2473_support_nodes:
   i=n['source_axis'];u=n['station'];us=self.plans[i]['us'];j=max(0,min(len(us)-2,bisect.bisect_right(us,u)-1));path=self.paths[i]
   # True donor finite base radius from organs_traced.leaf, not invented
   # coverage: Cam .0009m, Rhodo .0012m. Existing branch source clock
   # requires >=.00060m real radial tissue at first visible node.
   base=.0012 if self.rho else .0009
   halo=max(.012,min(.036,(us[j+1]-us[j])*path.length*.45))
   needs[i].append((n,us[j],us[j+1],halo,base,scale_rows(n['attached_scale_rows'])))
  self.v2473_support_geometry=needs
 def source_state(self,frame):
  fronts={i:length_fraction(self.axes[i],frame)for i in self.plans}
  depths={i:depth_fraction(self.axes[i],frame)for i in self.plans}
  slug=self.v2472_slug
  def effective(i,u):
   front=fronts[i];v=min(front,u)
   if i==0 and front>1e-8:
    exponent=1+5*(1-smooth((frame-1)/90));relative=v/front;prior=relative**exponent
    if self.rho and frame<54:
     seat_limit=min(.975,max(self.axes[j].station for j in self.plans if self.axes[j].kind=='root')/front)
     basal_height=.024+.115*smooth((frame-1)/53)
     if relative<=seat_limit:local=basal_height*(relative/max(seat_limit,1e-8))**1.7
     else:local=basal_height+(1-basal_height)*smooth((relative-seat_limit)/(1-seat_limit))
     w=1-smooth((frame-1)/53);prior=prior*(1-w)+local*w
    v=front*prior
   return v+max(0,u-front)*.000018
  def raw_radii(i,u):
   # Real exposed radius includes exact old effective axis station used in
   # original source geometry. No change to already buried root or final body.
   a=self.axes[i];path=self.paths[i];front=fronts[i];depth=depths[i];ue=effective(i,u)
   r0=path.at(ue)[2]
   if u>front+1e-9:return min(r0*depth*.028,.00007),min(r0*depth*.028,.00007)
   old=prior_radius(a,path,u,frame,front,depth)
   if front<.999999:
    w=max(.008,min(.10,3*a.radii[0]/path.length));actual=r0*(depth*(.09+.91*smooth((front-u)/w)))
   else:actual=r0*depth
   desired=source_age_radius(a,path,u,frame,slug,front,depth)
   new=actual*(desired/old) if desired!=old else actual
   # At existing true leaf receptor nodes, physical cambial development
   # must meet the already-authorized .00060m first visible source clock.
   # The original finite petiole grows, so its genuine local base radius
   # sets an additional gradual target at the same actual node only.
   if frame<365 and a.kind!='root':
    for n,lo,hi,halo,base,rows in self.v2473_support_geometry.get(i,()):
     if frame<n['reach_frame']:continue
     ramp=smooth((frame-n['reach_frame'])/max(1,n['emergence_frame']-n['reach_frame']))
     sc=1. if frame>=n['full_frame']else sample_curve(rows,frame)
     target=max(.00060,base*max(0.,sc)*1.10)*ramp
     distance=(lo-u)*path.length if u<lo else (u-hi)*path.length if u>hi else 0.
     if distance>=halo:continue
     new=max(new,min(actual,target*(1.-smooth(distance/halo))))
   return actual,new
  # All new ring radii honor gradual exposed-source taper. A distal actual
  # radius imposes a proximal radial floor, capped by exact old source size,
  # never hiding tissue, weakening physical insertion or thickening an
  # original ring. This eliminates small reverse squeezes seen in V247.2.
  envelope={};collar_floors={};alpha=.52
  # Support parent's actual reached radius with the current real exposed
  # child first ring. V2473 leaf-receptor floors previously increased
  # certain child/parent ratios above the exact old source maximum.
  # Build bottom-up so every actual child final constrained radius is known
  # before its parent's own age-local field is finalized, using true original
  # collar footprint and a source ceiling (never enlarge an old radius).
  def collar_raw(i,u):
   old,new=raw_radii(i,u)
   if u>fronts[i]+1e-9:return old,new
   path=self.paths[i]
   for lo,hi,halo,target in collar_floors.get(i,()):
    distance=(lo-u)*path.length if u<lo else (u-hi)*path.length if u>hi else 0.
    if distance<halo:new=max(new,min(old,target*(1.-smooth(distance/halo))))
   return old,new
  def radii(i,u):
   m=envelope[i]
   if u in m:return m[u]
   old,new=collar_raw(i,u)
   if self.axes[i].kind=='root' or u>fronts[i]+1e-9 or frame>=365:return old,new
   strength=max((n/o**alpha for v,(o,n)in m.items()if u<v<=fronts[i]+1e-9),default=0.)
   new=min(old,max(new,min(old,old**alpha*strength)))
   return old,old if abs(old-new)<1e-15 else new
  for i in sorted(self.plans,reverse=True):
   a=self.axes[i];us=self.plans[i]['us'];path=self.paths[i]
   floor=[]
   if a.kind!='root' and frame<365:
    for h in self.plans[i]['holes']:
     aid=h['child'];ch=self.axes[aid]
     if ch.kind=='root' or frame<ch.birth or self.start[aid]>fronts[aid]+1e-9 or ch.station>fronts[i]+1e-9:continue
     # Current actual modest branch diameter is already computed from its
     # own biological lifetime and leaf receptor radius. A parent radius
     # floor of child/.58 (when the exact old source permits) maintains the
     # natural relative cambial strength. If old actual parent ratio was
     # already >.58, cap parent at exact prior source radius and the new
     # child never exceeds its own original size.
     cr0,cr=radii(aid,self.start[aid]);pr0,pr=raw_radii(i,ch.station)
     target=min(pr0,cr/.58)
     if target<=pr:continue
     halo=min(.10,max(.018,(h['hi']-h['lo'])*path.length*.45))
     floor.append((h['lo'],h['hi'],halo,target))
   collar_floors[i]=floor
   m={u:collar_raw(i,u)for u in us};strength=0.
   if a.kind!='root' and frame<365:
    for u in reversed(us):
     if u>fronts[i]+1e-9:continue
     o,n=m[u];n=min(o,max(n,min(o,o**alpha*strength)))
     if abs(o-n)<1e-15:n=o
     strength=max(strength,n/o**alpha);m[u]=(o,n)
   envelope[i]=m
  # Generate original actual source offsets and new radius-consistent offsets
  # in parallel, preserving earlier parent origin/centerline/staggered clock.
  old_offsets={0:(0.,0.,0.)};offsets={0:(0.,0.,0.)}
  for i in sorted(self.plans):
   if not i:continue
   a=self.axes[i];path=self.paths[i];par=a.parent;parent=self.axes[par]
   pc,pt,pr=self.paths[par].at(effective(par,a.station));base=path.at(0.)[0]
   _,ct,_=path.at(0.);radial=unit(sub(ct,mul(pt,dot(ct,pt))))
   if a.station<=fronts[par]:
    pr*=depths[par];before,after=radii(par,a.station);ratio=after/before
   else:pr*=.005*depths[par];ratio=1.
   inactive=1-smooth((frame-a.birth+1)/10) if a.kind!='root' else 0.
   former=add(add(pc,old_offsets[par]),mul(radial,pr*.90*inactive))
   current=add(add(pc,offsets[par]),mul(radial,pr*.90*inactive*ratio))
   old_offsets[i]=sub(former,base);offsets[i]=sub(current,base)
  return fronts,depths,effective,radii,old_offsets,offsets
 def all_axis_offsets(self,frame):
  """Correct absolute source centerline translation of actual native
  connected axes and original native minor descendants at body keys.
  Existing nonintegrated curve points remain unchanged relative to the
  actual moving parent's measured source origin when they emerge."""
  *unused,old,new=self.source_state(frame)
  # Old primary offset after body birth may already be small/nonzero in
  # V246; we explicitly model the true *new* parent translation for all
  # inherited minor curve and original organ roots. No new source graph.
  old_all={};new_all={}
  for a in self.axes:
   if a.id in new:old_all[a.id]=old[a.id];new_all[a.id]=new[a.id]
   else:
    old_all[a.id]=old_all[a.parent]
    new_all[a.id]=new_all[a.parent]
  return old_all,new_all
 def positions(self,frame):
  # The mature previous exact source stays byte-identical by definition.
  if frame>=365:return super().positions(frame)
  fronts,depths,effective,radii,old_offsets,offsets=self.source_state(frame);cache={}
  for i in sorted(self.plans):
   a=self.axes[i];path=self.paths[i];d=depths[i]
   for k,u in enumerate(self.plans[i]['us']):
    ue=effective(i,u);q,t,r=path.at(ue);q=add(q,offsets[i]);x,y,_=basis(t,self.ref[i])
    if a.kind=='root':q=add(q,(0.,0.,-(1-d)*self.cfg['base_radius']*.15*smooth(u/.23)))
    old,r=radii(i,u);cache[(i,k)]=(q,x,y,r)
  out=[]
  for i,k,j in self.descriptors:
   u=self.plans[i]['us'][k];theta=TAU*j/self.plans[i]['n'];q,x,y,r=cache[(i,k)]
   out.append(add(q,self.radial(i,u,theta,x,y,r)))
  return out
