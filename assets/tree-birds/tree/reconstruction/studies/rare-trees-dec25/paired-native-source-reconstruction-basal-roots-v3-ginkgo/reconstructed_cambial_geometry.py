"""Ginkgo V3 exact juvenile root radius correction from the V2 source.

A new low, physically grounded root socket, asymmetric root body and direct
collar continuation. Original canopy, organs, developmental clock and
source hierarchy remain. This does not restore any lost R10C/R11 native file.

Original species source supplies every axis, donor, birth, leaf/organ ID and clock.
This additive module rebuilds only the wood surface: non-overlapping parent sockets,
continuous welded collar topology, refined woody rings and embedded individual roots.
No native imports or external geometry.
"""
from dataclasses import replace
from math import sin,cos,pi,tau,exp,sqrt,atan2,ceil,floor,isfinite
from collections import defaultdict,Counter
import numpy as np
from botanical_geometry import Plant as OriginalPlant,sm,clamp

def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,s):return (a[0]*s,a[1]*s,a[2]*s)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def norm(a):
 l=sqrt(max(0.,dot(a,a)));return mul(a,1/l) if l>1e-11 else (0.,0.,1.)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def length(a):return sqrt(max(0.,dot(a,a)))
def scalar(a,b,t):return a+(b-a)*t
def angle_delta(a,b):return (a-b+pi)%tau-pi
def land_z(x,y):
 # Same stable, rooted ground sheet as the published portrait; no moving soil tricks.
 return .008*cos(.71*x+.48*y)-.008+.026*sin(.14*x)*sin(.12*y)-.016*(1-exp(-.22*(x*x+y*y)))
def default_direction(b):
 return norm((cos(b.angle),sin(b.angle),-.22 if b.order==-1 else b.rise))
def basis(b,d,prev=None):
 # Continuous projected/transported frame, no sudden vertical-threshold axis switch.
 ref=prev if prev is not None else ((1.,0.,0.) if b.order==0 else (-sin(b.angle),cos(b.angle),0.))
 q=sub(ref,mul(d,dot(ref,d)))
 if length(q)<1e-6:
  ref=(0.,1.,0.) if abs(d[1])<.8 else (1.,0.,0.);q=sub(ref,mul(d,dot(ref,d)))
 u=norm(q);return u,norm(cross(d,u))
def patch_perimeter(k,j,a,w):
 return ([(k,j+i) for i in range(w+1)]+[(k+i,j+w) for i in range(1,a+1)]+
         [(k+a,j+i) for i in range(w-1,-1,-1)]+[(k+i,j) for i in range(a-1,0,-1)])
def patch_cells(k,j,a,w,s):
 return {(z,x%s) for z in range(k,k+a) for x in range(j,j+w)}
def annulus(a,b):
 # Filled annular transition, matching the actual parent and child boundary vertex indices.
 # No overlapping caps, independent floating cone, or hidden CSG dependency.
 i=j=0;A=len(a);B=len(b);faces=[]
 while i<A or j<B:
  x=(i+1)*B if i<A else 10**12;y=(j+1)*A if j<B else 10**12
  p=a[i%A];q=b[j%B]
  if x==y:faces.append((p,a[(i+1)%A],b[(j+1)%B],q));i+=1;j+=1
  elif x<y:faces.append((p,a[(i+1)%A],q));i+=1
  else:faces.append((p,b[(j+1)%B],q));j+=1
 return faces

class CambialPlant:
 def __init__(self,c):
  self.c=c;self.source=OriginalPlant(c);self.is_g=c["kind"]=="ginkgo"
  self.baseline_axes=getattr(self.source,"baseline_axes",len(self.source.axes))
  # Increased physical resolution where zoom sees the change, old organ ring address
  # remapped by exact integer ring/side factors. Fine living tips retain original donors.
  self.axes=[];self.offset={};self.roff={};self.factors={};self.childs=defaultdict(list)
  vr=rr=0
  for b in self.source.axes:
   rf,sf={-1:(2,2),0:(2,3),1:(2,2),2:(2,2),3:(1,2)}.get(b.order,(1,1))
   q=replace(b,rings=(b.rings-1)*rf+1,sides=b.sides*sf)
   self.axes.append(q);self.offset[q.id]=vr;self.roff[q.id]=rr;self.factors[q.id]=(rf,sf)
   vr+=q.rings*q.sides;rr+=q.rings
   if q.parent>=0:self.childs[q.parent].append(q)
  self.ring_vertices=vr;self.nrings=rr
  self.sockets={};self.removed=defaultdict(set)
  self._allocate()
  # Stable parent-surface socket geometry uses one actual smooth continuation surface.
  # Two intermediate rings for large collars; very fine spurs use the tiny exact zipper.
  self.collar_offsets={};extra=vr
  for b in self.axes[1:]:
   loops=2 if b.order in (-1,1,2,3) else (1 if b.order==4 else 0)
   self.collar_offsets[b.id]=tuple(extra+i*b.sides for i in range(loops))
   extra+=loops*b.sides
  self.n_verts=extra
  # Precompute immutable radial profiles and indices. Only cambial age envelopes change.
  self._radial=[]
  self._setup_radial()
  # Collar orientation is pinned once using adult actual socket and tube directions.
  self._phase={}
  cc,ww,uu,vv=self._state(1.)
  for b in self.axes[1:]:
   p=self.axes[b.parent];k,j,a,w=self.sockets[b.id];s0=self._sample(p,k,j,1.,cc,ww,uu,vv)
   center=self._sample(p,k+a*.5,j+w*.5,1.,cc,ww,uu,vv)
   q=sub(s0,center);u=uu[b.id][0];v=vv[b.id][0]
   self._phase[b.id]=int(round(atan2(dot(q,v),dot(q,u))*b.sides/tau))%b.sides
  self.faces=[];self.face_role=[];self._topology()
  # Parent patch interiors that were replaced by collar lofts must not remain loose
  # mesh vertices. The old logical seat is mapped to the nearest surviving seat of
  # that *same axis* below; all stable organ IDs keep their earlier identity.
  self._all_vertices=self.n_verts
  used=np.zeros(self._all_vertices,dtype=np.bool_)
  for f in self.faces:used[list(f)]=True
  self._keep=np.flatnonzero(used);self._dense=np.full(self._all_vertices,-1,dtype=np.int32)
  self._dense[self._keep]=np.arange(len(self._keep),dtype=np.int32)
  self.faces=[tuple(int(self._dense[v]) for v in f) for f in self.faces];self.n_verts=len(self._keep)
  self._cached_age=None;self._cached_state=None
 def _allocate(self):
  base_c,base_r=self.source.centres(1.)
  for parent,children in self.childs.items():
   p=self.axes[parent];old=self.source.axes[parent];blocked=self.removed[parent]
   for b in sorted(children,key=lambda z:(z.order!=-1,-z.radius,z.id)):
    # Select anatomical station and circumferential side from the actual old parent
    # direction and outgoing child ray. Roots share low trunk cells, not a common tube.
    t=.018 if b.order==-1 else b.t
    kf=clamp(t)*(p.rings-1)
    if b.order==-1:kf=2.9+1.2*sin(b.phase)
    o=min(old.rings-2,max(0,int(t*(old.rings-1))))
    d=norm(sub(base_c[parent][o+1],base_c[parent][o]));u,v=basis(p,d)
    q=default_direction(b);jf=(atan2(dot(q,v),dot(q,u))%tau)*p.sides/tau
    rp=max(.0002,base_r[parent][o]);rc=min(b.radius,rp*.66)
    step=max(.001,length(sub(base_c[parent][o+1],base_c[parent][o]))/self.factors[parent][0])
    # Larger root/scaffold sockets consume an appropriately broad cambial patch;
    # smaller axes each get their own free surface cell. No overlapping face removals.
    desired_w=min(p.sides-1, max(1,ceil(2.5*rc/(tau*rp/p.sides))))
    desired_a=min(p.rings-1,max(1,ceil(2.2*rc/step)))
    if b.order==-1:desired_w=min(6,max(3,desired_w));desired_a=3
    if b.order>=4:desired_a=desired_w=1
    desired_w=min(desired_w,7);desired_a=min(desired_a,4)
    best=None
    # Greedy local rectangles ranked by actual axial/angular distance; if larger
    # rectangle intersects an earlier socket, a physically narrower patch is chosen.
    for sa in range(desired_a,0,-1):
     for sw in range(desired_w,0,-1):
      for z in range(max(0,round(kf-sa*.5)-4),min(p.rings-sa,round(kf-sa*.5)+5)):
       for x in range(round(jf-sw*.5)-4,round(jf-sw*.5)+5):
        jj=x%p.sides;cells=patch_cells(z,jj,sa,sw,p.sides)
        if cells&blocked:continue
        ad=abs(z+sa*.5-kf);aa=abs(((jj+sw*.5-jf+p.sides*.5)%p.sides)-p.sides*.5)
        penalty=.19*(desired_a-sa)+.22*(desired_w-sw)
        score=ad*.88+aa*.74+penalty
        if best is None or score<best[0]:best=(score,z,jj,sa,sw,cells)
    if best is None:
     for z in range(p.rings-1):
      for jj in range(p.sides):
       if (z,jj) in blocked:continue
       score=abs(z+.5-kf)*.88+abs(((jj+.5-jf+p.sides*.5)%p.sides)-p.sides*.5)*.74+2.
       if best is None or score<best[0]:best=(score,z,jj,1,1,{(z,jj)})
    if best is None:raise RuntimeError("No distinct physical socket for existing branch "+str(b.id))
    _,k,j,a,w,cells=best;blocked.update(cells);self.sockets[b.id]=(k,j,a,w)
  # Keep every original nonroot socket exactly. The old basal root openings
  # were allowed to reach ring 5 (>0.5 m in the adult); this produced tall
  # lateral poles rather than ground-seated woody roots. Replace just seven
  # physical openings, with one shared connected manifold surface afterwards.
  root_axes=[b for b in self.axes if b.order==-1]
  p=self.axes[0]; blocked=self.removed[0]
  old_sockets={b.id:self.sockets[b.id] for b in root_axes}
  for b in root_axes:
   k,j,a,w=old_sockets[b.id];blocked.difference_update(patch_cells(k,j,a,w,p.sides))
  allocated=[]
  for b in sorted(root_axes,key=lambda x:(-x.radius,x.id)):
   k0,j0,a0,w0=old_sockets[b.id];target=(j0+w0*.5)%p.sides
   # The earlier trunk has nonuniform physical ring spacing. Ring 3 is
   # ~0.15–0.19 m above mature grade. Each aperture starts at or below grade,
   # not high on the shaft. Width follows the measured individual real root.
   width=4 if b.radius>=.114 else 3
   ka=[(0,3),(1,2)] if b.radius>=.135 else [(1,2),(0,2),(0,3)]
   # Exact V1 stock contact witness: root7 radius .1483m was seated at
   # k=0,a=3; its lower collar 4823 intersected original bottom cap 3333.
   # Preserve its real upper aperture ring and actual radial orientation.
   if self.is_g and b.id==7:ka=[(1,2)]
   best=None
   for k,a in ka:
    for w in (width,max(2,width-1)):
     for j in range(p.sides):
      cells=patch_cells(k,j,a,w,p.sides)
      if cells & blocked:continue
      center=(j+w*.5)%p.sides
      angle=abs(((center-target+p.sides*.5)%p.sides)-p.sides*.5)
      # Prefer one spare circumferential column between living root collars.
      near=sum(1 for z,x in cells if (z,(x-1)%p.sides) in blocked or (z,(x+1)%p.sides) in blocked)
      score=1.2*angle+.3*near+.26*(width-w)+.15*ka.index((k,a))
      candidate=(score,k,j,a,w)
      if best is None or candidate<best:best=candidate
   if best is None:raise RuntimeError("no physically distinct low root socket")
   _,k,j,a,w=best;cells=patch_cells(k,j,a,w,p.sides)
   if cells&blocked:raise RuntimeError("new root socket overlaps")
   blocked.update(cells);self.sockets[b.id]=(k,j,a,w);allocated.append(b.id)
  if len(allocated)!=7:raise RuntimeError("all seven original roots re-seated")
  self.original_root_sockets=old_sockets
 def _setup_radial(self):
  ri=[];cs=[];sn=[];am=[]
  for b in self.axes:
   local=[]
   for k in range(b.rings):
    x=k/(b.rings-1);s=[]
    for j in range(b.sides):
     t=tau*j/b.sides
     # Low-frequency changing ring eccentricity, then genuine long longitudinal ridges.
     # Sweetgum has narrow raised fissure lips/cork ribs; ginkgo broader irregular plates.
     if b.order==0:
      broad=.053*cos(3*t+b.phase+.9*x)+.026*sin(5*t-1.2*x+b.phase)
      furrow=(.020*cos(8*t+.8*sin(7*x)+b.phase)+.010*cos(13*t-.7*x)) if self.is_g else (.029*cos(11*t+.8*sin(7*x)+b.phase)+.013*cos(17*t-.8*x))
      zrel=x if x>.14 else .14*(x/.14)**1.58
      # Remove the overwide annular skirt. Local low cambial ridges are
      # aligned to individual woody roots, never a repeated uniform ring.
      root_children=[q for q in self.childs[b.id] if q.order==-1]
      old_lobes=sum((.13+.16*clamp((q.radius-.08)/.08))*exp(-(angle_delta(t,q.angle)/.50)**2) for q in root_children)
      new_lobes=sum((.070+.067*clamp((q.radius-.08)/.08))*exp(-(angle_delta(t,q.angle)/(.31+.05*sin(q.phase)))**2) for q in root_children)
      root_scope=1.-sm(.045,.11,x)
      lobes=scalar(old_lobes,new_lobes,root_scope)
      flare=lobes*exp(-zrel*43)
      m=broad+furrow+flare
     elif b.order==-1:
      m=.046*cos(3*t+b.phase+.7*x)+.028*sin(5*t+2*x)
     else:
      m=(.033*cos(3*t+b.phase+1.3*x)+.014*sin(5*t+2*x))*max(.40,1-.55*x)
      if b.cork:
       m+=b.cork*(max(0.,cos(2*t+b.phase))**8+.46*max(0.,cos(3*t+b.phase+.7))**12)*sin(pi*x)**1.3
      if b.order in (1,2,3):
       m+=.026*cos(7*t+b.phase+.8*sin(5*x))
     # Root cross-section is an uneven thick woody ellipse, not a tall
     # exposed conical fin. Underlying branch/root transport frame is intact.
     cx=cos(t);sy=sin(t)*(.71+.24*x if b.order==-1 else 1.)
     s.append((cx,sy,m));ri.append(self.roff[b.id]+k);cs.append(cx);sn.append(sy);am.append(m)
    local.append(s)
   self._radial.append(local)
  self._idx=np.asarray(ri,dtype=np.int32);self._cos=np.asarray(cs,dtype=np.float32);self._sin=np.asarray(sn,dtype=np.float32);self._mod=np.asarray(am,dtype=np.float32)
 def _frame(self,b,points):
  uu=[];vv=[];prev=None
  for k in range(len(points)):
   dr=sub(points[min(k+1,len(points)-1)],points[max(k-1,0)])
   d=norm(dr) if length(dr)>1e-9 else ((0.,0.,1.) if b.order==0 else default_direction(b))
   u,v=basis(b,d,prev);uu.append(u);vv.append(v);prev=u
  return uu,vv
 def _vertex(self,b,k,j,age,cc,ww,uu,vv):
  c=cc[b.id][k];rx,ry,mod=self._radial[b.id][k][j%b.sides]
  flex=sm(.07,.82,age);r=ww[b.id][k]*(1.+mod*flex)
  return add(c,add(mul(uu[b.id][k],r*rx),mul(vv[b.id][k],r*ry)))
 def _sample(self,b,kf,jf,age,cc,ww,uu,vv):
  k=max(0,min(b.rings-2,int(kf)));u=clamp(kf-k)
  j=floor(jf);v=jf-j
  a=mix(self._vertex(b,k,j,age,cc,ww,uu,vv),self._vertex(b,k,j+1,age,cc,ww,uu,vv),v)
  z=mix(self._vertex(b,k+1,j,age,cc,ww,uu,vv),self._vertex(b,k+1,j+1,age,cc,ww,uu,vv),v)
  return mix(a,z,u)
 def _state(self,age):
  cc=[];ww=[];uu=[];vv=[];h=scalar(self.c["early_height"],self.c["height"],sm(0.,1.,age)**1.19)
  for b in self.axes:
   ls=[];rs=[]
   if b.order==0:
    lean=self.c["lean"]*sm(.10,1.,age);r0=scalar(.0085,self.c["base_radius"],sm(.02,1,age)**1.29)
    depth=.005+.08*sm(.04,.89,age);mature=sm(.1,.85,age)
    for k in range(b.rings):
     x=k/(b.rings-1);u=x if x>.14 else .14*(x/.14)**1.58
     # Irregular growth line is fixed in plant space; it never resets with a season.
     ls.append((lean*(.8*u**1.8+.29*sin(2.5*u))*sm(0,.2,u)+.036*mature*sin(8*u+b.phase)*sin(pi*u),
                lean*.57*sin(3.25*u)*u+.026*mature*sin(10*u)*sin(pi*u),h*u-depth*(1-sm(0,.055,u))))
     rr=r0*max(.010,(1-u)**(1.04 if self.is_g else 1.14))
     old_flare=.40 if self.is_g else .51
     local_scope=1.-sm(.025,.080,u)
     gentle_flare=.23 if self.is_g else .27
     rr*=1.+scalar(old_flare,gentle_flare,local_scope)*exp(-u*43)*mature
     rr*=1.+mature*(.033*sin(8*u+b.phase)+.022*cos(16*u+.7))
     # Mild cambial swell at stronger permanent scaffold origins.
     swell=sum(min(.035,q.radius/max(.001,r0)*.040)*exp(-((u-q.t)/.030)**2)
               for q in self.childs[b.id] if q.order==1)
     rr*=1.+swell*mature
     rs.append(rr)
   else:
    p=self.axes[b.parent];k,j,a,w=self.sockets[b.id];kf=k+a*.5;jf=j+w*.5
    sock=self._sample(p,kf,jf,age,cc,ww,uu,vv);z=min(p.rings-2,int(kf));f=kf-z
    pc=mix(cc[p.id][z],cc[p.id][z+1],f);pr=scalar(ww[p.id][z],ww[p.id][z+1],f)
    out=norm(sub(sock,pc)) if length(sub(sock,pc))>1e-8 else default_direction(b)
    live=sm(b.start,b.full,age)
    if p.order>0:live*=sm(p.start,min(p.full,p.start+.085),age)
    reach=live**.83*(.83+.17*sm(.34,1.,age) if b.order>=1 else 1.)
    # Branch diameter follows actual parent cambium, not a constant ornamental rod.
    r0=min(b.radius*live**.73,pr*(.69 if b.order in (-1,1) else .63))
    L=b.l*reach;direction=default_direction(b)
    # Lean outward through actual selected socket before transitioning into original
    # phyllotactic scaffold direction, so an oblique branch cannot begin inside parent.
    tilt=norm(add(mul(out,.66),mul(direction,.65)))
    push=min(1.12*r0,.22*L)
    if b.order in (2,3):
     # The actual oblique younger fork must clear the local outward cambial plane.
     # Its terminal neck is moved only along its naturally outgoing shoulder tangent.
     # The bound avoids extruding a long collar on an extremely short real twig.
     push=min(1.36*r0/max(.46,dot(tilt,out)),.42*L)
    edge=add(sock,mul(tilt,push))
    if b.order==-1:
     # Keep old birth and full-growth dates. Root collar sinks into the real
     # existing terrain before its lateral wood expands, not afterwards.
     # The lower collar remains embedded even before the full mature taper.
     terrain=land_z(edge[0],edge[1])
     attach_grade=terrain+.33*r0
     settle=sm(.04,.26,age)*sm(b.start,min(b.full,b.start+.22),age)
     edge=(edge[0],edge[1],scalar(edge[2],min(edge[2],attach_grade),settle))
    for q in range(b.rings):
     x=q/(b.rings-1);az=b.angle+b.drift*x+.045*sin(b.phase+6*x)*x
     dd=x*L;dx=cos(az)*dd*(.92+.08*sin(pi*x));dy=sin(az)*dd
     if b.order==-1:
      px=edge[0]+dx;py=edge[1]+dy
      old_z=scalar(edge[2],land_z(px,py)-(.09+.10*sm(.15,.75,age))*reach,sm(.03,.91,x))+.047*reach*sin(pi*x)*(1-x)
      # Gradual radial taper and species-independent physical grade crossing.
      # The irregular individual root curves and source lengths remain; only
      # the anatomically impossible airborne portion is seated earlier.
      terrain=land_z(px,py)
      shoulder=land_z(edge[0],edge[1])
      h=edge[2]-shoulder
      burial=(.09+.10*sm(.15,.75,age))*reach
      curve=sm(0.,1.,x)**(.78+.10*sin(b.phase))
      new_z=terrain+scalar(h,-burial,curve)
      dz=scalar(old_z,new_z,sm(.12,.52,age))
      point=(px,py,dz)
      rr=r0*max(.025,(1-x)**(1.12+.12*sin(b.phase)))*(1+.10*sin(pi*x))
      # Root7 has a later established source birth and smaller initial
      # radial cambium than neighboring root1; the old parent cap forced
      # their young radii to be equal and their collars intersected.
      # The continuous delay reaches exactly 1 before the adult body.
      # Root centreline/seat stays immutable; no pop, removal, or cap trick.
      if self.is_g and b.id==7:rr*=.68+.32*sm(.20,.34,age)
     else:
      dz=dd*(b.rise-.26*x)+L*.14*x*x
      if not self.is_g:dz+=.13*dd*x*x*(1. if b.order>1 else .65)
      curved=(dx,dy,dz)
      # Brief outward anatomical shoulder curvature with vanishing distal displacement.
      collar=mul(sub(tilt,direction),L*.19*x*exp(-x*6.))
      point=add(edge,add(curved,collar));rr=r0*max(.012,(1-x)**(1.10+.20*sin(b.phase)))
      rr*=1.+.105*exp(-x*8.)+.023*sin(7*x+b.phase)*sin(pi*x)
     ls.append(point);rs.append(rr)
   ub,vb=self._frame(b,ls);cc.append(ls);ww.append(rs);uu.append(ub);vv.append(vb)
  return cc,ww,uu,vv
 def _topology(self):
  def emit(f,m):
   if len(f)<3 or len(set(f))!=len(f):raise RuntimeError("topological degeneracy")
   self.faces.append(f);self.face_role.append(m)
  role=lambda b: 0 if b.order in (-1,0) else (1 if b.order in (1,2) else (3 if self.is_g and b.order==5 else 2))
  for b in self.axes:
   o=self.offset[b.id];s=b.sides;mask=self.removed[b.id]
   for k in range(b.rings-1):
    for j in range(s):
     if (k,j) not in mask:emit((o+k*s+j,o+k*s+(j+1)%s,o+(k+1)*s+(j+1)%s,o+(k+1)*s+j),role(b))
   emit(tuple(o+(b.rings-1)*s+j for j in range(s)),role(b))
   if b.order==0:emit(tuple(o+j for j in reversed(range(s))),0)
   else:
    p=self.axes[b.parent];k,j,a,w=self.sockets[b.id];per=patch_perimeter(k,j,a,w)
    prev=[self.offset[p.id]+z*p.sides+x%p.sides for z,x in per]
    loops=self.collar_offsets[b.id]
    for ix,lo in enumerate(loops):
     nxt=[lo+i for i in range(s)]
     for f in annulus(prev,nxt):emit(f,role(p) if ix==0 else role(b))
     prev=nxt
    ring=[o+(self._phase[b.id]+i)%s for i in range(s)]
    for f in annulus(prev,ring):emit(f,role(b) if loops else role(p))
 def centres(self,age):
  if self._cached_age==age and self._cached_state is not None:return self._cached_state[0],self._cached_state[1]
  s=self._state(age);self._cached_age=age;self._cached_state=s
  return s[0],s[1]
 def wood(self,age):
  if self._cached_age==age and self._cached_state is not None:cc,ww,uu,vv=self._cached_state
  else:cc,ww,uu,vv=self._state(age);self._cached_age=age;self._cached_state=(cc,ww,uu,vv)
  centers=np.asarray([q for r in cc for q in r],dtype=np.float32);radii=np.asarray([q for r in ww for q in r],dtype=np.float32)
  U=np.asarray([q for r in uu for q in r],dtype=np.float32);V=np.asarray([q for r in vv for q in r],dtype=np.float32)
  ids=self._idx;r=radii[ids]*(1.+self._mod*sm(.07,.82,age));xyz=np.empty((self._all_vertices,3),dtype=np.float32)
  xyz[:self.ring_vertices]=centers[ids]+U[ids]*(r*self._cos)[:,None]+V[ids]*(r*self._sin)[:,None]
  for b in self.axes[1:]:
   loops=self.collar_offsets[b.id]
   if not loops:continue
   p=self.axes[b.parent];k,j,a,w=self.sockets[b.id];per=patch_perimeter(k,j,a,w);size=len(per)
   center_k=k+a*.5;center_j=j+w*.5;live=sm(b.start,b.full,age);s=b.sides
   for t in range(s):
    q=t*size/s;i=int(q);f=q-i
    z,jj=per[i];zz,j1=per[(i+1)%size]
    if i==size-1:j1=per[0][1]
    fz=scalar(z,zz,f);fj=scalar(jj,j1,f)
    # The foot ring is an inset on the actual parent surface; the collar then rises
    # asymmetrically into the child's real first radial cross section.
    # A root collar starts from its true parent aperture perimeter, not
    # from an inset that pulls the first collar beneath the parent surface.
    inset=.55+.22*live if b.order!=-1 else 1.
    site=self._sample(p,scalar(center_k,fz,inset),scalar(center_j,fj,inset),age,cc,ww,uu,vv)
    end=xyz[self.offset[b.id]+(self._phase[b.id]+t)%s]
    for ix,lo in enumerate(loops):
     u=(ix+1)/(len(loops)+1);blend=u if len(loops)==1 else (.16 if ix==0 else .64)
     if b.order==-1:
      blend=(.30 if ix==0 else .71)
     xyz[lo+t]=np.asarray(site,dtype=np.float32)*(1-blend)+end*blend
  return xyz[self._keep]
 def organs(self):
  leaves,rep=self.source.organs()
  def remap(x):
   old=self.source.axes[x["branch"]];ot=self.source.offset[old.id];rings,sides=self.factors[old.id]
   r,j=divmod(x["host"]-ot,old.sides);q=self.axes[old.id]
   rk=r*rings;sj=j*sides;start=self.offset[q.id];addr=start+rk*q.sides+sj
   if self._dense[addr]<0:
    # Rare old station lay in a replaced hole interior. Preserve axis and organ
    # identity, move just to the nearest exact surviving cambial rim vertex.
    choices=((abs(k-rk)+min((v-sj)%q.sides,(sj-v)%q.sides)*.65,k,v)
             for k in range(q.rings) for v in range(q.sides) if self._dense[start+k*q.sides+v]>=0)
    _,k,v=min(choices);addr=start+k*q.sides+v
   y=dict(x);y["host"]=int(self._dense[addr])
   if not 0<=y["host"]<self.n_verts:raise RuntimeError("invalid stable organ surface address")
   return y
  return [remap(x) for x in leaves],[remap(x) for x in rep]
 def witness(self):
  return {"axes":len(self.axes),"welded_parent_sockets":len(self.sockets),"original_axis_count":len(self.source.axes),
   "ring_vertices":self.ring_vertices,"collar_vertices":self._all_vertices-self.ring_vertices,"removed_loose_ring_vertices":self._all_vertices-self.n_verts,"total_wood_vertices":self.n_verts,
   "faces":len(self.faces),"removed_parent_cells":sum(map(len,self.removed.values())),"root_axes":len([q for q in self.axes if q.order==-1]),
   "trunk_rings":self.axes[0].rings,"trunk_sides":self.axes[0].sides,"stable_organ_indices_preserved":True,
   "new_root_source_scope":"Seven low original-root apertures, reduced basal skirt, individual embedded tapered bodies and direct collar loft; not historic R10C/R11 restoration",
   "old_root_sockets":self.original_root_sockets,"new_root_sockets":{b.id:self.sockets[b.id] for b in self.axes if b.order==-1}}
