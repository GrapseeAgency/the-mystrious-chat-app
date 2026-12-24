"""Native source: independent species designs, mineral ground, persistent tree and timed original anatomy."""
from pathlib import Path
from mathutils import Vector, Quaternion
from math import sin, cos, pi, sqrt, atan2, exp
import bpy, math, random, hashlib, json, sys, array
from bisect import bisect_right
arg=sys.argv[sys.argv.index('--')+1:]; SPEC=Path(arg[0]); OUT=Path(arg[1]); assert not OUT.exists()
Q=json.loads(SPEC.read_text()); A=Q['kind']=='albizia'; H=Q['habit']; R=random.Random(Q['seed'])
V=Vector; Z=V((0,0,1)); O=V((0,0,0)); W=2*pi
bpy.ops.wm.read_factory_settings(use_empty=True)
D=bpy.data; S=bpy.context.scene
S.name=Q['name']+' | living specimen'
S.frame_start=1;S.frame_end=840
S.render.fps=24;S.render.resolution_x=540;S.render.resolution_y=920;S.render.resolution_percentage=100
S.render.engine='CYCLES'; S.cycles.samples=36;S.cycles.use_denoising=True
S.cycles.max_bounces=7;S.cycles.transmission_bounces=4;S.cycles.transparent_max_bounces=6
S.view_settings.view_transform='AgX';S.view_settings.exposure=.05
S['Scientific design basis']=Q['taxon'];S['Identity status']=Q['taxon_status'];S['Calendar scope']=Q['phenology']
S['Persistent stem setup']='Only one stem and branch graph. Elongation passes birth points in sequence; closed hidden tips exist for editability.'
def coll(n):
 q=D.collections.new(n);S.collection.children.link(q);return q
wood=coll('01 • living wood and rooted hierarchy'); leaf=coll('02 • compound leaves, actual petiole seats')
flow=coll('03 • native floral cohorts'); fruit=coll('04 • real fruit bodies and older capsules')
ground=coll('05 • mineral soil, forest-edge understory'); light=coll('06 • daylight and editable cameras')
def cut(x):return min(1.,max(0.,x))
def s(x):
 x=cut(x);return x*x*(3.-2.*x)
def ramp(x,a,b):return s((x-a)/(b-a))
def window(x,a,b,c,d):return ramp(x,a,b)*(1-ramp(x,c,d))
def interp(x,pts):
 i=min(len(pts)-2,max(0,bisect_right([p[0]for p in pts],x)-1))
 a,y=pts[i];b,z=pts[i+1];return y+(z-y)*cut((x-a)/(b-a))
def scalar_mat(n,c,rough=.58,trans=0):
 m=D.materials.new(n); m.diffuse_color=(*c,1.);m.use_nodes=True
 q=m.node_tree; p=q.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1.);p.inputs['Roughness'].default_value=rough
 if trans:
  out=q.nodes.get('Material Output'); g=q.nodes.new('ShaderNodeBsdfTranslucent');g.inputs[0].default_value=(*c,1.)
  mix=q.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=trans
  q.links.new(p.outputs[0],mix.inputs[1]);q.links.new(g.outputs[0],mix.inputs[2]);q.links.new(mix.outputs[0],out.inputs[0])
 return m
def substrate(n,a,b,detail,size,fac=.32):
 m=scalar_mat(n,a,.86); t=m.node_tree;l=t.links;p=t.nodes.get('Principled BSDF')
 tc=t.nodes.new('ShaderNodeTexCoord');v=t.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=fac if isinstance(fac,tuple)else(1,1,1)
 l.new(tc.outputs['Object'],v.inputs[0]); no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=size;no.inputs['Detail'].default_value=detail;l.new(v.outputs[0],no.inputs[0])
 r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.24;r.color_ramp.elements[0].color=(*a,1)
 r.color_ramp.elements[1].position=.79;r.color_ramp.elements[1].color=(*b,1)
 l.new(no.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
 hi=t.nodes.new('ShaderNodeTexNoise');hi.inputs['Scale'].default_value=size*7;l.new(v.outputs[0],hi.inputs[0])
 bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.27;bu.inputs['Distance'].default_value=.018
 l.new(hi.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],p.inputs['Normal']);return m
bark=substrate('Mature lenticelled gray-brown bark' if A else 'Thin pale gray-cinnamon bark and shallow scaling',
 (.082,.060,.038)if A else(.105,.072,.051),(.24,.176,.118)if A else(.29,.223,.166),3.5,8.,(1.9,1.9,.44 if A else .63))
twig=substrate('Native green-gray current twig',(.042,.049,.025),(.14,.102,.057),2,17,(1,1,.6))
greens=[scalar_mat(n,c,.49,.18)for n,c in (
 ('Sun leaf upper',(.059,.19,.021) if A else (.061,.201,.042)),('Mid crown leaf',(.038,.135,.019) if A else (.042,.150,.027)),
 ('Folded or young leaf',(.093,.218,.036) if A else (.100,.238,.047)),('Rachis and rachillae',(.100,.138,.032)),
 ('Soft leaf underside',(.066,.148,.044)),('Cuticle vein',(.116,.200,.049)))]
filament=[scalar_mat(n,c,.5,.18)for n,c in (
 ('Cream at stem of filament',(.88,.58,.50)),('Pink transition',(.72,.135,.239)),('Rose silk outer tip',(.80,.048,.176)),
 ('Blush outer tip',(.90,.235,.354)),('Calyx and green floral pedicel',(.10,.17,.030)))]
violet=[scalar_mat(n,c,.49,.22)for n,c in (
 ('Violet tube shaded base',(.153,.041,.304)),('Lilac open corolla',(.29,.111,.57)),
 ('Outer blue violet petal margin',(.209,.062,.49)),('Fine pale inner petal throat',(.57,.323,.67)),
 ('Green-maroon split calyx',(.155,.076,.077)),('Cream fertile anthers',(.78,.56,.336)))]
pod_green=scalar_mat('Unripe fruit skin',(.109,.183,.038),.62,.09)
pod_edge=scalar_mat('Raised natural fruit seam',(.246,.161,.067),.72)
pod_dry=substrate('Fibrous tan retained legume valve'if A else 'Lenticelled woody capsule exterior',(.13,.071,.029),(.34,.213,.099),2.3,21,(1.5,.8,1.0))
sand=substrate('Humic mottled earth'if A else 'Warm oxidized Cerrado soil',(.125,.087,.058)if A else(.238,.106,.041),(.28,.205,.139)if A else(.434,.223,.083),4,4.3)
grassm=scalar_mat('Dry ground blades, low saturation',(.115,.105,.043)if not A else(.071,.115,.032),.9,.08)
st=scalar_mat('Quartz and weathered small pebbles',(.21,.182,.132),.93)
class G:
 def __init__(self):self.p=[];self.f=[];self.m=[];self.flat=[]
 def face(self,poly,mat):self.f.append(tuple(poly));self.m.append(mat)
 def tube(self,path,radii,N=6,mat=0,ripple=0):
  p0=len(self.p)
  for i,(z,r)in enumerate(zip(path,radii)):
   axis=(path[min(len(path)-1,i+1)]-path[max(0,i-1)])
   if axis.length<1.e-8:axis=Z
   axis=axis.normalized();w=(V((0,1,0))if abs(axis.z)>.86 else Z).cross(axis).normalized(); v=axis.cross(w)
   for k in range(N):
    a=W*k/N;d=r*(1+ripple*sin(k*1.84+i*.8));self.p.append(tuple(z+d*(cos(a)*w+sin(a)*v)))
  for i in range(len(path)-1):
   for j in range(N):
    k=(j+1)%N;self.face((p0+i*N+j,p0+i*N+k,p0+(i+1)*N+k,p0+(i+1)*N+j),mat[i]if isinstance(mat,list)else mat)
  self.face(tuple(p0+k for k in reversed(range(N))),mat[0]if isinstance(mat,list)else mat)
  self.face(tuple(p0+(len(path)-1)*N+k for k in range(N)),mat[-1]if isinstance(mat,list)else mat)
 def mesh(self,n,mats):
  m=D.meshes.new(n);m.from_pydata(self.p,[],self.f);m.update()
  for mat in mats:m.materials.append(mat)
  m.polygons.foreach_set('material_index',self.m)
  for p in m.polygons:p.use_smooth=len(p.vertices)<8
  return m
def obj(n,m,c):
 o=D.objects.new(n,m);c.objects.link(o);return o
def elong(a,b,rt):return max(0,min(1,(a-b)/rt))
def heading(a):return V((cos(a),sin(a),0))
class Axis:
 def __init__(self,n,parent,t,end,born,life,girth,amplitude,rng,root=False):
  self.n=n;self.par=parent;self.t=t;self.end=V(end);self.b=born;self.span=life;self.r=girth;self.tw=amplitude;self.ph=rng;self.root=root
  self.children=[];self.depth=(parent.depth+1 if parent else 0); self.a=atan2(end[1],end[0])
  if parent: parent.children.append(self)
 def e(self,age):
  f=elong(age,self.b,self.span);return f**(.79 if self.depth<2 else .88)
 def rad(self,t,age):
  grown=self.e(age)
  thick=(.00125*self.r/.225+(.29*grown+.71*cut((age-self.b)/(1.-self.b)))**.66)
  return max(.000018,self.r*thick*(1-.91*t**1.22)*(1+(.17 if self.depth==0 else .05)*exp(-t*16)))
 def local(self,t):
  D=self.end; h=heading(self.a+pi/2.)
  b=(sin(t*pi)*self.tw+.15*self.tw*sin(W*t+self.ph)*sin(pi*t))
  if not self.par and not self.root:
   return V((D.x*t+b,D.y*t+.4*b,D.z*t))
  arch=(.20 if A else .152)*max(.05,D.z)*sin(pi*t)
  return V((D.x*t,D.y*t,D.z*t+arch))+h*b
 def point(self,t,age,f):
  q=min(t,self.e(age));o=self.local(q)
  if self.par:o+=self.par.point(self.t,age,f)
  gustz=max(0,o.z); fx=max(0, o.z-(self.par.point_quiet(self.t,age).z if self.par else 0))
  if not self.root:
   u=(.00115 if self.depth<2 else .0081)*fx*max(.12,q)
   o+=V((u*sin(.129*f+self.ph),.73*u*sin(.183*f+self.ph*.44),.12*u*cos(.201*f+self.ph)))
  return o
 def point_quiet(self,t,age):
  return self.local(min(t,self.e(age)))+(self.par.point_quiet(self.t,age)if self.par else O)
 def points(self,age,f,n=12):
  pp=[self.point(i/(n-1),age,f)for i in range(n)]
  # Small numerical separation for latent un-emerged ring topology.
  if all((x-pp[0]).length<2.e-8 for x in pp):pp=[pp[0]+Z*i*1.e-7for i in range(n)]
  return pp
axes=[]
def make(parent,t,end,born,life,r,tw,root=False):
 q=Axis(len(axes),parent,t,end,born,life,r,tw,R.uniform(0,W),root);axes.append(q);return q
tr=make(None,0,(-.16,.16,3.35 if A else 3.62),0,.46,.236 if A else .205,.12)
# Unequal root toes from the same woody collar into the soil, not a floating cylinder.
for j in range(6):
 h=heading(j*W/6+R.uniform(-.22,.24))
 vp=h*R.uniform(.45,.85)+V((0,0,-.133))
 make(tr,.006,vp,.012,R.uniform(.29,.46),R.uniform(.034,.062),R.uniform(.007,.03),True)
# Spread and altitude are hand staged; no even balloon or axis-aligned crown.
count=7 if A else 8
prim=[]
for i in range(count):
 a=(i*W/count)+R.uniform(-.33,.31);low=i in (0,4);t=R.uniform(.60,.81)if low else R.uniform(.78,.978)
 h=heading(a)
 reach=R.uniform(2.4,3.46)if A else R.uniform(1.95,2.98);rise=R.uniform(1.43,2.52)if A else R.uniform(2.1,3.48)
 p=make(tr,t,h*reach+Z*rise,R.uniform(.265,.37),R.uniform(.41,.50),R.uniform(.079,.115),R.uniform(.08,.2));prim.append(p)
 for j in range(R.randint(4,5)):
  t=.39+j*.135+R.uniform(-.038,.038)
  a2=a+(-1 if j%2 else 1)*R.uniform(.53,1.47)
  if j>=3:a2=a+R.uniform(-.71,.71)
  q=make(p,t,heading(a2)*R.uniform(.78,1.50)+Z*R.uniform(.29,1.01 if A else 1.13),p.b+R.uniform(.18,.27),R.uniform(.19,.29),R.uniform(.031,.058),R.uniform(.036,.11))
  for k in range(R.randint(3,5)):
   ti=.32+k*.145+R.uniform(-.052,.052)
   a3=a2+(-1 if k%2 else 1)*R.uniform(.55,1.32)
   h3=heading(a3)*R.uniform(.25,.74)+Z*R.uniform(.16,.59 if A else .78)
   sp=make(q,ti,h3,q.b+R.uniform(.10,.24),R.uniform(.15,.25),R.uniform(.011,.023),R.uniform(.013,.048))
   for z in range(R.randint(2,3)):
    tt=.51+z*.19+R.uniform(-.063,.062)
    a4=a3+(-1 if z%2 else 1)*R.uniform(.31,1.22)
    make(sp,tt,heading(a4)*R.uniform(.18,.51)+Z*R.uniform(.07,.32 if A else .44),sp.b+R.uniform(.07,.13),R.uniform(.13,.18),R.uniform(.0044,.010),R.uniform(.007,.032))
# Juvenile branches remain in the same trunk graph but are not decorative mature grafts.
for i,(t,a,span,sz)in enumerate(((.090,.15,.18,.45),(.159,2.71,.22,.55),(.251,-1.1,.23,.66),(.345,.75,.22,.63),(.412,2.97,.29,.51))):
 p=make(tr,t,heading(a)*sz+Z*(.38 if i<3 else .49),.06+i*.026,span,.026-.002*i,.02)
 make(p,.70,heading(a+.84)*.24+Z*.24,p.b+.12,.18,.009,.015)
def age(f):
 return interp(f,((1,.032),(48,.077),(108,.147),(175,.245),(245,.431),(315,.632),(380,.867),(451,1.),(840,1.)))
ages=[1,15,30,48,70,90,108,132,154,175,198,220,245,270,290,315,338,362,380,401,425,451]
wind=sorted(set(ages+list(range(462,841,12))+[840]))
def woodmesh(a0,ageq,f):
 g=G(); n=13 if a0.depth<=2 else 9;K=11 if a0.depth<=1 else 7
 p=a0.points(ageq,f,n);p[0]+=Z*(-.011 if a0 is tr else 0)
 rr=[a0.rad(i/(n-1),ageq)*(1 if i/(n-1)<=a0.e(ageq)+.06 else .032)for i in range(n)]
 # Parent collar embed and natural flattening where the axes merge.
 if a0.par:
  p[0]=p[0]-(p[1]-p[0]).normalized()*(.35*a0.par.rad(a0.t,ageq))
 g.tube(p,rr,K,0,ripple=.080 if a0.depth<2 else .046);return g
def keys(o,targets):
 for fr,at,rot,scale0 in targets:
  o.location=at;o.rotation_euler=rot;o.scale=(scale0,)*3
  o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_euler',frame=fr);o.keyframe_insert('scale',frame=fr)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
def hide_at(o,on):
 for f,v in on:
  o.hide_render=not v;o.keyframe_insert('hide_render',frame=f)
  o.hide_viewport=not v;o.keyframe_insert('hide_viewport',frame=f)
 for f in o.animation_data.action.fcurves:
  if f.data_path.startswith('hide'):
   for k in f.keyframe_points:k.interpolation='CONSTANT'
def set_shapes(o,frames,build):
 b=o.shape_key_add(name='Persistent topology • seed frame',from_mix=False)
 K=o.data.shape_keys;K.use_relative=False
 for f in frames[1:]:
  g=build(f);b=o.shape_key_add(name='Native continuity | %03d'%f,from_mix=False)
  b.data.foreach_set('co',array.array('f',(x for v in g.p for x in v)));b.interpolation='KEY_LINEAR'
 for i,f in enumerate(frames):
  K.eval_time=K.key_blocks[i].frame;K.keyframe_insert('eval_time',frame=f)
 for fc in K.animation_data.action.fcurves:
  for q in fc.keyframe_points:q.interpolation='LINEAR'
WIT=[]
for ar in axes:
 # Keep imported-style default wood compact; each native axis is independently editable.
 fr=[1]+[f for f in wind[1:] if age(f)>ar.b-.035]
 b=woodmesh(ar,age(fr[0]),fr[0]);o=obj(('%03d • ' % ar.n)+('seed-origin leader'if ar is tr else ('root toe' if ar.root else 'living axis depth %d'%ar.depth)),b.mesh('Wood taper | %03d'%ar.n,[bark if ar.depth<3 else twig]),wood)
 set_shapes(o,fr,lambda f:woodmesh(ar,age(f),f))
 born=next((f for f in range(1,471)if ar.e(age(f))>.005 and(not ar.par or ar.par.e(age(f))>ar.t-.03)),1)
 ar.live=born;o['Parent axis ID']=ar.par.n if ar.par else -1;o['Fixed parent material station']=float(ar.t);o['First emergence native frame']=born
 hide_at(o,[(1,True)]if born==1 else[(1,False),(born,True)])
 ar.O=o
 WIT.append({'id':ar.n,'parent':ar.par.n if ar.par else None,'parent_station':ar.t,'born':born,'wood_mature_axis_tip':list(ar.point_quiet(1,1.0)),'mature_base_diameter_m':2*ar.rad(0.,1.),'native_object':o.name})
def leaf_shape(id,juvenile,fold=0):
 r=random.Random(Q['seed']+43671+id*61);g=G()
 P=r.randint(*(H['young_pinna_pairs']if juvenile else H['adult_pinna_pairs']))
 N=r.randint(*(H['adult_leaflet_pairs']));N=max(7,round(N*.67))if juvenile else N
 L=r.uniform(*H['leaf_length_m'])*(.53 if juvenile else 1.)
 g.tube([V((0,0,0)),V((0,L*.16,.006)),V((0,L*.52,.013)),V((0,L,.027))],[L*.006,L*.0045,L*.0033,L*.0009],5,3)
 for i in range(P):
  ti=.19+i*.75/(P-1); B=V((0,L*ti,.006+.021*ti)); strength=(sin(pi*(.18+i*.78/P))**.75)*(1-.23*i/P)
  for ss in (-1,1):
   theta=ss*(1.17+.07*r.random()+.07*sin(i*2.18))
   u=V((sin(theta),cos(theta),.035)).normalized(); uxy=V((u.x,u.y,0))
   pin=L*(.42 if A else .37)*strength
   v=Z.cross(uxy).normalized(); fold_axis=uxy
   g.tube([B,B+.51*pin*u+Z*.003,B+pin*u+Z*.005],[L*.0037,L*.0021,L*.00065],4,3)
   for j in range(N):
    a=.105+(j*.86)/(N-1)
    p0=B+a*pin*u+Z*(.005*a)
    for ksgn in (-1,1):
     k=ksgn*(-1 if ss<0 else 1)
     tip=(u*(.32 if A else .58)+v*k).normalized()
     side=Z.cross(tip).normalized()
     dim=pin/(N+.8)*(1.60 if A else 2.15)*(1.13-.52*a+.14*sin(pi*a))*(.91+.17*r.random())
     short=dim*(.24 if A else .245)
     Qf=Quaternion(fold_axis,fold*k*(.86+.10*sin(j)))
     def at(x,y,z):return tuple(p0+Qf@(tip*(x*dim)+side*(y*short)+Z*z))
     o=len(g.p)
     if A:
      g.p.extend([at(0,0,0),at(.32,-.59,.00035),at(.72,-.78,.0004),at(1,.18,.0006),at(.61,.86,.00045),at(.18,.72,.0002),at(.51,.10,.00118)])
     else:
      g.p.extend([at(0,0,0),at(.25,-.66,.00034),at(.61,-.62,.00042),at(1,.13,.00055),at(.66,.72,.00053),at(.24,.68,.00027),at(.46,.12,.00115)])
     shade=2 if juvenile else (0 if (id+i+j)%6<3 else 1)
     # The raised midrib is true geometry, the two sides are real curved blades.
     for d in range(6):g.face((o+d,o+(d+1)%6,o+6),shade)
 return g,dict(pinna_pairs=P,leaflet_pairs_per_pinna=N,rachis_length_m=L)
LE=[];Lstats=[]
for k in range(7):
 ju=k<2;g,r=leaf_shape(k,ju); mm=g.mesh('Native twice-divided compound leaf • %02d'%k,greens)
 if A:
  stand=obj('Leaf morphology template %02d'%k,mm,leaf);stand.hide_render=True;stand.hide_viewport=True
  stand.shape_key_add(name='Daylit expanded pairs');sk=stand.shape_key_add(name='Nyctinasty illustration • app clock not wired')
  fg,_=leaf_shape(k,ju,.82)
  sk.data.foreach_set('co',array.array('f',(x for item in fg.p for x in item)))
  for f,x in ((1,0),(553,0),(574,.70),(583,.82),(601,0),(840,0)):
   sk.value=x;sk.keyframe_insert('value',frame=f)
 else:
  stand=obj('Leaf morphology template %02d'%k,mm,leaf);stand.hide_render=True;stand.hide_viewport=True
 LE.append(mm);Lstats.append(r)
def spindle(g,p,d,r,ma):
 # Endpoint shape knitted to the same geometry mesh, with a real connected stalk.
 g.tube([p,p+.44*d,p+.83*d,p+d],[r*.45,r,r*.64,r*.12],7,ma)
def albizia(k):
 rng=random.Random(41731+k*137);g=G()
 root=V((0.,0.,.042+rng.uniform(-.007,.010)));g.tube([O,V((.005,-.003,.028)),root],[.0014,.00124,.00108],6,4)
 cnt=13+k%3
 for i in range(cnt):
  a=i*2.39996+k*.4;u=heading(a);r=.019*sqrt(i/(cnt-1));p=root+u*r+Z*(.007*(1-i/cnt))
  fl=(Z*(.69-i/cnt*.46)+u*.20).normalized()
  spindle(g,root,p-root,.00131,4)
  g.tube([p,p+fl*.008,p+fl*.012],[.00164,.00151,.00136],6,4)
  b=p+fl*.009; N=17+(i+k)%9
  for t in range(N):
   beta=W*t/N+rng.uniform(-.12,.12); h=heading(beta)
   theta=.20+.57*sqrt((t+.41)/N);ax=(Z*(.76-.35*theta)+h*(.51+.47*theta)+u*.16).normalized()
   ln=rng.uniform(*H['flower_filament_m']);off=V((rng.uniform(-.0011,.0011),rng.uniform(-.0011,.0011),0))
   ps=[b+off+ax*(ln*t1)+Z*(.0037*sin(pi*t1))-h*(.0028*t1*t1)for t1 in (0,.21,.47,.72,1)]
   g.tube(ps,[.000179,.000145,.000131,.000112,.000081],4,[0,0,1,2 if (i+t)%8 else 3])
 return g
def trumpet(g,p,d,l,r,k):
 u=d.normalized();x=u.cross(V((1,0,0))).normalized();y=u.cross(x).normalized();centers=[p+d*t+Z*(.004*sin(t*pi)) for t in (0,.21,.44,.66,.83,1.)]
 q=len(g.p);N=20
 for j,C in enumerate(centers):
  for i in range(N):
   a=i*W/N
   extent=r*(.21,.35,.56,.73,.84,1.16)[j]*(1+(.22 if j==5 else .035)*cos(5*a))
   ledge=(.003*cos(5*a)+.0015*sin(a))if j==5 else 0
   g.p.append(tuple(C+(x*cos(a)+y*sin(a))*extent+u*ledge))
 for j in range(5):
  for i in range(N):
   o=(i+1)%N;g.face((q+j*N+i,q+j*N+o,q+(j+1)*N+o,q+(j+1)*N+i),[0,0,3,1,2 if (i//4+k)%3==0 else 1][j])
 # Small split reflexed acuminate calyx lobes, and cream throat structures.
 for i in range(5):
  a=W*i/5;v=x*cos(a)+y*sin(a);w=x*cos(a+.87)+y*sin(a+.87);z=len(g.p)
  g.p.extend([tuple(p+.0012*v),tuple(p+.004*u+.0016*w),tuple(p+.0047*u+.0026*v),tuple(p+.002*u+.002*v)])
  g.face((z,z+1,z+2,z+3),4)
 for i in range(4):
  h=(x*cos(i*1.7)+y*sin(i*1.7));h*=.13*r
  g.tube([p+d*.28+h,p+d*.50+h,p+d*.57+h],[.00025,.00024,.00048],5,5)
def jacaranda(k):
 rng=random.Random(6923+k*23);g=G()
 top=V((.006,.008,.146+rng.uniform(-.02,.038)))
 g.tube([O,top*.35,top*.75,top],[.0019,.0016,.0011,.00065],6,4)
 for i in range(14+k%4):
  t=.22+.76*i/(13+k%4);a=i*2.39996+k*.67; h=heading(a)
  center=t*top; p=center+h*(.014+.035*sin(t*pi))+Z*(.009+.005*rng.random())
  g.tube([center,center.lerp(p,.56)+Z*.0017,p],[.00096,.00065,.00045],5,4)
  length=rng.uniform(*H['corolla_length_m']);axis=(h*(.64+.30*rng.random())+Z*(.52+.50*rng.random())).normalized()
  trumpet(g,p,axis*length,length,rng.uniform(.0065,.0086),i+k)
 return g
F=[(albizia(k)if A else jacaranda(k)).mesh('Actual flowering anatomy variant %s'%k,filament if A else violet)for k in range(6)]
def fruit_shape(k):
 r=random.Random(Q['seed']+985+k*743);g=G();L=r.uniform(*(H['dry_pod_length_m']if A else H['woody_capsule_m']))
 N=14;K=14
 # Local Y axis follows the pod keel; two genuinely curved valves.
 for i in range(N):
  t=i/(N-1);width=(.013 if A else .027)*(sin(pi*t)**(.66 if A else .53)+.012)
  for j in range(K):
   v=j*W/K
   bulge=(.0019 if A else .0061)*(sin(pi*t)**.76+.02)+(.00065*sin(t*W*(7+k%3)) if A else 0)
   g.p.append((width*cos(v)+.005*sin(pi*t),L*t,.004*sin(pi*t)+bulge*sin(v)))
 for i in range(N-1):
  for j in range(K):
   j2=(j+1)%K;g.face((i*K+j,i*K+j2,(i+1)*K+j2,(i+1)*K+j),0)
 for ksign in [-1,1]:
  v=[V((ksign*((.012 if A else .026)*(sin(pi*t)**.56)+.0006)+.005*sin(pi*t),t*L,.004*sin(pi*t)))for t in (0,.16,.32,.48,.64,.80,1)]
  g.tube(v,[.00038,.00048,.00049,.00049,.00049,.00048,.00029],4,1)
 return g,L
POD=[]
for k in range(4):
 g,l=fruit_shape(k);POD.append((g.mesh('Green actual %s %i'%('legume'if A else 'capsule',k),[pod_green,pod_edge]),g.mesh('Dry actual %s %i'%('legume'if A else 'capsule',k),[pod_dry,pod_edge]),l))
def sparse_light_leaf(a,j,t,ordinal,juvenile=False):
 # Different parts of the same branch flush or shed days apart. Use a shared
 # spatial gust at the hinge and a slower organ-specific reaction at its tip.
 r=random.Random(Q['seed']*23+ordinal*197); phi=r.uniform(-.75,.75)
 orientation=a.a+phi+(pi*.85 if j%2 else pi*.12)+r.uniform(-.28,.27); unit=r.uniform(.74,1.19)
 if a is tr:orientation=j*2.39+r.uniform(-.14,.14)
 variant=r.randrange(2)if juvenile else r.randrange(2,len(LE))
 o=obj('Leaf %04d • %03d axis actual station'%(ordinal,a.n),LE[variant],leaf)
 o['Hinged on actual axis']=a.n;o['Stable native station']=float(t);o['Compound morphology variant']=variant
 first=next((f for f in range(1,480)if age(f)>=a.b and a.e(age(f))>t-.009 and f>=a.live),460)
 ls=[]
 for f in wind:
  ageq=age(f);vis=.005+.995*ramp(f,first-2,first+31)
  if f>=452:
   if A:
    # True Albizia keeps summer green; heterogeneous late cool-season drop.
    vis*=1-.999*window(f,637.+r.random()*12,673.+r.random()*14,752.,791.+r.random()*14)
   else:
    # Dry-season bloom precedes most green. Late-dry flower flush is not snow.
    vis*=(.11+.89*ramp(f,550.+r.random()*9,600.+r.random()*11))*(1-.997*window(f,723.+r.random()*15,764.+r.random()*9,813.,839.))
    if f<550:vis*=.14+.86*(r.random()<.14)
  if juvenile:vis*=1-.999*ramp(f,261,335)if a is tr else 1.-.89*ramp(f,285,407)
  span=unit*vis
  p=a.point(t,ageq,f)
  hinge=sin(.138*f+a.ph+ordinal*.071)
  roll=.23*sin(phi*2.7)+.072*hinge
  tip=.11+.21*sin(phi)+.072*sin(.162*f+phi)
  yaw=orientation+.033*sin(.127*f+ordinal*.181)
  ls.append((f,p,(tip,roll,yaw),span))
 keys(o,ls);return dict(axis=a.n,station=t,first=first,name=o.name)
RLS=[]
for j,t in enumerate((.07,.094,.119,.151,.192,.221,.256,.288,.326,.398,.490)):
 RLS.append(sparse_light_leaf(tr,j,t,len(RLS),True))
for b in axes[1:]:
 if b.root:continue
 young=b.b<.24
 if young or b.depth in (3,4):
  stations=(.29,.46,.64,.82,.97)if young else ((.48,.70,.90,1.) if b.depth==4 else (.80,.96))
  for j,t in enumerate(stations):
   if not young and ((b.n+j)%11==0):continue
   RLS.append(sparse_light_leaf(b,j,t,len(RLS),young))
   if not A and (not young) and (b.n+j)%3!=0:
    RLS.append(sparse_light_leaf(b,j+1,t,len(RLS),young))
def plant_clock(a,t,f):return a.point(t,age(f),f)
BLO=[];FRU=[]
for a in axes:
 if a.depth not in (3,4)or a.root or a.b<.41:continue
 rng=random.Random(Q['seed']+a.n*56); rich=(.65+.35*sin(3*a.a+a.t*4))
 n=(1+(a.n%3==0))if A else(1+(a.n%2==0)+(a.n%9==2))
 if rng.random()>.68+rich*.28:continue
 for z in range(n):
  t=(.86+.108*z/max(1,n-1)) if A else(.75+.244*z/max(1,n-1))
  k=rng.randrange(len(F));id=len(BLO);p=rng.uniform(-.12,.12);q=rng.uniform(-.15,.15); d=rng.uniform(-13,13)
  f0=obj('Bloom %04d • axis %03d attached'%(id,a.n),F[k],flow)
  f0['Flowering panicle station']=float(t);f0['Bearing axis']=a.n
  ar=[]
  for f in wind:
   if A:
    b0=window(f,486+d,521+d,552+d*.53,592+d);b1=window(f,805+d,835+d,850,875)
   else:
    b0=window(f,461+d,493+d,523+d*.65,558+d);b1=window(f,772+d,798+d,820+d,850+d)
   vis=max(b0,b1);turn=.052*sin(.19*f+a.ph)+p
   ar.append((f,plant_clock(a,t,f),(q,turn,a.a+.48*sin(p*5)),.002+vis*(1+.21*sin(a.ph+a.t))))
  keys(f0,ar)
  if A: hide_at(f0,[(1,False),(470,True),(612,False),(787,True)])
  else: hide_at(f0,[(1,False),(446,True),(577,False),(754,True)])
  BLO.append(dict(axis=a.n,station=t,name=f0.name))
 if a.n%8<=1:
  t=.823+(a.n%3)*.07;k=a.n%len(POD);m,g,sz=POD[k]
  # Different actual linked fruit states, not a vegetation shader tint.
  for dried,data in ((False,m),(True,g)):
   n=obj(('Dry retained 'if dried else 'Growing ') + ('flat legume'if A else 'woody capsule')+(' • axis %03d'%a.n),data,fruit)
   arm=[]; len0=rng.uniform(.88,1.04);v=rng.uniform(-.41,.41)
   for f in wind:
    dd=(a.n%13)-6
    alive=(window(f,633+dd,666+dd,757+dd,794+dd) if dried else window(f,551+dd,585+dd,637+dd,668+dd)) if A else (
      max(window(f,448,458,502+dd,533+dd),ramp(f,676+dd,712+dd))if dried else window(f,552+dd,611+dd,685+dd,714+dd))
    pitch=-1.22+.13*sin(f*.093+a.ph)+v*.3;roll=.13*sin(f*.126+a.ph)+v
    arm.append((f,plant_clock(a,t,f),(pitch,roll,a.a),.002+alive*len0))
   keys(n,arm)
   hide_at(n,[(1,False),(440 if dried and not A else 537,True)])
   n['Bearing axis']=a.n;n['Native fruit book']='Green before brown; split/dispersion only visualized in the reference notes, no seeded physics claim.'
   FRU.append(dict(axis=a.n,station=t,length_m=sz,dry=dried,name=n.name))
# Natural turf scale is deliberately kept near the root; no meadow cutout under a stem.
gg=G()
ds=9;NN=38
for j in range(NN+1):
 for i in range(NN+1):
  x=ds*(i-NN/2)/NN;y=ds*(j-NN/2)/NN
  z=(.009*sin(2.9*x)*cos(4*y)+.017*sin(.7*x+1.5*y));z*=ramp(sqrt(x*x+y*y),.39,1.29)
  gg.p.append((x,y,z-.012))
for j in range(NN):
 for i in range(NN):
  a=NN+1;u=j*a+i;gg.face((u,u+1,u+a+1,u+a),0)
obj('Ground ledge with actual root contact',gg.mesh('Gently uneven topsoil surface',[sand]),ground)
p=G();p.p=[(-200,-200,-.102),(200,-200,-.102),(200,200,-.102),(-200,200,-.102)];p.face((0,1,2,3),0)
obj('Continuous garden environment floor below local mineral soil',p.mesh('Extending background floor',[sand]),ground)
gr=G(); rng=random.Random(23922 if A else 578991)
for i in range(310 if A else 205):
 a=rng.uniform(0,W);r=.39+2.38*rng.random()**1.51; x,y=r*cos(a),r*sin(a)
 if sin(3*x+4*y)*cos(4*x-1.8*y)<-.25 and rng.random()<.77:continue
 z=(.009*sin(2.9*x)*cos(4*y)+.017*sin(.7*x+1.5*y))*ramp(r,.39,1.29)-.012
 if i%9==0:
  t=rng.uniform(.008,.056); base=V((x,y,z))
  gr.tube([base,base+Z*.021],[t,t*.43],7,1,.13)
 else:
  for j in range(rng.randint(3,7)):
   u=heading(rng.uniform(0,W));ln=rng.uniform(.020,.129)*(.75 if not A else 1.)
   base=V((x,y,z))+u*rng.uniform(-.029,.023); z0=len(gr.p);w=heading(rng.uniform(0,W))*.0046
   gr.p.extend([tuple(base+w),tuple(base-w),tuple(base+u*(ln*.25)+Z*(ln*.58)-w*.44),tuple(base+u*(ln*.63)+Z*(ln*.83)),tuple(base+u*(ln*.25)+Z*(ln*.58)+w*.44)])
   gr.face([z0+i for i in (0,1,2,3,4)],0)
obj('Native uneven grass and shallow pebbles',gr.mesh('Small ground plants + mineral fragments',[grassm,st]),ground)
def area(n,xyz,to,color,energy,size):
 d=D.lights.new(n,'AREA');d.energy=energy;d.color=color;d.shape='DISK';d.size=size
 o=obj(n,d,light);o.location=xyz;o.rotation_euler=(V(to)-o.location).to_track_quat('-Z','Y').to_euler()
area('Soft high side sunlit sky',(-7,-8,14),(0,0,3),(1,.86,.70),1760,8)
area('Cool open sky opposite', (8,6,9),(0,0,4),(.66,.81,1),1340,9)
d=D.lights.new('Low warm sun grazing the collar','SUN');d.energy=1.35;d.angle=.19;d.color=(1,.88,.74)
sun=obj('Low warm sun grazing the collar',d,light);sun.rotation_euler=(.62,-.48,-.43)
S.world=D.worlds.new('Diffuse sky • background plate');S.world.use_nodes=True
N=S.world.node_tree.nodes.get('Background');N.inputs[0].default_value=(.36,.43,.50,1);N.inputs[1].default_value=.46
def cam(n):
 d=D.cameras.new(n);d.type='ORTHO';d.clip_start=.004;d.clip_end=450
 o=obj(n,d,light);return o
def orient(o,xyz,aim):
 o.location=xyz;o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler()
C=cam('01 | Portrait from seedling through standing seasons');S.camera=C
# Timeline holds are compositional only; plant architecture and calendar are independent.
srow=[]
for f in wind:
 pts=[ar.point(1.,age(f),f)for ar in axes if not ar.root and ar.e(age(f))>.05]
 hi=max(v.z for v in pts);lo=min(0.,min(v.x for v in pts));mx=max(0.,max(v.x for v in pts))
 x=(lo+mx)*.46; z=hi*.51; target=V((x,0.,z)); eye=target+V((-.07,-1,.16)).normalized()*20
 orient(C,eye,target);C.data.ortho_scale=max(1.17,(hi+(.38 if hi<2 else 1.2))*1.13,(mx-lo+.34)*1.12*920/540)
 C.keyframe_insert('location',frame=f);C.keyframe_insert('rotation_euler',frame=f);C.data.keyframe_insert('ortho_scale',frame=f)
 srow.append(dict(frame=f,age=age(f),max_tip_z_m=hi,actual_x_span_m=mx-lo,ortho_scale_m=C.data.ortho_scale))
BLOOM=532 if A else 504
for label, f in [('01 rooted seedling',32),('02 persistent juvenile',175),('03 crown forms',360),('04 before floral show',465),('05 peak bloom',BLOOM),('06 leafy with young fruit',595),('07 mature fruit',666),('08 bare winter' if A else '08 late dry pause',736 if A else 770),('09 return flush',830)]:
 S.timeline_markers.new(label,frame=f)
types={'crown':BLOOM,'silk':BLOOM,'leaf':601,'fruit':692 if A else 720,'root':605}
cammap={}
for label,f in types.items():
 o=cam('Macro | '+label);low=label=='root'
 if low:p=V((-.08,-.05,.35)); scale0=1.30;dist=2.;v=V((-.24,-1,.10))
 else:
  pick=[b for b in (BLO if label in ('crown','silk')else RLS if label=='leaf'else FRU)if axes[b['axis']].point_quiet(b['station'],1.).y<-.97]
  if label=='fruit':pick=[q for q in pick if q['dry']]
  pick=sorted(pick,key=lambda q: abs(axes[q['axis']].point_quiet(q['station'],1.).z-4.8)+.08*abs(axes[q['axis']].point_quiet(q['station'],1.).x))
  record=pick[0];p=plant_clock(axes[record['axis']],record['station'],f)+V((0,0,.055))
  scale0=1.5 if label=='crown' else (.37 if label=='silk' and A else .46 if label=='silk' else .60)
  dist=.28 if label!='crown' else 1.1
  v=V((.12,-1,.29))
 orient(o,p+v.normalized()*dist,p);o.data.ortho_scale=scale0
 cammap[label]=dict(name=o.name,frame=f,ortho_m=scale0)
# Timeline markers describe the authored lifecycle, not field-measured chronological years.
S.frame_set(BLOOM);bpy.context.view_layer.update()
S['Original authoring seed']=str(Q['seed'])
S['Whole profile camera']=C.name
S['One runtime master, no external resource requirement']=True
S['Native source design limits']='First reconstruction. No global collision, field-calibrated allometry, app behavior, or real specimen identification for the Jacaranda reference.'
txt=D.texts.new('Botanical design provenance')
txt.write(json.dumps(Q,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
with OUT.open('rb')as f:h0=hashlib.file_digest(f,'sha256').hexdigest()
out=dict(species=Q['taxon'],status=Q['taxon_status'],seed=Q['seed'],master=OUT.name,sha256=h0,nbytes=OUT.stat().st_size,
 full_profile_camera=C.name,native_macro_optics=cammap,summary=dict(owned_wood_axis_count=len(axes),real_compound_leaf_count=len(RLS),native_flowering_cohorts=len(BLO),native_persistent_and_green_fruit_actors=len(FRU)),
 stable_axis_history=WIT,real_leaf_traits=Lstats,leaf_anchor_witnesses=RLS,flower_anchor_witnesses=BLO,fruit_anchor_witnesses=FRU,life_camera_rows=srow,
 physical_pose_frames=wind)
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('NATIVE SOURCE SAVED',Q['name'],h0,out['summary'],flush=True)
