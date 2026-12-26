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
from cambial_wood import AGE_FRAMES as FRAMES,MAX_FRAME,SPECS,grow_tree,wood_geom,wood_at,absolute_point,organ_point,org,proof,reach as reaches,roots_at,organ_point_cached,phenology_spans,wood_frames,root_plate_view,settled_release_anchor,settled_leaf_ground
from botanical_primitives import Soup,lin,material,node,link,ramp,texture_noise,shader_detail,tint_material
from species_anatomy import age_aware_bark,donors
from juvenile_node_coverage import GAP_GROUP
from true_host_seats import TrueHostSeats
from root_continuity_author_source import RootPlateContinuity
from root_crest_author import RootCrestAuthor
from bark_age_fields import bark_age_fields,FIELDS as BARK_FIELDS
from bark_axis_texture import bark_axis_coordinates,ATTR as BARK_AXIS_ATTR
from fruit_node_continuity import GROUP_ATTR,INDEX_ATTR
from late_leaf_fall import apply_height_aware_fall
from leaf_mass_contact import prepare as prepare_leaf_mass_contact,ANCHOR as FALL_ANCHOR,EULER as FALL_EULER,SIZE as FALL_SIZE,END as FALL_END,DECAY as FALL_DECAY,PHASE1 as FALL_PHASE1,PHASE2 as FALL_PHASE2,GROUND as FALL_GROUND,SAFETY as FALL_SAFETY,N0,N1,N2,SAMPLES as FALL_GROUND_SAMPLES,exact_terrain_grid,ActualPolarGround,h32
from fast_exact_author import prepare_point_decks,CachedAbsolutePoints
P=argparse.ArgumentParser()
P.add_argument('--species',choices=tuple(SPECS),required=True)
for n in ['out','report']:P.add_argument('--'+n,type=Path,required=True)
P.add_argument('--execution',choices=['BOUNDED_RARE_TREE_CROWN_B_AUTHOR'],required=True)
a=P.parse_args(sys.argv[sys.argv.index('--')+1:])
assert bpy.app.version[:3]==(4,3,2) and not bpy.data.filepath,'4.3.2 factory scene only'
dir=Path(__file__).resolve().parents[1]
assert dir.name=='revision-c3-10-1-aperture-root-crest' and dir.parent.name==a.species and all(x.parent==dir/'deliver' and not x.exists() and not x.is_symlink() for x in (a.out,a.report))
assert a.out.suffix=='.blend' and a.report.suffix=='.json'
author_started_monotonic=time.monotonic()
def status(**kw):print('RARE_TREE_V1 '+json.dumps(kw,sort_keys=True),flush=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
for c in list(scene.collection.children):scene.collection.children.unlink(c)
sp,a0=grow_tree(a.species)
bee=a.species=='copper-beech'
scene.name=sp['label']+' | Seated growth C3.1.2'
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
 def perform_preserved_leaf_flight(self,ob,proto):
  # Same single original native attached living leaf and source clock.
  # At actual detachment freeze its real visible dimensions, actual Euler
  # and live wind, then that same leaf completes unchanged flight. Only
  # grounded tissue can settle, dry and gradually leave original source.
  loc=self.n('GeometryNodeSetPosition','Original living then physically released leaf root');self.slot(loc.inputs['Geometry'],self.i.outputs['Geometry'])
  birth,span,exit0,drop,flight,close=(self.named(x) for x in ('Start frame','Open span','Exit frame','Release frame','Flight length','Senescence span'))
  onset=self.ease(self.ratio(self.f,birth,span));demise=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',exit0,self.f),close)));live_size=self.m('MULTIPLY',self.named('Specimen scale'),self.m('MULTIPLY',onset,demise))
  started=self.m('SUBTRACT',1.,self.m('LESS_THAN',self.f,drop));before=self.m('SUBTRACT',1.,started)
  end=self.named(FALL_END);decay0=self.named(FALL_DECAY);visible=self.m('MULTIPLY',self.m('GREATER_THAN',self.f,self.m('SUBTRACT',birth,.01)),self.m('LESS_THAN',self.f,self.mix(exit0,end,started)))
  fade=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',end,self.f),self.m('SUBTRACT',end,decay0))))
  land=self.m('ADD',drop,flight);q=self.ratio(self.f,drop,flight);q2=self.m('POWER',q,1.63)
  settle=self.ease(self.ratio(self.f,land,self.m('MULTIPLY',flight,.28)));dry=self.ease(self.ratio(self.f,land,16.))
  phase=self.named('Wind and phyllotaxis phase');flutter=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,5.16),phase));roll=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,7.22),self.m('MULTIPLY',phase,2.64)))
  release_size=self.m('MULTIPLY',self.named(FALL_SIZE),fade);shrink=self.m('ADD',.18,self.m('MULTIPLY',self.m('SINE',phase),.04))
  horizontal=self.m('MULTIPLY',release_size,self.m('SUBTRACT',1.,self.m('MULTIPLY',shrink,dry)));thin=self.m('MULTIPLY',release_size,self.m('SUBTRACT',1.,self.m('MULTIPLY',.74,settle)))
  size=self.xyz(self.mix(live_size,horizontal,started),self.mix(live_size,horizontal,started),self.mix(live_size,thin,started))
  # Actual original native soil triangle-height contact profile evaluated
  # on this very same donor's retained fold/dehydration history, with
  # more source time samples where it first rests and lastly decays.
  t1=self.named(FALL_PHASE1);t2=self.named(FALL_PHASE2)
  fp=0.
  for count,lo,hi in ((N0,land,t1),(N1,t1,t2),(N2,t2,end)):
   fp=self.m('ADD',fp,self.m('MULTIPLY',float(count),self.ratio(self.f,lo,self.m('MAXIMUM',.00001,self.m('SUBTRACT',hi,lo)))))
  offset=0.
  for i,label in enumerate(FALL_GROUND_SAMPLES):
   w=self.m('MAXIMUM',0.,self.m('SUBTRACT',1.,self.m('ABSOLUTE',self.m('SUBTRACT',fp,float(i)))))
   offset=self.m('ADD',offset,self.m('MULTIPLY',w,self.named(label)))
  anchor=self.named(FALL_ANCHOR,'FLOAT_VECTOR');x,y,z=self.components(anchor);dx,dy,gz=self.components(self.named(FALL_GROUND,'FLOAT_VECTOR'));gz=self.m('ADD',gz,self.m('ADD',offset,self.named(FALL_SAFETY)))
  mod=self.m('MULTIPLY',self.m('MULTIPLY',q,self.m('SUBTRACT',1.,q)),.42)
  offx=self.m('ADD',self.m('MULTIPLY',dx,q),self.m('MULTIPLY',flutter,mod));offy=self.m('MULTIPLY',dy,q);offz=self.m('MULTIPLY',self.m('SUBTRACT',gz,z),q2)
  free=self.v('ADD',self.v('SUBTRACT',anchor,self.pos),self.xyz(offx,offy,offz));self.slot(loc.inputs['Offset'],self.v('ADD',self.v('SCALE',self.wind(),before),self.v('SCALE',free,started)))
  rx,ry,rz=self.components(self.named('Station attitude','FLOAT_VECTOR'));rx=self.m('ADD',rx,self.m('MULTIPLY',flutter,.086));rz=self.m('ADD',rz,self.m('MULTIPLY',roll,.041))
  fx,fy,fz=self.components(self.named(FALL_EULER,'FLOAT_VECTOR'));lx,ly,lz=self.components(self.named('Natural ground resting attitude','FLOAT_VECTOR'))
  ax=self.mix(self.m('ADD',fx,self.m('MULTIPLY',roll,self.m('MULTIPLY',mod,6.1))),lx,q2);ay=self.mix(self.m('ADD',fy,self.m('MULTIPLY',flutter,self.m('MULTIPLY',mod,5.7))),ly,q2);az=self.mix(self.m('ADD',fz,self.m('MULTIPLY',q,self.m('MULTIPLY',phase,2.))),lz,q2)
  euler=self.n('FunctionNodeEulerToRotation');self.slot(euler.inputs[0],self.xyz(self.mix(rx,ax,started),self.mix(ry,ay,started),self.mix(rz,az,started)))
  obj=self.n('GeometryNodeObjectInfo','Exact same original editable living and fallen leaf');obj.transform_space='ORIGINAL';obj.inputs['Object'].default_value=proto;obj.inputs['As Instance'].default_value=False
  inst=self.n('GeometryNodeInstanceOnPoints','Same direct leaf source identity, no duplicate detached object');self.slot(inst.inputs['Points'],loc.outputs['Geometry']);self.slot(inst.inputs['Selection'],visible);self.slot(inst.inputs['Instance'],obj.outputs['Geometry']);self.slot(inst.inputs['Rotation'],euler.outputs[0]);self.slot(inst.inputs['Scale'],size);self.slot(self.o.inputs['Geometry'],inst.outputs['Instances']);mod=ob.modifiers.new(self.t.name,'NODES');mod.node_group=self.t
 def perform(self,ob,proto=None,is_fall=False):
  if is_fall and not bee:
   assert proto is not None
   self.perform_preserved_leaf_flight(ob,proto);return
  loc=self.n('GeometryNodeSetPosition','Shared current-year wind field')
  self.slot(loc.inputs['Geometry'],self.i.outputs['Geometry'])
  wind=self.wind()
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
   sz=self.m('MULTIPLY',self.named('Specimen scale'),self.m('MULTIPLY',onset,demise))
   size_vec=self.xyz(sz,sz,sz)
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
    # After detachment, this same leaf cannot travel with the growing
    # parent branch. Release point matches actual linear shape-key age
    # interpolation, so the switch itself is spatially continuous.
    anchor_shift=self.xyz(0.,0.,0.)
    leaf_position=self.pos
    if not bee:
     started=self.m('GREATER_THAN',self.f,self.m('SUBTRACT',drop,.0001))
     release_anchor=self.named('Actual release attachment','FLOAT_VECTOR')
     anchor_shift=self.v('SCALE',self.v('SUBTRACT',release_anchor,self.pos),started)
     leaf_position=self.v('ADD',self.pos,anchor_shift)
    x,y,z=self.components(leaf_position)
    mod=self.m('MULTIPLY',self.m('MULTIPLY',q,self.m('SUBTRACT',1.,q)),.42)
    offx=self.m('ADD',self.m('MULTIPLY',dx,q),self.m('MULTIPLY',flutter,mod))
    offy=self.m('MULTIPLY',dy,q)
    offz=self.m('MULTIPLY',self.m('SUBTRACT',gz,z),q2)
    drift=self.xyz(offx,offy,offz)
    self.slot(loc.inputs['Offset'],self.v('ADD',anchor_shift,self.v('ADD',self.v('SCALE',wind,self.m('SUBTRACT',1.,q)),drift)))
    # Land onto the real ground grade at the end instead of holding a floating rotation.
    if not bee:
     lx,ly,lz=self.components(self.named('Natural ground resting attitude','FLOAT_VECTOR'))
     rx=self.mix(self.m('ADD',rx,self.m('MULTIPLY',roll,self.m('MULTIPLY',mod,6.1))),lx,q2)
     ry=self.mix(self.m('ADD',ry,self.m('MULTIPLY',flutter,self.m('MULTIPLY',mod,5.7))),ly,q2)
     rz=self.mix(self.m('ADD',rz,self.m('MULTIPLY',q,self.m('MULTIPLY',phase,2.))),lz,q2)
     # Settle thin lamina into its real soil/grass surface. Only after
     # actual contact dry tissue contracts a modest 14–22 percent; no
     # adult attached leaf or living organ size is reduced.
     settle=self.ease(self.ratio(self.f,self.m('ADD',drop,self.m('MULTIPLY',fall,.72)),self.m('MULTIPLY',fall,.28)))
     dry=self.ease(self.ratio(self.f,self.m('ADD',drop,fall),16.))
     shrink=self.m('ADD',.18,self.m('MULTIPLY',self.m('SINE',phase),.04))
     horizontal=self.m('MULTIPLY',sz,self.m('SUBTRACT',1.,self.m('MULTIPLY',shrink,dry)))
     thin=self.m('MULTIPLY',sz,self.m('SUBTRACT',1.,self.m('MULTIPLY',.74,settle)))
     size_vec=self.xyz(horizontal,horizontal,thin)
    else:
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
   self.slot(inst.inputs['Scale'],size_vec)
   self.slot(self.o.inputs['Geometry'],inst.outputs['Instances'])
  mod=ob.modifiers.new(self.t.name,'NODES');mod.node_group=self.t

# Age-invariant graph. Trunk and skeleton remain physically connected from
# emergence to adult; they are not swaps between full tree meshes.
faces,meta,ranges=wood_geom(a0);rows=org(a.species,sp,a0)
models=proof(a.species,(sp,a0,rows,faces,meta,ranges))
models['newJuvenileFixedNodeLeaves']={'count':len(rows[GAP_GROUP]),'sameOldWoodAndMatureTissue':False,'samePhysicalStationIdentitiesAndOldRootScaffold':True,'actualFreshPhysicalSourceNodes':True,'firstBirth':min(q['birth'] for q in rows[GAP_GROUP]),'lastExit':max(q['end'] for q in rows[GAP_GROUP])}
axis_ord={k:i for i,k in enumerate(a0)}
wood_dates=wood_frames(a0);wood_labels=[f'{f:04} • cambial station {i:02}' for i,f in enumerate(wood_dates)]
# Same exact keyed wood and organ clock now samples the additional
# real emergence dates. Original point and wood poses all retained.
organ_dates=wood_dates;growth_labels=[f'{f:04} • seated age station {i:02}' for i,f in enumerate(organ_dates)]
models['syncedWoodAndOrganPoseDates']=list(organ_dates)
models['originalConservativeCameraBirthWitnessCount']=len(a0.original_camera_births)
models['seatedGrowthScope']='Original shape/seat paths and season clocks; extra authored emergence birth keys, corrected premature tissue activation, matched actual release interpolation.'
models['newLeaderTissueScope']='Physically seated upper fixed leaves and active live apex; true winter terminal bud only in Fagus, small lateral winter buds in Cercis; all original tissue identities, dimensions and clocks unchanged; measured corrected physical descendant nodes.'
models['seasonalHandoffScope']='Inherited localized leaf/flower handoff; the new C3.5 exception reseats only the existing paired fruits at actual unique flower-node bases, preserving old fruit donor size, maturity/end dates and every other old tissue identity and camera; later physical host-seat correction updates exact descendant station coordinates only.'
status(stage='source_graph_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),axes=len(a0),stations=sum(map(len,rows.values())))
state_cache={};rootposes={f:roots_at(a0,f,state_cache) for f in wood_dates};del state_cache
status(stage='exact_root_state_deck_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),poseCount=len(rootposes))
kinematics={};xyz=[wood_at(a0,ranges,f,rootposes[f],kinematics) for f in wood_dates];del kinematics
status(stage='exact_wood_pose_deck_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),poseCount=len(xyz))
root_plate_camera_plan=root_plate_view(a.species,a0,ranges,xyz[-1]);models['rootPlateCameraSourceWitness']=root_plate_camera_plan
mature_wood_envelope=xyz[-1][xyz[-1][:,2]>=-.035].copy()
# Derive physically measured current source host seats only after the
# independent all-date source collision policy is sealed. No fallback.
seat_policy=json.loads((dir/'src/DISTAL-HOST-SEAT-POLICY.json').read_text())
station_expect=json.loads((dir/'src/DISTAL-HOST-STATION-EXPECTATIONS.json').read_text());assert station_expect['sourceProofSHA256']==seat_policy['sourceProofSHA256']
assert seat_policy['allRigorousTargetsKept'] and seat_policy['allSourceDatesCollisionFree'] and seat_policy['allSourceDates']==list(wood_dates) and not seat_policy['nativeStarted']
seats=TrueHostSeats(a0,ranges,meta);target=set(seat_policy['selectedStrictDetachedAxes']);corrected={}
for f,old_xyz in zip(wood_dates,xyz):
 assert hashlib.sha256(np.asarray(old_xyz,dtype='<f4').tobytes()).hexdigest()==seat_policy['exactPriorWoodPoseHashes'][str(f)]
 new_xyz,shift=seats.wood_pose(old_xyz,rootposes[f],seat_policy['measuredSeatPolicy'],target,seat_policy['collisionDeflectionPolicy'])
 assert hashlib.sha256(np.asarray(new_xyz,dtype='<f4').tobytes()).hexdigest()==seat_policy['exactCorrectedWoodPoseHashes'][str(f)]
 corrected[f]=new_xyz
# Independently source-proven actual gradual local root cambial collar
# geometry. Existing distal source, every original trunk/aerial/other root
# vertex and original root/branch/organ/camera clock are preserved.
root_policy=json.loads((dir/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json').read_text())
assert root_policy['all35SourceDatesCollisionClear'] and root_policy['allOldOuterRootAndTrunkGeometryExact'] and root_policy['allOriginalOrganOwnersAerial'] and not root_policy['nativeStarted']
root_surface=RootPlateContinuity(a0,ranges,faces,corrected[282],root_policy['actualMatureRootPolicy'],root_policy['sourceRootRadiusMaturityThresholdFraction'],root_policy['actualMappedRootAxes'])
for f in wood_dates:
 assert hashlib.sha256(np.asarray(corrected[f],dtype='<f4').tobytes()).hexdigest()==root_policy['exactC38PriorWoodPoseHashes'][str(f)]
 y0,rw=root_surface.apply(corrected[f],f)
 assert hashlib.sha256(np.asarray(y0,dtype='<f4').tobytes()).hexdigest()==root_policy['exactCorrectedRootWoodPoseHashes'][str(f)]
 corrected[f]=y0
models['actualRootPlateCollarSourceContinuity']={'all35ActualRootSourceHashesExact':True,'allFourOriginalPrimaryRootCollarsPhysicallyRefined':True,'actualOriginalRootAndProximalVertexScope':len(root_surface.moved),'allOriginalOtherWoodVerticesExact':int(np.count_nonzero(root_surface.outside)),'allOriginalOuterRootAndTrunkGeometryExact':True,'actualMaturityRadiusGate':root_policy['sourceRootRadiusMaturityThresholdFraction'],'actualOriginalRootCameraExact':True,'actualOriginalRootCameraNewGeometryProjectionNDC':root_policy['actualOriginalRootCameraNewGeometryProjectionNDC'],'actualMatureAllFourLocalNoNewIntersectionAndNoPriorCrossings':True,'actualRootSourceProofSHA256':root_policy['sourceProofSHA256'],'allOriginalOrganSeatOwnersAndClocksExact':True}
del root_surface
# C3.10.1: true aperture permits the original visible radial root03
# buttress to broaden as the stem matures, not a full root redesign.
crest_policy=json.loads((dir/'src/ROOT03-EXPOSED-CREST-POLICY.json').read_text())
assert crest_policy['actualAllOtherSourceVerticesByteExact']==99246 and crest_policy['actualRootOnlySourceNoOrganOwnership'] and crest_policy['actualAffectedSourceNewContacts']==0 and not crest_policy['nativeStarted'] and crest_policy['actualC310ImmutableParentSourceSHA256']=='b59c0a45708fa12cf0171cc812593fb2eb14c95ac0ca9365f3d0c6758b3bd80a' and len(crest_policy['actualAll35NewSourcePoseSHA256'])==len(wood_dates)==35
root_terrain,root_terrain_faces,root_terrain_radii=exact_terrain_grid();assert h32(root_terrain)==crest_policy['actualOriginalSoilPositionSHA256'];root_terrain_grade=ActualPolarGround(root_terrain,root_terrain_faces,root_terrain_radii)
crest=RootCrestAuthor(a0,ranges,faces,corrected[282],root_terrain_grade,crest_policy)
assert list(map(int,crest.ids))==crest_policy['actualCrestChangedSourceVertexIndices'] and all(meta[i][0]=='root/03' for i in crest.ids) and all(not a0[q['owner']]['root'] for values in rows.values() for q in values)
for f in wood_dates:
 assert h32(corrected[f])==crest_policy['actualAll35OldSourcePoseSHA256'][str(f)]
 y0,cw,detail=crest.apply(corrected[f],f)
 assert h32(y0)==crest_policy['actualAll35NewSourcePoseSHA256'][str(f)]
 corrected[f]=y0
models['actualPhysicalApertureCoupledRoot03Crest']={'actualCrestRootScope':'root/03','actualChangedSourceVertexScope':len(crest.ids),'actualAllOtherOriginalSourceVerticesExact':int(crest.outside.sum()),'actualMatureRootLateralRatioAtFirstRing':detail['actualMatureRootLateralRatioAtFirstRing'],'actualMatureOriginalExposedRootVertexWidthsM':detail['actualOriginalExposedRootVertexLateralWidthsM'],'actualMatureNewExposedRootVertexWidthsM':detail['actualCandidateExposedRootVertexLateralWidthsM'],'actualProtectedOuterSharedChildRing':detail['actualProtectedOriginalBuriedChildRing'],'actualAll35SourceKeysExact':True,'actualSourceHalfFrameContactSamples':crest_policy['actualAffectedSourceHalfFrameSampleCount'],'actualSourceNewHalfFrameContacts':0,'actualOriginalSoilGeometryAndCameraPreserved':True,'actualNewExposedRootProjectionNDC':crest_policy['actualNewExposedRootProjectionNDCMinMax'],'actualAllOriginalC310SourceOrganOwnersAerial':True,'actualC310LeafContactFixtureManifestSHA256':crest_policy['actualAllExactC310LeafContactFixtureManifestSHA256'],'actualSourceProofSHA256':crest_policy['actualSourceRootCrestProofSHA256']}
del crest,root_terrain,root_terrain_faces,root_terrain_radii,root_terrain_grade
xyz=[corrected[f] for f in wood_dates]
models['distalMeasuredHostContinuity']={'rigorousOldDetachedAxesCorrected':len(target),'collisionDeflectionAxes':len(seat_policy['collisionDeflectionPolicy']),'allOldRootTrunkScaffoldCoordinatesExact':False,'allOldRootTrunkScaffoldCoordinatesExactAtDistalStage':True,'allOtherRootTrunkScaffoldCoordinatesExactAfterProximalRootCorrection':True,'allParentChildSourceClocksAndDimensionsRetained':True,'allSourceDatesCollisionAuditExact':True,'actualStationSourceUsesMeasuredCorrectedPhysicalHostRing':True,'oldNativeNotReplaced':True}
status(stage='measured_deformed_host_wood_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),rigorousDetachedAxes=len(target))

wood=simplemesh('Rooted perennial cambium; shared-vertex host collars',xyz[0],[face[:-1] for face in faces],timber,[age_aware_bark(a.species,0),age_aware_bark(a.species,1)])
wood.data.polygons.foreach_set('material_index',[int(face[-1]>=3) for face in faces])
bark_start,bark_span,bark_root=bark_age_fields(a.species,a0,ranges,meta)
for field,values in zip(BARK_FIELDS,(bark_start,bark_span,bark_root)):attr(wood.data,field,'FLOAT',values)
axiscoords,axisw=bark_axis_coordinates(a0,ranges,xyz[-1])
assert h32(axiscoords)==crest_policy['actualNewMatureBarkAxisFieldSHA256'] and crest_policy['actualPreviousExactNativeRootBarkFieldSHA256']==root_policy['exactUpdatedMatureLocalBarkFieldSHA256']
attr(wood.data,BARK_AXIS_ATTR,'FLOAT_VECTOR',axiscoords)
models['newLocalBarkAxisField']={'attribute':BARK_AXIS_ATTR,'nativeFloat32SHA256':hashlib.sha256(np.asarray(axiscoords,dtype='<f4').tobytes()).hexdigest(),'vertexCount':len(axiscoords),'sharedGraftWitnesses':len(axisw),'matureMeshUnchanged':False,'rootTrunkScaffoldExact':False,'allOtherRootTrunkScaffoldExact':True,'measuredCorrectedDistalAndProximalRootCoordinateField':True}
del axiscoords,axisw
models['outerBarkMaturitySource']={'localAttributeNames':list(BARK_FIELDS),'pointCount':len(bark_start),'youngToOldClockHeldAt':282,'startFramesRange':[float(bark_start.min()),float(bark_start.max())],'windowRange':[float(bark_span.min()),float(bark_span.max())],'sourceStationReachBased':True,'geometryUnchanged':False,'rootTrunkScaffoldGeometryExact':False,'allOtherRootTrunkScaffoldGeometryExact':True,'notAClaimOfInternalBarkAnatomy':True}
wood['outer bark maturity']='Actual modeled station birth supplies smooth juvenile color and old texture activation. Root tissue uses muted brown; exact local axial coordinates follow the newly refined physical proximal root surface. Original root camera unchanged.'
del bark_start,bark_span,bark_root
attr(wood.data,'Axis emerges at','FLOAT',[q[4] for q in meta]);attr(wood.data,'Support axis ordinal','FLOAT',[axis_ord[q[0]] for q in meta])
for name,values in (('Cambial face start',ranges.face_start),('Cambial face end',ranges.face_end)):
 aa=wood.data.attributes.new(name,'FLOAT','FACE');aa.data.foreach_set('value',values)
wood['collar topology']='Original shared indexed slots, trunk, outer rooted system and aerial scaffold held exact; all four prior physical proximal root surfaces retain their proof. Root03 exposed crest additionally follows measured host aperture breadth and original soil, keeping the first buried child ring fixed. All exact C3.10 aerial organs remain.'
wood['growth identity']='Original B2 aerial graph and axis births, continuous height/cambial radius, persistent root-to-crown index topology.'
age_keys(wood,xyz,wood_labels,wood_dates)
del xyz,faces,meta  # corrected physical source poses retained only until exact organ deck authoring
NG('Wood • Spatial wind with stationary root').perform(wood)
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
assets=donors(a.species,shelf,rows)
assert set(assets)==set(rows),(set(rows)-set(assets),set(assets)-set(rows))
status(stage='donors_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),groupCount=len(assets))
attachment_decks=prepare_point_decks(a0,rows,organ_dates,rootposes)
fallnotes=apply_height_aware_fall(a.species,rows,attachment_decks,organ_dates)
models['newHeightAwareLateLeafFall']={'changedRows':len(fallnotes),'scope':'only fall time and XY drift on late juvenile release rows; no birth, drop, end, blade scale, fixed owner, axis, origin anchor or mature season changes','heightRangeM':[min(z['heightM'] for z in fallnotes),max(z['heightM'] for z in fallnotes)],'nativeFlightSecondsNotPhysicalDays':True}
del fallnotes
# Retain old height-aware late-flight source durations and drift exactly; only actual node/release position is corrected.
attachment_decks=seats.corrected_decks(rows,organ_dates,rootposes,corrected);del corrected
for k,poses in attachment_decks.items():
 assert all(hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()==station_expect['correctedStoredPointDeckHashesByGroup'][k][str(f)] for f,x in zip(organ_dates,poses))
models['distalMeasuredHostContinuity']['allExactPhysicallyCorrectedSourceStationDeckHashesMatched']=True
leaf_mass_expect=json.loads((dir/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json').read_text());leaf_mass_profiles=json.loads((dir/'src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json').read_text());assert leaf_mass_profiles['actualFullIndependentSourceExpectationSHA256']==hashlib.sha256((dir/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json').read_bytes()).hexdigest() and set(leaf_mass_profiles['actualGroupProfileSources'])==set(leaf_mass_expect['actualAllOriginalDirectLeafSourceActorTransfers']);soil_v,soil_f,soil_r=exact_terrain_grid();soil_sampler=ActualPolarGround(soil_v,soil_f,soil_r);soil_expect=leaf_mass_expect['actualOriginalTrueNativeTerrainSource'];assert h32(soil_v)==soil_expect['actualOriginalNativeSoilPositionsSHA256'] and hashlib.sha256(np.asarray([i for f in soil_f for i in f],dtype='<i4').tobytes()).hexdigest()==soil_expect['actualOriginalNativeSoilCornerVertexSHA256'] and hashlib.sha256(np.r_[0,np.cumsum([len(f) for f in soil_f])].astype('<i4').tobytes()).hexdigest()==soil_expect['actualOriginalNativeSoilFaceOffsetSHA256']
assert sp['H']==leaf_mass_expect['sourceActualOriginalSpeciesHeightM'];real_leaf_mass={}
status(stage='exact_attachment_decks_ready',elapsedSeconds=round(time.monotonic()-author_started_monotonic,3),groupCount=len(attachment_decks))
data=[]
for n,(key,stations) in enumerate(rows.items()):
 proto=assets[key];up='Y' if 'leaf' in key or 'spray' in key or key=='young heart' else 'Z'
 proto.location=(1040.+.28*n,-45.,6.)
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
 actual_angles=np.asarray([attitude(seats.rotated_axis(q),up) for q in stations],dtype='<f4');attr(ob.data,'Station attitude','FLOAT_VECTOR',actual_angles)
 attr(ob.data,'Support axis ordinal','FLOAT',[axis_ord[q['owner']] for q in stations])
 if key=='flat pods':
  attr(ob.data,'Fruit source flower cohort','FLOAT',[q[GROUP_ATTR] for q in stations]);attr(ob.data,'Fruit source flower row','FLOAT',[q[INDEX_ATTR] for q in stations]);ob['fruit continuity']='Actual paired fruit base shares the listed original flowering fascicle point; no one-to-one individual ovary pollination claim.'
 def land(q):
  ff=max(1.,min(q['drop'],282.))
  x,y,_=organ_point_cached(a0,rootposes[ff],q,ff) if ff in rootposes else organ_point(a0,q,ff)
  dx,dy,dz=q['drift'];return dx,dy,grade(x+dx,y+dy)+dz
 native_drop=any(q['drop']<MAX_FRAME for q in stations)
 if native_drop and not bee:
  release=[];landing=[];rest=[]
  for i,row in enumerate(stations):
   pt=settled_release_anchor([pose[i] for pose in pointposes],organ_dates,row['drop'])
   yaw=attitude(seats.rotated_axis(row),up)[2]+2.*row['flutter']
   pos,tilt=settled_leaf_ground(a.species,pt,row,yaw)
   release.append(pt);landing.append(pos);rest.append(tilt)
  e0=station_expect['correctedFrozenReleaseRowsAndGradeHashes'][key];assert hashlib.sha256(np.asarray(release,dtype='<f4').tobytes()).hexdigest()==e0['correctedFrozenSourceAnchorFloat32SHA256'] and hashlib.sha256(np.asarray(landing,dtype='<f4').tobytes()).hexdigest()==e0['correctedLandingGradeFloat32SHA256']
  attr(ob.data,'Actual release attachment','FLOAT_VECTOR',release)
  attr(ob.data,'Drift and true grade','FLOAT_VECTOR',landing)
  attr(ob.data,'Natural ground resting attitude','FLOAT_VECTOR',rest)
  ex=leaf_mass_expect['actualAllOriginalDirectLeafSourceActorTransfers'][key];ks=proto.data.shape_keys;assert ks and len(ks.key_blocks)==2 and len(proto.data.vertices)==290
  A=np.empty(290*3,dtype='<f4');B=np.empty_like(A);ks.key_blocks[0].data.foreach_get('co',A);ks.key_blocks[1].data.foreach_get('co',B);curve=[x for x in ks.animation_data.action.fcurves if x.data_path==ks.key_blocks[1].path_from_id('value')];assert len(curve)==1
  coords=np.asarray([[list(k.handle_left)+[0.],list(k.co)+[0.],list(k.handle_right)+[0.]] for k in curve[0].keyframe_points],dtype='<f4')
  # Native BezTriple vec is XYZ but FCurve keys operate on XY; exact
  # original handles/curve and native source geometry continue unchanged.
  oldcurve=np.asarray(ex['actualParentNativeFoldBezierCoords'],dtype='<f4');assert np.array_equal(coords[:,:,:2],oldcurve[:,:,:2]) and h32(A)==ex['actualOldExactOriginalDonorBasisSHA256'] and h32(B)==ex['actualOldExactOriginalDonorFoldedSHA256']
  assert h32(actual_angles)==ex['actualOldNativeStationAttitudeSHA256'] and h32(rest)==ex['actualOldNativeGroundRestEulerSHA256']
  fixture=leaf_mass_profiles['actualGroupProfileSources'][key];path=dir/fixture['sourcePath'];assert path.resolve().parent==dir/'src/ground-profiles' and path.stat().st_size==fixture['sourceBytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==fixture['sourceSHA256'];profile=np.loadtxt(path,delimiter=',',dtype='<f4',ndmin=2);assert profile.shape==(len(stations),len(FALL_GROUND_SAMPLES)) and h32(profile)==fixture['exactWholeFloat32NumericTableSHA256'] and all(h32(profile[:,i])==ex['actualSourceFieldsSHA256'][label] for i,label in enumerate(FALL_GROUND_SAMPLES))
  af,proof=prepare_leaf_mass_contact(key,stations,pointposes,organ_dates,actual_angles,rest,(A.reshape(290,3),B.reshape(290,3)),oldcurve,phenology_spans,sp['H'],soil_sampler,audit_dense=False,safety_override=ex['actualSoilSourceFoldAndSettleContact']['actualPerRowContactClearanceFloat32'],profile_override=profile)
  assert proof['actualSourceFieldsSHA256']==ex['actualSourceFieldsSHA256'] and proof['actualOnlyMeasuredShortGroundLifetimeRowsExtended']==ex['actualOnlyMeasuredShortGroundLifetimeRowsExtended'],key
  for label,v in af.items():attr(ob.data,label,'FLOAT_VECTOR' if np.ndim(v)==2 else 'FLOAT',v)
  proof['actualIndependentPriorSourceSoilContactProof']={k:v for k,v in ex['actualSoilSourceFoldAndSettleContact'].items() if k!='actualPerRowContactClearanceFloat32'};real_leaf_mass[key]=proof
 else:attr(ob.data,'Drift and true grade','FLOAT_VECTOR',[land(q) for q in stations])
 age_keys(ob,pointposes,growth_labels,organ_dates)
 NG('Living attachment • '+key).perform(ob,proto,native_drop)
 data.append(dict(group=key,stations=len(stations),prototype=proto.name,faces=len(proto.data.polygons),animatedFall=native_drop))
models['distalMeasuredHostContinuity']['allExactPhysicallyCorrectedSourceReleaseDeckHashesMatched']=True
del attachment_decks
models['actualDirectLeafReleaseMassAndSoilContinuity']=real_leaf_mass;assert sum(x['actualOriginalSameDirectLeafActorRows'] for x in real_leaf_mass.values())==14870
status(stage='organs',groups=len(data),points=sum(v['stations'] for v in data),elapsedSeconds=round(time.monotonic()-author_started_monotonic,3))

mat,bs,nd=material('Loam, grass and small leaf litter • ground grade','686445',.93)
coord=node(nd,'ShaderNodeTexCoord',-803,157)
tex=texture_noise(nd,-640,160,.83 if not bee else .59,4,coord.outputs['Object'])
mm=ramp(nd,-458,195,[(.15,'344128'),(.33,'4b5937'),(.56,'69724b'),(.86,'7f825b')])
link(nd,tex.outputs['Fac'],mm.inputs['Fac'])
geo=node(nd,'ShaderNodeNewGeometry',-803,415);flt=node(nd,'ShaderNodeVectorMath',-616,430);flt.operation='MULTIPLY'
link(nd,geo.outputs['Position'],flt.inputs[0]);flt.inputs[1].default_value=(1.,1.22,0.)
norm=node(nd,'ShaderNodeVectorMath',-440,430);norm.operation='LENGTH';link(nd,flt.outputs[0],norm.inputs[0])
soil=node(nd,'ShaderNodeMapRange',-270,418);soil.inputs['From Min'].default_value=.13;soil.inputs['From Max'].default_value=.78 if not bee else 1.68
link(nd,norm.outputs['Value'],soil.inputs['Value'])
mix=node(nd,'ShaderNodeMixRGB',-79,173);mix.inputs[1].default_value=lin('645345')
link(nd,soil.outputs[0],mix.inputs[0]);link(nd,mm.outputs[0],mix.inputs[2])
# Subtle centimeter-scale loam mottling gives true ground depth without
# adding blades or oversized stones; no extra relief/exaggerated bump.
patch0=texture_noise(nd,-617,-455,17.,3,coord.outputs['Object'],.67)
patch_color=ramp(nd,-390,-464,[(.19,'88816c'),(.48,'c4bca2'),(.82,'e0dbbf')]);link(nd,patch0.outputs['Fac'],patch_color.inputs['Fac'])
soil_tint=node(nd,'ShaderNodeMixRGB',98,177);soil_tint.blend_type='MULTIPLY';soil_tint.inputs[0].default_value=.32;link(nd,mix.outputs[0],soil_tint.inputs[1]);link(nd,patch_color.outputs[0],soil_tint.inputs[2]);link(nd,soil_tint.outputs[0],bs.inputs['Base Color'])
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
assert h32(gverts)==soil_expect['actualOriginalNativeSoilPositionsSHA256'] and hashlib.sha256(np.asarray([i for f in gfaces for i in f],dtype='<i4').tobytes()).hexdigest()==soil_expect['actualOriginalNativeSoilCornerVertexSHA256'],'actual same exact native terrain source mesh kept'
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
  rotation=rng.uniform(0,math.tau);sz=rng.uniform(slo,shi)
  scale=(sz*rng.uniform(.86,1.15),sz*rng.uniform(.87,1.13),sz*rng.uniform(.85,1.17))
  if not bee:
   # Opening behind this actual three-quarter plant silhouette. Tall
   # foliage lives at the garden edges; a handful of small natural shrubs
   # and terrain keep distant depth without merging with spring twigs.
   az=math.radians(-43.)
   across=x*cos(az)+y*sin(az);behind=-x*sin(az)+y*cos(az)
   corridor=3.5+.117*max(0.,behind)+1.45*sz
   if abs(across+.28)<corridor:
    if rng.random()<.86:continue
    shrink=rng.uniform(.24,.36);scale=tuple(shrink*v for v in scale)
  o=linked(f'Garden edge actual canopy {band+1}-{i+1}',canopies[(i+band)%3],habitat)
  o.location=(x,y,grade(x,y));o.rotation_euler[2]=rotation;o.scale=scale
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
  if bee:
   xr=(-.15)*min(1.,f/282.);yaw=math.radians(-8.)*(f/282.)**.5
   cam.location=(xr+dist*math.sin(yaw),-dist*math.cos(yaw),ch)
   dst=Vector((xr,.055 if f<42 else 0.,tz));cam.rotation_euler=(dst-cam.location).to_track_quat('-Z','Y').to_euler()
   c.dof.focus_distance=(dst-cam.location).length;bpy.context.view_layer.update()
   vals=np.array([tuple(world_to_camera_view(scene,cam,Vector(p))) for p in kind])
   return [float(vals[:,0].min()),float(vals[:,0].max()),float(vals[:,1].min()),float(vals[:,1].max())],xr,math.degrees(yaw)
  yaw=math.radians(-43.)*min(1.,f/242.)**.55
  rr=np.array((cos(yaw),sin(yaw),0.));rad=np.array((sin(yaw),-cos(yaw),0.))
  coords=np.asarray(kind,dtype=float)
  ac=coords@rr;center=float((ac.min()+ac.max())*.5);vfov=24./51.;hfov=vfov*9./16.
  # Solve the exact width midpoint from the 3-D canopy points. The
  # perspective camera's horizontal basis is not a stretched image.
  for step in range(5):
   eye=rr*center+rad*dist+np.array((0.,0.,ch));dst=rr*center+np.array((0.,0.,tz))
   fw=(dst-eye)/np.linalg.norm(dst-eye);up=np.cross(rr,fw);up/=np.linalg.norm(up)
   delta=coords-eye;depth=delta@fw
   if depth.min()<=1e-4:return [-100.,100.,-100.,100.],center,math.degrees(yaw)
   xx=.5+(delta@rr)/depth/hfov;yy=.5+(delta@up)/depth/vfov
   if step<4:center+=float(((xx.max()+xx.min())*.5-.5)*dist*hfov)
  cam.location=Vector(eye);aim=Vector(dst);cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
  c.dof.focus_distance=(aim-cam.location).length;bpy.context.view_layer.update()
  return [float(xx.min()),float(xx.max()),float(yy.min()),float(yy.max())],center,math.degrees(yaw)
scene.render.resolution_x=432;scene.render.resolution_y=768;scene.render.resolution_percentage=100
for f,d,h,z in lens_plans[bee]:
 # Verify measured wood and the unrolled donor half widths, from their
 # actual world-space attached seats. No hand-entered “fits phone” claims.
 pts=[Vector((0.,0.,-.01))];camera_points=CachedAbsolutePoints(a0,f)
 for k,q in a0.items():
  if not q['root'] and (k=='stem' or q['birth']<=f):
   for u in (.23,.60,1.):pts.append(Vector(camera_points.point(k,u)))
 if f<190:
  for ky in ('nursery leaf','juvenile leaf','age-fill leaf','young spray','young heart','young detached leaf'):
   for j,q in enumerate(rows.get(ky,[])):
    # Same exact previous C3.1.1 conservative camera fit envelope,
    # independent of when the now-corrected live tissue truly opens.
    guidebirth=a0.original_camera_births.get((ky,j),q['birth'])
    if guidebirth<=f<q['end']:
     pos=Vector(organ_point_cached(a0,rootposes[f],q,f))
     pts.append(pos+Vector(q['axis'])*(.15*q['scale']))
 if not bee and f==282:
  # Full actual mature tube geometry. A 30cm conservative envelope at
  # every unchanged adult leaf seat covers blade+petiole and shared wind.
  leaf_seats=np.asarray([organ_point_cached(a0,rootposes[282],q,282) for k,r in rows.items() if k.startswith('adult leaf ') for q in r],float)
  offsets=np.array([(0,0,0),(.30,0,0),(-.30,0,0),(0,.30,0),(0,-.30,0),(0,0,.30),(0,0,-.30)])
  pts=np.concatenate((mature_wood_envelope.astype(float),*(leaf_seats+o for o in offsets)))
 else:pts=np.asarray(pts,float)
 scaled=1.
 for n in range(50):
  fit,offset,yaw=fit_positions(f,d*scaled,h,z,pts)
  lo,hi,bottom,top=fit
  if lo>.045 and hi<.955 and bottom>.075 and top<.933:break
  scaled*=1.045
 else:raise RuntimeError(f'No portrait fit at {f}: {fit}')
 # The calculated matrix is the native camera, not resized/cropped output.
 # Confirm the numerical witness on the actual Blender camera and extremal
 # points for the mature shot; a different projection fails closed.
 if not bee and f==282:
  rr=np.array((cos(math.radians(yaw)),sin(math.radians(yaw)),0.))
  ii=np.argsort(pts@rr)
  selected=np.concatenate((ii[:12],ii[-12:],np.argsort(pts[:,2])[:8],np.argsort(pts[:,2])[-8:]))
  pv=np.array([tuple(world_to_camera_view(scene,cam,Vector(pts[j]))) for j in selected])
  assert pv[:,0].min()>.04 and pv[:,0].max()<.96 and pv[:,1].min()>.07 and pv[:,1].max()<.94,'native whole portrait extreme did not fit'
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 c.dof.keyframe_insert('focus_distance',frame=f)
 aim_bounds.append({'frame':f,'witnessBoundsNDC':fit,'eyeHeightM':h,'distanceM':d*scaled,'targetHeightM':z,'screenCenterOffsetM':offset,'viewYawDegrees':yaw})
# After maturity, the very slow lateral movement preserves visual comparison.
for f in (315,357,416,469,525,581,633,672):
 late=aim_bounds[-1];d=late['distanceM']
 if not bee:
  angle=math.radians(late['viewYawDegrees']);cxy=late['screenCenterOffsetM'];rr=Vector((cos(angle),sin(angle),0.));rad=Vector((sin(angle),-cos(angle),0.))
  z0=rr*cxy;cam.location=z0+rad*d+Vector((0.,0.,late['eyeHeightM']));dst=z0+Vector((0.,0.,late['targetHeightM']))
 else:
  angle=math.radians((-8.)+2.95*(1-math.cos(math.pi*(f-282)/390.)));xr=-.15
  cam.location=(xr+d*math.sin(angle),-d*math.cos(angle),late['eyeHeightM']);dst=Vector((xr,0.,late['targetHeightM']))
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

scene['lineage']='Additive C3 from exact C2 root/fork and litter feedback. Same persistent tree, shallow cambial collars, matte irregular old bark scales, exact frozen release anchors and natural grade-resting dry lamina.'
scene['true proximal root collar continuum']='Measured actual parent bark aperture and original root shaft drive real shared indexed local transition geometry across biological root radius growth; all old root outer ends, trunk, aerial tree, organs, seasons and original camera retained.'
scene['physical exposed root crest']='Actual root03 broadens only as its own exact original host aperture permits; exposed height settles proportionally into unchanged original soil. Exact former outer shared roots, all other wood, aerial organs, C3.10 leaf flight/soil source and prior cameras held.'
scene['juvenile bark']='Additive C3.1 age-appropriate outer surface, exact parent root, crown, leaf/flower/litter clocks and cameras; local station maturity, no geometry changes.'
scene['taxon']=sp['taxon'];scene['starting plant']='Vegetative own-root cultivar liner (not a seed-genetic claim)' if not bee else 'Tiny nursery seedling expressing a purple-leaved phenotype'
scene['goal']='Chronological edit; age increases over years then one mature season sequence. Frames are not calendar days. Beech uses native attached leafy sprays with a representative independent subset of physically detached leaves, not falling wood.'
scene['wood']=len(a0);scene['organs']=sum(len(v) for v in rows.values())
scene['seated growth']='C3.1.2 same exact graph, root, trunk, bark and donors; synchronously sampled at actual emergence dates, living tissue starts only on its real support; frozen release uses the same live attachment deck.'
scene['new apical tissue']='Separate species-true active shoot apex and permanent fixed upper juvenile leaf stations; Cercis only lateral resting buds. Earlier source geometry and apical tissue retained.'
scene['late ground fall']='C3.3 height-dependent original actual flight time and coherent drift retained. C3.10 keeps same real visible living-leaf dimensions and actual release wind through unchanged flight, then source true original soil mesh contact; after landing only, dry leaf can flatten and decay. Historical original owner, size, motion and clock fields preserved.'
scene['local old bark']='Same geometry, locally axial irregular fine mature plate shading with continuous shared collar coordinates; young skin age gate retained.'
scene['actual fruit node continuity']='Each of the prior 99 paired fruit stations is mapped to one unique existing spring fascicle base, with locally continuous onset; old full-size date, dimensions, donor and winter exit remain exact. Cluster base identity, not tracked individual ovaries.'
scene['cultivar mature leaf pigment']='Additive JN2 adult leaf pigment, original curves outside gate and nursery, anatomy, bark, fruit, flowers, clocks and camera preserved; not exact RHS color chip reproduction.'
scene['juvenile fixed blade continuity']='Additional real individual blades on actual early newly reached nodes, original nursery mesh linked and original old blade dimensions/clock fixed. Actual new single-leaf release freezes sampled same node; all supplemental leaves end before f248, mature foliage unchanged.'
scene['leaf relative fold direction']='Mature actual open basis (relative alternate value zero), folded early leaf and gradual late contraction. Existing f282 nursery/litter and f644 onward winter donor shape held exactly. Original full blade anatomy, sizes, point geometry/timing/material and cameras unchanged.'
scene['seasonal handoff']='Source-only localized biologically ordered spring overlap and slow real fruit growth; no enlarged donor blossoms or leaf canopy replacement.'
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
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.05 if bee else .15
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
