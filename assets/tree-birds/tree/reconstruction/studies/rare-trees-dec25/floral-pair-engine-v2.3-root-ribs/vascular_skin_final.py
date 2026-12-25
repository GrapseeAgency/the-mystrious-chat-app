"""Metric cambial envelope, one welded trunk/root/scaffold surface.
Independent tubes are not hidden under decorative balls or toroidal collars.
A hole is made in the parent skin and its oriented boundary is stitched to the
child collar ring. Child tissue, parent tissue and buttresses share edge topology.
The native author uses this editable topology and time-sampled vertex positions.
"""
import math,collections
from plant_graph import ArcPath,add,sub,mul,norm,unit,dot,cross,smooth,length_fraction,depth_fraction
TAU=math.tau

def basis(t,ref):
 t=unit(t);u=sub(ref,mul(t,dot(ref,t)))
 if norm(u)<.05:u=cross((0,1,0),t)
 x=unit(u);y=unit(cross(t,x));return x,y,t

def angle_frame(path,u,ref,v):
 _,t,_=path.at(u);x,y,_=basis(t,ref);return math.atan2(dot(v,y),dot(v,x))%TAU

def core_candidate(a):return a.kind in ('trunk','root') or (a.kind=='wood' and 1<=a.order<=2)

def choose_ref(path):
 _,t,_=path.at(0.);return (1.,0.,0.) if abs(t[2])>.78 else (0.,0.,1.)

def wrap(x):return (x+math.pi)%TAU-math.pi

class Skin:
 def __init__(self,cfg,axes,slug):
  self.cfg=cfg;self.axes=axes;self.rho=slug.startswith('rhodo');self.paths={a.id:ArcPath(a.points,a.radii) for a in axes};self.ref={i:choose_ref(p) for i,p in self.paths.items()};self.children=collections.defaultdict(list)
  for a in axes:
   if a.parent>=0 and core_candidate(a):self.children[a.parent].append(a.id)
  self.plans={};self.start={0:0.};self.holes={};self.faces=[];self.face_axis=[];self.descriptors=[];self.rings={};self.skipped=[]
  self.plan_axis(0)
  self.rootangles=[(angle_frame(self.paths[0],self.axes[i].station,self.ref[0],self.paths[i].at(0)[1]),self.axes[i].radii[0]/self.cfg['base_radius'],self.paths[i].length/self.cfg['base_radius']) for i in sorted(self.start) if self.axes[i].kind=='root']
  for i in sorted(self.plans):self.make_rings(i)
  for i in sorted(self.plans):self.make_side_faces(i)
  for i in sorted(self.holes):self.stitch(i)
  self.compact();self.proof=self.topology_proof()
 def ring_resolution(self,a):return 48 if a.kind=='trunk' else 16 if a.kind=='root' else 24 if a.order==1 else 16
 def plan_axis(self,i):
  a=self.axes[i];path=self.paths[i];n=self.ring_resolution(a);start=self.start[i]
  eligible=sorted(self.children[i],key=lambda j:(self.axes[j].station,j));holes=[]
  for id_ in eligible:
   child=self.axes[id_];cp=self.paths[id_];u=child.station;_,pt,pr=path.at(u);_,ct,cr=cp.at(0.)
   if not start+1e-5<u<1-1e-5:self.skipped.append(id_);continue
   sine=math.sqrt(max(.03,1-dot(pt,ct)**2));half=min(.10,max(.00065,cr*1.24/(path.length*max(.38,sine))))
   # Longitudinal seat collars can spread farther on the underside of shallow
   # forks. Keep neighboring non-root patches separated at their midpoint.
   if child.kind!='root':
    others=[abs(u-self.axes[j].station) for j in eligible if j!=id_ and self.axes[j].kind!='root']
    if others:half=min(half,min(others)*.40)
   lo=max(start+1e-5,u-half);hi=min(1-1e-5,u+half*1.12)
   if hi-lo<.00015:self.skipped.append(id_);continue
   angle=angle_frame(path,u,self.ref[i],ct);center=int(round(angle*n/TAU))%n
   angular=max(1,min(n//7,math.ceil((math.asin(min(.85,cr/max(pr,.000001)))*1.10)*n/TAU)))
   if child.kind=='root':angular=min(2,angular)
   # Reserve nonoverlapping rectangular surface patches. Different near-grade
   # roots may share longitudinal height but never angular boundary vertices.
   selected=None
   for w in range(angular,0,-1):
    cols={(center-w+k)%n for k in range(2*w)};edgecols=cols|{(center+w)%n,(center-w-1)%n}
    if all(hi<h['lo']-1e-7 or lo>h['hi']+1e-7 or not edgecols.intersection(h['edgecols']) for h in holes):
     selected=dict(child=id_,lo=lo,hi=hi,j0=(center-w)%n,w=2*w,cols=cols,edgecols=edgecols);break
   if selected is None:self.skipped.append(id_);continue
   holes.append(selected)
   # First exposed ring: parent surface intersection + short collar throat.
   emerge=max(.016,min(.32,(pr*.78+cr*.58)/(cp.length*max(.40,sine))))
   descendant=[self.axes[j].station for j in self.children[id_] if self.axes[j].station>0]
   if descendant:emerge=min(emerge,min(descendant)*.58)
   self.start[id_]=emerge;self.holes[id_]=(i,selected)
  # Add measured collar endpoints plus adaptive axial subdivisions; distinct
  # rings around basal root junctions are more detailed than thin supports.
  count=28 if a.kind=='trunk' else 15 if a.kind=='root' else 13 if a.order==1 else 9
  us=[start+(1-start)*k/count for k in range(count+1)]
  us.extend((start+min((1-start)*.13,.042),start+min((1-start)*.27,.085)))
  if a.kind=='trunk':us.extend((.002,.006,.012,.018,.025,.04,.06,.085,.11))
  for h in holes:us.extend((h['lo'],h['hi']))
  us=sorted({round(u,10) for u in us if start-1e-9<=u<=1.+1e-9});self.plans[i]=dict(us=us,n=n,holes=holes)
  for h in holes:
   h['r0']=us.index(round(h['lo'],10));h['r1']=us.index(round(h['hi'],10));self.plan_axis(h['child'])
 def make_rings(self,i):
  p=self.plans[i];rows=[]
  for k,u in enumerate(p['us']):
   row=[]
   for j in range(p['n']):
    row.append(len(self.descriptors));self.descriptors.append((i,k,j))
   rows.append(row)
  self.rings[i]=rows
 def face(self,f,i):
  assert len(set(f))==len(f) and len(f)>=3;self.faces.append(tuple(f));self.face_axis.append(i)
 def make_side_faces(self,i):
  p=self.plans[i];rows=self.rings[i];n=p['n'];omit={(k,j) for h in p['holes'] for k in range(h['r0'],h['r1']) for j in h['cols']}
  for k,(r,s) in enumerate(zip(rows,rows[1:])):
   for j in range(n):
    if (k,j) in omit:continue
    nj=(j+1)%n;self.face((r[j],r[nj],s[nj],s[j]),i)
  if i==0:self.face(tuple(reversed(rows[0])),i)
  self.face(rows[-1],i)
 def hole_boundary(self,parent,h):
  rows=self.rings[parent];n=self.plans[parent]['n'];r0=h['r0'];r1=h['r1'];j0=h['j0'];w=h['w'];j1=(j0+w)%n
  # Orientation is exactly the omitted parent patch's outward boundary.
  return ([rows[r0][(j0+k)%n] for k in range(w+1)]+[rows[k][j1] for k in range(r0+1,r1+1)]+[rows[r1][(j0+k)%n] for k in range(w-1,-1,-1)]+[rows[k][j0] for k in range(r1-1,r0,-1)])
 def adult_point(self,descriptor):
  i,k,j=descriptor;a=self.axes[i];p=self.plans[i];u=p['us'][k];theta=TAU*j/p['n'];center,t,r=self.paths[i].at(u);x,y,_=basis(t,self.ref[i]);return add(center,self.radial(i,u,theta,x,y,r))
 def radial(self,i,u,theta,x,y,r):
  a=self.axes[i];phase=(a.id*2.399963)%(TAU);wr=(.017 if self.rho else .010)*math.sin(theta*7+phase+u*12)+.028*math.cos(theta*2+phase)
  # Butt swells are keyed to the actual seven/six root directions rather than
  # a uniform symmetrical ring. Both decay naturally a few trunk radii upward.
  if a.kind=='trunk':
   # A broad root-aligned asymmetrical collar, not separate ridged cones.
   # Relief strength follows each actual root's radius and length; its angular
   # shoulder and trunkward decay merge into a natural low butt flare.
   # Actual structural root dominance drives local compression wood: only
   # two or three larger ribs have a broad pronounced rising trunk shoulder;
   # small embedded roots have subdued attachment, not six equal feet.
   zheight=u*self.paths[i].length/self.cfg['base_radius'];lobe=0.
   for phi,radius,length in self.rootangles:
    prominence=max(0.,min(1.,(radius-.16)/(.24 if self.rho else .23)))**1.5
    amplitude=.018+(.19 if self.rho else .165)*prominence
    sigma=.34+.22*prominence;rise=1.25+1.55*prominence
    lobe+=amplitude*math.exp(-(wrap(theta-phi)/sigma)**2)*math.exp(-zheight/rise)
   wr+=lobe+.025*math.exp(-zheight/2.5)*math.cos(theta-.48)+.015*math.exp(-zheight/1.5)*math.cos(theta*3+.6*math.sin(theta+phase))
  if a.kind=='root':
   # Vertically low, horizontally broad structural roots. Cross-section
   # flattening and asymmetric shoulder taper into the actual buried path.
   dominance=max(0.,min(1.,(a.radii[0]/self.cfg['base_radius']-.16)/.24))
   vf=(.58 if self.rho else .49)-.15*smooth((u-.20)/.46)+.035*dominance
   hf=1.02+.17*dominance*(1-smooth((u-.20)/.50))+.045*math.sin(phase+3*u)
   v=add(mul(x,math.cos(theta)*vf),mul(y,math.sin(theta)*hf))
   wr+=.028*math.sin(theta*3+phase)*math.exp(-u*4)
  else:v=add(mul(x,math.cos(theta)),mul(y,math.sin(theta)))
  if a.parent>=0:
   _,parent_t,_=self.paths[a.parent].at(a.station)
   # Underside collar overlaps the stem, with a gentler upper bark ridge.
   # It decays away from the actual opening; no extra disconnected decorative mesh.
   fade=math.exp(-max(0,u-self.start[i])*self.paths[i].length/max(.002,3*a.radii[0]))
   # Gentle branch-ridge relief follows the actual lower collar, asymmetric
   # along cambial tissue; it is not a disconnected torus or spike.
   ridge=max(0,-dot(unit(v),parent_t))
   if a.kind=='root':wr+=fade*(.025+.075*ridge+.013*math.sin(theta+phase))
   else:wr+=fade*(.070+.125*ridge+.024*math.cos(2*theta+phase)*ridge)
  return mul(v,r*(1+wr))
 def stitch(self,i):
  parent,h=self.holes[i];p=self.hole_boundary(parent,h);child=self.rings[i][0];m=len(p);n=len(child)
  c0=self.paths[i].at(self.start[i])[0];target=self.adult_point(self.descriptors[p[0]]);direction=unit(sub(target,c0))
  shift=max(range(n),key=lambda k:dot(unit(sub(self.adult_point(self.descriptors[child[k]]),c0)),direction))
  q=child[shift:]+child[:shift];j=k=0
  # Oriented zipper stitches a measured parent opening to the exposed child
  # loop even when the two loop resolutions differ. No coincident caps remain.
  while j<m or k<n:
   p0=p[j%m];q0=q[k%n];jn=(j+1)*n;kn=(k+1)*m
   if j<m and k<n and jn==kn:self.face((p0,p[(j+1)%m],q[(k+1)%n],q0),i);j+=1;k+=1
   elif j<m and (k==n or jn<kn):self.face((p0,p[(j+1)%m],q0),i);j+=1
   else:self.face((p0,q[(k+1)%n],q0),i);k+=1
 def compact(self):
  used=sorted({v for f in self.faces for v in f});m={old:new for new,old in enumerate(used)};self.descriptors=[self.descriptors[i] for i in used];self.faces=[tuple(m[v] for v in f) for f in self.faces]
 def topology_proof(self):
  edge=collections.Counter();direct=collections.Counter();adj=collections.defaultdict(set)
  for f in self.faces:
   for a,b in zip(f,f[1:]+f[:1]):
    edge[tuple(sorted((a,b)))]+=1;direct[(a,b)]+=1;adj[a].add(b);adj[b].add(a)
  assert all(c==2 for c in edge.values()),'nonmanifold skin edge'
  assert all(direct[(a,b)]==direct[(b,a)]==1 for a,b in edge),'orientation break'
  seen={0};todo=[0]
  while todo:
   q=todo.pop()
   for w in adj[q]-seen:seen.add(w);todo.append(w)
  assert len(seen)==len(self.descriptors),'disconnected wood tissue'
  assert len(self.descriptors)-len(edge)+len(self.faces)==2,'unexpected closed branched genus'
  roots=sum(self.axes[i].kind=='root' for i in self.plans);assert roots==sum(a.kind=='root' for a in self.axes)
  return dict(integrated_axes=len(self.plans),welded_child_junctions=len(self.holes),integrated_roots=roots,integrated_primary=sum(self.axes[i].order==1 for i in self.plans),integrated_secondary=sum(self.axes[i].order==2 for i in self.plans),leafy_twig_axes_remaining=len(self.axes)-len(self.plans),fallback_overlapping_collars=len(self.skipped),vertices=len(self.descriptors),faces=len(self.faces),manifold_edge_count=len(edge),boundary_edges=0,orientation_errors=0,connected_components=1,euler_characteristic=2)
 def positions(self,frame):
  """The same welded surface develops through time, no disconnected meshes or
  whole-object scale. Not a physics solver: biological interpolation in metres.
  Unborn future tissue is compacted to an advancing frontier rather than
  extending as adult wood; a continuous child base stays seated on its parent.
  """
  fronts={i:length_fraction(self.axes[i],frame) for i in self.plans};depth={i:depth_fraction(self.axes[i],frame) for i in self.plans};offsets={0:(0.,0.,0.)};cache={}
  def effective(i,u):
   front=fronts[i]
   v=min(front,u)
   if i==0 and front>1e-8:
    # The adult root collar is already flared in the static metric atlas.
    # At seedling age parcel its height much nearer soil (initial trunk tissue
    # length still exact). The map converges to the adult measured arc before
    # the first lasting scaffold develops; no detached high seedling roots.
    exponent=1+5*(1-smooth((frame-1)/90))
    relative=v/front;prior=relative**exponent
    # Rhododendron's slightly taller adult root collars fall near the early
    # seedling apex in the adult arc atlas. Parcel only that basal mapped
    # region into the young groundward cambium; retain exact advancing tip.
    # Blend back completely before f54; no adult geometry/organ clocks change.
    if self.rho and frame<54:
     seat_limit=min(.975,max(self.axes[j].station for j in self.plans if self.axes[j].kind=='root')/front)
     basal_height=.024+.115*smooth((frame-1)/53)
     if relative<=seat_limit:local=basal_height*(relative/max(seat_limit,1e-8))**1.7
     else:local=basal_height+(1-basal_height)*smooth((relative-seat_limit)/(1-seat_limit))
     w=1-smooth((frame-1)/53);prior=prior*(1-w)+local*w
    v=front*prior
   return v+max(0,u-front)*.000018
  def center(i,u):return add(self.paths[i].at(effective(i,u))[0],offsets[i])
  # Root attaches at an exact measured seat. After elongation reaches a child
  # origin, the translation converges to zero. Before birth its tip is compact
  # on the parent's visible surface, not a recessed hole or future flying stick.
  for i in sorted(self.plans):
   a=self.axes[i];path=self.paths[i]
   if i:
    par=a.parent;pc,pt,pr=self.paths[par].at(effective(par,a.station));seat=add(pc,offsets[par]);base=path.at(0.)[0]
    _,ct,_=path.at(0.);radial=unit(sub(ct,mul(pt,dot(ct,pt))))
    # The visible cambial field at an inactive seat is minuscule at the frontier.
    pr*=depth[par] if a.station<=fronts[par] else .005*depth[par]
    inactive=1-smooth((frame-a.birth+1)/10) if a.kind!='root' else 0.
    seat=add(seat,mul(radial,pr*.90*inactive));offsets[i]=sub(seat,base)
   for k,u in enumerate(self.plans[i]['us']):
    front=fronts[i];ue=effective(i,u);q,t,r=path.at(ue);q=add(q,offsets[i]);x,y,_=basis(t,self.ref[i]);d=depth[i]
    if a.kind=='root':
     # During establishment, the root's developing distal part stays in the
     # soil. The adult flared junction slowly rises as cambium thickens rather
     # than exposing future supporting roots high on a tiny seedling stem.
     q=add(q,(0.,0.,-(1-d)*self.cfg['base_radius']*.15*smooth(u/.23)))
    if u>front+1e-9:r=min(r*d*.028,.00007)
    elif front<.999999:
     # Small live meristem, not a thick blunt truncation. Older proximal
     # rings continue cambial growth while newly emerged tips are thin.
     w=max(.008, min(.10,3*a.radii[0]/path.length));r*=d*(.09+.91*smooth((front-u)/w))
    else:r*=d
    cache[(i,k)]=(q,x,y,r)
  out=[]
  for i,k,j in self.descriptors:
   u=self.plans[i]['us'][k];theta=TAU*j/self.plans[i]['n'];q,x,y,r=cache[(i,k)];out.append(add(q,self.radial(i,u,theta,x,y,r)))
  return out
