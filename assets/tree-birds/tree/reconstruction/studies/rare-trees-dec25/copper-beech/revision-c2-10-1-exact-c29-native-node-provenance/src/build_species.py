#!/usr/bin/env python3
"""Author two independent, portrait native Blender living specimens. No UI, footage or master inputs."""
import argparse,hashlib,json,math,random,resource,sys,time
from math import sin,cos,pi
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cambial_wood import AGE_FRAMES as FRAMES,MAX_FRAME,SPECS,birth_switch,grow_tree,wood_geom,wood_at,absolute_point,organ_point,org,proof,reach as reaches,roots_at,organ_point_cached,phenology_spans,wood_frames,root_plate_view
from botanical_primitives import Soup,lin,material,node,link,ramp,texture_noise,shader_detail,tint_material
from species_anatomy import age_aware_bark,donors
from juvenile_node_coverage import GAP_GROUP
from true_host_seats import TrueHostSeats
from host_wind_routes import HostWindRoutes,ROUTE_ATTR,REFERENCE_NAME,STRIDE
from bark_age_fields import bark_age_fields,FIELDS as BARK_FIELDS
from fast_exact_author import prepare_attachment_data,CachedAbsolutePoints
from leader_sync import LEADER_GROUPS,LEADER_LEAF,prepare_synced_leader_data,frozen_new_leader_release
from spray_shedding import COUNTS,LOWERS,live_blades
from persistent_spray_wood import ANNUAL_GROUPS,BIRTH as TWIG_BIRTH,SPAN as TWIG_SPAN,growth_fields,h32
from detached_petiole_transfer import PAIR as LEAF_TRANSFER,prepare as prepare_actual_leaf_transfer,ROW as DETACHED_ROW,BLADE as DETACHED_BLADE,DROP as DETACHED_DROP,LOSS as DETACHED_LOSS,ATTACHED_EXIT,ATTACHED_CLOSE,SIZE as DETACHED_SIZE,EXIT as DETACHED_EXIT,DECAY as DETACHED_DECAY,ANCHOR as DETACHED_ANCHOR,EULER as DETACHED_EULER,GROUND as DETACHED_GROUND,GROUND_N,GROUND_SAMPLES,GROUND_CLEARANCE,GROUND_SAFETY,exact_terrain_grid,ActualPolarGround
from leaf_fold_clock import leaf_fold_keys
P=argparse.ArgumentParser()
P.add_argument('--species',choices=tuple(SPECS),required=True)
for n in ['out','report']:P.add_argument('--'+n,type=Path,required=True)
P.add_argument('--execution',choices=['BOUNDED_RARE_TREE_CROWN_B_AUTHOR'],required=True)
a=P.parse_args(sys.argv[sys.argv.index('--')+1:])
assert bpy.app.version[:3]==(4,3,2) and not bpy.data.filepath,'4.3.2 factory scene only'
dir=Path(__file__).resolve().parents[1]
assert dir.name=='revision-c2-10-1-exact-c29-native-node-provenance' and dir.parent.name==a.species and all(x.parent==dir/'deliver' and not x.exists() and not x.is_symlink() for x in (a.out,a.report))
assert a.out.suffix=='.blend' and a.report.suffix=='.json'
author_started_monotonic=time.monotonic()
def status(**kw):print('RARE_TREE_V1 '+json.dumps(kw,sort_keys=True),flush=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
for c in list(scene.collection.children):scene.collection.children.unlink(c)
sp,a0=grow_tree(a.species)
bee=a.species=='copper-beech'
scene.name=sp['label']+' | Actual node to earth leaf release C2.10.1'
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
def age_keys(ob, states, names, frames=FRAMES):
 # Both the wood mesh and the organ-point callers supply lists of rows.
 # Canonicalize the entire validated input contract before performing any
 # arithmetic. This also refuses mismatched Blender Mesh/shape topology.
 deck=[np.asarray(phase,dtype=np.float32) for phase in states]
 if len(deck)!=len(frames) or len(names)!=len(frames):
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
  prev=frames[j-1];cur=frames[j]
  ky.value=0.;ky.keyframe_insert('value',frame=prev)
  ky.value=1.;ky.keyframe_insert('value',frame=cur)
  if j+1<len(frames):ky.value=0.;ky.keyframe_insert('value',frame=frames[j+1])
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
 def physical_host_wind(self,wind,reference):
  # Source mesh vertices encode the actual deformed rest parent rings and
  # child cap across the original keyed age deck. Field sampling is on that
  # point-only local control geometry, never on the modified wood itself.
  # The same small coherent offset affects all geometry and organ points
  # with this genuine original owner route. Route zero stays identical.
  info=self.n('GeometryNodeObjectInfo','Exact local wind host reference')
  info.transform_space='ORIGINAL'
  info.inputs['Object'].default_value=reference
  info.inputs['As Instance'].default_value=False
  route=self.named(ROUTE_ATTR)
  r0=self.m('MULTIPLY',self.m('MAXIMUM',0.,self.m('SUBTRACT',route,1.)),float(STRIDE))
  def sample(field,j,label):
   n=self.n('GeometryNodeSampleIndex',label)
   n.data_type='FLOAT_VECTOR';n.domain='POINT';n.clamp=False
   self.slot(n.inputs['Geometry'],info.outputs['Geometry'])
   self.slot(n.inputs['Value'],field)
   self.slot(n.inputs['Index'],self.m('ADD',r0,float(j)))
   return n.outputs['Value']
  frac=self.components(sample(self.pos,18,'Actual source host section fraction'))[0]
  def sum6(j,label):
   z=sample(wind,j,label)
   for i in range(1,6):z=self.v('ADD',z,sample(wind,j+i,label))
   return z
  h0=sum6(0,'Actual earlier host ring wind')
  h1=sum6(6,'Actual next host ring wind')
  child=sum6(12,'Actual own cap wind')
  h=self.v('ADD',self.v('SCALE',h0,self.m('SUBTRACT',1.,frac)),self.v('SCALE',h1,frac))
  residual=self.v('SCALE',self.v('SUBTRACT',h,child),1./6.)
  coherent=self.v('SCALE',residual,self.m('GREATER_THAN',route,0.))
  return self.v('ADD',wind,coherent)
 def actual_detached_transfer(self,ob,transfer_spray):
  # A real detached blade appears only when the same original attached
  # selective donor loses that blade. Released tissue follows its previously
  # frozen routed physical petiole, not the live branch position afterwards.
  loc=self.n('GeometryNodeSetPosition','True released original petiole and original flight')
  self.slot(loc.inputs['Geometry'],self.i.outputs['Geometry'])
  release=self.named(DETACHED_DROP);end=self.named(DETACHED_EXIT);ds=self.named(DETACHED_DECAY)
  attached_exit=self.named(ATTACHED_EXIT);close=self.named(ATTACHED_CLOSE);threshold=self.named(DETACHED_LOSS)
  demise=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',attached_exit,self.f),close)));area=self.m('MULTIPLY',demise,demise)
  is_last=self.m('LESS_THAN',threshold,.00001)
  ordinary=self.m('SUBTRACT',1.,self.m('GREATER_THAN',area,threshold));last=self.m('SUBTRACT',1.,self.m('LESS_THAN',self.f,attached_exit))
  released=self.mix(ordinary,last,is_last);visible=self.m('MULTIPLY',released,self.m('LESS_THAN',self.f,end))
  decay=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',end,self.f),self.m('SUBTRACT',end,ds))))
  size=self.m('MULTIPLY',self.named(DETACHED_SIZE),decay)
  q=self.ratio(self.f,release,self.named('Flight length'));q2=self.m('POWER',q,1.63)
  phase=self.named('Wind and phyllotaxis phase');flutter=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,5.16),phase));roll=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,7.22),self.m('MULTIPLY',phase,2.64)))
  mod=self.m('MULTIPLY',self.m('MULTIPLY',q,self.m('SUBTRACT',1.,q)),.42)
  anchor=self.named(DETACHED_ANCHOR,'FLOAT_VECTOR');x,y,z=self.components(anchor);dx,dy,g0=self.components(self.named(DETACHED_GROUND,'FLOAT_VECTOR'))
  # The actual original shared blade fold animation is also the exact
  # real terrain-contact envelope driver, including lying curled leaves.
  val=self.n('ShaderNodeValue','Exact original relative leaf curl clock')
  for frame,v in leaf_fold_keys(True,transfer_spray['group'],transfer_spray['kind']):
   val.outputs[0].default_value=v;val.outputs[0].keyframe_insert('default_value',frame=frame)
  ad=self.t.animation_data;assert ad and ad.action
  curves=[fc for fc in ad.action.fcurves if fc.data_path==val.outputs[0].path_from_id('default_value')];assert len(curves)==1
  for k in curves[0].keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
  curves[0].update();fp=self.m('MULTIPLY',self.clamp(val.outputs[0]),float(GROUND_N));actual_contact=0.
  for i,label in enumerate(GROUND_SAMPLES):
   weight=self.m('MAXIMUM',0.,self.m('SUBTRACT',1.,self.m('ABSOLUTE',self.m('SUBTRACT',fp,float(i)))))
   actual_contact=self.m('ADD',actual_contact,self.m('MULTIPLY',weight,self.named(label)))
  gz=self.m('ADD',g0,self.m('ADD',self.m('MULTIPLY',decay,actual_contact),self.named(GROUND_SAFETY)))
  offx=self.m('ADD',self.m('MULTIPLY',dx,q),self.m('MULTIPLY',flutter,mod));offy=self.m('MULTIPLY',dy,q);offz=self.m('MULTIPLY',self.m('SUBTRACT',gz,z),q2)
  self.slot(loc.inputs['Offset'],self.v('ADD',self.v('SUBTRACT',anchor,self.pos),self.xyz(offx,offy,offz)))
  rx,ry,rz=self.components(self.named(DETACHED_EULER,'FLOAT_VECTOR'))
  rx=self.mix(self.m('ADD',rx,self.m('MULTIPLY',roll,self.m('MULTIPLY',mod,6.1))),.04,q2)
  ry=self.mix(self.m('ADD',ry,self.m('MULTIPLY',flutter,self.m('MULTIPLY',mod,5.7))),.06,q2)
  rz=self.m('ADD',rz,self.m('MULTIPLY',q,self.m('MULTIPLY',phase,2.)))
  euler=self.n('FunctionNodeEulerToRotation');self.slot(euler.inputs[0],self.xyz(rx,ry,rz))
  joined=self.n('GeometryNodeJoinGeometry','Same existing detached row, exact original lamina donor')
  blade=self.named(DETACHED_BLADE)
  for i,o in enumerate(transfer_spray['singles']):
   source=self.n('GeometryNodeObjectInfo','Exact actual corresponding original node blade');source.transform_space='ORIGINAL';source.inputs['Object'].default_value=o;source.inputs['As Instance'].default_value=False
   inst=self.n('GeometryNodeInstanceOnPoints','Complementary physical leaf detachment from same original twig')
   selection=self.m('MULTIPLY',visible,self.m('LESS_THAN',self.m('ABSOLUTE',self.m('SUBTRACT',blade,float(i))),.25))
   self.slot(inst.inputs['Points'],loc.outputs['Geometry']);self.slot(inst.inputs['Selection'],selection);self.slot(inst.inputs['Instance'],source.outputs['Geometry']);self.slot(inst.inputs['Rotation'],euler.outputs[0]);self.slot(inst.inputs['Scale'],self.xyz(size,size,size));self.slot(joined.inputs['Geometry'],inst.outputs['Instances'])
  self.slot(self.o.inputs['Geometry'],joined.outputs['Geometry']);modifier=ob.modifiers.new(self.t.name,'NODES');modifier.node_group=self.t
 def perform(self,ob,proto=None,is_fall=False,frozen_leader=False,shed_variants=None,wind_reference=None,annual_spray=None,transfer_spray=None):
  if transfer_spray is not None:
   assert is_fall and frozen_leader and annual_spray is None and shed_variants is None and len(transfer_spray['singles'])==10
   self.actual_detached_transfer(ob,transfer_spray);return
  loc=self.n('GeometryNodeSetPosition','Shared current-year wind field')
  self.slot(loc.inputs['Geometry'],self.i.outputs['Geometry'])
  wind=self.wind()
  if wind_reference is not None:wind=self.physical_host_wind(wind,wind_reference)
  if proto is None:
   birth=self.named('Cambial face start');end=self.named('Cambial face end')
   filt=self.n('GeometryNodeDeleteGeometry','Complementary host cover / shared graft faces')
   filt.domain='FACE';filt.mode='ONLY_FACE'
   self.slot(filt.inputs['Geometry'],self.i.outputs['Geometry'])
   before=self.m('LESS_THAN',self.f,birth);after=self.m('GREATER_THAN',self.f,self.m('SUBTRACT',end,.001))
   self.slot(filt.inputs['Selection'],self.m('MAXIMUM',before,after))
   self.slot(loc.inputs['Geometry'],filt.outputs['Geometry'])
   self.slot(loc.inputs['Offset'],wind)
   self.slot(self.o.inputs['Geometry'],loc.outputs['Geometry'])
  else:
   birth,span,exit,drop,fall,close=(self.named(x) for x in ('Start frame','Open span','Exit frame','Release frame','Flight length','Senescence span'))
   onset=self.ease(self.ratio(self.f,birth,span))
   demise=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',exit,self.f),close)))
   visible=self.m('MULTIPLY',self.m('GREATER_THAN',self.f,self.m('SUBTRACT',birth,.01)),self.m('LESS_THAN',self.f,exit))
   sz=self.m('MULTIPLY',self.named('Specimen scale'),onset if shed_variants else self.m('MULTIPLY',onset,demise))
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
    if frozen_leader:
     started=self.m('GREATER_THAN',self.f,self.m('SUBTRACT',drop,.0001))
     anchor_shift=self.v('SCALE',self.v('SUBTRACT',self.named('Actual leader release attachment','FLOAT_VECTOR'),self.pos),started)
     leaf_position=self.v('ADD',self.pos,anchor_shift)
     x,y,z=self.components(leaf_position)
    else:x,y,z=self.components(self.pos)
    mod=self.m('MULTIPLY',self.m('MULTIPLY',q,self.m('SUBTRACT',1.,q)),.42)
    offx=self.m('ADD',self.m('MULTIPLY',dx,q),self.m('MULTIPLY',flutter,mod))
    offy=self.m('MULTIPLY',dy,q)
    offz=self.m('MULTIPLY',self.m('SUBTRACT',gz,z),q2)
    drift=self.xyz(offx,offy,offz)
    if frozen_leader:
     self.slot(loc.inputs['Offset'],self.v('ADD',anchor_shift,self.v('ADD',self.v('SCALE',wind,self.m('SUBTRACT',1.,q)),drift)))
    else:
     self.slot(loc.inputs['Offset'],self.v('ADD',self.v('SCALE',wind,self.m('SUBTRACT',1.,q)),drift))
    # Land onto the real ground grade at the end instead of holding a floating rotation.
    rx=self.mix(self.m('ADD',rx,self.m('MULTIPLY',roll,self.m('MULTIPLY',mod,6.1))),.04,q2)
    ry=self.mix(self.m('ADD',ry,self.m('MULTIPLY',flutter,self.m('MULTIPLY',mod,5.7))),.06,q2)
    rz=self.m('ADD',rz,self.m('MULTIPLY',q,self.m('MULTIPLY',phase,2.)))
   else:self.slot(loc.inputs['Offset'],wind)
   euler=self.n('FunctionNodeEulerToRotation')
   attitude_vector=self.xyz(rx,ry,rz);self.slot(euler.inputs[0],attitude_vector)
   if annual_spray is not None:
    assert not is_fall and shed_variants and len(annual_spray['singles'])==10 and len(annual_spray['variants'])==len(COUNTS)
    joined=self.n('GeometryNodeJoinGeometry','Persistent original twig and exclusive actual blade geometry')
    source_scale=self.named('Specimen scale')
    twig_birth=self.named(TWIG_BIRTH);twig_span=self.named(TWIG_SPAN)
    twig_stage=self.ease(self.ratio(self.f,twig_birth,twig_span));twig_size=self.m('MULTIPLY',source_scale,twig_stage)
    def instance(donor,points,selection,size,tag):
     obj=self.n('GeometryNodeObjectInfo',tag);obj.transform_space='ORIGINAL';obj.inputs['Object'].default_value=donor;obj.inputs['As Instance'].default_value=False
     inst=self.n('GeometryNodeInstanceOnPoints',tag)
     self.slot(inst.inputs['Points'],points);self.slot(inst.inputs['Selection'],selection);self.slot(inst.inputs['Instance'],obj.outputs['Geometry']);self.slot(inst.inputs['Rotation'],euler.outputs[0]);self.slot(inst.inputs['Scale'],self.xyz(size,size,size));self.slot(joined.inputs['Geometry'],inst.outputs['Instances'])
    # Real source woody donor, same measured owner/seat, scale, wind and
    # orientation. This annual structure outlives every original leaf exit.
    instance(annual_spray['support'],loc.outputs['Geometry'],self.m('GREATER_THAN',twig_stage,0.),twig_size,'Actual annual woody support (independent of foliage)')
    area=self.m('MULTIPLY',demise,demise)
    expanded=self.m('SUBTRACT',1.,self.m('LESS_THAN',onset,1.));opening=self.m('SUBTRACT',1.,expanded)
    stage_flags=[]
    for i,donor in enumerate(annual_spray['variants']):
     lo=self.m('GREATER_THAN',area,LOWERS[i]) if i<len(COUNTS)-1 else 1.
     hi=self.m('SUBTRACT',1.,self.m('GREATER_THAN',area,LOWERS[i-1])) if i else 1.
     active=self.m('MULTIPLY',visible,self.m('MULTIPLY',lo,hi));stage_flags.append(active)
     # A fully opened blade-only mesh keeps every original position/face
     # and the old exact retained cohort. One mature instance per spray,
     # avoiding tenfold mature instance overhead or invisible old wood.
     instance(donor,loc.outputs['Geometry'],self.m('MULTIPLY',expanded,active),sz,'Original full-size blade-only retained cohort')
    alive=live_blades(annual_spray['group'])
    for j,donor in enumerate(annual_spray['singles']):
     stages=[active for active,ids in zip(stage_flags,alive) if j in ids];assert stages
     active=stages[0]
     for v in stages[1:]:active=self.m('ADD',active,v)
     # The real node advances with its own annual twig elongation exactly;
     # relative leaf growth changes only anatomy around that one node.
     # Same authored Euler angles as the actual original instance rotation.
     offset=self.v('SCALE',annual_spray['pivots'][j],twig_size)
     rot=self.n('ShaderNodeVectorRotate','Exact actual moving node offset');rot.rotation_type='EULER_XYZ';self.slot(rot.inputs['Vector'],offset);self.slot(rot.inputs['Rotation'],attitude_vector)
     at=self.n('GeometryNodeSetPosition','Same actual petiole root on its elongating woody support');self.slot(at.inputs['Geometry'],loc.outputs['Geometry']);self.slot(at.inputs['Offset'],rot.outputs['Vector'])
     instance(donor,at.outputs['Geometry'],self.m('MULTIPLY',opening,active),sz,'Individual original blade expanding about its real node')
    self.slot(self.o.inputs['Geometry'],joined.outputs['Geometry'])
   elif shed_variants:
    assert len(shed_variants)==len(COUNTS) and shed_variants[0]==proto and not is_fall
    area=self.m('MULTIPLY',demise,demise)
    joined=self.n('GeometryNodeJoinGeometry','Exactly one original donor or blade subset per living spray')
    for i,donor in enumerate(shed_variants):
     # Mutually exclusive source intervals; actual remaining blades retain
     # full calibrated shape and size, do not all become miniature.
     lo=self.m('GREATER_THAN',area,LOWERS[i]) if i<len(COUNTS)-1 else 1.
     hi=self.m('SUBTRACT',1.,self.m('GREATER_THAN',area,LOWERS[i-1])) if i else 1.
     selection=self.m('MULTIPLY',visible,self.m('MULTIPLY',lo,hi))
     obj=self.n('GeometryNodeObjectInfo','Original or exact retained blade subset');obj.transform_space='ORIGINAL'
     obj.inputs['Object'].default_value=donor;obj.inputs['As Instance'].default_value=False
     inst=self.n('GeometryNodeInstanceOnPoints','Exclusive actual retained-blade cohort')
     self.slot(inst.inputs['Points'],loc.outputs['Geometry']);self.slot(inst.inputs['Selection'],selection);self.slot(inst.inputs['Instance'],obj.outputs['Geometry'])
     self.slot(inst.inputs['Rotation'],euler.outputs[0]);self.slot(inst.inputs['Scale'],self.xyz(sz,sz,sz));self.slot(joined.inputs['Geometry'],inst.outputs['Instances'])
    self.slot(self.o.inputs['Geometry'],joined.outputs['Geometry'])
   else:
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
faces,meta,ranges=wood_geom(a0);rows=org(a.species,sp,a0)
models=proof(a.species,(sp,a0,rows,faces,meta,ranges))
models['newJuvenileFixedNodeLeaves']={'count':len(rows[GAP_GROUP]),'sameOldWoodAndMatureTissue':False,'samePhysicalStationIdentitiesAndOldRootScaffold':True,'actualFreshPhysicalSourceNodes':True,'firstBirth':min(q['birth'] for q in rows[GAP_GROUP]),'lastExit':max(q['end'] for q in rows[GAP_GROUP])}
axis_ord={k:i for i,k in enumerate(a0)}
growth_labels=[f'{f:04} • age station {i:02}' for i,f in enumerate(FRAMES)]
wood_dates=wood_frames(a0);wood_labels=[f'{f:04} • cambial station {i:02}' for i,f in enumerate(wood_dates)]
models['newLeaderTissueScope']='Physically seated upper fixed leaves and active live apex; true winter terminal bud only in Fagus, small lateral winter buds in Cercis; all original tissue identities, dimensions and clocks unchanged; measured corrected physical descendant nodes.'
models['seasonalHandoffScope']='Original owner, tissue sizes, camera and clock retained; actual distal source host seats physically corrected; measured local spring leaf/flower precedence and gradually developing post-flower fruit before summer maturity.'
status(stage='source_graph_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),axes=len(a0),stations=sum(map(len,rows.values())))
state_cache={};rootposes={f:roots_at(a0,f,state_cache) for f in wood_dates};del state_cache
status(stage='exact_root_state_deck_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),poseCount=len(rootposes))
kinematics={};xyz=[wood_at(a0,ranges,f,rootposes[f],kinematics) for f in wood_dates];del kinematics
status(stage='exact_wood_pose_deck_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),poseCount=len(xyz))
root_plate_camera_plan=root_plate_view(a.species,a0,ranges,xyz[-1]);models['rootPlateCameraSourceWitness']=root_plate_camera_plan
# Derive physically measured current source host seats only after the
# independent all-date source collision policy is sealed. No fallback.
seat_policy=json.loads((dir/'src/DISTAL-HOST-SEAT-POLICY.json').read_text())
station_expect=json.loads((dir/'src/DISTAL-HOST-STATION-EXPECTATIONS.json').read_text());assert station_expect['sourceProofSHA256']==seat_policy['sourceProofSHA256']
wind_policy=json.loads((dir/'src/TRUE-HOST-WIND-MOTION-POLICY.json').read_text());assert station_expect['windAgeFillSourceProofSHA256']==wind_policy['sourceProofSHA256'] and wind_policy['allOriginalRestWoodKeysUnchanged'] and wind_policy['allActualSourceMotionPredicatesClear'] and wind_policy['allNewUnintendedSourceWindTriangleContacts']==0
assert seat_policy['allRigorousTargetsKept'] and seat_policy['allSourceDatesCollisionFree'] and seat_policy['allSourceDates']==list(wood_dates) and not seat_policy['nativeStarted']
seats=TrueHostSeats(a0,ranges,meta);target=set(seat_policy['selectedStrictDetachedAxes']);corrected={}
for f,old_xyz in zip(wood_dates,xyz):
 assert hashlib.sha256(np.asarray(old_xyz,dtype='<f4').tobytes()).hexdigest()==seat_policy['exactPriorWoodPoseHashes'][str(f)]
 new_xyz,shift=seats.wood_pose(old_xyz,rootposes[f],seat_policy['measuredSeatPolicy'],target,seat_policy['collisionDeflectionPolicy'])
 assert hashlib.sha256(np.asarray(new_xyz,dtype='<f4').tobytes()).hexdigest()==seat_policy['exactCorrectedWoodPoseHashes'][str(f)]
 corrected[f]=new_xyz
xyz=[corrected[f] for f in wood_dates]
# Source C2.7 recovered all native saved wood keys exactly. No retapering or
# arbitrary deeper static seat (some were already measured core centres).
wind_routes=HostWindRoutes(a0,ranges,meta,wind_policy['actualWindRiskAxes'])
wind_reference_deck=[wind_routes.control(corrected[f],rootposes[f]) for f in wood_dates]
assert all(hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()==wind_policy['exactControlPoseHashes'][str(f)] for f,x in zip(wood_dates,wind_reference_deck))
assert hashlib.sha256(np.asarray(wind_routes.wood_route,dtype='<f4').tobytes()).hexdigest()==wind_policy['exactWoodRouteFieldSHA256']
wind_reference=simplemesh(REFERENCE_NAME,wind_reference_deck[0],[],timber)
wind_reference['role']='Point-only real source host ring, rootward cap and source section fraction controls. No surface, render or external file.'
age_keys(wind_reference,wind_reference_deck,[f'{f:04} • physical host wind reference' for f in wood_dates],wood_dates)
models['physicalHostWindMotion']={'originalRestWoodGeometryAndClockExact':True,'actualOnlyEvidenceMeasuredWindRiskAxes':list(wind_routes.targets),'actualExactControlSourcePoseHashesMatched':True,'referencePoints':len(wind_reference.data.vertices),'explicitSameRouteForWoodAndOrganPoints':True,'actualSourceMotionProofSHA256':wind_policy['sourceProofSHA256'],'originalNativePredicateThresholdUnchangedM':4e-6,'actualSourceAllMatureIntegerDatesChecked':True,'actualSourceWindCollisionProofExact':True}
models['distalMeasuredHostContinuity']={'rigorousOldDetachedAxesCorrected':len(target),'collisionDeflectionAxes':len(seat_policy['collisionDeflectionPolicy']),'allOldRootTrunkScaffoldCoordinatesExact':True,'allParentChildSourceClocksAndDimensionsRetained':True,'allSourceDatesCollisionAuditExact':True,'actualStationSourceUsesMeasuredCorrectedPhysicalHostRing':True,'oldNativeNotReplaced':True}
status(stage='measured_deformed_host_wood_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),rigorousDetachedAxes=len(target))

wood=simplemesh('Rooted perennial cambium; shared-vertex host collars',xyz[0],[face[:-1] for face in faces],timber,[age_aware_bark(a.species,0),age_aware_bark(a.species,1)])
wood.data.polygons.foreach_set('material_index',[int(face[-1]>=3) for face in faces])
bark_start,bark_span,bark_root=bark_age_fields(a.species,a0,ranges,meta)
for field,values in zip(BARK_FIELDS,(bark_start,bark_span,bark_root)):attr(wood.data,field,'FLOAT',values)
models['outerBarkMaturitySource']={'localAttributeNames':list(BARK_FIELDS),'pointCount':len(bark_start),'youngToOldClockHeldAt':282,'startFramesRange':[float(bark_start.min()),float(bark_start.max())],'windowRange':[float(bark_span.min()),float(bark_span.max())],'sourceStationReachBased':True,'geometryUnchanged':False,'rootTrunkScaffoldGeometryExact':True,'notAClaimOfInternalBarkAnatomy':True}
wood['outer bark maturity']='Actual modeled station birth supplies smooth juvenile color and old texture activation. Root tissue uses muted brown. No extra bark displacement; corrected true host attachment geometry only; original camera.'
del bark_start,bark_span,bark_root
attr(wood.data,'Axis emerges at','FLOAT',[q[4] for q in meta]);attr(wood.data,'Support axis ordinal','FLOAT',[axis_ord[q[0]] for q in meta]);attr(wood.data,ROUTE_ATTR,'FLOAT',wind_routes.wood_route)
for name,values in (('Cambial face start',ranges.face_start),('Cambial face end',ranges.face_end)):
 aa=wood.data.attributes.new(name,'FLOAT','FACE');aa.data.foreach_set('value',values)
wood['collar topology']='Original shared indexed sockets, roots and scaffold held exact. All rigorously proven detached source caps corrected to measured actual parent tissue; complete rigid descendant geometry follows physical node with collision-reviewed small deflections. Other old distal overlaps retained.'
wood['growth identity']='Original B2 aerial graph and axis births, continuous height/cambial radius, persistent root-to-crown index topology.'
age_keys(wood,xyz,wood_labels,wood_dates)
del xyz,faces,meta  # corrected physical source poses retained only until exact organ deck authoring
NG('Wood • Spatial wind with stationary root').perform(wood,wind_reference=wind_reference)
status(stage='wood',axes=len(a0),vertices=len(wood.data.vertices),elapsedSeconds=round(time.monotonic()-author_started_monotonic,3))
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
shed_variants={};annual_sprays={};assets=donors(a.species,shelf,rows,shed_variants,annual_sprays)
assert set(annual_sprays)==set(ANNUAL_GROUPS) and bee
annual_expect=json.loads((dir/"src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json").read_text())
for group,spray in annual_sprays.items():
 w=spray["proof"];e=annual_expect["actualOriginalFourDonors"][str(spray["group"])]
 assert w["originalFullBasisSHA256"]==e["originalActualNativeFullBasisSHA256"] and w["originalFullAlternateSHA256"]==e["originalActualNativeFoldedSHA256"],group
 assert w["correctedTwigSHA256"]==e["correctedTwigSHA256"],(group,w["correctedTwigSHA256"],e["correctedTwigSHA256"])
 for j,b in enumerate(w["individualBlades"]):
  x=e["originalFullNativeBladeBasisAndFoldedSubsetsPreserveExactSHA256"][j]
  assert b["sourceBasisSHA256"]==x["basis"] and b["sourceAltSHA256"]==x["alternate"],(group,j)
assert set(shed_variants)=={k for k in rows if k.startswith('adult spray ') or k=='young spray'}
assert set(assets)==set(rows),(set(rows)-set(assets),set(assets)-set(rows))
status(stage='donors_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),groupCount=len(assets))
attachment_decks,landing_values,leader_release=prepare_synced_leader_data(a0,{k:v for k,v in rows.items() if k!=GAP_GROUP},FRAMES,wood_dates,rootposes,grade)
juvenile_decks,juvenile_landing=prepare_attachment_data(a0,{GAP_GROUP:rows[GAP_GROUP]},wood_dates,rootposes,grade)
juvenile_release,juvenile_landing[GAP_GROUP]=frozen_new_leader_release(juvenile_decks[GAP_GROUP],wood_dates,rows[GAP_GROUP],grade)
attachment_decks.update(juvenile_decks);landing_values.update(juvenile_landing);del juvenile_decks,juvenile_landing
models['newJuvenileFrozenReleaseRows']=len(juvenile_release)
leader_labels=[f'{f:04} • synchronized leader station {i:02}' for i,f in enumerate(wood_dates)]
models['newLeaderSynchronizedPoseDates']=list(wood_dates)
models['oldOrganPoseDatesRetained']=list(FRAMES)
models['newLeaderReleaseFrozenRows']=len(leader_release)
# Old calibrated source clocks/dimensions stay; corrected measured host
# geometry drives ALL source attachment poses and true fixed release.
# The age-fill leaf group actually had two visibly displaced physical
# source attachment positions at f148/169 from its coarser old key deck.
# Preserve every old authored coordinate and owner/clock; add only the
# seven measured physical source wood key positions. Other groups unchanged.
synchronized_groups=set(LEADER_GROUPS)|{GAP_GROUP,'age-fill leaf'}
oldgroups={k:v for k,v in rows.items() if k not in synchronized_groups}
newgroups={k:v for k,v in rows.items() if k in synchronized_groups}
models['synchronizedAgeFillSource']={'actualGroup':'age-fill leaf','sameOriginalOwnerDonorClock':True,'originalPoseDates':list(FRAMES),'newWoodKeyPoseDates':list(wood_dates),'allOriginal16RestPoseKeysByteExact':True,'actualSevenNewPhysicalSourceKeyDates':sorted(set(wood_dates)-set(FRAMES)),'actualSourceProofSHA256':wind_policy['sourceProofSHA256']}
attachment_decks=seats.corrected_decks(oldgroups,FRAMES,rootposes,corrected)
attachment_decks.update(seats.corrected_decks(newgroups,wood_dates,rootposes,corrected));del corrected
physical_release={}
for k,stations in rows.items():
 if any(q['drop']<MAX_FRAME for q in stations):
  ds=wood_dates if k in synchronized_groups else FRAMES
  physical_release[k],landing_values[k]=frozen_new_leader_release(attachment_decks[k],ds,stations,grade)
models['distalMeasuredHostContinuity']['allActualCopperDetachedGroupReleaseAnchorsFrozen']={k:len(v) for k,v in physical_release.items()}
for k,poses in attachment_decks.items():
 ds=wood_dates if k in synchronized_groups else FRAMES
 assert all(hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()==station_expect['correctedStoredPointDeckHashesByGroup'][k][str(f)] for f,x in zip(ds,poses))
for k,v in physical_release.items():
 e0=station_expect['correctedFrozenReleaseRowsAndGradeHashes'][k];assert hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()==e0['correctedFrozenSourceAnchorFloat32SHA256'] and hashlib.sha256(np.asarray(landing_values[k],dtype='<f4').tobytes()).hexdigest()==e0['correctedLandingGradeFloat32SHA256']
models['distalMeasuredHostContinuity']['allExactPhysicallyCorrectedSourceStationReleaseDeckHashesMatched']=True
# Same exact C2.9 persistent annual author source, paired with original
# previously illustrative detached representatives. New data is additive;
# every historical clock, source owner/scale and old release field retained.
transfer_expect=json.loads((dir/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json').read_text())
assert transfer_expect['actualPreviousC210ExactSourceProofSHA256']=='c850d48a7fab0cb9fb4cf425af3abe9344c5b7b8a630581cae1f93693d1b3053' and transfer_expect['actualFailedC210SourceBindingDiagnosisSHA256']=='0d95079605a3592a10406d823f5669d2de051184cc2116dd15deac85e299853f' and transfer_expect['actualActualParentIndependentStockSHA256']=='560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c' and transfer_expect['actualOldNeutralNativeRawSHA256']=='204532b3be4069be6f7569d42686c31b4733b4867b58c7ef5ba271ac1a2a9cac' and not transfer_expect['nativeStarted']
soil_v,soil_f,soil_r=exact_terrain_grid();soil_sampler=ActualPolarGround(soil_v,soil_f,soil_r);soil_expect=transfer_expect['actualOriginalTrueNativeTerrainMeshSource'];assert h32(soil_v)==soil_expect['actualNativeOriginalTerrainVerticesSHA256'] and hashlib.sha256(np.asarray([i for f in soil_f for i in f],dtype='<i4').tobytes()).hexdigest()==soil_expect['actualNativeOriginalTerrainCornerVerticesSHA256'] and hashlib.sha256(np.asarray(np.r_[0,np.cumsum([len(f) for f in soil_f])],dtype='<i4').tobytes()).hexdigest()==soil_expect['actualNativeOriginalTerrainFaceOffsetsSHA256']
transfer_fields={};annual_angle_cache={};annual_growth_cache={};annual_geometry_cache={}
for k,spray in annual_sprays.items():
 rr=rows[k];annual_angle_cache[k]=np.asarray([attitude(seats.rotated_axis(q),'Y') for q in rr],dtype='<f4');annual_growth_cache[k]=growth_fields(rr,a0,reaches,birth_switch,phenology_spans,k)
 B=[];A=[]
 for obj in spray['singles']:
  ks=obj.data.shape_keys.key_blocks;assert len(ks)==2 and len(obj.data.vertices)==78
  basis0=np.empty(78*3,dtype='<f4');alternate0=np.empty(78*3,dtype='<f4');ks[0].data.foreach_get('co',basis0);ks[1].data.foreach_get('co',alternate0);B.append(basis0.reshape(78,3));A.append(alternate0.reshape(78,3))
 annual_geometry_cache[k]={'pivots':spray['pivots'],'basis':np.asarray(B,dtype='<f4'),'alternate':np.asarray(A,dtype='<f4')}
 spray['kind']='nursery spray' if k=='young spray' else 'spray'
for detached,k in LEAF_TRANSFER.items():
 rr=rows[k];geo=annual_geometry_cache[k];expected=transfer_expect['actualSourceAndRealExistingBladeReleaseFields'][detached]
 # Actual C2.9 stock-verified source vectors and donor geometry, not
 # the two previously inferred 10-nm pivot values that failed C2.10.
 assert h32(annual_angle_cache[k])==expected['originalSourceFloat32StationAttitudeSHA256'],('exact actual parent station attitude',k)
 assert h32(geo['pivots'])==expected['actualOriginalNodePivotSourceSHA256'],('exact actual native parent graph petiole pivots',k)
 assert all(h32(x)==v['basis'] and h32(y)==v['alternate'] for x,y,v in zip(geo['basis'],geo['alternate'],expected['actualOriginalNodeBladeLocalGeometrySHA256s'])),('exact actual parent original detached local donor basis/alt',k)
 attrs,actual=prepare_actual_leaf_transfer(detached,rows[detached],rr,geo,attachment_decks[k],wood_dates if k in synchronized_groups else FRAMES,wind_reference_deck,wood_dates,wind_routes.organ_route(rr),annual_angle_cache[k],annual_growth_cache[k],phenology_spans,soil_sampler,audit_dense=False,safety_override=expected['physicalRealGroundSourceVertexEnvelope']['allPerRowMeasuredContactClearanceFloat32'])
 assert actual['actualExactNativeSourceClockFieldHashes']==expected['actualExactNativeSourceClockFieldHashes'] and actual['originalSourceSamePhysicalOwnerSeatMappingSHA256']==expected['originalSourceSamePhysicalOwnerSeatMappingSHA256'] and actual['actualOnlyMeasuredShortSourceLifetimeExtendedRows']==expected['actualOnlyMeasuredShortSourceLifetimeExtendedRows'],detached
 actual['actualIndependentExactSourceEnvelopeProof']={k:v for k,v in expected['physicalRealGroundSourceVertexEnvelope'].items() if k!='allPerRowMeasuredContactClearanceFloat32'};transfer_fields[detached]=(attrs,actual)
models['actualExactDetachedPetioleTransfers']={k:v[1] for k,v in transfer_fields.items()}
models['actualExactNativeC29DetachedDonorSourceBinding']={'actualPriorIndependentlyPassedNativeStockSHA256':transfer_expect['actualActualParentIndependentStockSHA256'],'actualExactOldNeutralNativeSourceSHA256':transfer_expect['actualOldNeutralNativeRawSHA256'],'actualPreviouslyFailedC210BindingDiagnosisSHA256':transfer_expect['actualFailedC210SourceBindingDiagnosisSHA256'],'allExactNativeParentStationAttitudesAndNodePivotsVerified':True,'allExactNativeParentOriginalSingleDonorBasisAndAlternateVerified':True,'actualNewSourceVerifiedChangedSelectedRows':transfer_expect['actualOriginalSourceDetachedRepresentativesTotals']['actualPreciseParentDonorAffectedRowsRechecked']}
assert sum(v[1]['originalDetachedRepresentativeRows'] for v in transfer_fields.values())==11988
status(stage='exact_attachment_decks_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),groupCount=len(attachment_decks))
data=[]
for n,(key,stations) in enumerate(rows.items()):
 proto=assets[key];up='Y' if 'leaf' in key or 'spray' in key or key=='young heart' else 'Z'
 proto.location=(1040.+.28*n,-45.,6.)
 for vi,v in enumerate(shed_variants.get(key,())[1:],1):v.location=(1050.+.28*n,-45.-.40*vi,6.)
 if key in annual_sprays:
  x=annual_sprays[key]
  for vi,v in enumerate([x['support']]+x['singles']+x['variants']):v.location=(1070.+.28*n,-45.-.50*vi,6.)
 proto['role']='Off-camera editable native mesh, instanced at actual host-wood attachment points.'
 pointposes=attachment_decks[key]
 ob=simplemesh('Attachment cloud • '+key,pointposes[0],[],organs)
 attr(ob.data,'Start frame','FLOAT',[q['birth'] for q in stations])
 spans=[phenology_spans(key,q) for q in stations]
 attr(ob.data,'Open span','FLOAT',[z[0] for z in spans]);attr(ob.data,'Senescence span','FLOAT',[z[1] for z in spans])
 attr(ob.data,'Exit frame','FLOAT',[q['end'] for q in stations])
 attr(ob.data,'Release frame','FLOAT',[q['drop'] for q in stations])
 attr(ob.data,'Flight length','FLOAT',[q['fall'] for q in stations])
 attr(ob.data,'Specimen scale','FLOAT',[q['scale'] for q in stations])
 attr(ob.data,'Wind and phyllotaxis phase','FLOAT',[q['flutter'] for q in stations])
 attr(ob.data,'Station attitude','FLOAT_VECTOR',annual_angle_cache[key] if key in annual_angle_cache else [attitude(seats.rotated_axis(q),up) for q in stations])
 attr(ob.data,'Support axis ordinal','FLOAT',[axis_ord[q['owner']] for q in stations])
 if key in annual_sprays:
  gf=annual_growth_cache[key];e=annual_expect['groupActualFields'][key]
  assert len(gf)==e['sourceRows'] and h32(gf[:,0])==e['twigBirthFloat32SHA256'] and h32(gf[:,1])==e['twigSpanFloat32SHA256'],key
  attr(ob.data,TWIG_BIRTH,'FLOAT',gf[:,0]);attr(ob.data,TWIG_SPAN,'FLOAT',gf[:,1])
  annual_sprays[key]['proof']['actualGrowthFieldHashes']={'twigBirthFloat32SHA256':h32(gf[:,0]),'twigSpanFloat32SHA256':h32(gf[:,1])}
 if key in transfer_fields:
  for label,v in transfer_fields[key][0].items():attr(ob.data,label,'FLOAT_VECTOR' if np.ndim(v)==2 else 'FLOAT',v)
 attr(ob.data,'Drift and true grade','FLOAT_VECTOR',landing_values[key])
 if key in synchronized_groups:age_keys(ob,pointposes,leader_labels,wood_dates)
 else:age_keys(ob,pointposes,growth_labels)
 native_drop=any(q['drop']<MAX_FRAME for q in stations)
 if native_drop:attr(ob.data,'Actual leader release attachment','FLOAT_VECTOR',physical_release[key])
 organ_route=wind_routes.organ_route(stations)
 referenced=bool(np.any(organ_route))
 if referenced:
  assert hashlib.sha256(np.asarray(organ_route,dtype='<f4').tobytes()).hexdigest()==wind_policy['exactAffectedOrganRouteFieldHashes'][key]
  attr(ob.data,ROUTE_ATTR,'FLOAT',organ_route)
 else:assert key not in wind_policy['exactAffectedOrganRouteFieldHashes']
 NG('Living attachment • '+key).perform(ob,proto,native_drop,native_drop,shed_variants.get(key),wind_reference=wind_reference if referenced else None,annual_spray=annual_sprays.get(key),transfer_spray=annual_sprays[LEAF_TRANSFER[key]] if key in LEAF_TRANSFER else None)
 data.append(dict(group=key,stations=len(stations),prototype=proto.name,faces=len(proto.data.polygons),animatedFall=native_drop,retainedBladeVariants=[{'count':cnt,'object':v.name,'faces':len(v.data.polygons)} for cnt,v in zip(COUNTS,shed_variants.get(key,()))]))
del attachment_decks,landing_values
status(stage='organs',groups=len(data),points=sum(v['stations'] for v in data),elapsedSeconds=round(time.monotonic()-author_started_monotonic,3))

mat,bs,nd=material('Loam, grass and small leaf litter • ground grade','686445',.93)
coord=node(nd,'ShaderNodeTexCoord',-803,157)
tex=texture_noise(nd,-640,160,.83 if not bee else .59,4,coord.outputs['Object'])
mm=ramp(nd,-458,195,[(.15,'344128'),(.33,'4f6335'),(.56,'697b43'),(.86,'8b935c')])
link(nd,tex.outputs['Fac'],mm.inputs['Fac'])
geo=node(nd,'ShaderNodeNewGeometry',-803,415);flt=node(nd,'ShaderNodeVectorMath',-616,430);flt.operation='MULTIPLY'
link(nd,geo.outputs['Position'],flt.inputs[0]);flt.inputs[1].default_value=(1.,1.22,0.)
norm=node(nd,'ShaderNodeVectorMath',-440,430);norm.operation='LENGTH';link(nd,flt.outputs[0],norm.inputs[0])
soil=node(nd,'ShaderNodeMapRange',-270,418);soil.inputs['From Min'].default_value=.13;soil.inputs['From Max'].default_value=.78 if not bee else 1.68
link(nd,norm.outputs['Value'],soil.inputs['Value'])
mix=node(nd,'ShaderNodeMixRGB',-79,173);mix.inputs[1].default_value=lin('645345')
link(nd,soil.outputs[0],mix.inputs[0]);link(nd,mm.outputs[0],mix.inputs[2]);link(nd,mix.outputs[0],bs.inputs['Base Color'])
grit=texture_noise(nd,-635,-70,95,3,coord.outputs['Object']);grain=shader_detail(nd,bs.inputs['Normal'],grit.outputs['Fac'],.30,.007 if not bee else .012)
loam=texture_noise(nd,-635,-292,18,3,coord.outputs['Object']);rough=node(nd,'ShaderNodeBump',-340,-290);rough.inputs['Strength'].default_value=.18;rough.inputs['Distance'].default_value=.011;link(nd,loam.outputs['Fac'],rough.inputs['Height']);link(nd,rough.outputs['Normal'],grain.inputs['Normal'])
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
assert h32(gverts)==soil_expect['actualNativeOriginalTerrainVerticesSHA256'] and hashlib.sha256(np.asarray([i for f in gfaces for i in f],dtype='<i4').tobytes()).hexdigest()==soil_expect['actualNativeOriginalTerrainCornerVerticesSHA256'],'unchanged actual original soil source contact mesh'
simplemesh('Continuous garden valley to horizon; dense rooted foreground',gverts,gfaces,habitat,[mat])
del gverts,gfaces
# Real foreground grass blades. Bare collar stays visible; hard horizon
# disappears behind irregular back slopes. Ground is dirt, not a green plate.
# Preserve exact C1 backdrop placement RNG sequence despite new grass
# anatomy. Replay its scalar draw roster only; do not rebuild the old mesh.
def c1_backdrop_rng():
 old=random.Random(150071 if bee else 59043)
 for j in range(16500 if bee else 12800):
  if j<5400:
   r=.15+old.random()**1.68*5.2;theta=old.random()*math.tau;x,y=cos(theta)*r,sin(theta)*r
   if r<.29 and old.random()<.94:continue
  else:x=old.uniform(-37.,37.) if bee else old.uniform(-13,13);y=old.uniform(-78,19) if bee else old.uniform(-25,14)
  patch=.67+.17*sin(1.77*x+.67*y)+.13*sin(-.78*x+2.46*y)
  if old.random()>patch:continue
  old.uniform(.041,.16);old.random();old.uniform(.0028,.0096)
  for k in range(old.randint(3,6)):
   old.uniform(-.023,.023);old.uniform(-.023,.023);old.random();old.uniform(.52,1.31);old.random()
 return old
# A root-shaped grass exclusion near exposed cambial ridges, not a circular
# fake clearing. Finer curved blades occupy the true ground beside roots.
root_corridors=[]
for k,x0 in a0.items():
 if x0.get('c1_root_class')!='primary':continue
 path=x0['path'];tt=np.linspace(0,1,len(path));limit=x0['c2_surface_end']
 for q0,q1,t0,t1 in zip(path[:-1],path[1:],tt[:-1],tt[1:]):
  if t0>limit:continue
  ax,ay=q0[:2];dx,dy=q1[:2]-q0[:2];l2=dx*dx+dy*dy
  if l2>1e-9:root_corridors.append((ax,ay,dx,dy,l2,max(.018,x0['R']*(1.-t0)**.89)*1.45))
rng=random.Random(211608 if bee else 161509)
grass=[tint_material('Grass blades / '+str(i),c,.86,.009,.08) for i,c in enumerate(('394d30','55683d','687a49','869057'))]
g=Soup()
for j in range(14000 if bee else 10900):
 if j<4750:
  r=.17+rng.random()**1.63*5.2;theta=rng.random()*math.tau;x,y=cos(theta)*r,sin(theta)*r
  if r<sp['R']*1.34 and rng.random()<.96:continue
 else:x=rng.uniform(-37.,37.) if bee else rng.uniform(-13,13);y=rng.uniform(-78,19) if bee else rng.uniform(-25,14)
 patch=.66+.17*sin(1.77*x+.67*y)+.13*sin(-.78*x+2.46*y)
 if rng.random()>patch:continue
 near=1.0;rr=math.hypot(x,y)
 if rr<(3.7 if bee else 1.5):
  for ax,ay,dx,dy,l2,w in root_corridors:
   t=max(0.,min(1.,((x-ax)*dx+(y-ay)*dy)/l2));dist=math.hypot(x-(ax+t*dx),y-(ay+t*dy));near=min(near,dist/max(.012,w))
  if near<.84 and rng.random()<.91:continue
 # 3.4–8mm total common turf blade width, longer curved distal ends,
 # individually rooted tufts. Near the actual exposed ridge, shorter and
 # sparser grass reveals real root/soil contact rather than blocking it.
 z=grade(x,y);h=rng.uniform(.028,.105)*(1.22 if rng.random()<.10 else 1.);wd=rng.uniform(.0017,.004)
 clearance=max(.0,min(1.,(rr-sp['R']*1.13)/(.95 if bee else .49)));h*=.39+.61*(clearance*clearance*(3-2*clearance));h*=min(1.,.59+.41*near)
 for k in range(rng.randint(3,5)):
  xy=(x+rng.uniform(-.019,.019),y+rng.uniform(-.019,.019));p=Vector((*xy,grade(*xy)-.001));th=rng.random()*math.tau;u=Vector((cos(th),sin(th),0));f=Vector((-u.y,u.x,0));h0=h*rng.uniform(.60,1.30);curve=rng.uniform(.18,.65)
  p1=p+f*h0*curve*.17+Vector((0,0,h0*.36));p2=p+f*h0*curve*.58+Vector((0,0,h0*.72));tip=p+f*h0*curve+Vector((0,0,h0*.93))
  v0=[p-u*wd,p+u*wd,p1+u*wd*.74,p1-u*wd*.74,p2+u*wd*.30,p2-u*wd*.30,tip]
  basecol=lin('435735');midcol=lin('6b7c48');tipcol=lin('a0a66d');idx=[g.pt(v,basecol if i<2 else midcol if i<6 else tipcol) for i,v in enumerate(v0)];c=int(rng.random()*len(grass));g.face((idx[0],idx[1],idx[2],idx[3]),c);g.face((idx[3],idx[2],idx[4],idx[5]),c);g.face((idx[5],idx[4],idx[6]),c)
g.object('C2 fine curved meadow blades • rooted gradients',habitat,grass)
del g
rng=c1_backdrop_rng()

# Irregular native twig and lamina backdrop, attenuated behind the specimen.
# Branch heights and volumes are unequal; no deterministic row of shapes.
# Distant overlapping foliage under a true multi-tier woody architecture.
# Three editable native shrub/copse prototypes share mesh, rotated and scaled
# slightly at individual real terrain stations. No sparse wireframe sprouts,
# silhouettes, random spheres, planes, or texture foliage.
greens=[tint_material('Garden back leaf '+str(i),col,.74,.02,.12) for i,col in enumerate(
 ('3b5533','546c3d','6d844a','768e5b'))]
smallwood=tint_material('Distant woody branch','5d6042',.82)
def back_leaf(mesh,base,d,L,W,mi,rng):
 d=Vector(d).normalized();u=d.cross(Vector((.23,.09,1))).normalized();v=u.cross(d).normalized()
 c0=lin(('3f5a36','506837','66834a','738658')[mi])
 c1=lin(('5b7543','81904f','829454','99a872')[mi])
 q=base+d*L*.48+v*.16*W
 p0=mesh.pt(base,c0);p1=mesh.pt(q-u*W,c1);p2=mesh.pt(q+v*W*.27,c1);p3=mesh.pt(q+u*W,c1)
 p4=mesh.pt(base+d*L+v*W*rng.uniform(-.24,.21),c0)
 mesh.face((p0,p1,p2),mi);mesh.face((p0,p2,p3),mi);mesh.face((p1,p4,p2),mi);mesh.face((p2,p4,p3),mi)
canopies=[]
for j in range(3):
 q=Soup();h=(4.70 if bee else 2.15)*(1.+j*.08);r=random.Random(31646+j*157+(1058 if bee else 0))
 stem=Vector((r.uniform(-.11,.14)*h,r.uniform(-.07,.12)*h,h*.88))
 q.tube([(0,0,0),stem*.32,stem*.65,stem],[h*.019,h*.013,h*.007,h*.002],[lin('52583b'),lin('8b8155')],4,7)
 for k in range(18 if bee else 16):
  u=.19+.80*(k+.22)/18;root=stem*u
  theta=k*2.399963+j*.812+r.uniform(-.28,.28)
  reach=h*(.32+.19*sin(pi*u))*r.uniform(.67,1.17)
  end=root+Vector((math.cos(theta)*reach,math.sin(theta)*reach,h*r.uniform(.07,.24)))
  bend=root.lerp(end,.45)+Vector((0,0,h*.07))
  q.tube([root,bend,end],[h*.0061,h*.0039,h*.0011],[lin('555d3a'),lin('7c7950')],4,5)
  for n in range(8):
   w=.18+.81*(n+.31)/8;seat=root.lerp(end,w)+Vector((0,0,h*.045*sin(pi*w)))
   phi=theta+(1 if n%2 else -1)*r.uniform(.50,1.48)
   side=h*r.uniform(.10,.24)*(1.20-.39*w)
   shoot=Vector((cos(phi)*side,sin(phi)*side,h*r.uniform(-.013,.093)))
   q.tube([seat,seat+shoot*.52,seat+shoot],[h*.0019,h*.0011,h*.0004],[lin('716c42'),lin('a39a57')],4,4)
   for m in range(26 if bee else 19):
    t=(m+.43)/(26 if bee else 19);backdrop_leaf_seat=seat+shoot*t
    ang=phi+(-1 if m%2 else 1)*r.uniform(.44,1.48)
    L=r.uniform(.072,.137) * (1.11 if bee else 1.)
    d=(cos(ang),sin(ang),r.uniform(-.38,.49))
    back_leaf(q,backdrop_leaf_seat,d,L,L*r.uniform(.37,.52),(n+m+j)%4,r)
  # Several terminal fans give the branch ends varied volume rather than
  # leaves arranged only on a single linear wire.
  for n in range(4):
   phi=theta+n*1.583+r.uniform(-.23,.39);u=Vector((cos(phi)*h*.12,sin(phi)*h*.12,h*r.uniform(.026,.09)))
   q.tube([end,end+u],[h*.0011,h*.0004],[lin('6c7144'),lin('a29361')],4,4)
   for m in range(11):
    t=(m+.4)/11;backdrop_leaf_seat=end+u*t;ang=phi+(-1 if m%2 else 1)*r.uniform(.5,1.48)
    L=r.uniform(.071,.135)*(1.1 if bee else 1.)
    back_leaf(q,backdrop_leaf_seat,(cos(ang),sin(ang),r.uniform(-.4,.6)),L,L*.44,(m+n+j)%4,r)
 donor=q.object('Backdrop actual deciduous foliage prototype '+str(j+1),shelf,[*greens,smallwood])
 donor.location=(1100.+j*10,-54,0);canopies.append(donor.data)
 del q
bands=((27,25,47,45,.95,1.36),(34,47,87,76,1.08,1.66),(27,87,160,135,1.31,1.94)) if bee else (
       (23,9,18,15,.78,1.21),(28,19,36,29,.92,1.45),(21,33,63,51,1.16,1.75))
for band,(count,ylo,yhi,xlim,slo,shi) in enumerate(bands):
 for i in range(count):
  x=rng.uniform(-xlim,xlim);y=rng.uniform(ylo,yhi)
  if abs(x)<(.28 if bee else .27)*xlim and band==0 and rng.random()<.72:continue
  o=linked(f'Garden edge actual canopy {band+1}-{i+1}',canopies[(i+band)%3],habitat)
  o.location=(x,y,grade(x,y))
  o.rotation_euler[2]=rng.uniform(0,math.tau)
  sz=rng.uniform(slo,shi);o.scale=(sz*rng.uniform(.86,1.15),sz*rng.uniform(.87,1.13),sz*rng.uniform(.85,1.17))
# Sky: a gentler exposure for direct rays; a clear cool portrait background.
world=bpy.data.worlds.new('Open diffuse sky above the garden');scene.world=world;world.use_nodes=True
nw=world.node_tree;no=nw.nodes;no.clear()
wo=node(nw,'ShaderNodeOutputWorld',455,130);sb=node(nw,'ShaderNodeBackground',275,30);bb=node(nw,'ShaderNodeBackground',279,242)
sky=node(nw,'ShaderNodeTexSky',-539,-115);sky.sky_type='NISHITA';sky.sun_disc=False
sky.sun_elevation=math.radians(34);sky.sun_rotation=math.radians(235);sky.altitude=.12;sky.air_density=.94;sky.dust_density=.23;sky.ozone_density=1.
link(nw,sky.outputs['Color'],sb.inputs['Color']);sb.inputs['Strength'].default_value=.20
tx=node(nw,'ShaderNodeTexCoord',-627,243);zz=node(nw,'ShaderNodeSeparateXYZ',-459,260)
# 'Normal' is defined for World sky direction; Generated is not. Using
# actual direction rather than a textured flat layer leaves true open sky.
link(nw,tx.outputs['Normal'],zz.inputs[0])
mr=node(nw,'ShaderNodeMapRange',-295,260);mr.inputs['From Min'].default_value=-.28;mr.inputs['From Max'].default_value=.01
link(nw,zz.outputs['Z'],mr.inputs['Value'])
tint=ramp(nw,-124,281,[(0.,'526f95' if bee else '5d79a0'),(.48,'88a9c4'),(1.,'c9d7d4')])
link(nw,mr.outputs[0],tint.inputs[0]);link(nw,tint.outputs[0],bb.inputs['Color']);bb.inputs['Strength'].default_value=.91
lp=node(nw,'ShaderNodeLightPath',-122,-171);mixw=node(nw,'ShaderNodeMixShader',364,137)
link(nw,lp.outputs['Is Camera Ray'],mixw.inputs[0]);link(nw,sb.outputs[0],mixw.inputs[1]);link(nw,bb.outputs[0],mixw.inputs[2]);link(nw,mixw.outputs[0],wo.inputs['Surface'])
sun_data=bpy.data.lights.new('Late morning sun through broad soft sky','SUN')
sun=linked('Daylight • west-southwest',sun_data,optics)
sun_data.energy=2.75 if bee else 2.95;sun_data.color=(1.,.928,.82);sun_data.angle=math.radians(3.2)
sun.rotation_euler=Vector((.58,.62,-.72)).to_track_quat('-Z','Y').to_euler()
# The lens is a grounded dolly-out, not one full-size tree with an animated
# scale. The far eyeline stays below the crown at adult size.
c=bpy.data.cameras.new('Portrait 9:16 / grounded garden optics');cam=linked('Main lifecycle portrait',c,optics);scene.camera=cam
c.sensor_fit='VERTICAL';c.sensor_height=24.;c.lens=51.;c.clip_start=.012;c.clip_end=405.
c.dof.use_dof=True;c.dof.aperture_blades=9
for f,v in ((1,11.),(82,9.),(282,5.6 if bee else 4.7)):
 c.dof.aperture_fstop=v;c.dof.keyframe_insert('aperture_fstop',frame=f)
aim_bounds=[]
lens_plans={
 False:[(1,.6,.139,.080),(18,.69,.151,.097),(38,1.12,.213,.172),(58,1.78,.295,.270),(82,3.36,.48,.510),(106,5.78,.70,.78),(132,8.72,.93,1.13),(161,12.34,1.15,1.47),(193,16.70,1.39,1.81),(226,21.56,1.56,2.06),(254,23.1,1.65,2.05),(282,22.8,1.67,2.04)],
 True:[(1,.58,.143,.073),(18,.72,.162,.107),(38,4.67,.68,.81),(58,6.85,1.09,1.31),(82,12.55,1.45,2.52),(106,18.66,1.55,3.55),(132,27.81,1.60,4.82),(161,40.40,1.65,6.34),(193,55.80,1.69,8.05),(226,72.75,1.71,9.94),(254,83.50,1.76,10.9),(282,86.00,1.77,11.15)]}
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
 pts=[Vector((0.,0.,-.01))];camera_points=CachedAbsolutePoints(a0,f)
 for k,q in a0.items():
  # The actual B1 camera already encloses all verified B2 added interior shoots.
  # Do not change dolly/framing because an extra inner support exists.
  if q.get('crown_overlap_b2'):continue
  if not q['root'] and (k=='stem' or q['birth']<=f):
   for u in (.23,.60,1.):pts.append(Vector(camera_points.point(k,u)))
 if f<190:
  for ky in ('nursery leaf','juvenile leaf','age-fill leaf','young spray','young heart','young detached leaf'):
   for q in rows.get(ky,[]):
    if a0[q['owner']].get('crown_overlap_b2'):continue
    if q['birth']<=f<q['end']:
     pos=Vector(organ_point_cached(a0,rootposes[f],q,f))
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
chosen=sorted((r for r in focus_group if 1.8<organ_point_cached(a0,rootposes[282],r,282)[2]<(12. if bee else 2.9)),
  key=lambda r:organ_point_cached(a0,rootposes[282],r,282)[1])[0]
seat=Vector(organ_point_cached(a0,rootposes[282],chosen,282));mdata=bpy.data.cameras.new('Detail / attached phenology');detail=linked('Ancillary close lens, not part of main film',mdata,optics)
mdata.sensor_fit='VERTICAL';mdata.sensor_height=24.;mdata.lens=60.;mdata.clip_start=.007;mdata.clip_end=110.
mdata.dof.use_dof=True;mdata.dof.aperture_fstop=7.1
detail.location=seat+Vector((-.241,-.64,.10) if not bee else (-.29,-.69,.12))
detail.rotation_euler=(seat-detail.location).to_track_quat('-Z','Y').to_euler()
mdata.dof.focus_distance=(seat-detail.location).length
detail['target attachment']=chosen['owner'];detail['phenological review frame']=365 if bee else 347
# Native close inspection of the actual C1 root plate and primary junction.
# The whole lifecycle still selects the original main portrait camera.
def close_camera(name,aim,eye,lens):
 c0=bpy.data.cameras.new(name);o=linked(name,c0,optics);c0.sensor_fit='VERTICAL';c0.sensor_height=24.;c0.lens=lens;c0.clip_start=.005;c0.clip_end=160.;c0.dof.use_dof=True;c0.dof.aperture_fstop=10.
 o.location=Vector(eye);point=Vector(aim);o.rotation_euler=(point-o.location).to_track_quat('-Z','Y').to_euler();c0.dof.focus_distance=(point-o.location).length;return o
root_size=sp['R'];rp=root_plate_camera_plan;root_cam=close_camera('C2 root plate close',rp['aim'],rp['eye'],rp['lensMM']);root_cam['source root witness NDC']=rp['rootPlateVisibleNDC']
fork_key=next((k for k in ranges.sockets if not a0[k]['root'] and a0[k]['level']==1),'arm/00');fork=a0[fork_key];fork_center=Vector(absolute_point(a0,fork['host'],fork['seat'],282));fork_direction=Vector(fork['path'][1]-fork['path'][0]).normalized();fork_aim=fork_center+fork_direction*root_size*.72
side=Vector((-fork_direction.y,fork_direction.x,0.));side.normalize();fork_eye=fork_aim+side*root_size*6.4+Vector((0.,0.,root_size*1.6));focus=close_camera('C2 shared fork close',fork_aim,fork_eye,51.);focus['actual socket owner']=fork_key

scene['lineage']='Additive C2.1 root plate from preserved C2/C1 sources, Redbud actual close feedback; early tissue activation tied to physically live stations. Longer tapering root continuations, embedded fine roots, species-specific subtle bark relief, finer curved grass, better root plate framing.'
scene['physical host wind motion']='The actual parent wind ring and child cap source point fields drive one coherent residual for every selected descendant and owned organ; original radial growth, wind, source clocks, ground and camera remain.'
scene['juvenile bark']='Additive C2.2 age-appropriate outer surface, exact parent root, crown, leaf/flower/litter clocks and cameras; local station maturity, no geometry changes.'
scene['taxon']=sp['taxon'];scene['starting plant']='Vegetative own-root cultivar liner (not a seed-genetic claim)' if not bee else 'Tiny nursery seedling expressing a purple-leaved phenotype'
scene['goal']='Chronological edit; age increases over years then one mature season sequence. Frames are not calendar days. Beech uses native attached leafy sprays with a representative independent subset of physically detached leaves, not falling wood.'
scene['wood']=len(a0);scene['organs']=sum(len(v) for v in rows.values())
scene['exact computational author']='Inherited C2.2.1 memoized exact root/wood states, original organ RNG rows and batched point decks; C2.3 adds only modeled leader tissue.'
scene['new apical tissue']='Separate synced C2.3.1 active shoot apex, 31 permanent fixed upper juvenile leaf stations with sampled frozen release anchors, and two Fagus slender resting terminal buds. All earlier tissue rows and their 16 pose-key and landing decks retained.'
scene['juvenile fixed blade continuity']='Additional real individual blades on actual early newly reached nodes, original nursery mesh linked and original old blade dimensions/clock fixed. Actual new single-leaf release freezes sampled same node; all supplemental leaves end before f248, mature foliage unchanged.'
scene['leaf relative fold direction']='Mature actual open basis (relative alternate value zero), folded early leaf and gradual late contraction. Existing f282 nursery/litter and f644 onward winter donor shape held exactly. Original full blade anatomy, sizes, point geometry/timing/material and cameras unchanged.'
scene['seasonal handoff']='Source-only localized biologically ordered spring overlap and slow real fruit growth; no enlarged donor blossoms or leaf canopy replacement.'
scene['selective autumn blade abscission']='Exact original annual spray source rows, lamina geometry, leaf openings and mutually exclusive retention masks. Existing woody donor supports now remain alive and independently elongate. Each opening lamina expands at its own actual original petiole node. Each existing original detached representative now shares its exact original corresponding lamina, real petiole, complementary loss gate and frozen routed host wind; all old original source actor fields remain separately editable.'
scene['real existing detached leaf transfer']='Every old representative uses its actual corresponding original spray row and selected real lost lamina geometry. No attached/airborne duplicate. Same old flight duration and horizontal drift; the real existing curled leaf contact fits the original local terrain envelope. Only evidenced previously subframe-grounded actors receive minimal original fade window after real landing.'
scene['persistent annual spray wood']='Exact original 36,156 juvenile and adult spray stations. Only the existing middle woody ring is reseated minimally toward actual petiole starts; original twig endpoints, cross-section dimensions, blade basis/folded coordinates, current host wind and seasonal clocks remain. No annual wood is deleted at leaf exit.'
models['actualPersistentAnnualSprayWood']={k:v['proof'] for k,v in annual_sprays.items()}
models['selectiveAutumnSprayVariants']={k:[{'count':cnt,'faces':len(v.data.polygons),'object':v.name} for cnt,v in zip(COUNTS,vs)] for k,vs in shed_variants.items()}
status(stage='camera_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3))
scene['reference URLs']=' | '.join(sp['references'])
for f,name in [(1,'First living shoot'),(132,'Persistent juvenile architecture'),(282,'Adult crown retains earlier wood'),
              *((f,name) for name,f in sp['clock'].items())]:scene.timeline_markers.new(name,frame=f)
scene.frame_start=1;scene.frame_end=MAX_FRAME;scene.render.fps=24
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.cycles.preview_samples=16
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.030;scene.cycles.adaptive_min_samples=7
scene.cycles.use_denoising=True;scene.cycles.denoising_use_gpu=False;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.use_simplify=False
scene.render.film_transparent=False;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8';scene.render.use_stamp=False
scene.render.filepath='//native-sample-'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.05 if bee else .04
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
      'hostIndependentAssetFiles':0,'runtimeSeconds':round(time.monotonic()-author_started_monotonic,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
      'framesAuthored':MAX_FRAME,'authoredClockFPS':24,'executedBeautyFrames':0,'note':'This receipt proves native author/save only, not optical quality. Close and whole-tree proof use the same edits.'}
with a.report.open('x') as out:json.dump(res,out,sort_keys=True,indent=2)
status(stage='saved_native',sceneSHA256=sha,bytes=a.out.stat().st_size)
