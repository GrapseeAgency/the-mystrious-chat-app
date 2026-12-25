"""Metric organ geometry for the two evergreen flowering trees.
Actual shell surfaces / veins / pedicels / corollas / stamens / sepals;
not textured cards, sprites, spheres for flowers, or proxy foliage.
"""
import math, random
from mathutils import Vector
PI=math.pi
TAU=2*PI
Z=Vector((0,0,1))
class Geo:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.leaf_count=0;self.folded_v={};self.leaf_ranges=[]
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

def leaf(g,rho,base,phi,length,width,petiole,tilt,rng,M,young=False):
 v0=len(g.v);f0=len(g.f);g.leaf_count+=1
 radial=Vector((math.cos(phi),math.sin(phi),0));x=(radial+V((0,0,tilt))).normalized()
 y=V((-math.sin(phi),math.cos(phi),0));z=x.cross(y).normalized();tx=transform(base,(x,y,z))
 vein_m=M["vein_rho"] if rho else M["vein_cam"]; under_m=M["rho_under"] if rho else M["cam_under"]
 up_mat=M["leaf_new"] if young else M[rng.choice(("leaf_dark","leaf_green","leaf_deep"))]
 tube(g,[(0,0,0),(petiole*.55,0,.001),(petiole,0,.0009)],[.0012 if rho else .0009,.001,.00075],vein_m,6,tx)
 L=length;W=width; phase=rng.uniform(0,TAU); nu=34 if rho else 48
 def blade(u,v,i=None):
  # Rhodo narrow-oblanceolate with recurved entire margin; Camellia
  # short-acuminate, serrulate dark glossy ellipse. Margin teeth not cartoon sawblade.
  if i is None:i=round(u*nu)
  profile=(math.sin(PI*u)**(.78 if rho else .66))*(.83+.34*u if rho else 1.03-.10*u)
  half=W*.5*max(.009,profile)
  if not rho:
   margin_amp=.0008*math.sin(PI*u)**.4*(1 if i%2==0 else -.86)
   half=max(.0002,half+margin_amp*abs(v)**5)
  else:
   half*=1+.017*math.sin(u*TAU*2+phase)*abs(v)**3
  center=.015*L*math.sin(PI*u)-.12*L*u**2.7 if rho else .028*L*math.sin(PI*u)-.045*L*u**3
  arch=(.061 if rho else .053)*W*math.sin(PI*u)*(1-v*v)
  roll=-(.075 if rho else .019)*W*(abs(v)**5)*math.sin(PI*u)
  furrow=-.00035*math.sin(PI*u)*math.exp(-v*v*25) if rho else .00016*math.sin(PI*u)*math.exp(-v*v*25)
  return (petiole+u*L,half*v,center+arch+roll+furrow+.0009*v*math.sin(PI*u)*math.sin(phase+u*4))
 shell_grid(g,blade,nu,6,up_mat,under_m,.0007 if rho else .00055,tx)
 def b(u,v,zoff):
  p=V(blade(u,v));p.z+=zoff;return p
 # Subtle prominent midrib and measurable branching lateral veins. 
 path=[b(u/12,0,.00046) for u in range(13)]
 tube(g,path,[.00052*(1-i/13)+.00008 for i in range(13)],vein_m,5,tx)
 # Lateral pairs as true thin surfaces: 18-23 Rhododendron / 7-9 Camellia.
 pairs=rng.randint(18,22) if rho else rng.randint(7,9)
 for k in range(pairs):
  u=.09+.77*(k+.5)/pairs
  for side in [-1,1]:
   uu=min(.975,u+(.085 if rho else .13))
   line=[b(u,0,.00039),b(u+(uu-u)*.2,side*.30,.00038),b(u+(uu-u)*.58,side*.64,.00035),b(uu,side*.90,.00031)]
   # Rhodo lateral veins are subdued; both blades have continuous petiole/midrib.
   tube(g,line,[.00012,.000105,.000075,.000025],M["leaf_vein_shadow"] if rho else vein_m,4,tx)

 # Source-only identity ledger for this exact finite leaf/petiole organ.
 g.leaf_ranges.append(dict(first_vertex=v0,last_vertex=len(g.v),first_face=f0,last_face=len(g.f),pivot=tuple(base),blade_length_m=float(L),blade_width_m=float(W),angle_rad=float(phi),blade_direction=tuple(x),blade_normal=tuple(z),juvenile=bool(young)))

RHO_ADULT_SPRAY_ENVELOPE_M=.420

def _append_transformed(target,source,fn):
 off=len(target.v);foff=len(target.f)
 target.v.extend(tuple(fn(V(v))) for v in source.v)
 target.f.extend(tuple(off+i for i in f) for f in source.f);target.mi.extend(source.mi);target.leaf_count+=source.leaf_count
 for q in source.leaf_ranges:
  target.leaf_ranges.append(dict(**{k:v for k,v in q.items() if k not in ('first_vertex','last_vertex','first_face','last_face','pivot','blade_direction','blade_normal')},first_vertex=q['first_vertex']+off,last_vertex=q['last_vertex']+off,first_face=q['first_face']+foff,last_face=q['last_face']+foff,pivot=tuple(fn(V(q['pivot']))),blade_direction=tuple((fn(V(q['blade_direction']))-fn(V((0,0,0)))).normalized()),blade_normal=tuple((fn(V(q['blade_normal']))-fn(V((0,0,0)))).normalized())))

def _rho_terminal_leaf_cluster(g,local_origin,axis_direction,stem_length,N,rng,M,variant,shoot_index):
 """True subordinate woody flush and terminal leaf rosette. Its mesh is linked
 to the original real twig; every petiole touches its own physical stem node.
 The individual leaf blade dimensions are Flora of China calibrated; no scale
 inflation, opacity bank, leafy blob or fake silhouette card.
 """
 sub=Geo();x,y,z=frame_from_z(axis_direction);tx=transform(local_origin,(x,y,z))
 tube(sub,[(0,0,0),(.004*math.sin(variant),0,stem_length*.35),(0,.003,stem_length*.70),(0,0,stem_length)],[.0035,.0029,.0022,.00175],M["twig_rho"],8)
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
  leaf(sub,True,seat,angle,L,W,Lp,tilt,rng,M,young=False)
 _append_transformed(g,sub,tx)

def foliage_geo(rho,cfg,variant,M,renewal=False):
 rng=random.Random(cfg["seed"]+variant*12407+(99 if renewal else 0));g=Geo(); S=cfg["shoot_length"]*rng.uniform(.91,1.035)
 if not renewal:
  tube(g,[(0,0,0),(0,0,S*.32),(0,0,S*.68),(0,0,S)],[.0048 if rho else .0038,.0035,.0025,.0021],M["twig_rho"] if rho else M["twig_cam"],8)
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
  leaf(g,rho,V((0,0,S*u)),angle,L,W,Lp,tilt,rng,M,young=renewal)
 if rho and not renewal:
  # Staggered vegetative side branches below the central floral seat. A terminal
  # flower stays at the original central stem end S, with no scaled corolla.
  for j in range(1 if variant in (0,2,4,6) else 2):
   u=(.34,.61)[j]+rng.uniform(-.04,.04);phi=variant*2.399963+j*3.03+rng.uniform(-.28,.28)
   direction=V((math.cos(phi)*.82,math.sin(phi)*.82,rng.uniform(.33,.68))).normalized()
   ll=rng.uniform(.100,.151)
   _rho_terminal_leaf_cluster(g,V((0,0,S*u)),direction,ll,rng.randint(7,9),rng,M,variant,j)
 return g,S

def rose_bell(g,origin,direction,rng,M,scale=1,roll=0.):
 # Five fused lobes; five near-basal nectar pouches; subtly indented lip.
 x,y,z=frame_from_z(direction);x,y=x*math.cos(roll)+y*math.sin(roll),-x*math.sin(roll)+y*math.cos(roll)
 tx0=transform(origin,(x,y,z));tx=lambda p:tx0(V(p)*scale)
 # tiny sepals, right at the floral base.
 for k in range(5):
  a=TAU*k/5
  v1=g.vertex(tx((.003*math.cos(a-.25),.003*math.sin(a-.25),0)))
  v2=g.vertex(tx((.005*math.cos(a),.005*math.sin(a),.003)))
  v3=g.vertex(tx((.003*math.cos(a+.25),.003*math.sin(a+.25),0)))
  g.face((v1,v2,v3),M["sepal"])
 rings=[]; inner=[]; N=50
 profile=[(.000,.0040),(.004,.0050),(.010,.0066),(.017,.0092),(.024,.0131),(.029,.0169),(.034,.0189),(.038,.0200)]
 for k,(zz,r) in enumerate(profile):
  out=[];inside=[];t=k/(len(profile)-1)
  for j in range(N):
   a=TAU*j/N; lobes=math.cos(5*a);w=(1+.10*lobes*t*t*t+.017*math.cos(a*11+roll)*t)
   pouch=.0007*max(0,math.cos(5*a))*math.exp(-((t-.20)/.20)**2)
   depth=zz+(t**5)*(.0024*lobes-.0009*math.cos(10*a))
   q=V(((r*w+pouch)*math.cos(a),(r*w+pouch)*math.sin(a),depth))
   qi=V(((r*w+pouch-.00032)*math.cos(a),(r*w+pouch-.00032)*math.sin(a),depth+.00016))
   # Five-lobed bell opens by expanding its actual distal corolla wall, not
   # scaling the whole pedicel/truss. Basal pouches remain nearly unchanged.
   oo=g.vertex(tx(q));ii=g.vertex(tx(qi));out.append(oo);inside.append(ii)
   contraction=1-(.57+.035*math.sin(roll))*t**1.45
   extension=.0055*t**3
   g.folded_v[oo]=tuple(tx((q.x*contraction,q.y*contraction,q.z+extension)))
   g.folded_v[ii]=tuple(tx((qi.x*contraction,qi.y*contraction,qi.z+extension)))
  rings.append(out);inner.append(inside)
 for k in range(len(rings)-1):
  for j in range(N):
   j2=(j+1)%N
   g.quad(rings[k][j],rings[k][j2],rings[k+1][j2],rings[k+1][j],M["rho_petals"])
   fleck=(k in (2,3,4) and (j%10 in (0,1) and rng.random()<.38))
   im=M["rho_fleck"] if fleck else (M["rho_throat"] if k<3 else M["rho_petals_inside"])
   g.quad(inner[k][j2],inner[k][j],inner[k+1][j],inner[k+1][j2],im)
 for a,b in [(rings[-1],inner[-1]),(inner[0],rings[0])]:
  for j in range(N):j2=(j+1)%N;g.quad(a[j],a[j2],b[j2],b[j],M["rho_petals_inside"])
 # Ten unequal stamens and a longer single style.
 for k in range(10):
  a=TAU*k/10; h=rng.uniform(.019,.027); r=.0065
  path=[(.0015*math.cos(a),.0015*math.sin(a),.0025),(.004*math.cos(a),.004*math.sin(a),h*.55),(r*math.cos(a),r*math.sin(a),h)]
  tube(g,path,[.00029,.00022,.00016],M["rho_filament"],5,tx)
  ellipsoid(g,(r*math.cos(a),r*math.sin(a),h),(.00085,.00065,.0012),M["rho_anther"],7,4,tx)
 tube(g,[(0,0,.001),(.0006,-.0006,.019),(.0012,-.001,.032)],[.0005,.0004,.00025],M["rho_filament"],6,tx)
 ellipsoid(g,(.0012,-.001,.032),(.00095,.00095,.0006),M["rho_stigma"],7,4,tx)

def rho_truss(cfg,variant,M):
 rng=random.Random(cfg["seed"]+variant*4019);g=Geo(); places=[(0.,0.)]
 # 1 + 6 + 12 = 19 flowers, dense terminal inflorescence.
 for n,polar in ((6,.69),(12,1.18)):
  for i in range(n):places.append((TAU*i/n+(polar*.36)+rng.uniform(-.04,.04),polar+rng.uniform(-.07,.07)))
 for ang,pol in places:
  direction=V((math.sin(pol)*math.cos(ang),math.sin(pol)*math.sin(ang),math.cos(pol)))
  base=direction*rng.uniform(.010,.018)+V((0,0,.004))
  tube(g,[(0,0,0),(base*.55),base],[.0016,.0010,.00088],M["rho_pedicel"],6)
  rose_bell(g,base,direction,rng,M,rng.uniform(.88,1.10),rng.random()*TAU)
 return g

def petal(g,o,angle,R,W,mat,back,rng,tx):
 # A fleshy obovate cup petal with rounded/notched end. Curves vary independently.
 X=V((math.cos(angle),math.sin(angle),0));Y=V((-math.sin(angle),math.cos(angle),0));O=V(o)
 phase=rng.uniform(0,TAU)
 def pg(u,v,i):
  width=W*(.07+.93*math.sin(PI*u*.77)**.85)*(1-.27*u**7)
  radial=.003+R*u
  # Inner tube, open outward petals, cup edge lobes.
  zz=.002+.021*(1-math.exp(-5*u))-.006*u+.006*u*u*v*v + .0009*math.sin(v*6+phase)*u**3
  radial-=.0025*u**10*math.exp(-v*v*7)
  return (radial*X.x+width*.5*v*Y.x+O.x,radial*X.y+width*.5*v*Y.y+O.y,zz+O.z)
 def folded(q):
  # The fleshy camellia petals begin cupped around the filament column.
  # Rotate each blade about its own basal radial seat, progressively stronger
  # toward the petal tip. Overlap and thickness remain; never move the stamen.
  delta=q-O;radial=delta.dot(X);across=delta.dot(Y);u=max(0,min(1,(radial-.003)/R));a=1.22*(.62+.38*u)
  rr=radial-.003;zz=delta.z-.002
  rnew=max(.0012,.003+rr*math.cos(a)-zz*math.sin(a))
  znew=.002+rr*math.sin(a)+zz*math.cos(a)
  return O+X*rnew+Y*(across*(1-.20*u))+V((0,0,znew))
 shell_grid(g,pg,15,8,mat,back,.00048,tx,fold=folded)
def cam_flower(cfg,variant,M,origin=(0,0,0),direction=(0,0,1)):
 rng=random.Random(cfg["seed"]+variant*9919);g=Geo();tx=transform(origin,frame_from_z(direction))
 N=6+(variant%2);offset=rng.uniform(.0,TAU)
 # Nine imbricated basal bracts/sepals. Smaller outer, broader inner.
 for k in range(9):
  a=TAU*k/9+(.20 if k>4 else 0); p=V((.008*math.cos(a),.008*math.sin(a),.004))
  # actual rounded bract shell; not a generic sphere.
  def sep(u,v,i):
   r=.002+(.012 if k<4 else .016)*u
   w=max(.000045,.0065*math.sin(PI*u)**.57)
   return (r*math.cos(a)-v*w*math.sin(a),r*math.sin(a)+v*w*math.cos(a),.001+.007*u+.0018*u*v*v)
  shell_grid(g,sep,7,4,M["sepal"],M["cam_under"],.00035,tx)
 for k in range(N):
  a=offset+TAU*k/N+rng.uniform(-.055,.055)
  R=rng.uniform(.034,.044);W=rng.uniform(.021,.027)
  petal(g,(0,0,.001+(k%2)*.0008),a,R,W,M["cam_petal_light"] if k%3==0 else M["cam_petal"],M["cam_petal_back"],rng,tx)
 # Conjoined outer filaments visibly form a pale central tube; no yellow solid ball.
 tube(g,[(0,0,.001),(0,0,.007),(0,0,.013)],[.0046,.0061,.0060],M["cam_filament"],24,tx)
 for row,n in ((0,22),(1,19),(2,14),(3,11)):
  for k in range(n):
   a=TAU*k/n+row*.23; r=.0098-row*.00165; h=.0219+row*.002+rng.uniform(-.003,.002)
   a0=.0037*math.cos(a);b0=.0037*math.sin(a)
   tube(g,[(a0,b0,.006),(r*.62*math.cos(a),r*.62*math.sin(a),.014),(r*math.cos(a),r*math.sin(a),h)],[.00038,.00027,.00018],M["cam_filament"],5,tx)
   ellipsoid(g,(r*math.cos(a),r*math.sin(a),h),(.0007,.00054,.00112),M["cam_anther"],7,4,tx)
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
  # Camellia globose flower bud with imbricate, brown-tipped green scales.
  ellipsoid(g,(0,0,.013),(.011,.011,.013),M["bud_cam"],18,8)
  for k in range(9):
   a=TAU*k/9
   def sep(u,v,i):
    r=.003+.008*math.sin(PI*u)**.7
    w=max(.000045,.0046*math.sin(PI*u))
    return(r*math.cos(a)-v*w*math.sin(a),r*math.sin(a)+v*w*math.cos(a),.0008+.022*u)
   shell_grid(g,sep,8,5,M["bud_cam"],M["sepal"],.0004,lambda p:V(p))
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
  leaf(g,rho,(0,0,0),phi,L,W,petiole,rng.uniform(-.21,.65),rng,M,young=bool(variant%3==0))
 return g
