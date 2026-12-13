"""Continue the delivered native file. Run inside Blender 4.3.2, no auto-run required."""
from pathlib import Path
import bpy,numpy as np, math,hashlib,sys,json,time
from mathutils import Vector as V,Euler,Quaternion as Q
from collections import defaultdict
start=time.time()
def note(*a):print('ASCENT',round(time.time()-start,2),*a,flush=True)
a=sys.argv[sys.argv.index('--')+1:]; dst=Path(a[0]).resolve()
src=Path(bpy.data.filepath).resolve()
if src==dst:raise ValueError('Keep One Life unchanged')
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert sha=='b41a7dcc5c8b452e6f9823dd62f3b469d225fbc24fbf2ebe0cf35f897fcdbfb1'
s=bpy.context.scene;w={o.name:o for o in bpy.data.collections['01 Woody organs'].objects};assert len(w)==1503
names=json.loads(s['source_wood_ids']);z=V((0,0,1));X=V((1,0,0))
def get(k):
 v=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',v);return v.reshape(-1,3)
def put(k,v):k.data.foreach_set('co',np.array(v,'f').ravel())
def keys(o):return list(o.data.shape_keys.key_blocks) if o.data.shape_keys else []
def age(k):return int(k.name.split(' ')[1]) if k.name.startswith('Station ')else 1
tr=w['TRUNK']
origin=get(keys(tr)[-1])[:110].reshape(10,11,3).mean(1).astype('d')
# Keep the first 135 mm, including the graft and flare. Re-author the succeeding internodes and cambium.
new=np.array([[*xy,h]for xy,h in zip([v[:2] for v in origin[:3]]+[(.077,-.061),(-.117,.044),(.064,.124),(.279,.211),(.186,.327),(-.059,.286),(-.134,.202)],(0.085,.11,.135,.85,2.02,3.31,4.31,5.33,6.19,6.78))],float)
def guide(v):
 zz=v[:,2].copy()
 return v+np.column_stack([np.interp(zz,origin[:,2],new[:,j]-origin[:,j],left=0)for j in range(3)])
def remap_shaft(v,f):
 q=v.copy();mat=max(0,min(1,(f-18)/150));mat=mat*mat*(3-2*mat)
 rings=q[:110].reshape(10,11,3);c=rings.mean(1);p=guide(c)
 width=1.+(.51+.49*mat)*np.array([.274,.274,.274,.287,.323,.345,.39,.39,.36,.225])
 rings[:]=p[:,None]+(rings-c[:,None])*width[:,None,None]
 # The flare and its top share the same radial factor. Graft plane and soil remain stationary.
 base=q[110:].reshape(6,44,3)
 for r in base:r[:,:2]=r[:,:2]*(1+.274*(.51+.49*mat))
 return q
def station(o):
 # The first ring of each primary enters the existing bole.
 x=get(keys(o)[-1])[:48].reshape(8,6,3).mean(1);return x[0],x[-1]-x[0]
rotations={};positions={}
for i,(angle,spread)in enumerate([(19.,-5.),(23.,4.),(19.,-3.),(23.,6.),(12.,-5.),(16.,4.),(9.,2.),(14.,-5.)],1):
 b='B0'+str(i);p,d=station(w[b]);ax=V(d).cross(z).normalized()
 rot=Q(z,math.radians(spread))@Q(ax,math.radians(angle))
 rotations[b]=rot;positions[b]=(p.astype('d'),guide(p[None])[0],np.asarray(rot.to_matrix()))
def move(b,v):
 if b=='TRUNK':return guide(v)
 p,t,m=positions[b[:3]];return (v-p)@m.T+t
oldtip={age(k):get(k)[99:110].mean(0)for k in keys(tr)}
def live(k):return float(np.ptp(k,axis=0).max())>.00001
def soften(o,level):
 mod=o.modifiers.new('Rounded cambium • Catmull-Clark','SUBSURF')
 mod.levels=level;mod.render_levels=level;mod.show_only_control_edges=True
 if o.name=='TRUNK':
  # A simple crease at ground level keeps the trunk seated.
  attr=o.data.attributes.new('crease_edge','FLOAT','EDGE')
  for e in o.data.edges:
   if all(110<=i<154 for i in e.vertices):attr.data[e.index].value=.92
   if max(e.vertices)<110 and e.vertices[0]//11==e.vertices[1]//11:
    attr.data[e.index].value=1. if min(e.vertices)>=99 else .945
 else:
  attr=o.data.attributes.new('crease_edge','FLOAT','EDGE')
  for e in o.data.edges:
   if e.vertices[0]//6==e.vertices[1]//6:attr.data[e.index].value=.97
def skin(v):
 if not live(v):return v
 # The branch collar is part of its original wood. Do not change distal tissue.
 for i,g in enumerate([2.74,1.89,1.32,1.115]):
  r=v[6*i:6*i+6];c=r.mean(0);r[:]=c+(r-c)*g
 return v
for n,o in w.items():
 for k in keys(o):
  v=get(k);f=age(k)
  if n=='TRUNK':v=remap_shaft(v,f)
  elif n in positions:
   if live(v):v=skin(move(n,v))
   else:v=guide(v)
  else:v=move(n,v)
  # Seat the dormant B01.3.1 origin 1.8 mm into the curved parent at its
  # first emergence. Zero extent is preserved; the next pose is untouched.
  if n=='B01.3.1' and f<=73:v-=np.array((.001438,.000248,.001054))
  put(k,v)
 if n=='TRUNK':soften(o,2)
 elif n in positions and n!='B01':soften(o,1)
 elif n.count('.')==1 and n not in ('B01.3','B01.A2') and len(o.data.vertices)>30:soften(o,1)
 # Store the original object identifier; no object or sub-tree scale is used.
 o['continuation_id']=n
note('Original wood remapped')
# At each age, use the same rigid articulation for branch, spur and seasonal sites.
# The cap is shifted by the actual terminal displacement, not stretched to a new length.
cap=bpy.data.objects['Scion | extending apical tip']
for k in keys(cap):
 p=oldtip[age(k)];v=get(k)+(guide(p[None])[0]-p)
 if live(v):
  c=v[:11].mean(0);v[:11]=c+(v[:11]-c)*.88;v[:11,2]-=.004
 put(k,v)
for ob in list(s.objects):
 if ob.type!='MESH' or 'parent_index' not in ob.data.attributes:continue
 mesh=ob.data;A=mesh.attributes
 parent=np.empty(len(mesh.vertices),'i');A['parent_index'].data.foreach_get('value',parent)
 groups=defaultdict(list)
 for j,p in enumerate(parent):
  n=names[p];groups[n if n=='TRUNK'else n[:3]].append(j)
 def relocate(v,f):
  if ob.name.startswith('07'):
   p=oldtip[f];return v+(guide(p[None])[0]-p)
  for owner,ix in groups.items():v[ix]=move(owner,v[ix])
  return v
 for k in keys(ob):put(k,relocate(get(k),age(k)))
 v=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',v)
 v=relocate(v.reshape(-1,3),1)
 mesh.vertices.foreach_set('co',np.asarray(v,'f').ravel())
 R=A['natural_roll'];v=np.empty(len(mesh.vertices)*3,'f');R.data.foreach_get('vector',v);v=v.reshape(-1,3)
 for b,ix in groups.items():
  if b=='TRUNK':continue
  q=rotations[b]
  for j in ix:v[j]=(q@Euler(v[j]).to_quaternion()).to_euler()[:]
 R.data.foreach_set('vector',v.ravel())
 # More asynchronous flowering. A quieter transition into leaf-out.
 if ob.name[:2] in ('02','03','05'):
  m=A['microclimate'];salt=np.empty(len(mesh.vertices),'f');m.data.foreach_get('value',salt)
  m.data.foreach_set('value',np.clip(salt*1.36,-.045,.045).astype('f'))
 ng=ob.modifiers[0].node_group
 for n in ng.nodes:
  if n.type!='MAP_RANGE':continue
  lo=n.inputs[1];hi=n.inputs[2]
  if lo.is_linked or hi.is_linked:continue
  l,h=round(lo.default_value,3),round(hi.default_value,3)
  if (l,h)==(.266,.327):lo.default_value=.272;hi.default_value=.343
  if (l,h)==(.291,.409):lo.default_value=.273;hi.default_value=.421
  if (l,h)==(.865,.909):lo.default_value=.849;hi.default_value=.916
  if (l,h)==(.275,.347):lo.default_value=.275;hi.default_value=.371
 # Lateral air drag and inward eddy on release, so the same loose material
 # can cross the crown without firing beyond either side of a portrait.
 travel=next((n for n in ng.nodes if n.bl_idname=='GeometryNodeSetPosition'),None)
 if travel:
  n0=travel.inputs['Offset'].links[0].from_socket
  tint=ng.nodes.new('ShaderNodeVectorMath');tint.operation='MULTIPLY';tint.inputs[1].default_value=(.43,.43,1.);tint.label='Low-speed drift in shelter'
  tint.location=(travel.location.x-480,travel.location.y-640);ng.links.new(n0,tint.inputs[0])
  eddy=ng.nodes.new('ShaderNodeVectorMath');eddy.operation='MULTIPLY';eddy.inputs[1].default_value=(-.135,-.135,0.);eddy.label='Return flow below the crown';eddy.location=(travel.location.x-780,travel.location.y-950)
  ng.links.new(next(k for k in ng.nodes if k.bl_idname=='GeometryNodeInputPosition').outputs[0],eddy.inputs[0])
  scale=ng.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.label='Only after release';scale.location=(travel.location.x-450,travel.location.y-980)
  ng.links.new(eddy.outputs[0],scale.inputs[0])
  progress=next(k for k in ng.nodes if k.type=='MAP_RANGE' and (abs(k.inputs[1].default_value-.849)<1.e-5 or abs(k.inputs[1].default_value-.275)<1.e-5))
  ng.links.new(progress.outputs[0],scale.inputs['Scale'])
  combined=ng.nodes.new('ShaderNodeVectorMath');combined.operation='ADD';combined.label='Soft settling';combined.location=(travel.location.x-220,travel.location.y-700)
  ng.links.new(tint.outputs[0],combined.inputs[0]);ng.links.new(scale.outputs[0],combined.inputs[1]);ng.links.new(combined.outputs[0],travel.inputs['Offset'])

 mesh.update()
note('Sites re-seated')
# Native regrowth: the same organs continue from winter through another flowering and leaf expansion.
# Each seasonal curve is repeated at the same normalized phase on the mature tree.
cycles=0
for action in list(bpy.data.actions):
 for fc in action.fcurves:
  kp=fc.keyframe_points
  if not kp or kp[-1].co[0]<624.99:continue
  ext=[(float(x.co[0])+241.,float(x.co[1]))for x in kp if x.co[0]>=384.99]
  for time_,value in ext:
   p=kp.insert(time_,value,options={'FAST'});p.interpolation='LINEAR'
  fc.update();cycles+=1
  if 'outputs[0]' in fc.data_path:
   for p,q in zip(kp,list(kp)[1:]):
    if p.co[1]>.99 and q.co[1]<.01:p.interpolation='CONSTANT'
# Leaf shedding and standstill now meet on the bare framework. Hold a short frost before reawakening.
s.frame_start=1;s.frame_end=760
for f,n in [(626,'Winter turn'),(645,'New bud swelling'),(681,'Returning blossom'),(703,'Second petal drift'),(727,'Unfurl again'),(760,'Fresh green')]:s.timeline_markers.new(n,frame=f)
s['source_revision_sha256']=sha;s['repeated_season_channels']=cycles
s['articulation_degrees']=json.dumps({k:list(q)for k,q in rotations.items()})
s['standing_leader_m']=6.78;s['full_height_revision']='Rearticulated internodes • no image or object stretching'
s['story']='One lineage. Chronological growth at 1–373. The crown flowers, greens, turns, sheds and renews on the same wood through 760.'
# Softened daylight and portrait-friendly evergreen sweep.
soil=bpy.data.objects['Neutral matte ground'];m=soil.active_material;N=m.node_tree.nodes
bs=next(n for n in N if n.type=='BSDF_PRINCIPLED')
for n in N:
 if n.type=='MIX_RGB' and n.inputs[2].is_linked==False:n.inputs[2].default_value=(.017,.044,.038,1.)
 if n.type=='MAP_RANGE' and n.inputs[2].default_value>10:n.inputs[2].default_value=21.
bs.inputs['Emission Color'].default_value=(.006,.015,.019,1.)
s.world.color=(.409,.49,.59);bpy.data.objects['Fine translucent rim'].data.energy=1220
bpy.data.objects['Fine translucent rim'].location=(1.1,3.3,8.5)
bpy.data.objects['Fine translucent rim'].rotation_euler=(V((0,0,5.1))-bpy.data.objects['Fine translucent rim'].location).to_track_quat('-Z','Y').to_euler()
s.view_settings.exposure=.41
# A full-profile camera, held still in depth, with a fixed-scale comparison camera.
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear()
cam.name='Yoshino • full profile';s.render.resolution_x=780;s.render.resolution_y=1688;s.render.resolution_percentage=100
s.render.fps=24;cam.data.type='ORTHO';cam.data.sensor_fit='VERTICAL'
yaw=math.radians(41);co=V((18*math.sin(yaw),-18*math.cos(yaw),1.88));cam.rotation_euler=(-co).to_track_quat('-Z','Y').to_euler()
# Same profile size across all chronological ages by default; tracked detail stays available.
rt=cam.rotation_euler.to_quaternion()@X;cam.location=co+V((0,0,3.88))+.212*rt;cam.data.ortho_scale=10.94
track=cam.copy();track.data=cam.data.copy();track.name='Follow the young crown';cam.users_collection[0].objects.link(track)
for f,h,size in [(1,.34,1.25),(13,.82,2.58),(25,1.38,4.03),(37,2.1,5.76),(49,2.67,7.26),(61,3.20,8.81),(73,3.4,9.73),(97,3.64,10.35),(145,3.82,10.75),(193,3.89,11.2),(373,3.89,11.2)]:
 track.location=co+V((0,0,h))+rt*.212*min(1.,max(0.,(f-35)/80.));track.data.ortho_scale=size;track.keyframe_insert('location',frame=f);track.data.keyframe_insert('ortho_scale',frame=f)
for child in [track,track.data]:
 for fc in child.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
s.name='Yoshino | Ascending seasons';s.frame_set(440)
s.render.filepath='//render/Yoshino-tall-';s.cycles.samples=32
text=bpy.data.texts.get('READ ME • Yoshino');old=text.as_string()
text.clear();text.write("""YOSHINO • ASCENDING SEASONS
Continuation of the delivered One Life project, not a new tree.
The graft and buttresses remain rooted. Extended internodes, rounded shoulders,
and re-angled scaffold arms carry the original buds, leaves and flower sites.
No object-level scaling, no stretched screen renders.
625   Dormancy     645   Reawaken     681   Bloom again     760   New leaves.
The full-profile camera is locked; switch to Follow the young crown for a tracking view.
The historic source angle is retained only as a close study, not a full-body camera.
The following original notes describe the prior pass. Its mature coordinates have
changed by design and the new terminal season extends through the following summer.

"""+old)
s.frame_set(440);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
note('OK',cycles,'channels on new cycle')
