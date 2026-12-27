"""Metric organ geometry for the two evergreen flowering trees.
Actual shell surfaces / veins / pedicels / corollas / stamens / sepals;
not textured cards, sprites, spheres for flowers, or proxy foliage.
"""
import math, random
from juvenile_photosynthetic_blade import shape_juvenile_leaf
from leafy_shoot_transition import mature_shoot_path,shoot_seat,annotate_shoot
from mathutils import Vector
PI=math.pi
TAU=2*PI
Z=Vector((0,0,1))
class Geo:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.leaf_count=0;self.folded_v={};self.leaf_pivots=[];self.fixed_renewal=False;self.anthesis_fields=None;self.senescence_fields=None;self.senescence_members=[];self.capsule_fields=None;self.capsule_original_face_map={};self.capsule_valves=[];self.capsule_seed_ids=[];self.rho_mature_leaf_metres={};self.rho_mature_leaf_uv={};self.rho_mature_leaf_frames={};self.cam_petal_uv={};self.cam_petal_metres={};self.cam_petal_frames={};self.cam_corolla_adnate_ids=[];self.cam_corolla_fixed_ids=[];self.rho_bell_uv={};self.rho_bell_metres={};self.rho_bell_frames={};self.rho_bell_bases=[];self.rho_truss_pedicel_seats=[];self.cam_leaf_metres={};self.cam_leaf_uv={};self.cam_leaf_frames={};self.shoot_tissue_fraction={}
 def vertex(self,p):self.v.append(tuple(p));return len(self.v)-1
 def face(self,a,mat):self.f.append(tuple(a));self.mi.append(mat)
 def quad(self,a,b,c,d,m):self.face((a,b,c,d),m)
 def mesh(self,bpy,name,materials):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  for mat in materials:me.materials.append(mat)
  # Native batch assignment of identical polygon fields; avoids repeated
  # per-poly dependency tagging. Geometry, materials, roughness and smoothing
  # remain exactly those built by this Geo object.
  assert len(me.polygons)==len(self.mi)
  me.polygons.foreach_set("material_index",self.mi)
  me.polygons.foreach_set("use_smooth",[True]*len(self.mi));me.update()
  if self.leaf_count:me["actual_leaf_blades"]=self.leaf_count
  if self.folded_v:
   # Actual same-topology local petal folds: stable calyx/pedicel/stamens,
   # opened corolla at stored vertex and folded-position attribute per point.
   attr=me.attributes.new(name="closed_bud_position",type="FLOAT_VECTOR",domain="POINT")
   attr.data.foreach_set("vector",[x for i,v in enumerate(self.v) for x in self.folded_v.get(i,v)])
   me["true_morph_vertex_count"]=len(self.folded_v)
   me["folded_tissue_scope"]="Corolla-only fold; calyx, pedicels and reproductive structures retain metric positions"
  if self.fixed_renewal:
   values=[None]*len(self.v)
   for first,last,base in self.leaf_pivots:
    for i in range(first,last):values[i]=base
   assert len(self.leaf_pivots) in (1,3) and all(q is not None for q in values)
   att=me.attributes.new(name='fixed_renewal_leaf_base',type='FLOAT_VECTOR',domain='POINT')
   att.data.foreach_set('vector',[x for q in values for x in q])
  if self.anthesis_fields is not None:
   assert len(self.anthesis_fields)==len(self.v)
   for j,name in enumerate(('actual_local_anthesis_onset','actual_local_anthesis_finish')):
    att=me.attributes.new(name=name,type='FLOAT',domain='POINT')
    att.data.foreach_set('value',[q[j] for q in self.anthesis_fields])
  if self.senescence_fields is not None:
   # Original complete donor coordinates, face topology and materials remain.
   # Actual old individual leaf/corolla point ranges are independent fields.
   assert len(self.senescence_fields)==len(self.v)
   wilt=me.attributes.new('native_tissue_wilt_target','FLOAT_VECTOR','POINT')
   wilt.data.foreach_set('vector',[x for a,b,c in self.senescence_fields for x in a])
   for j,name in ((1,'native_abscission_threshold'),(2,'native_tissue_selected')):
    att=me.attributes.new(name,'FLOAT','POINT')
    att.data.foreach_set('value',[x[j] for x in self.senescence_fields])
   me['actual_seasonal_tissue_members']=len(self.senescence_members)
  if self.capsule_fields is not None:
   assert len(self.capsule_fields)==len(self.v)
   at=me.attributes.new('native_capsule_open_position','FLOAT_VECTOR','POINT')
   at.data.foreach_set('vector',[x for q,d,s in self.capsule_fields for x in q])
   for j,name in ((1,'native_valve_open_delay'),(2,'native_capsule_seed')):
    at=me.attributes.new(name,'FLOAT','POINT');at.data.foreach_set('value',[x[j] for x in self.capsule_fields])
   me['actual_dehiscent_valves']=len(self.capsule_valves);me['representative_seed_count']=len(self.capsule_seed_ids)
  if self.rho_mature_leaf_metres:
   assert set(self.rho_mature_leaf_metres)==set(self.rho_mature_leaf_uv)
   for name,values in (('rho_mature_leaf_metres',self.rho_mature_leaf_metres),('rho_mature_leaf_uv',self.rho_mature_leaf_uv)):
    at=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',[x for i in range(len(self.v)) for x in values.get(i,(0.,0.,0.))])
   me['actual_mature_rho_metric_leaf_vertices']=len(self.rho_mature_leaf_metres)
  if self.cam_petal_metres:
   assert set(self.cam_petal_metres)==set(self.cam_petal_uv)
   for name,values in (('cam_petal_metres',self.cam_petal_metres),('cam_petal_uv',self.cam_petal_uv)):
    at=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',[x for i in range(len(self.v))for x in values.get(i,(0.,0.,0.))])
   me['actual_camellia_petal_surface_vertices']=len(self.cam_petal_metres)
  if self.rho_bell_metres:
   assert set(self.rho_bell_metres)==set(self.rho_bell_uv)
   for name,values in (('rho_bell_metres',self.rho_bell_metres),('rho_bell_uv',self.rho_bell_uv)):
    at=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',[x for i in range(len(self.v))for x in values.get(i,(0.,0.,0.))])
   me['actual_rho_bell_surface_vertices']=len(self.rho_bell_metres)
  if self.cam_leaf_metres:
   assert set(self.cam_leaf_metres)==set(self.cam_leaf_uv)
   for name,values in (('cam_leaf_metres',self.cam_leaf_metres),('cam_leaf_uv',self.cam_leaf_uv)):
    at=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',[x for i in range(len(self.v))for x in values.get(i,(0.,0.,0.))])
   me['actual_camellia_leaf_surface_vertices']=len(self.cam_leaf_metres)
  if self.shoot_tissue_fraction:
   for name,values in (('actual_leafy_shoot_fraction',self.shoot_tissue_fraction),('actual_leafy_shoot_present',{i:1. for i in self.shoot_tissue_fraction})):
    at=me.attributes.new(name,type='FLOAT',domain='POINT');at.data.foreach_set('value',[values.get(i,0.)for i in range(len(self.v))])
  return me

def V(x):return Vector(x)
def frame_from_z(direction):
 z=V(direction).normalized(); ref=Vector((0,0,1)) if abs(z.z)<.9 else Vector((0,1,0)); x=ref.cross(z).normalized();y=z.cross(x).normalized()
 return x,y,z
def transform(origin,xyz):
 x,y,z=xyz;o=V(origin)
 return lambda p:o+x*p[0]+y*p[1]+z*p[2]
def tube(g,path,radii,mat,res=7,tx=lambda p:V(p)):
 path=[V(p) for p in path]; rings=[]
 for i,p in enumerate(path):
  t=path[min(i+1,len(path)-1)]-path[max(0,i-1)]
  if t.length<1e-10:t=Z.copy()
  x,y,z=frame_from_z(t);row=[]
  for j in range(res):a=TAU*j/res;row.append(g.vertex(tx(p+(x*math.cos(a)+y*math.sin(a))*radii[i])))
  rings.append(row)
 for a,b in zip(rings,rings[1:]):
  for j in range(res):j2=(j+1)%res;g.quad(a[j],a[j2],b[j2],b[j],mat)
 g.face(tuple(reversed(rings[0])),mat);g.face(rings[-1],mat)

def ellipsoid(g,o,r,mat,nu=9,nv=5,tx=lambda p:V(p)):
 # Modest full surfaces, with distinct pointed poles.
 c=V(o);bottom=g.vertex(tx(c+Vector((0,0,-r[2]))));rows=[]
 for k in range(1,nv):
  b=-PI/2+PI*k/nv;row=[]
  for j in range(nu):
   a=TAU*j/nu;row.append(g.vertex(tx(c+V((r[0]*math.cos(b)*math.cos(a),r[1]*math.cos(b)*math.sin(a),r[2]*math.sin(b))))))
  rows.append(row)
 top=g.vertex(tx(c+V((0,0,r[2]))))
 for j in range(nu):j2=(j+1)%nu;g.face((bottom,rows[0][j2],rows[0][j]),mat);g.face((rows[-1][j],rows[-1][j2],top),mat)
 for a,b in zip(rows,rows[1:]):
  for j in range(nu):j2=(j+1)%nu;g.quad(a[j],a[j2],b[j2],b[j],mat)

def shell_grid(g,fn,nu,nv,m_top,m_bottom,thick,tx,edge=None,fold=None):
 up=[];dn=[]
 for i in range(nu+1):
  u=i/nu; a=[];b=[]
  for j in range(nv+1):
   v=2*j/nv-1;p=V(fn(u,v,i))
   pa=p+V((0,0,thick/2));pb=p-V((0,0,thick/2));ia=g.vertex(tx(pa));ib=g.vertex(tx(pb));a.append(ia);b.append(ib)
   if fold is not None:g.folded_v[ia]=tuple(tx(fold(pa)));g.folded_v[ib]=tuple(tx(fold(pb)))
  up.append(a);dn.append(b)
 for i in range(nu):
  for j in range(nv):
   g.quad(up[i][j],up[i+1][j],up[i+1][j+1],up[i][j+1],m_top)
   g.quad(dn[i][j+1],dn[i+1][j+1],dn[i+1][j],dn[i][j],m_bottom)
 m=m_bottom if edge is None else edge
 for i in range(nu):
  g.quad(up[i+1][0],up[i][0],dn[i][0],dn[i+1][0],m);g.quad(up[i][-1],up[i+1][-1],dn[i+1][-1],dn[i][-1],m)
 for j in range(nv):
  g.quad(up[0][j],up[0][j+1],dn[0][j+1],dn[0][j],m);g.quad(up[-1][j+1],up[-1][j],dn[-1][j],dn[-1][j+1],m)

def _cam_leaf_profile(u):
 # Monotonic cubic interpolation with slope limiting, no outline oscillation.
 knots=((0,.009),(.08,.28),(.18,.60),(.32,.88),(.46,1.),(.58,.97),(.72,.80),(.84,.55),(.91,.31),(.97,.08),(1.,.009))
 d=[(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(knots,knots[1:])]
 m=[d[0]]+[0. if x*y<=0 else 2*x*y/(x+y) for x,y in zip(d,d[1:])]+[d[-1]]
 for i,((x,y),(xx,yy)) in enumerate(zip(knots,knots[1:])):
  if u<=xx:
   h=xx-x;t=(u-x)/h
   return (2*t**3-3*t*t+1)*y+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*yy+(t**3-t*t)*h*m[i+1]
 return knots[-1][1]

def leaf(g,rho,base,phi,length,width,petiole,tilt,rng,M,young=False,mature_surface=False):
 first_leaf_vertex=len(g.v);g.leaf_count+=1
 radial=Vector((math.cos(phi),math.sin(phi),0));x=(radial+V((0,0,tilt))).normalized()
 y=V((-math.sin(phi),math.cos(phi),0));z=x.cross(y).normalized();tx=transform(base,(x,y,z))
 vein_m=M["vein_rho"] if rho else M["vein_cam"]; under_m=M["rho_under"] if rho else M["cam_under"]
 top_name="leaf_new" if young else rng.choice(("leaf_dark","leaf_green","leaf_deep"))
 mature_rho=rho and not young and mature_surface
 up_mat=M["rho_mature_"+top_name] if mature_rho else M[top_name]
 if mature_rho:under_m=M["rho_mature_indumentum"]
 if not rho:
  up_mat=M["cam_leaf_young_top"] if young else M["cam_leaf_mature_"+top_name.split("_")[-1]]
  under_m=M["cam_leaf_young_under"] if young else M["cam_leaf_mature_under"]
  vein_m=M["cam_leaf_young_vein"] if young else M["cam_leaf_mature_vein"]
 tube(g,[(0,0,0),(petiole*.55,0,.001),(petiole,0,.0009)],[.0012 if rho else .0009,.001,.00075],M["rho_mature_petiole"] if mature_rho else vein_m,6,tx)
 L=length;W=width; phase=rng.uniform(0,TAU); nu=34 if rho else 48
 # Same random draw/order; true pair count available to mature surface.
 pairs=rng.randint(18,22) if rho else rng.randint(7,9)
 def blade(u,v,i=None):
  # Rhodo narrow-oblanceolate with recurved entire margin; Camellia
  # short-acuminate, serrulate dark glossy ellipse. Margin teeth not cartoon sawblade.
  if i is None:i=round(u*nu)
  if rho:
   profile=(math.sin(PI*u)**.78)*(.83+.34*u)
   half=W*.5*max(.009,profile)
   half*=1+.017*math.sin(u*TAU*2+phase)*abs(v)**3
  else:
   # Broad cuneate lower shoulder, elliptic body and short blunt acumen.
   # Fine, uneven rounded denticulation is a physical edge, not a texture.
   profile=_cam_leaf_profile(u)
   half=W*.5*max(.009,profile)
   side=1 if v>=0 else -1
   margin_amp=.00041*math.sin(PI*u)**.8*(1 if i%2==0 else -.60)
   margin_amp*=.84+.16*math.sin(phase+u*19+side*.8)
   half=max(.00016,half*(1+side*.025*math.sin(PI*u)*math.sin(phase+u*5))+margin_amp*abs(v)**5)
  center=.015*L*math.sin(PI*u)-.12*L*u**2.7 if rho else .028*L*math.sin(PI*u)-.045*L*u**3
  arch=(.061 if rho else .053)*W*math.sin(PI*u)*(1-v*v)
  roll=-(.075 if rho else .019)*W*(abs(v)**5)*math.sin(PI*u)
  furrow=-.00035*math.sin(PI*u)*math.exp(-v*v*25) if rho else .00016*math.sin(PI*u)*math.exp(-v*v*25)
  if mature_rho:
   # Physical impressed dorsal midrib and shallow interveinal tissue
   # bullation; entire blade silhouette, thickness, petiole are retained.
   furrow-=.00022*math.sin(PI*u)*math.exp(-v*v*29)
   pairphase=(u-.085*min(1.,abs(v)/.90)-.09)*pairs/.77-.5
   between=math.sin(PI*pairphase)**2
   arch+=.00015*between*math.sin(PI*u)*abs(v)*(1-abs(v))
  return (petiole+u*L,half*v,center+arch+roll+furrow+.0009*v*math.sin(PI*u)*math.sin(phase+u*4))
 shell_grid(g,blade,nu,6,up_mat,under_m,.0007 if rho else .00055,tx)
 def b(u,v,zoff):
  p=V(blade(u,v));p.z+=zoff;return p
 # Subtle prominent midrib and measurable branching lateral veins. 
 path=[b(u/12,0,-.00040 if mature_rho else .00046) for u in range(13)]
 tube(g,path,[.00052*(1-i/13)+.00008 for i in range(13)],M["rho_mature_lower_midrib"] if mature_rho else vein_m,5,tx)
 # Mature Rhodo dorsal veins are impressed; actual fine ribs are below.
 # Lateral pairs remain exact original 18-22 Rhodo / 7-9 Camellia.
 for k in range(pairs):
  u=.09+.77*(k+.5)/pairs
  for side in [-1,1]:
   uu=min(.975,u+(.085 if rho else .13))
   off=(-.00037,-.00037,-.00035,-.00033) if mature_rho else (.00039,.00038,.00035,.00031)
   line=[b(u,0,off[0]),b(u+(uu-u)*.2,side*.30,off[1]),b(u+(uu-u)*.58,side*.64,off[2]),b(uu,side*.90,off[3])]
   tube(g,line,[.00012,.000105,.000075,.000025],M["rho_mature_lower_lateral"] if mature_rho else M["leaf_vein_shadow"] if rho else vein_m,4,tx)
 if mature_rho:
  g.rho_mature_leaf_frames[first_leaf_vertex]=(tuple(x),tuple(y),tuple(z),L,W,tuple(base))
  # Real leaf-local physical metres and individual paired-vein coordinate
  # fields, not Object-Generated coordinates shared across entire sprays.
  for j in range(first_leaf_vertex,len(g.v)):
   d=V(g.v[j])-V(base);q=(d.dot(x),d.dot(y),d.dot(z))
   u=max(0.,min(1.,(q[0]-petiole)/L))
   profile=(math.sin(PI*u)**.78)*(.83+.34*u)
   half=W*.5*max(.009,profile)
   vv=max(-1.,min(1.,q[1]/max(half,.0001)))
   g.rho_mature_leaf_metres[j]=q;g.rho_mature_leaf_uv[j]=(u,vv,float(pairs))
 if not rho:
  # Actual S2 blade-local physical coordinates, no geometry modification.
  for j in range(first_leaf_vertex,len(g.v)):
   d=V(g.v[j])-V(base);q=(d.dot(x),d.dot(y),d.dot(z))
   u=max(0.,min(1.,(q[0]-petiole)/L));half=W*.5*max(.009,_cam_leaf_profile(u))
   vv=max(-1.,min(1.,q[1]/max(half,.0001)))
   g.cam_leaf_metres[j]=q;g.cam_leaf_uv[j]=(u,vv,phase/TAU)
  g.cam_leaf_frames[first_leaf_vertex]=(tuple(x),tuple(y),tuple(z),L,W,phase)
 g.leaf_pivots.append((first_leaf_vertex,len(g.v),tuple(base)))

RHO_ADULT_SPRAY_ENVELOPE_M=.420

def _append_transformed(target,source,fn):
 off=len(target.v)
 target.v.extend(tuple(fn(V(v))) for v in source.v)
 target.f.extend(tuple(off+i for i in f) for f in source.f);target.mi.extend(source.mi);target.leaf_count+=source.leaf_count
 target.rho_mature_leaf_metres.update({off+i:q for i,q in source.rho_mature_leaf_metres.items()})
 target.rho_mature_leaf_uv.update({off+i:q for i,q in source.rho_mature_leaf_uv.items()})
 target.shoot_tissue_fraction.update({off+i:q for i,q in source.shoot_tissue_fraction.items()})
 for i,(x,y,z,L,W,base) in source.rho_mature_leaf_frames.items():
  o=fn(V((0,0,0)))
  target.rho_mature_leaf_frames[off+i]=(tuple(fn(V(x))-o),tuple(fn(V(y))-o),tuple(fn(V(z))-o),L,W,tuple(fn(V(base))))

def _rho_terminal_leaf_cluster(g,local_origin,axis_direction,stem_length,N,rng,M,variant,shoot_index):
 """True subordinate woody flush and terminal leaf rosette. Its mesh is linked
 to the original real twig; every petiole touches its own physical stem node.
 The individual leaf blade dimensions are Flora of China calibrated; no scale
 inflation, opacity bank, leafy blob or fake silhouette card.
 """
 sub=Geo();x,y,z=frame_from_z(axis_direction);tx=transform(local_origin,(x,y,z))
 tube(sub,[(0,0,0),(.004*math.sin(variant),0,stem_length*.35),(0,.003,stem_length*.70),(0,0,stem_length)],[.0035,.0029,.0022,.00175],M["rho_mature_shoot"],8)
 annotate_shoot(sub,0,8,(0.,.35,.70,1.))
 phase=rng.uniform(0,TAU)+shoot_index*.81
 for k in range(N):
  u=.46+.48*k/max(1,N-1);angle=phase+k*2.399963229728653+rng.uniform(-.15,.15)
  # Curvature and oblique drooping show the leathery broadleaf faces in a real portrait.
  L=rng.uniform(.103,.146);W=min(.045,L*rng.uniform(.290,.345));Lp=rng.uniform(.012,.021)
  tilt=rng.uniform(-.98,.32)
  # Petiole seats are interpolated exactly on the native polyline of this shoot.
  wp=[V((0,0,0)),V((.004*math.sin(variant),0,stem_length*.35)),V((0,.003,stem_length*.70)),V((0,0,stem_length))]
  if u<=.35:seat=wp[0].lerp(wp[1],u/.35)
  elif u<=.70:seat=wp[1].lerp(wp[2],(u-.35)/.35)
  else:seat=wp[2].lerp(wp[3],(u-.70)/.30)
  leaf(sub,True,seat,angle,L,W,Lp,tilt,rng,M,young=False,mature_surface=True)
 _append_transformed(g,sub,tx)

def foliage_geo(rho,cfg,variant,M,renewal=False):
 rng=random.Random(cfg["seed"]+variant*12407+(99 if renewal else 0));g=Geo();g.fixed_renewal=bool(renewal); S=cfg["shoot_length"]*rng.uniform(.91,1.035)
 mature_S,shoot=mature_shoot_path(rho,cfg,variant)
 if not renewal:
  assert mature_S==S
  tube(g,shoot,[.0048 if rho else .0038,.0035,.0025,.0021],M["rho_mature_shoot"] if rho else M["twig_cam"],8)
  annotate_shoot(g,0,8,(0.,.32,.68,1.))
 N=rng.randint(9,12) if rho else rng.randint(8,10)
 if renewal:N=3 if rho else 3
 for i in range(N):
  if renewal:u=.32+.48*(i+1)/N
  else:u=(.44+.49*i/max(1,N-1)) if rho else (.11+.81*i/max(1,N-1))
  angle=i*2.399963229728653+rng.uniform(-.16,.16)+variant*.58+(.9 if renewal else 0)
  L=(rng.uniform(.104,.146) if rho and not renewal else rng.uniform(cfg["leaf_min"],cfg["leaf_max"])*(rng.uniform(.74,.91) if renewal else 1))
  W=min(.045,L*rng.uniform(.29,.345)) if rho else min(.06,L*rng.uniform(.44,.56))
  Lp=rng.uniform(.010,.021) if rho else rng.uniform(.006,.010)
  tilt=rng.uniform(-.94,.33) if rho and not renewal else rng.uniform(-.54,.48) if rho else rng.uniform(-.23,.66)
  leaf(g,rho,V(shoot_seat(shoot,S*u)),angle,L,W,Lp,tilt,rng,M,young=renewal,mature_surface=(rho and not renewal))
 if rho and not renewal:
  # Staggered vegetative side branches below the central floral seat. A terminal
  # flower stays at the original central stem end S, with no scaled corolla.
  for j in range(1 if variant in (0,2,4,6) else 2):
   u=(.34,.61)[j]+rng.uniform(-.04,.04);phi=variant*2.399963+j*3.03+rng.uniform(-.28,.28)
   direction=V((math.cos(phi)*.82,math.sin(phi)*.82,rng.uniform(.33,.68))).normalized()
   ll=rng.uniform(.100,.151)
   _rho_terminal_leaf_cluster(g,V(shoot_seat(shoot,S*u)),direction,ll,rng.randint(7,9),rng,M,variant,j)
 return g,S

def annual_tissue_fields(g,members,rho,flower=False):
 # Each member is an exact set of original vertices and a real basal pivot.
 # Preserve its attachment pivot, bend distal tissue down as chlorophyll
 # or corolla turgor is lost. Identity at zero progress by native field.
 fields=[(p,2.,0.) for p in g.v];used=set();g.senescence_members=[]
 for j,(inds,base) in enumerate(members):
  inds=tuple(inds);assert inds and not used.intersection(inds);used.update(inds)
  base=V(base);radius=max((V(g.v[k])-base).length for k in inds);assert radius>0
  # Single leaves and individual petals/corollas have staggered terminal
  # detachment. No connected woody/pedicel/stamen geometry is selected.
  threshold=(.68+.27*(j/max(1,len(members)-1))) if not flower else (.64+.33*((j*5)%len(members))/max(1,len(members)-1))
  cam_old_leaf=not rho and not flower
  fixed=set(inds[:(100 if rho else 18) if flower else (18 if cam_old_leaf else 6)])
  if cam_old_leaf:
   X,Y,Z,L,W,phase=g.cam_leaf_frames[inds[0]];X=V(X);Y=V(Y);Z=V(Z)
  for k in inds:
   # The real finite basal ring remains exactly on its original physical
   # support through all wilt states, not merely its average centre.
   if k in fixed:fields[k]=(g.v[k],threshold,1.);continue
   v=V(g.v[k]);q=v-base;u=min(1.,q.length/radius)
   # Bend and gently curl only distal tissue, rather than scaling a donor.
   # Lower edge droop is stronger near tip. Unselected stem remains exact.
   bend=(.25 if rho else .31) if not flower else (.24 if rho else .34)
   wilt=base+V((q.x*(1-.12*u*u),q.y*(1-.13*u*u),q.z-.55*bend*radius*u**1.5-.13*q.length*u))
   if cam_old_leaf:
    # Evergreen old leaf usually loses turgor delicately, without turning
    # into a collapsed scaled leaf. Same original threshold and release,
    # complete petiole seated, soft local distal droop and small edge curl.
    uu,vv,_=g.cam_leaf_uv[k];local=g.cam_leaf_metres[k]
    t=smooth_cam((uu-.04)/.96)
    curl=W*.045*math.sin(PI*uu)*vv*vv*(.65+.35*math.sin(phase+vv*2))
    droop=L*(.058+.017*math.sin(phase)**2)*t**1.5
    wilt=v-X*(L*.041*t*t)-Y*(local[1]*.075*t)+Z*(-droop+curl)
   fields[k]=(tuple(wilt),threshold,1.)
  g.senescence_members.append((inds,tuple(base),threshold))
 # No polygon may bridge selected and retained disconnected leaf units.
 # The existing vessel/twig and calyx/stamen structures are actual separate
 # geometry. A native point deletion cannot tear a shared original face.
 for face in g.f:
  count=sum(x in used for x in face)
  assert count in (0,len(face))
 g.senescence_fields=fields
 return g

def adult_annual_foliage_geo(rho,cfg,variant,M):
 g,L=foliage_geo(rho,cfg,variant,M)
 # Original chronological primary main-axis leaves are proximal oldest;
 # the native Rhodo subordinate leaf sprays remain completely preserved.
 # Cam retains more leaves on its two-year mean foliage rotation.
 selected=g.leaf_pivots[:(3 if rho else 2)]
 assert len(selected)==(3 if rho else 2)
 annual_tissue_fields(g,[(range(lo,hi),base) for lo,hi,base in selected],rho)
 return g,L

def rose_bell(g,origin,direction,rng,M,scale=1,roll=0.):
 # Five fused lobes; five near-basal nectar pouches; subtly indented lip.
 x,y,z=frame_from_z(direction);x,y=x*math.cos(roll)+y*math.sin(roll),-x*math.sin(roll)+y*math.cos(roll)
 tx0=transform(origin,(x,y,z));tx=lambda p:tx0(V(p)*scale)
 # tiny sepals, right at the floral base.
 for k in range(5):
  a=TAU*k/5
  v1=g.vertex(tx((.003*math.cos(a-.25),.003*math.sin(a-.25),0)))
  v2=g.vertex(tx((.00425*math.cos(a),.00425*math.sin(a),.00075)))
  v3=g.vertex(tx((.003*math.cos(a+.25),.003*math.sin(a+.25),0)))
  g.face((v1,v2,v3),M["sepal"])
 # Existing original bell count and actual 50-sector, 8-row closed
 # topology preserved; distinct five free lobes begin above fused tube.
 # Basal pouches are physical swellings, not dark painted geometry.
 rings=[];inner=[];N=50
 # Slender fused basal tube leaves physical space around neighboring
 # pedicels, retaining the actual five pouch amplitudes and broad lobes.
 profile=[(.000,.00355),(.004,.00470),(.010,.00605),(.017,.00835),(.024,.01215),(.029,.0160),(.034,.0188),(.038,.0203)]
 first=len(g.v)
 for k,(zz,r) in enumerate(profile):
  out=[];inside=[];t=k/(len(profile)-1)
  free=smooth_cam((zz-.023)/.015)
  opening_fold=smooth_cam((t-.20)/.80)
  for j in range(N):
   a=TAU*j/N;cos5=math.cos(5*a);sin5=math.sin(5*a);lobe=.5+.5*cos5
   # Actual five broad rounded lobes and emarginate center tip; valleys
   # substantially shorter than shoulders, not a uniform wavy trumpet.
   angle=((5*a+PI)%TAU-PI)/5
   notch=math.exp(-(angle/.075)**2)
   pouch=.00145*max(0,cos5)**3*math.exp(-((t-.20)/.17)**2)
   radial=r+pouch+free*(.0032*lobe-.0030*(1-lobe)**1.4)+.00045*free*math.sin(11*a+roll)
   # A genuinely tubular-campanulate 3.8–4.1cm nominal mouth fits the
   # dense 19-flowered species truss better than a broad 4.7cm trumpet.
   # Preserve original near-basal nectar pouches and biological axial length.
   narrowing=.205*smooth_cam((zz-.009)/.029)
   radial=.004+(radial-.004)*(1-narrowing)
   depth=zz+free*(.0016*lobe-.0058*(1-lobe)**2-.0017*notch)+.00045*free*math.sin(7*a+roll)
   qo=V((radial*math.cos(a),radial*math.sin(a),depth))
   qi=V(((radial-.00034)*math.cos(a),(radial-.00034)*math.sin(a),depth+.00013))
   # Preserve wall thickness through real folded distal corolla. The
   # basal pouch/calyx geometry remains unchanged throughout anthesis.
   center_r=radial-.00017;center_z=depth+.000065
   contraction=1-(.62+.035*math.sin(roll))*opening_fold
   closed_r=center_r*contraction
   closed_z=center_z+.0044*opening_fold+.0011*free*lobe
   for side,q in ((0,qo),(1,qi)):
    idx=g.vertex(tx(q));(out if side==0 else inside).append(idx)
    if t<=.20:folded=q
    else:
     rr=closed_r+(.00017 if side==0 else -.00017)
     zf=closed_z+(-.000065 if side==0 else .000065)
     folded=V((rr*math.cos(a),rr*math.sin(a),zf))
    g.folded_v[idx]=tuple(tx(folded))
    g.rho_bell_uv[idx]=(t,cos5,sin5);g.rho_bell_metres[idx]=tuple(q*scale)
    g.rho_bell_frames[idx]=(t,a,tuple(x),tuple(y),tuple(z),tuple(origin),float(scale),roll)
  rings.append(out);inner.append(inside)
 g.rho_bell_bases.append((first,tuple(origin),tuple(direction),float(scale),roll))
 for k in range(len(rings)-1):
  for j in range(N):
   j2=(j+1)%N
   g.quad(rings[k][j],rings[k][j2],rings[k+1][j2],rings[k+1][j],M["rho_petals"])
   # Retain exact original RNG draw order for all subsequent source
   # stamens, flowers and truss placement; pigment moved to smooth field.
   _old_fleck=(k in (2,3,4)and(j%10 in (0,1)and rng.random()<.38))
   im=M["rho_throat"] if k<3 else M["rho_petals_inside"]
   g.quad(inner[k][j2],inner[k][j],inner[k+1][j],inner[k+1][j2],im)
 for a,b in [(rings[-1],inner[-1]),(inner[0],rings[0])]:
  for j in range(N):j2=(j+1)%N;g.quad(a[j],a[j2],b[j2],b[j],M["rho_petals_inside"])
 # Small actual conoid ovary (4–6 mm nominal full length), beneath style
 # and inside corolla base, retained when individual fused bell releases.
 tube(g,[(0,0,.0005),(0,0,.0026),(0,0,.0051)],[.00165,.00215,.00115],M["rho_ovary_tomentum"],10,tx)
 # Ten unequal stamens and a longer single style.
 for k in range(10):
  a=TAU*k/10; h=rng.uniform(.019,.027); r=.0065
  path=[(.0015*math.cos(a),.0015*math.sin(a),.0025),(.004*math.cos(a),.004*math.sin(a),h*.55),(r*math.cos(a),r*math.sin(a),h)]
  tube(g,path,[.00029,.00022,.00016],M["rho_filament"],5,tx)
  ellipsoid(g,(r*math.cos(a),r*math.sin(a),h),(.00085,.00065,.0012),M["rho_anther"],7,4,tx)
 tube(g,[(0,0,.001),(.0006,-.0006,.019),(.0012,-.001,.032)],[.0005,.0004,.00025],M["rho_filament"],6,tx)
 ellipsoid(g,(.0012,-.001,.032),(.00095,.00095,.0006),M["rho_stigma"],7,4,tx)

def rho_crowded_truss_lobe_flex(g):
 # Real neighboring flower axes and bases define natural available distal
 # tissue space. Crowded fleshy lobes yield inward along their local radial
 # direction, never clip/delete geometry or move root seats, nectary pouches
 # or any reproductive structures. Maximum local yield is 35% of radius.
 # Both actual wall vertices move together; thickness and smooth fold retain.
 metas=g.rho_bell_bases;assert len(metas)==19
 for i,(first,origin,direction,scale,roll) in enumerate(metas):
  O=V(origin);Z=V(direction).normalized();spaces=[]
  for j,(_,po,dj,_,_) in enumerate(metas):
   if i==j:continue
   D=V(dj).normalized()
   if Z.dot(D)<.48:continue
   N=(D-Z).normalized();mid=(O+V(po))*.5
   spaces.append((N,mid))
  for k in range(0,800,2):
   ix=first+k;t=g.rho_bell_uv[ix][0]
   weight=smooth_cam((t-.20)/.47)
   if weight<=0.:continue
   A=V(g.v[ix]);B=V(g.v[ix+1]);q=(A+B)*.5;axial=Z*(q-O).dot(Z);center=O+axial
   rad=q-center;r=rad.length
   if r<1e-9:continue
   unit=rad/r;bound=r
   for N,mid in spaces:
    dot=unit.dot(N)
    if dot>.06:
     allowed=((mid-center).dot(N)-.00025)/dot
     bound=min(bound,allowed)
   move=max(0.,min(r*.35,r-bound))*weight
   if move<=1e-10:continue
   delta=unit*move
   F=V(g.folded_v[ix]);G=V(g.folded_v[ix+1]);fc=(F+G)*.5
   fr=(fc-O-Z*(fc-O).dot(Z)).length
   folded_delta=delta*(fr/r)
   for v in (ix,ix+1):
    g.v[v]=tuple(V(g.v[v])-delta);g.folded_v[v]=tuple(V(g.folded_v[v])-folded_delta)
    t,a,X,Y,axis,origin,scale,roll=g.rho_bell_frames[v];point=V(g.v[v])-V(origin)
    g.rho_bell_metres[v]=(point.dot(V(X)),point.dot(V(Y)),point.dot(V(axis)))

def rho_truss(cfg,variant,M):
 rng=random.Random(cfg["seed"]+variant*4019);g=Geo(); places=[(0.,0.)]
 # 1 + 6 + 12 = 19 flowers, dense terminal inflorescence.
 for n,polar in ((6,.69),(12,1.18)):
  for i in range(n):places.append((TAU*i/n+(polar*.36)+rng.uniform(-.04,.04),polar+rng.uniform(-.07,.07)))
 # True short terminal rachis (existing terminal site origin unchanged).
 # The 19 original flower orientations and RNG draws remain exact; small local pedicel spacing differs.
 tube(g,[(0,0,0),(0,0,.006),(0,0,.012),(0,0,.016)],[.0023,.00195,.00155,.0010],M["rho_pedicel"],9)
 for j,(ang,pol) in enumerate(places):
  direction=V((math.sin(pol)*math.cos(ang),math.sin(pol)*math.sin(ang),math.cos(pol)))
  base=direction*rng.uniform(.010,.018)+V((0,0,.004))
  # Lower tubes need real spatial room, not extreme distal petal pinching.
  # Shift existing individual floral seat by a few millimetres on a real
  # pedicel; exact original orientations and local reproductive geometry
  # retained. The actual terminal graph owner never moves.
  outward=V((math.cos(ang),math.sin(ang),0))
  if j==0:base=base+V((0,0,.0026))
  else:
   spread=(.0038 if j<=6 else .0048)*(.87+.13*math.sin(j*2.399963)**2)
   base=base+outward*spread+V((0,0,.0010*math.sin(j*2.399963)))
  axial=min(base.z*.74,max(.001,base.z-.0053),.013 if j==0 else (.0095 if j<=6 else .0054)+.00105*math.sin(ang*2.4+j*.7))
  seat=V((0,0,axial))+(outward*.00075 if j else V((0,0,0)));side=V((-math.sin(ang),math.cos(ang),0))
  bend=.0007*math.sin(j*2.399963)
  mid=seat+(base-seat)*.55+side*bend
  g.rho_truss_pedicel_seats.append((tuple(seat),tuple(mid),tuple(base)))
  tube(g,[seat,mid,base],[.00138,.0010,.00088],M["rho_pedicel"],6)
  rose_bell(g,base,direction,rng,M,rng.uniform(.88,1.10),rng.random()*TAU)
 rho_crowded_truss_lobe_flex(g)
 return g

def petal(g,o,angle,R,W,mat,back,rng,tx):
 # Same seed/individual petal count and actual dimensions, but a natural
 # broad obovate fleshy cup; small emarginate rounded distal shoulder.
 X=V((math.cos(angle),math.sin(angle),0));Y=V((-math.sin(angle),math.cos(angle),0));O=V(o)
 phase=rng.uniform(0,TAU);join=.22
 def pg(u,v,i):
  if u<=join:
   t=u/join;radial=.0042+.0020*t
   zz=.002+.010*t
   width=.0036+.0060*t
  else:
   t=(u-join)/(1-join)
   radial=.0062+(R+.003-.0062)*(.80*t+.20*t*t)
   zz=.012+.0095*math.sin(PI*t*.62)-.0035*t*t
   width=.0096+(W-.0096)*math.sin(PI*t*.71)**.72
   width*=1-.16*t**7
   radial-=.0033*t**8*abs(v)**2+.0018*t**10*math.exp(-v*v*9)
   zz+=.0040*t*t*v*v+.00065*math.sin(v*5+phase)*t**3
  return tuple(O+X*radial+Y*(width*.5*v)+V((0,0,zz)))
 first=len(g.v);shell_grid(g,pg,15,8,mat,back,.00048,tx)
 # The actual basal joined tissue remains fixed throughout opening.
 # The free blade unrolls from the real annular corolla/filament collar;
 # do not clamp points to a radial spear or collapse its physical thickness.
 pivot=V(pg(join,0,0));PR=(pivot-O).dot(X);PZ=(pivot-O).z
 for i in range(16):
  u=i/15;t=max(0.,(u-join)/(1-join));turn=1.20*smooth_cam(t/.45)*(.86+.14*t)
  for j in range(9):
   v=j/4-1;q=V(pg(u,v,i))
   for side in (0,1):
    idx=first+i*18+j*2+side;point=q+V((0,0,.00024 if side==0 else -.00024))
    d=point-O;rad=d.dot(X);across=d.dot(Y)
    if u<=join:folded=point
    else:
     dr=rad-PR;dz=d.z-PZ
     rr=PR+dr*math.cos(turn)-dz*math.sin(turn)
     zz=PZ+dr*math.sin(turn)+dz*math.cos(turn)
     folded=O+X*rr+Y*(across*(1-.42*t))+V((0,0,zz))
    g.folded_v[idx]=tuple(tx(folded))
    g.cam_petal_uv[idx]=(u,v,phase/TAU);g.cam_petal_metres[idx]=(rad,across,d.z)
    g.cam_petal_frames[idx]=(u,v,tuple(X),tuple(Y),tuple(O),phase)
    if u<=join:g.cam_corolla_fixed_ids.append(idx)

def smooth_cam(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)

def cam_adnate_corolla_band(g,M,tx):
 # Actual closed annular tissue joins the petal bases, physically overlaps
 # the original conjoined filament tube, and remains with the corolla.
 N=32;outer=[];inner=[];first=len(g.v)
 for z,ro,ri in ((.0025,.0058,.0033),(.0064,.0068,.0038),(.0118,.0072,.0050)):
  outer.append([g.vertex(tx((ro*math.cos(TAU*j/N),ro*math.sin(TAU*j/N),z)))for j in range(N)])
  inner.append([g.vertex(tx((ri*math.cos(TAU*j/N),ri*math.sin(TAU*j/N),z)))for j in range(N)])
 for l in range(2):
  for j in range(N):
   k=(j+1)%N;g.quad(outer[l][j],outer[l][k],outer[l+1][k],outer[l+1][j],M["cam_petal_light"])
   g.quad(inner[l][k],inner[l][j],inner[l+1][j],inner[l+1][k],M["cam_petal_back"])
 for j in range(N):
  k=(j+1)%N;g.quad(outer[0][k],outer[0][j],inner[0][j],inner[0][k],M["cam_petal_back"])
  g.quad(outer[-1][j],outer[-1][k],inner[-1][k],inner[-1][j],M["cam_petal_light"])
 g.cam_corolla_fixed_ids.extend(list(outer[0])+list(inner[0]))
 return first

def cam_flower(cfg,variant,M,origin=(0,0,0),direction=(0,0,1)):
 rng=random.Random(cfg["seed"]+variant*9919);g=Geo();tx=transform(origin,frame_from_z(direction))
 N=6+(variant%2);offset=rng.uniform(.0,TAU)
 # Nine imbricated basal bracts/sepals. Smaller outer, broader inner.
 for k in range(9):
  a=TAU*k/9+(.20 if k>4 else 0); p=V((.008*math.cos(a),.008*math.sin(a),.004))
  # actual rounded bract shell; not a generic sphere.
  def sep(u,v,i):
   outer=k<4
   r=.002+(.00345 if outer else .016)*u
   w=max(.000045,(.00145 if outer else .0065)*math.sin(PI*u)**.57)
   z=.001+(.0012 if outer else .007)*u+(.00024 if outer else .0018)*u*v*v
   return (r*math.cos(a)-v*w*math.sin(a),r*math.sin(a)+v*w*math.cos(a),z)
  shell_grid(g,sep,7,4,M["sepal"],M["cam_under"],.00035,tx)
 for k in range(N):
  a=offset+TAU*k/N+rng.uniform(-.055,.055)
  R=rng.uniform(.034,.044);W=rng.uniform(.021,.027)
  petal(g,(0,0,.001+(k%2)*.0008),a,R,W,M["cam_petal_light"] if k%3==0 else M["cam_petal"],M["cam_petal_back"],rng,tx)
 # Genuine annular corolla base, physically joined to the existing
 # conjoined filament tube. All existing filament/anther anatomy retained.
 attached_start=cam_adnate_corolla_band(g,M,tx)
 filament_start=len(g.v)
 tube(g,[(0,0,.001),(0,0,.007),(0,0,.013)],[.0046,.0061,.0060],M["cam_filament"],24,tx)
 g.cam_corolla_fixed_ids.extend(range(filament_start,filament_start+24))
 for row,n in ((0,22),(1,19),(2,14),(3,11)):
  for k in range(n):
   a=TAU*k/n+row*.23; r=.0098-row*.00165; h=.0219+row*.002+rng.uniform(-.003,.002)
   a0=.0037*math.cos(a);b0=.0037*math.sin(a)
   tube(g,[(a0,b0,.006),(r*.62*math.cos(a),r*.62*math.sin(a),.014),(r*math.cos(a),r*math.sin(a),h)],[.00038,.00027,.00018],M["cam_filament"],5,tx)
   ellipsoid(g,(r*math.cos(a),r*math.sin(a),h),(.0007,.00054,.00112),M["cam_anther"],7,4,tx)
 g.cam_corolla_adnate_ids=list(range(attached_start,len(g.v)))
 # Gynoecium remains seated on the calyx when the adnate corolla falls.
 tube(g,[(0,0,.003),(0,0,.018),(.0002,0,.025)],[.00057,.00049,.00035],M["cam_style"],7,tx)
 for j in range(3):
  a=TAU*j/3;t=(.0018*math.cos(a),.0018*math.sin(a),.028)
  tube(g,[(.0002,0,.0245),t],[.00034,.00022],M["cam_style"],5,tx)
 return g

def bud_geo(rho,cfg,variant,M):
 rng=random.Random(cfg["seed"]+variant*737);g=Geo()
 if rho:
  # Rhodo terminal flower bud: multiple overlapping protective pointed scales.
  for k in range(9):
   a=TAU*k/9
   def sep(u,v,i):
    r=.005+.012*math.sin(PI*u)**.62
    w=max(.000045,.006*math.sin(PI*u))
    return(r*math.cos(a)-v*w*math.sin(a),r*math.sin(a)+v*w*math.cos(a),.002+.029*u)
   shell_grid(g,sep,12,5,M["bud_rho"],M["sepal"],.0004,lambda p:V(p))
  ellipsoid(g,(0,0,.012),(.009,.009,.014),M["bud_rho"],16,8)
 else:
  # Actual imbricate perules wrap a globose/ovoid bud on its curved surface.
  # Every short, rounded protective scale is independently closed in thickness.
  H=rng.uniform(.0195,.0230);rx=rng.uniform(.0097,.0113);ry=rx*rng.uniform(.95,1.04)
  c=.001+H*.5
  ellipsoid(g,(0,0,c),(rx,ry,H*.5),M["bud_cam"],24,14)
  g.cam_bud_body_shape=(rx,ry,H,c,len(g.v))
  g.cam_bud_scale_groups=[]
  phase=rng.uniform(0,TAU)
  for tier,(N,lo,hi,offset) in enumerate(((5,.018,.47,.00072),(6,.24,.76,.00051),(5,.51,.972,.00036))):
   mt=M["cam_bud_outer_scale"] if tier==0 else M["cam_bud_inner_scale"]
   for k in range(N):
    a=phase+TAU*(k+.45*tier)/N+rng.uniform(-.035,.035)
    stop=hi+rng.uniform(-.012,.012);start=lo+rng.uniform(-.009,.009)
    first=len(g.v);up=[];dn=[]
    for i in range(9):
     u=i/8
     # Width narrows to a rounded (not needle-pointed) free tip.
     width=.10+.48*math.sin(PI*u)**.64+.08*(1-u)
     zr=start+(stop-start)*u
     A=2*zr-1;R=math.sqrt(1-A*A)
     U=[];D=[]
     for j in range(7):
      v=j/3-1;theta=a+v*width
      # Rounded tip margin: the shoulder terminates below the central apex.
      zz=zr-.020*(abs(v)**2)*math.sin(PI*u/2)**5
      A=2*zz-1;R=math.sqrt(1-A*A)
      q=(rx*R*math.cos(theta),ry*R*math.sin(theta),c+(zz-.5)*H)
      n=V((q[0]/rx**2,q[1]/ry**2,(q[2]-c)/(H*.5)**2)).normalized()
      seat=min(1.,u/.25);seat=seat*seat*(3-2*seat)
      lip=-.00034+(offset+.00034)*seat+.00017*u**4*(1-.4*abs(v))
      U.append(g.vertex(V(q)+n*(lip+.00009)))
      D.append(g.vertex(V(q)+n*(lip-.00009)))
     up.append(U);dn.append(D)
    for i in range(8):
     for j in range(6):
      g.quad(up[i][j],up[i][j+1],up[i+1][j+1],up[i+1][j],mt)
      g.quad(dn[i][j],dn[i+1][j],dn[i+1][j+1],dn[i][j+1],M["cam_bud_inner_scale"])
     g.quad(up[i][0],up[i+1][0],dn[i+1][0],dn[i][0],mt)
     g.quad(up[i+1][-1],up[i][-1],dn[i][-1],dn[i+1][-1],mt)
    for j in range(6):
     g.quad(up[0][j+1],up[0][j],dn[0][j],dn[0][j+1],mt)
     g.quad(up[-1][j],up[-1][j+1],dn[-1][j+1],dn[-1][j],M["cam_bud_scale_edge"])
    g.cam_bud_scale_groups.append((tier,first,len(g.v),start,stop))
 return g

def fruit_geo(rho,cfg,variant,M):
 rng=random.Random(cfg["seed"]+variant*6091);g=Geo()
 if rho:
  for k in range(9):
   a=k*TAU/9; d=V((.66*math.cos(a),.66*math.sin(a),.75)).normalized();p=d*.012+V((0,0,.002));tr=transform(p,frame_from_z(d))
   tube(g,[(0,0,0),p],[.0012,.0008],M["rho_pedicel"],6)
   ellipsoid(g,(0,0,.009),(.0037,.0037,.010),M["rho_capsule"],10,7,tr)
   tube(g,[(0,0,.017),(0,0,.023)],[.0005,.00024],M["rho_capsule"],5,tr)
 else:
  # Three-loculed developing capsule; ellipsoid sectors with sutures.
  N=36;rows=[]
  for k in range(1,10):
   phi=-PI/2+PI*k/10; row=[]
   for j in range(N):
    a=TAU*j/N;r=.014*(1+.065*math.cos(3*a))
    row.append(g.vertex((math.cos(phi)*r*math.cos(a),math.cos(phi)*r*math.sin(a),.015+.016*math.sin(phi))))
   rows.append(row)
  b=g.vertex((0,0,-.001));top=g.vertex((0,0,.031))
  for j in range(N):j2=(j+1)%N;g.face((b,rows[0][j2],rows[0][j]),M["cam_capsule"]);g.face((rows[-1][j],rows[-1][j2],top),M["cam_capsule"])
  for i in range(len(rows)-1):
   for j in range(N):j2=(j+1)%N;g.quad(rows[i][j],rows[i][j2],rows[i+1][j2],rows[i+1][j],M["capsule_suture"] if j%12==6 else M["cam_capsule"])
  tube(g,[(0,0,0),(0,0,.002)],[.002,.0015],M["sepal"],6)
 return g

def pioneer_geo(rho,cfg,variant,M):
 """Old leaf cohort on a temporary active-growth station, no woody proxy.
 Both have real petioles rooted at the existing axis, which remains after leaf turnover.
 """
 rng=random.Random(cfg["seed"]+variant*14213+4);g=Geo();N=3 if rho else 1
 for i in range(N):
  phi=i*2.3999632297+variant*.79+rng.uniform(-.12,.12)
  L=rng.uniform(cfg["leaf_min"],cfg["leaf_max"])*.90
  W=min(.045,L*rng.uniform(.26,.34)) if rho else min(.06,L*rng.uniform(.44,.55))
  petiole=rng.uniform(.01,.018) if rho else rng.uniform(.006,.009)
  tilt=rng.uniform(-.21,.65);first=len(g.v)
  leaf(g,rho,(0,0,0),phi,L,W,petiole,tilt,rng,M,young=bool(variant%3==0))
  shape_juvenile_leaf(g,first,len(g.v),rho,phi,L,W,petiole,tilt,variant,i)
 return g

def upper_individual_leaf_geo(rho,cfg,variant,M):
 """One true photosynthetic blade and actual finite modelled petiole.
 Unlike the old large adult spray donor, local +X is a single leaf on
 the actual alternating upper leader station.
 """
 rng=random.Random(cfg['seed']+variant*3011+93037);g=Geo()
 L=rng.uniform(.073,.119) if rho else rng.uniform(.044,.084)
 W=L*rng.uniform(.285,.34) if rho else L*rng.uniform(.45,.54)
 lp=rng.uniform(.011,.018) if rho else rng.uniform(.0065,.010)
 # Natural juvenile blades do not all stand steeply erect like rigid
 # spears. Rhodo leathery leaves include gently inclined/drooping blades;
 # Camellia remains somewhat more erect but naturally varied.
 tilt=rng.uniform(-.42,.22) if rho else rng.uniform(-.15,.39)
 leaf(g,rho,(0,0,0),0.,L,W,lp,tilt,rng,M,True)
 # Preserve the actual complete 3-ring/6-vertex petiole and physical
 # attachment exactly. Bend all distal blade/vein vertices consistently,
 # not a separate fake textured region or a cut silhouette.
 for i,v in enumerate(g.v):
  if i<18:continue
  u=max(0.,min(1.,(math.sqrt(sum(x*x for x in v))-lp)/L))
  sag=L*(.045 if rho else .027)*(.84+.16*math.sin(variant*3.1))*u**2.2
  twist=L*.006*math.sin(variant*2.4)*math.sin(PI*u)
  g.v[i]=(v[0],v[1]+twist,v[2]-sag)
 assert g.leaf_count==1 and len(g.leaf_pivots)==1
 return g

def juvenile_upper_leaf_geo(rho,cfg,variant,M):
 # Keep the permanent adult second-year donor and exact 18 petiole vertices.
 # Juvenile R. arboreum displays crowded broad leathery oblong/oblanceolate
 # blades rather than the narrow, arrow-like previous upper donor.
 g=upper_individual_leaf_geo(rho,cfg,variant,M)
 if not rho:
  # New Camellia juvenile-only gentle flex; adult second annual donor
  # remains unchanged and actual petiole/attachment geometry is retained.
  rng=random.Random(cfg['seed']+variant*3011+93037)
  L=rng.uniform(.044,.084);W=L*rng.uniform(.45,.54);lp=rng.uniform(.0065,.010);tilt=rng.uniform(-.15,.39)
  return shape_juvenile_leaf(g,0,len(g.v),False,0.,L,W,lp,tilt,variant)
 rng=random.Random(cfg['seed']+variant*3011+93037)
 L=rng.uniform(.073,.119);W=L*rng.uniform(.285,.34);lp=rng.uniform(.011,.018);tilt=rng.uniform(-.42,.22)
 # Same actual petiole frame; local x along the length, y across blade.
 x=V((1,0,tilt)).normalized();y=V((0,1,0));z=x.cross(y).normalized()
 # Subtle relative broadening to 0.35–0.40 aspect, maximum width above
 # middle; short rounded distal acumen, entire softly revolute margins.
 target=min(.045,L*(.355+.038*(.5+.5*math.sin(variant*2.12))))
 for i,p in enumerate(g.v):
  if i<18:continue
  q=V(p);xx=q.dot(x);yy=q.dot(y);zz=q.dot(z)
  u=max(0.,min(1.,(xx-lp)/L));edge=math.sin(PI*u)**.55
  broaden=1+(target/W-1)*edge*(.91+.18*u)
  # Supple distal droop, maximum on the terminal half, not on the seat.
  sag=L*(.045+.026*(.5+.5*math.sin(variant*2.41)))*u**2.1
  roll=.017*target*edge*(abs(yy)/max(W*.5,.0001))**1.6
  # A rounded blade broadens in the distal shoulder and closes naturally
  # at the original acuminate apex, with all actual veins moving together.
  shoulder=1+.09*math.sin(PI*u)*max(0.,(u-.37)/.63)
  g.v[i]=tuple(x*xx+y*(yy*broaden*shoulder)+z*(zz-sag-roll))
 return g

def cam_corolla_senescence_fields(g,members):
 # C. japonica petals are basally joined to the androecium. Leave the
 # original calyx/style and their coordinates intact; one adnate corolla
 # unit releases at the existing first .64 threshold / original date.
 # Restrained loss of turgor prior to whole-corolla abscission.
 inds=tuple(i for q in members for i in q)+tuple(g.cam_corolla_adnate_ids)
 assert len(set(inds))==len(inds);selected=set(inds);fixed=set(g.cam_corolla_fixed_ids)
 assert fixed<=selected
 fields=[(p,2.,0.)for p in g.v];threshold=.64;base=(0.,0.,.0025)
 for i in inds:
  q=V(g.v[i]);w=q
  if i not in fixed and i in g.cam_petal_frames:
   u,v,X,Y,O,phase=g.cam_petal_frames[i];X=V(X);Y=V(Y);O=V(O);t=max(0.,(u-.22)/.78)
   d=q-O;rad=d.dot(X);across=d.dot(Y)
   radial_pull=.075*t*t*max(0.,rad-.0062)
   edgecurl=.0014*t*t*abs(v)**2*math.sin(phase+v*2)
   droop=(.0042+.0020*math.sin(phase)**2)*t**1.65
   w=q-X*radial_pull-Y*(across*.085*t)+V((0,0,-droop+edgecurl))
  elif i not in fixed:
   # Filament/anther and annular tissue remain part of the actual unit;
   # tiny upper-tissue wilt, no violent center collapse.
   t=smooth_cam((q.z-.009)/.020);w=q+V((0,0,-.0011*t))
  fields[i]=(tuple(w),threshold,1.)
 assert all(sum(i in selected for i in f)in (0,len(f))for f in g.f)
 g.senescence_members=[(inds,base,threshold)];g.senescence_fields=fields
 return g

def rho_bell_senescence_fields(g,members):
 # Each original fused corolla is a distinct real member, released at
 # exactly the old staggered original local thresholds. Pedicels, calyx,
 # ovary, stamens and style retain their authentic separate geometry.
 fields=[(p,2.,0.)for p in g.v];selected=set();g.senescence_members=[]
 for j,ids in enumerate(members):
  inds=tuple(ids);assert not selected.intersection(inds);selected.update(inds)
  basal=inds[:100];base=tuple(sum(g.v[k][z]for k in basal)/len(basal)for z in range(3))
  threshold=.64+.33*((j*5)%len(members))/max(1,len(members)-1)
  for i in inds:
   t,a,X,Y,Z,O,scale,roll=g.rho_bell_frames[i];q=V(g.v[i])
   if i in basal:fields[i]=(g.v[i],threshold,1.);continue
   radial=V(X)*math.cos(a)+V(Y)*math.sin(a);u=smooth_cam((t-.22)/.78)
   # Local bell wall loses turgor distally, slightly inward toward tube,
   # with restrained irregular lobe curl and actual gravity-directed droop.
   pull=scale*.0024*u*(.83+.17*math.cos(5*a))
   lipcurl=scale*.0014*u*u*math.sin(5*a+roll)
   q2=q-radial*pull+V(Z)*(scale*(-.0020*u+lipcurl))+V((0,0,-scale*.0036*u**1.5))
   fields[i]=(tuple(q2),threshold,1.)
  g.senescence_members.append((inds,base,threshold))
 assert all(sum(i in selected for i in f)in(0,len(f))for f in g.f)
 g.senescence_fields=fields
 return g

def local_anthesis_donor(cfg,variant,rho,M):
 """Capture actual revised corolla shell member vertex ranges.
 Existing RNG and local onset/finish clocks retain asynchronous opening;
 actual fused Rhodo bells and Cam obovate petals have species morphology.
 """
 members=[];key='rose_bell' if rho else 'petal';original=globals()[key]
 def record(g,*args,**kwargs):
  lo=len(g.v);original(g,*args,**kwargs);hi=len(g.v)
  ids=[i for i in range(lo,hi) if i in g.folded_v]
  assert ids;members.append(ids)
 globals()[key]=record
 try:g=rho_truss(cfg,variant,M) if rho else cam_flower(cfg,variant,M)
 finally:globals()[key]=original
 assert len(members)==(19 if rho else 6+variant%2)
 rng=random.Random(cfg['seed']+variant*931+2127);fields=[(0.,1.) for p in g.v];owned=set()
 for j,ids in enumerate(members):
  if rho:
   onset=(0. if j==0 else .03 if j<=6 else .085)+rng.uniform(0.,.048 if j<=6 else .105)
   finish=max(onset+.65,min(1.,.91+.38*onset+rng.uniform(.015,.05)))
  else:
   onset=rng.uniform(0.,.035)+(.023 if j%2 else 0.)
   finish=min(1.,.982+.30*onset+rng.uniform(0.,.012))
  assert 0<=onset<finish<=1
  for i in ids:assert i not in owned;owned.add(i);fields[i]=(onset,finish)
 assert owned==set(g.folded_v)
 g.anthesis_fields=fields
 # Original actual corolla shell members (not the calyx or reproductive
 # structures) acquire a second independent physical aging field.
 # Bell base ring (two 50-fold shells) / petal's first 9 paired vertices.
 seats=[]
 for ids in members:
  basal=ids[:100 if rho else 18]
  base=tuple(sum(g.v[k][z] for k in basal)/len(basal) for z in range(3))
  seats.append((ids,base))
 if rho:rho_bell_senescence_fields(g,members)
 else:cam_corolla_senescence_fields(g,members)
 return g


def detached_original_member_geo(g,member,progress,actual_vertices=None):
 # The exact real original member's faces and material indices, not
 # a recreated generic bell/leaf, scale proxy, or complete flower.
 inds,base,threshold=g.senescence_members[member]
 weight=max(0.,min(1.,progress/threshold));out=Geo();remap={j:k for k,j in enumerate(inds)}
 for j in inds:
  original=V(g.v[j]);wilt=V(g.senescence_fields[j][0]);expected=original+(wilt-original)*weight
  # Optional actual evaluated native pose at last attached frame. Source
  # proof must preserve exact mapped topology, native author compares the
  # actual visible source position to the analytic donor field first.
  pos=V(actual_vertices[j]) if actual_vertices is not None else expected
  assert (pos-expected).length<.000003
  new_id=out.vertex(pos-V(base))
  if j in g.rho_mature_leaf_metres:
   out.rho_mature_leaf_metres[new_id]=g.rho_mature_leaf_metres[j]
   out.rho_mature_leaf_uv[new_id]=g.rho_mature_leaf_uv[j]
  if j in g.cam_petal_metres:
   out.cam_petal_metres[new_id]=g.cam_petal_metres[j]
   out.cam_petal_uv[new_id]=g.cam_petal_uv[j]
  if j in g.rho_bell_metres:
   out.rho_bell_metres[new_id]=g.rho_bell_metres[j]
   out.rho_bell_uv[new_id]=g.rho_bell_uv[j]
  if j in g.cam_leaf_metres:
   out.cam_leaf_metres[new_id]=g.cam_leaf_metres[j]
   out.cam_leaf_uv[new_id]=g.cam_leaf_uv[j]
 for f,mat in zip(g.f,g.mi):
  inside=sum(j in remap for j in f);assert inside in (0,len(f))
  if inside:out.face(tuple(remap[j] for j in f),mat)
 assert len(out.v)==len(inds) and len(out.f)>0
 return out,tuple(base),tuple(inds),threshold


def capsule_dehiscence_geo(rho,cfg,variant,M):
 # Outer closed donor is generated by the exact original fruit source.
 # Preserve every exterior original face and its exact point coordinates,
 # duplicating only shared seam vertices into actual independent valves.
 # Camellia 3 locules, thick woody wall; representative Rhododendron
 # 5-valved cylindrical capsule (genus typical) with small sample seeds.
 from collections import Counter
 old=fruit_geo(rho,cfg,variant,M);g=Geo();fields={}
 def add(p,target=None,delay=0.,seed=0.):
  i=g.vertex(p);fields[i]=(tuple(p) if target is None else tuple(target),delay,seed);return i
 def rotate(q,axis,theta):
  c=math.cos(theta);s=math.sin(theta)
  return q*c+axis.cross(q)*s+axis*(axis.dot(q)*(1-c))
 def valve(face_ids,center,hinge,axis,angle,thick,delay,capsule_id,valve_id):
  inds=sorted({j for f in face_ids for j in old.f[f]})
  outer={};inner={};base=V(hinge);centre=V(center);ax=V(axis).normalized()
  for i in inds:
   q=V(old.v[i]);ins=q-(q-centre).normalized()*thick
   outer[i]=add(q,base+rotate(q-base,ax,angle),delay)
   inner[i]=add(ins,base+rotate(ins-base,ax,angle),delay)
  edge=Counter();orientation={}
  for fi in face_ids:
   f=old.f[fi];g.capsule_original_face_map[fi]=len(g.f);g.face(tuple(outer[j]for j in f),old.mi[fi])
   g.face(tuple(inner[j]for j in reversed(f)),M['capsule_inner'])
   for a,b in zip(f,f[1:]+f[:1]):
    k=tuple(sorted((a,b)));edge[k]+=1;orientation[k]=(a,b)
  for k,n in edge.items():
   assert n in (1,2)
   if n==1:
    a,b=orientation[k];g.quad(outer[b],outer[a],inner[a],inner[b],M['capsule_inner'])
  g.capsule_valves.append(dict(capsule=capsule_id,valve=valve_id,exact_original_outer_faces=tuple(face_ids),actual_outer_vertices=tuple(outer.values()),actual_inner_vertices=tuple(inner.values()),actual_hinge=tuple(base),delay=delay,angle_rad=angle))
 def unchanged_submesh(face_ids):
  inds=sorted({j for f in face_ids for j in old.f[f]});mapping={i:add(old.v[i])for i in inds}
  for fi in face_ids:
   g.capsule_original_face_map[fi]=len(g.f);g.face(tuple(mapping[j]for j in old.f[fi]),old.mi[fi])
 def seed(center,r,tx):
  temp=Geo();ellipsoid(temp,center,r,M['capsule_seed'],7,5,tx);off=len(g.v)
  for p in temp.v:add(p,seed=1.)
  for f,mat in zip(temp.f,temp.mi):g.face(tuple(off+j for j in f),mat)
  g.capsule_seed_ids.append(tuple(range(off,len(g.v))))
 if rho:
  # Exact original source blocks: each fruit pedicel (8 faces) + actual
  # original narrow capsule ellipsoid (70 faces) + style (7 faces).
  assert len(old.v)==9*84 and len(old.f)==9*85
  for k in range(9):
   f0=k*85;v0=k*84
   unchanged_submesh(tuple(range(f0,f0+8))+tuple(range(f0+78,f0+85)))
   a=k*TAU/9;direction=V((.66*math.cos(a),.66*math.sin(a),.75)).normalized()
   origin=direction*.012+V((0,0,.002));xyz=frame_from_z(direction);tx=transform(origin,xyz)
   hinge=old.v[v0+12];center=tx((0,0,.009))
   for j in range(5):
    sector=range(2*j,2*j+2);phi=TAU*(2*j+1)/10
    face_ids=[f0+8+2*n+k0 for n in sector for k0 in (0,1)]
    face_ids.extend(f0+8+20+row*10+n for row in range(5)for n in sector)
    tangent=xyz[0]*(-math.sin(phi))+xyz[1]*math.cos(phi)
    valve(face_ids,center,hinge,tangent,.47+.06*math.sin(k+j*1.7),.00055,.025*((j*3)%5),k,j)
    # Numerous real seeds in the taxon. Model a visibly representative
    # small sample (three per valve), not the complete seed count.
    for n in range(3):
     z=.0045+.0043*n;rr=.0014;angle=phi+(n-1)*.16
     seed((rr*math.cos(angle),rr*math.sin(angle),z),(.00048,.00045,.00115),tx)
 else:
  # Original Cam mesh: 9 latitude rows x36 + two poles; outer capsule
  # faces form three exact 12-sector groups, stem remains exact.
  assert len(old.v)>=326 and len(old.f)>=360
  unchanged_submesh(tuple(range(360,len(old.f))))
  centre=(0,0,.015);hinge=old.v[324]
  for j in range(3):
   sector=range(12*j,12*j+12);phi=TAU*(12*j+6)/36
   face_ids=[2*n+k0 for n in sector for k0 in (0,1)]
   face_ids.extend(72+row*36+n for row in range(8)for n in sector)
   tangent=(-math.sin(phi),math.cos(phi),0.)
   valve(face_ids,centre,hinge,tangent,.82+.08*math.sin(variant+j*1.4),.0055,.055*j,0,j)
   # One true botanical-sized seed per locule. Species can have 1-2.
   seed((.0042*math.cos(phi),.0042*math.sin(phi),.014),(.0033,.0033,.0045),lambda p:V(p))
 assert set(g.capsule_original_face_map)==set(range(len(old.f)))
 g.capsule_fields=[fields[i]for i in range(len(g.v))]
 assert len(g.capsule_valves)==(45 if rho else 3)
 return g

def second_year_branchlet_geo(rho,cfg,variant,M):
 """A real tapered continuation from a basal node on the old central
 vegetative twig; flower at its own distal endpoint, not the old calyx."""
 rng=random.Random(cfg['seed']+variant*6037+1251);phi=variant*2.399963229728653+rng.uniform(-.3,.3)+((0.5235987755982988, -1.0471975511965976, -0.5235987755982988, 2.6179938779914944, 2.0943951023931953, 0.0, 0.0, 0.0) if rho else (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0))[variant]
 az=V((math.cos(phi),math.sin(phi),0.));L=rng.uniform(.085,.127) if rho else rng.uniform(.055,.092)
 rise=.74 if rho else .48
 points=[V((0,0,0)),az*(L*.26)+V((0,0,L*rise*.26)),az*(L*.58)+V((0,0,L*rise*.65)),az*(L*.82)+V((0,0,L*rise))]
 g=Geo();tube(g,points,[.00165 if rho else .00135,.00125,.0009,.00062],M['twig_rho'] if rho else M['twig_cam'],8)
 tangent=(points[-1]-points[-2]).normalized()
 leaves=[]
 # Two true alternate leaves on the actual separate branchlet centreline.
 for k,(i,t) in enumerate(((1,.24),(2,.55))):
  q=points[i].lerp(points[i+1],t);d=(points[i+1]-points[i]).normalized()
  # leaf petiole center resides just inside real new stem bark.
  r=(.00125*(1-t)+.0009*t) if i==1 else (.0009*(1-t)+.00062*t)
  leaves.append((tuple(q),tuple(d),r,(phi+k*2.399963229728653+.63)%TAU,(variant+k*3)%8))
 return g,tuple(points[-1]),tuple(tangent),leaves

def supported_new_individual_leaf_geo(rho,cfg,variant,M,host_radius):
 """Actual 3×6 petiole tube rings, not a whole blade rescale. The mature
 branchlet host radius supports a proportionate newly grown petiole and
 the basal center is unchanged; remaining blade/venation exact."""
 g=upper_individual_leaf_geo(rho,cfg,variant,M);assert len(g.leaf_pivots)==1 and len(g.v)>18
 limit=host_radius*.72
 for k in range(3):
  ids=range(k*6,(k+1)*6);pts=[V(g.v[i])for i in ids]
  center=V(tuple(sum(v[j]for v in pts)/6 for j in range(3)))
  maximum=max((q-center).length for q in pts);factor=min(1.,limit/maximum)
  for i,q in zip(ids,pts):g.v[i]=tuple(center+(q-center)*factor)
 g.fixed_renewal=True
 return g
