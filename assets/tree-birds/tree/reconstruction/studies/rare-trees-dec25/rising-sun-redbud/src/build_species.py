#!/usr/bin/env python3
"""Author two independent, portrait native Blender living specimens. No UI, footage or master inputs."""
import argparse,hashlib,json,math,random,resource,sys,time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plant_model import AGE_FRAMES as FRAMES,MAX_FRAME,SPECS,grow_tree,wood_geom,wood_at,absolute_point,organ_point,org,proof,reaches
from botanical_primitives import Soup,lin,material,node,link,ramp,texture_noise,shader_detail,tint_material
from species_anatomy import bark,donors
P=argparse.ArgumentParser()
P.add_argument('--species',choices=tuple(SPECS),required=True)
for n in ['out','report']:P.add_argument('--'+n,type=Path,required=True)
P.add_argument('--execution',choices=['BOUNDED_RARE_TREE_INITIAL_AUTHOR'],required=True)
a=P.parse_args(sys.argv[sys.argv.index('--')+1:])
assert bpy.app.version[:3]==(4,3,2) and not bpy.data.filepath,'4.3.2 factory scene only'
dir=Path(__file__).resolve().parents[1]
assert dir.name==a.species and all(x.parent==dir/'deliver' and not x.exists() and not x.is_symlink() for x in (a.out,a.report))
assert a.out.suffix=='.blend' and a.report.suffix=='.json'
t0=time.monotonic()
def status(**kw):print('RARE_TREE_V1 '+json.dumps(kw,sort_keys=True),flush=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
for c in list(scene.collection.children):scene.collection.children.unlink(c)
sp,a0=grow_tree(a.species)
bee=a.species=='copper-beech'
scene.name=sp['label']+' | one living specimen'
def collection(label):
 c=bpy.data.collections.new(label);scene.collection.children.link(c);return c
timber=collection('01 • Persistent root, trunk and branch collars')
organs=collection('02 • Seasons, growth and attached tissue')
habitat=collection('03 • Continuous native terrain and living hedgerow')
optics=collection('04 • Portrait optics and natural light')
shelf=collection('05 • Editable native organ donor meshes (off camera)')
def linked(name,data,col):
 o=bpy.data.objects.new(name,data);col.objects.link(o);return o
def simplemesh(name,data,faces,col,materials=(),smooth=True):
 m=bpy.data.meshes.new(name+' · mesh');m.from_pydata(data,[],faces);m.update()
 for x in materials:m.materials.append(x)
 if m.polygons:m.polygons.foreach_set('use_smooth',[smooth]*len(m.polygons))
 return linked(name,m,col)
def lin_key(owner):
 ad=getattr(owner,'animation_data',None)
 if ad and ad.action:
  for fc in ad.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
def attr(mesh,name,typ,values):
 a=mesh.attributes.new(name,typ,'POINT')
 if typ=='FLOAT_VECTOR':a.data.foreach_set('vector',[float(c) for x in values for c in x])
 else:a.data.foreach_set('value',[float(x) for x in values])
 return a
def age_keys(ob, states, names):
 # Both the wood mesh and the organ-point callers supply lists of rows.
 # Canonicalize the entire validated input contract before performing any
 # arithmetic. This also refuses mismatched Blender Mesh/shape topology.
 deck=[np.asarray(phase,dtype=np.float32) for phase in states]
 if len(deck)!=len(FRAMES) or len(names)!=len(FRAMES):
  raise ValueError('growth pose roster must exactly match the authored chronology')
 if not deck or deck[0].shape!=(len(ob.data.vertices),3):
  raise ValueError('growth coordinates must be Nx3 and match Blender mesh vertices')
 bases=deck[0]
 for a in deck:
  if a.shape!=bases.shape or not np.isfinite(a).all():
   raise ValueError('non-finite or inconsistent growth pose topology')
 if all(np.array_equal(a,bases) for a in deck):return
 ob.shape_key_add(name='Basis · first authored shoot',from_mix=False)
 for j,a in enumerate(deck[1:],1):
  ky=ob.shape_key_add(name=names[j],from_mix=False)
  ky.data.foreach_set('co',a.ravel())
  prev=FRAMES[j-1];cur=FRAMES[j]
  ky.value=0.;ky.keyframe_insert('value',frame=prev)
  ky.value=1.;ky.keyframe_insert('value',frame=cur)
  if j+1<len(FRAMES):ky.value=0.;ky.keyframe_insert('value',frame=FRAMES[j+1])
 lin_key(ob.data.shape_keys)

# All point and wood modifiers share one low-frequency spatial wind field.
# The same world coordinate receives the same offset; z<=ground stays still.
class NG:
 def __init__(self,name):
  g=self.t=bpy.data.node_groups.new(name,'GeometryNodeTree')
  g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  self.i=g.nodes.new('NodeGroupInput');self.o=g.nodes.new('NodeGroupOutput')
  self.i.location=(-960,350);self.o.location=(930,360)
  self.clock=g.nodes.new('GeometryNodeInputSceneTime');self.clock.label='Authored edit clock, not native capture dates'
  self.f=self.clock.outputs['Frame'];self.sec=self.clock.outputs['Seconds']
  self.pos=g.nodes.new('GeometryNodeInputPosition').outputs['Position']
 def n(self,t,l=''):
  n=self.t.nodes.new(t)
  j=len(self.t.nodes);n.location=((-9+j%9)*180,150-(j//9)*172)
  if l:n.label=l
  return n
 def slot(self,i,v):
  if isinstance(v,bpy.types.NodeSocket):self.t.links.new(v,i)
  else:i.default_value=v
 def m(self,op,a,b=None,l=''):
  n=self.n('ShaderNodeMath',l);n.operation=op;self.slot(n.inputs[0],a)
  if b is not None:self.slot(n.inputs[1],b)
  return n.outputs[0]
 def v(self,op,a,b):
  n=self.n('ShaderNodeVectorMath');n.operation=op;self.slot(n.inputs[0],a)
  self.slot(n.inputs['Scale'] if op=='SCALE' else n.inputs[1],b)
  return n.outputs[0]
 def xyz(self,x,y,z):
  n=self.n('ShaderNodeCombineXYZ')
  for i,v in enumerate((x,y,z)):self.slot(n.inputs[i],v)
  return n.outputs['Vector']
 def components(self,v):
  n=self.n('ShaderNodeSeparateXYZ');self.slot(n.inputs[0],v)
  return tuple(n.outputs[x] for x in 'XYZ')
 def named(self,name,typ='FLOAT'):
  n=self.n('GeometryNodeInputNamedAttribute');n.data_type=typ;n.inputs['Name'].default_value=name
  return n.outputs['Attribute']
 def clamp(self,s):return self.m('MINIMUM',1.,self.m('MAXIMUM',0.,s))
 def ratio(self,x,a,b):return self.clamp(self.m('DIVIDE',self.m('SUBTRACT',x,a),b))
 def ease(self,s):return self.m('MULTIPLY',self.m('MULTIPLY',s,s),self.m('SUBTRACT',3.,self.m('MULTIPLY',2.,s)))
 def mix(self,a,b,s):return self.m('ADD',a,self.m('MULTIPLY',s,self.m('SUBTRACT',b,a)))
 def wind(self):
  x,y,z=self.components(self.pos)
  # Root zero; influence proportional to square of unrestrained height.
  lift=self.m('POWER',self.clamp(self.m('DIVIDE',z,sp['H'])),1.52)
  ph=self.m('ADD',self.m('MULTIPLY',self.sec,1.79),self.m('ADD',self.m('MULTIPLY',x,.73),self.m('MULTIPLY',z,-.38)))
  sw=self.m('SINE',ph)
  yy=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,3.73),self.m('MULTIPLY',y,1.12)))
  dx=self.m('MULTIPLY',lift,self.m('ADD',self.m('MULTIPLY',sw,(.157 if bee else .071)),self.m('MULTIPLY',yy,(.047 if bee else .022))))
  dy=self.m('MULTIPLY',lift,self.m('ADD',self.m('MULTIPLY',sw,(.058 if bee else .029)),self.m('MULTIPLY',yy,.014)))
  dz=self.m('MULTIPLY',lift,self.m('MULTIPLY',yy,.008))
  young=self.m('MULTIPLY',self.m('SUBTRACT',1.,self.ratio(self.f,36.,55.)),self.m('POWER',self.clamp(self.m('DIVIDE',z,.34)),1.64))
  dx=self.m('ADD',dx,self.m('MULTIPLY',young,self.m('MULTIPLY',sw,.0068)))
  dy=self.m('ADD',dy,self.m('MULTIPLY',young,self.m('MULTIPLY',yy,.0032)))
  return self.xyz(dx,dy,dz)
 def perform(self,ob,proto=None,is_fall=False):
  loc=self.n('GeometryNodeSetPosition','Shared current-year wind field')
  self.slot(loc.inputs['Geometry'],self.i.outputs['Geometry'])
  wind=self.wind()
  if proto is None:
   birth=self.named('Axis emerges at')
   filt=self.n('GeometryNodeDeleteGeometry','Exclude still-dormant collapsed wood before birth')
   filt.domain='POINT';filt.mode='ALL'
   self.slot(filt.inputs['Geometry'],self.i.outputs['Geometry'])
   self.slot(filt.inputs['Selection'],self.m('LESS_THAN',self.f,birth))
   self.slot(loc.inputs['Geometry'],filt.outputs['Geometry'])
   self.slot(loc.inputs['Offset'],wind)
   self.slot(self.o.inputs['Geometry'],loc.outputs['Geometry'])
  else:
   birth,span,exit,drop,fall=(self.named(x) for x in ('Start frame','Open span','Exit frame','Release frame','Flight length'))
   onset=self.ease(self.ratio(self.f,birth,span))
   demise=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',exit,self.f),15.)))
   visible=self.m('MULTIPLY',self.m('GREATER_THAN',self.f,self.m('SUBTRACT',birth,.01)),self.m('LESS_THAN',self.f,exit))
   sz=self.m('MULTIPLY',self.named('Specimen scale'),self.m('MULTIPLY',onset,demise))
   phase=self.named('Wind and phyllotaxis phase')
   rx,ry,rz=self.components(self.named('Station attitude','FLOAT_VECTOR'))
   flutter=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,5.16),phase))
   roll=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,7.22),self.m('MULTIPLY',phase,2.64)))
   rx=self.m('ADD',rx,self.m('MULTIPLY',flutter,.086))
   rz=self.m('ADD',rz,self.m('MULTIPLY',roll,.041))
   if is_fall:
    q=self.ratio(self.f,drop,fall)
    q2=self.m('POWER',q,1.63)
    dx,dy,gz=self.components(self.named('Drift and true grade','FLOAT_VECTOR'))
    x,y,z=self.components(self.pos)
    mod=self.m('MULTIPLY',self.m('MULTIPLY',q,self.m('SUBTRACT',1.,q)),.42)
    offx=self.m('ADD',self.m('MULTIPLY',dx,q),self.m('MULTIPLY',flutter,mod))
    offy=self.m('MULTIPLY',dy,q)
    offz=self.m('MULTIPLY',self.m('SUBTRACT',gz,z),q2)
    drift=self.xyz(offx,offy,offz)
    self.slot(loc.inputs['Offset'],self.v('ADD',self.v('SCALE',wind,self.m('SUBTRACT',1.,q)),drift))
    # Land onto the real ground grade at the end instead of holding a floating rotation.
    rx=self.mix(self.m('ADD',rx,self.m('MULTIPLY',roll,self.m('MULTIPLY',mod,6.1))),.04,q2)
    ry=self.mix(self.m('ADD',ry,self.m('MULTIPLY',flutter,self.m('MULTIPLY',mod,5.7))),.06,q2)
    rz=self.m('ADD',rz,self.m('MULTIPLY',q,self.m('MULTIPLY',phase,2.)))
   else:self.slot(loc.inputs['Offset'],wind)
   euler=self.n('FunctionNodeEulerToRotation')
   self.slot(euler.inputs[0],self.xyz(rx,ry,rz))
   obj=self.n('GeometryNodeObjectInfo','Editable original organ prototype');obj.transform_space='ORIGINAL'
   obj.inputs['Object'].default_value=proto;obj.inputs['As Instance'].default_value=False
   inst=self.n('GeometryNodeInstanceOnPoints','Spatial geometry, no image or billboard')
   self.slot(inst.inputs['Points'],loc.outputs['Geometry'])
   self.slot(inst.inputs['Selection'],visible)
   self.slot(inst.inputs['Instance'],obj.outputs['Geometry'])
   self.slot(inst.inputs['Rotation'],euler.outputs[0])
   self.slot(inst.inputs['Scale'],self.xyz(sz,sz,sz))
   self.slot(self.o.inputs['Geometry'],inst.outputs['Instances'])
  mod=ob.modifiers.new(self.t.name,'NODES');mod.node_group=self.t

# Age-invariant graph. Trunk and skeleton remain physically connected from
# emergence to adult; they are not swaps between full tree meshes.
models=proof(a.species)
faces,meta,ranges=wood_geom(a0);rows=org(a.species,sp,a0)
axis_ord={k:i for i,k in enumerate(a0)}
growth_labels=[f'{f:04} • age station {i:02}' for i,f in enumerate(FRAMES)]
xyz=[wood_at(a0,ranges,f) for f in FRAMES]
wood=simplemesh('Rooted perennial skeleton; connected collar overlaps',xyz[0],[face[:-1] for face in faces],timber,[bark(a.species,0),bark(a.species,1)])
wood.data.polygons.foreach_set('material_index',[int(face[-1]>=3) for face in faces])
attr(wood.data,'Axis emerges at','FLOAT',[q[4] for q in meta]);attr(wood.data,'Support axis ordinal','FLOAT',[axis_ord[q[0]] for q in meta])
wood['collar topology']='Closed physical tubes seated inside the parent wood; intersects by design, not a welded remesh.'
wood['growth identity']='The same axes, root and collars persist from first shoot.'
age_keys(wood,xyz,growth_labels)
del xyz,faces,meta
NG('Wood • Spatial wind with stationary root').perform(wood)
status(stage='wood',axes=len(a0),vertices=len(wood.data.vertices))
# Gentle nearly flat rooted area; contours rise only far behind the tree and
# preserve actual sky through crown openings. No painted sky or cards.
def grade(x,y):
 r=math.hypot(x,y)
 edge=1-math.exp(-max(0.,r-1.12)*.36)
 back=max(0.,min(1.,(y-(13 if bee else 6))/(28 if bee else 11)))
 return -.012*(1-math.exp(-r*r*2.1))+edge*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+back*(
    (2.8 if bee else 2.3)*math.exp(-((y-(101 if bee else 57))/(29 if bee else 20))**2)*(1.+.43*math.sin(.11*x))+
    (3.35 if bee else 2.68)*math.exp(-((y-(169 if bee else 108))/(49 if bee else 35))**2)*(1.+.30*math.cos(.071*x)))
def attitude(v,local):
 q=Vector(v).normalized().to_track_quat(local,'Z' if local!='Z' else 'Y')
 return tuple(q.to_euler('XYZ'))
assets=donors(a.species,shelf,rows)
assert set(assets)==set(rows),(set(rows)-set(assets),set(assets)-set(rows))
data=[]
for n,(key,stations) in enumerate(rows.items()):
 proto=assets[key];up='Y' if 'leaf' in key or 'spray' in key or key=='young heart' else 'Z'
 proto.location=(1040.+.28*n,-45.,6.)
 proto['role']='Off-camera editable native mesh, instanced at actual host-wood attachment points.'
 pointposes=[[organ_point(a0,q,f) for q in stations] for f in FRAMES]
 ob=simplemesh('Attachment cloud • '+key,pointposes[0],[],organs)
 attr(ob.data,'Start frame','FLOAT',[q['birth'] for q in stations])
 attr(ob.data,'Open span','FLOAT',[10.+q['flutter'] for q in stations])
 attr(ob.data,'Exit frame','FLOAT',[q['end'] for q in stations])
 attr(ob.data,'Release frame','FLOAT',[q['drop'] for q in stations])
 attr(ob.data,'Flight length','FLOAT',[q['fall'] for q in stations])
 attr(ob.data,'Specimen scale','FLOAT',[q['scale'] for q in stations])
 attr(ob.data,'Wind and phyllotaxis phase','FLOAT',[q['flutter'] for q in stations])
 attr(ob.data,'Station attitude','FLOAT_VECTOR',[attitude(q['axis'],up) for q in stations])
 attr(ob.data,'Support axis ordinal','FLOAT',[axis_ord[q['owner']] for q in stations])
 def land(q):
  x,y,_=organ_point(a0,q,max(1.,min(q['drop'],282.)))
  dx,dy,dz=q['drift'];return dx,dy,grade(x+dx,y+dy)+dz
 attr(ob.data,'Drift and true grade','FLOAT_VECTOR',[land(q) for q in stations])
 age_keys(ob,pointposes,growth_labels)
 native_drop=any(q['drop']<MAX_FRAME for q in stations)
 NG('Living attachment • '+key).perform(ob,proto,native_drop)
 data.append(dict(group=key,stations=len(stations),prototype=proto.name,faces=len(proto.data.polygons),animatedFall=native_drop))
status(stage='organs',groups=len(data),points=sum(v['stations'] for v in data))

mat,bs,nd=material('Loam, grass and small leaf litter • ground grade','686445',.93)
coord=node(nd,'ShaderNodeTexCoord',-803,157)
tex=texture_noise(nd,-640,160,.83 if not bee else .59,4,coord.outputs['Object'])
mm=ramp(nd,-458,195,[(.17,'4a482f'),(.36,'606042'),(.56,'74794d'),(.81,'8d8c5b')])
link(nd,tex.outputs['Fac'],mm.inputs['Fac'])
geo=node(nd,'ShaderNodeNewGeometry',-803,415);flt=node(nd,'ShaderNodeVectorMath',-616,430);flt.operation='MULTIPLY'
link(nd,geo.outputs['Position'],flt.inputs[0]);flt.inputs[1].default_value=(1.,1.22,0.)
norm=node(nd,'ShaderNodeVectorMath',-440,430);norm.operation='LENGTH';link(nd,flt.outputs[0],norm.inputs[0])
soil=node(nd,'ShaderNodeMapRange',-270,418);soil.inputs['From Min'].default_value=.13;soil.inputs['From Max'].default_value=.78 if not bee else 1.68
link(nd,norm.outputs['Value'],soil.inputs['Value'])
mix=node(nd,'ShaderNodeMixRGB',-79,173);mix.inputs[1].default_value=lin('514235')
link(nd,soil.outputs[0],mix.inputs[0]);link(nd,mm.outputs[0],mix.inputs[2]);link(nd,mix.outputs[0],bs.inputs['Base Color'])
grit=texture_noise(nd,-635,-70,33,3,coord.outputs['Object']);shader_detail(nd,bs.inputs['Normal'],grit.outputs['Fac'],.37,.022)
gverts=[(0.,0.,grade(0,0))];gfaces=[];NA=126
radii=[*np.linspace(.035,3.,55),*np.geomspace(3.12,26.,26),*np.geomspace(26.6,632.,36)]
for r in radii:
 for j in range(NA):
  theta=math.tau*j/NA;x,y=float(r*math.cos(theta)),float(r*math.sin(theta));gverts.append((x,y,grade(x,y)))
for j in range(NA):gfaces.append((0,j+1,(j+1)%NA+1))
for i in range(len(radii)-1):
 lo=1+i*NA;hi=lo+NA
 for j in range(NA):
  k=(j+1)%NA;gfaces.append((lo+j,hi+j,hi+k,lo+k))
simplemesh('Continuous garden valley to horizon; dense rooted foreground',gverts,gfaces,habitat,[mat])
del gverts,gfaces
# Real foreground grass blades. Bare collar stays visible; hard horizon
# disappears behind irregular back slopes. Ground is dirt, not a green plate.
rng=random.Random(150071 if bee else 59043)
grass=[tint_material('Grasses / '+str(i),c,.86,.012,.07) for i,c in enumerate(('4c5831','677044','7d8152','98916a'))]
g=Soup()
for j in range(11500 if bee else 8600):
 if j<3200:
  r=(.15+rng.random()**1.68*5.2);theta=rng.random()*math.tau
  x,y=math.cos(theta)*r,math.sin(theta)*r
  if r<.29 and rng.random()<.94:continue
 else:x=rng.uniform(-37.,37.) if bee else rng.uniform(-13,13);y=rng.uniform(-78,19) if bee else rng.uniform(-25,14)
 patch=(.55+.18*math.sin(1.77*x+.67*y)+.21*math.sin(-.78*x+2.46*y))
 if rng.random()>patch:continue
 z=grade(x,y);h=rng.uniform(.041,.16)*(1.35 if rng.random()<.11 else 1.);wd=rng.uniform(.0028,.0096)
 for k in range(rng.randint(3,6)):
  p=Vector((x+rng.uniform(-.023,.023),y+rng.uniform(-.023,.023),z-.001))
  th=rng.random()*math.tau;u=Vector((math.cos(th),math.sin(th),0));f=Vector((-u.y,u.x,0))
  h0=h*rng.uniform(.52,1.31);q=p+f*h0*.19+Vector((0,0,h0*.59));n=p+f*h0*.42+Vector((0,0,h0*.89))
  indices=[g.pt(v,lin('bab78b' if i>3 else '62674a')) for i,v in enumerate([p-u*wd,p+u*wd,q+u*wd*.61,q-u*wd*.61,n])]
  c=int(rng.random()*len(grass));g.face(indices[:4],c);g.face((indices[3],indices[2],indices[4]),c)
g.object('Photometric meadow blades • real discontinuous tufts',habitat,grass)
del g

# Irregular native twig and lamina backdrop, attenuated behind the specimen.
# Branch heights and volumes are unequal; no deterministic row of shapes.
greens=[tint_material('Garden back leaves '+str(i),s,.83,.018,.08) for i,s in enumerate(
 ('505d43','637555','829270','879d83'))]
smallwood=tint_material('Distant twig umber','6b6a56',.88)
bg=Soup()
def smallblade(base,d,L,W,mi):
 d=Vector(d).normalized();u=d.cross(Vector((.23,.09,1))).normalized();v=u.cross(d).normalized()
 c0=lin('b4c4ad');c1=lin('d6dbb4')
 q=base+d*L*.53+v*.14*W
 v0=bg.pt(base,c0);v1=bg.pt(q-u*W,c1);v2=bg.pt(q+v*W*.23,c1);v3=bg.pt(q+u*W,c1);v4=bg.pt(base+d*L-v*.11*W,c0)
 bg.face((v0,v1,v2),mi);bg.face((v0,v2,v3),mi);bg.face((v1,v4,v2),mi);bg.face((v2,v4,v3),mi)
for band,(num,y0,y1,xlim) in enumerate(((43,10,34,31),(40,31,63,56),(32,57,136,114)) if bee else ((37,10,23,17),(34,24,41,31),(27,40,83,61))):
 for i in range(num):
  x=rng.uniform(-xlim,xlim);y=rng.uniform(y0,y1)
  if abs(x)<((7.3 if bee else 2.1)+y*.035) and rng.random()<.68:continue
  h=(rng.uniform(.51,1.82) if band==0 else rng.uniform(1.4,4.7))*(rng.uniform(1.28,1.91) if bee else 1.)
  z=grade(x,y);b=Vector((x,y,z));v=Vector((rng.uniform(-.3,.3)*h,rng.uniform(-.2,.2)*h,h))
  bg.tube([b,b+v*.45,b+v],[h*.014,h*.0085,h*.0016],[lin('6e6c53'),lin('a29a76')],len(greens),5)
  for k in range(rng.randint(7,12)):
   u=rng.uniform(.20,.94);rad=h*rng.uniform(.17,.52)*(1.19-.43*u)
   theta=k*2.399963+rng.uniform(-.31,.31);f=Vector((math.cos(theta)*rad, math.sin(theta)*rad,h*rng.uniform(.08,.30)))
   spot=b+v*u;tip=spot+f
   bg.tube([spot,spot+f*.55,tip],[h*.0045,h*.0027,h*.0013],[lin('6e6c53'),lin('a29a76')],len(greens),4)
   for ell in range(rng.randint(14,22)):
    t=rng.uniform(.19,1.);dtheta=theta+(1 if ell%2==0 else -1)*rng.uniform(.41,1.38)
    seat=spot+f*t;direction=(math.cos(dtheta),math.sin(dtheta),rng.uniform(-.39,.49));L=h*rng.uniform(.046,.131)
    smallblade(seat,direction,L,L*rng.uniform(.28,.39), (band+(ell%5==2))%len(greens))
bg.object('Broken shade and garden-edge canopy / real native stems',habitat,[*greens,smallwood])
del bg
# Sky: a gentler exposure for direct rays; a clear cool portrait background.
world=bpy.data.worlds.new('Open diffuse sky above the garden');scene.world=world;world.use_nodes=True
nw=world.node_tree;no=nw.nodes;no.clear()
wo=node(nw,'ShaderNodeOutputWorld',455,130);sb=node(nw,'ShaderNodeBackground',275,30);bb=node(nw,'ShaderNodeBackground',279,242)
sky=node(nw,'ShaderNodeTexSky',-539,-115);sky.sky_type='NISHITA';sky.sun_disc=False
sky.sun_elevation=math.radians(34);sky.sun_rotation=math.radians(235);sky.altitude=.12;sky.air_density=.94;sky.dust_density=.23;sky.ozone_density=1.
link(nw,sky.outputs['Color'],sb.inputs['Color']);sb.inputs['Strength'].default_value=.25
tx=node(nw,'ShaderNodeTexCoord',-627,243);zz=node(nw,'ShaderNodeSeparateXYZ',-459,260)
# 'Normal' is defined for World sky direction; Generated is not. Using
# actual direction rather than a textured flat layer leaves true open sky.
link(nw,tx.outputs['Normal'],zz.inputs[0])
mr=node(nw,'ShaderNodeMapRange',-295,260);mr.inputs['From Min'].default_value=-.28;mr.inputs['From Max'].default_value=.01
link(nw,zz.outputs['Z'],mr.inputs['Value'])
tint=ramp(nw,-124,281,[(0.,'7095ad' if bee else '809eaf'),(.49,'93acbd'),(1.,'c9d2ca')])
link(nw,mr.outputs[0],tint.inputs[0]);link(nw,tint.outputs[0],bb.inputs['Color']);bb.inputs['Strength'].default_value=.91
lp=node(nw,'ShaderNodeLightPath',-122,-171);mixw=node(nw,'ShaderNodeMixShader',364,137)
link(nw,lp.outputs['Is Camera Ray'],mixw.inputs[0]);link(nw,sb.outputs[0],mixw.inputs[1]);link(nw,bb.outputs[0],mixw.inputs[2]);link(nw,mixw.outputs[0],wo.inputs['Surface'])
sun_data=bpy.data.lights.new('Late morning sun through broad soft sky','SUN')
sun=linked('Daylight • west-southwest',sun_data,optics)
sun_data.energy=2.35 if bee else 2.65;sun_data.color=(1.,.925,.817);sun_data.angle=math.radians(5.8)
sun.rotation_euler=Vector((.58,.62,-.72)).to_track_quat('-Z','Y').to_euler()
# The lens is a grounded dolly-out, not one full-size tree with an animated
# scale. The far eyeline stays below the crown at adult size.
c=bpy.data.cameras.new('Portrait 9:16 / grounded garden optics');cam=linked('Main lifecycle portrait',c,optics);scene.camera=cam
c.sensor_fit='VERTICAL';c.sensor_height=24.;c.lens=51.;c.clip_start=.012;c.clip_end=405.
c.dof.use_dof=True;c.dof.aperture_fstop=8.0;c.dof.aperture_blades=9
aim_bounds=[]
lens_plans={
 False:[(1,.6,.139,.080),(18,.69,.151,.097),(38,1.12,.213,.172),(58,1.78,.295,.270),(82,3.36,.48,.510),(106,5.78,.70,.78),(132,8.72,.93,1.13),(161,12.34,1.15,1.47),(193,16.70,1.39,1.81),(226,21.56,1.56,2.06),(254,24.01,1.65,2.26),(282,25.20,1.67,2.34)],
 True:[(1,.58,.143,.073),(18,.72,.162,.107),(38,4.67,.68,.81),(58,6.85,1.09,1.31),(82,12.55,1.45,2.52),(106,18.66,1.55,3.55),(132,27.81,1.60,4.82),(161,40.40,1.65,6.34),(193,55.80,1.69,8.05),(226,72.75,1.71,9.94),(254,82.50,1.76,11.0),(282,89.00,1.77,11.22)]}
def fit_positions(f,dist,ch,tz,kind,fin=True):
  xr=(-.41 if not bee else -.15)*min(1.,f/282.)
  # The original stem always remains centered enough during the first stages.
  yaw=math.radians(-6. if not bee else -8.)*(f/282.)**.5
  cam.location=(xr+dist*math.sin(yaw),-dist*math.cos(yaw),ch)
  dst=Vector((xr,.055 if f<42 else 0.,tz))
  cam.rotation_euler=(dst-cam.location).to_track_quat('-Z','Y').to_euler()
  c.dof.focus_distance=(dst-cam.location).length
  bpy.context.view_layer.update()
  vals=np.array([tuple(world_to_camera_view(scene,cam,p)) for p in kind])
  return [float(vals[:,0].min()),float(vals[:,0].max()),float(vals[:,1].min()),float(vals[:,1].max())]
scene.render.resolution_x=432;scene.render.resolution_y=768;scene.render.resolution_percentage=100
for f,d,h,z in lens_plans[bee]:
 # Verify measured wood and the unrolled donor half widths, from their
 # actual world-space attached seats. No hand-entered “fits phone” claims.
 pts=[Vector((0.,0.,-.01))]
 for k,q in a0.items():
  if not q['root'] and (k=='stem' or q['birth']<=f):
   for u in (.23,.60,1.):pts.append(Vector(absolute_point(a0,k,u,f)))
 if f<190:
  for ky in ('nursery leaf','juvenile leaf','age-fill leaf','young spray','young heart'):
   for q in rows.get(ky,[]):
    if q['birth']<=f<q['end']:
     pos=Vector(organ_point(a0,q,f))
     pts.append(pos+Vector(q['axis'])*(.15*q['scale']))
 scaled=1.
 for n in range(15):
  fit=fit_positions(f,d*scaled,h,z,pts)
  lo,hi,bottom,top=fit
  if lo>.06 and hi<.94 and bottom>.075 and top<.933:break
  scaled*=1.11
 else:raise RuntimeError(f'No portrait fit at {f}: {fit}')
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 c.dof.keyframe_insert('focus_distance',frame=f)
 aim_bounds.append({'frame':f,'witnessBoundsNDC':fit,'eyeHeightM':h,'distanceM':d*scaled,'targetHeightM':z})
# After maturity, the very slow lateral movement preserves visual comparison.
for f in (315,357,416,469,525,581,633,672):
 late=aim_bounds[-1];d=late['distanceM'];xr=-.41 if not bee else -.15
 angle=math.radians((-6. if not bee else -8.)+2.95*(1-math.cos(math.pi*(f-282)/390.)))
 cam.location=(xr+d*math.sin(angle),-d*math.cos(angle),late['eyeHeightM'])
 dst=Vector((xr,0.,late['targetHeightM']))
 cam.rotation_euler=(dst-cam.location).to_track_quat('-Z','Y').to_euler()
 c.dof.focus_distance=(dst-cam.location).length
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);c.dof.keyframe_insert('focus_distance',frame=f)
for owner in (cam,c):
 ad=owner.animation_data
 if ad and ad.action:
  for curve in ad.action.fcurves:
   for k in curve.keyframe_points:k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
# Optional editable native organ camera, never a cut inserted in the lifecycle.
# Framing clear anatomy on the same adult wood remains an independent review.
detail_link='male catkins' if bee else 'flower cluster 0'
focus_group=rows[detail_link]
chosen=sorted((r for r in focus_group if 1.8<organ_point(a0,r,282)[2]<(12. if bee else 2.9)),
  key=lambda r:organ_point(a0,r,282)[1])[0]
seat=Vector(organ_point(a0,chosen,282));mdata=bpy.data.cameras.new('Detail / attached phenology');detail=linked('Ancillary close lens, not part of main film',mdata,optics)
mdata.sensor_fit='VERTICAL';mdata.sensor_height=24.;mdata.lens=60.;mdata.clip_start=.007;mdata.clip_end=110.
mdata.dof.use_dof=True;mdata.dof.aperture_fstop=7.1
detail.location=seat+Vector((-.241,-.64,.10) if not bee else (-.29,-.69,.12))
detail.rotation_euler=(seat-detail.location).to_track_quat('-Z','Y').to_euler()
mdata.dof.focus_distance=(seat-detail.location).length
detail['target attachment']=chosen['owner'];detail['phenological review frame']=365 if bee else 347
scene['lineage']='Native new species specimen; no borrowed tree, no app and no external media.'
scene['taxon']=sp['taxon'];scene['starting plant']='Vegetative own-root cultivar liner (not a seed-genetic claim)' if not bee else 'Tiny nursery seedling expressing a purple-leaved phenotype'
scene['goal']='Chronological edit; age increases over years then one mature season sequence. Frames are not calendar days.'
scene['wood']=len(a0);scene['organs']=sum(len(v) for v in rows.values())
scene['reference URLs']=' | '.join(sp['references'])
for f,name in [(1,'First living shoot'),(132,'Persistent juvenile architecture'),(282,'Adult crown retains earlier wood'),
              *((f,name) for name,f in sp['clock'].items())]:scene.timeline_markers.new(name,frame=f)
scene.frame_start=1;scene.frame_end=MAX_FRAME;scene.render.fps=24
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.preview_samples=16
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.030;scene.cycles.adaptive_min_samples=7
scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.use_simplify=False
scene.render.film_transparent=False;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8';scene.render.use_stamp=False
scene.render.filepath='//native-sample-'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.18 if bee else .08
scene.frame_set(1)
bpy.context.view_layer.objects.active=wood;wood.select_set(True)
for ar in bpy.context.screen.areas if bpy.context.screen else []:
 if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
assert not bpy.data.libraries and not any(im.source=='FILE' for im in bpy.data.images),'scene must be portable'
bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
with a.out.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
res={'species':a.species,'taxon':sp['taxon'],'sourceRig':'same measured-in-construction 3D axes and native organ seats; independently authored not scan','model':models,
      'organAssets':data,'cameraWitness':aim_bounds,'nativeSceneSHA256':sha,'nativeSceneBytes':a.out.stat().st_size,'blenderVersion':bpy.app.version_string,
      'hostIndependentAssetFiles':0,'runtimeSeconds':round(time.monotonic()-t0,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
      'framesAuthored':MAX_FRAME,'authoredClockFPS':24,'executedBeautyFrames':0,'note':'This receipt proves native author/save only, not optical quality. Close and whole-tree proof use the same edits.'}
with a.report.open('x') as out:json.dump(res,out,sort_keys=True,indent=2)
status(stage='saved_native',sceneSHA256=sha,bytes=a.out.stat().st_size)
