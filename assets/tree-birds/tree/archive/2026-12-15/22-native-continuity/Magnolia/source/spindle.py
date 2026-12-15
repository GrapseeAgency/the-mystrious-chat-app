"""Magnolia × soulangeana • First Wood
Continuing the Silk calendar with the season that formed the existing
leader and its first lateral. Blender 4.3.2, no auto-run or external data.
"""
import bpy,sys,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
from math import pi,sin,cos,atan2,radians
from collections import Counter
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
ref=Path(bpy.data.filepath)
base=hashlib.sha256(ref.read_bytes()).hexdigest()
assert base=='a84839750832c0a838dcc5e4fa55c8f53611d936df642a0f48c89ee3ed0e79b2'
assert not (D/'Magnolia-First-Wood.blend').exists()
def ar(m):
 a=np.empty(3*len(m.vertices),'f')
 m.vertices.foreach_get('co',a)
 return a.reshape(-1,3).astype(float)
def ramp(a,b,x):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def point(x):return Vector(x)
def normalize(a):return a/np.maximum(1.e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def matrix(P,M):
 M=np.array(M)
 return P@M[:3,:3].T+M[:3,3]
def key(obj,path,frame,value):
 setattr(obj,path,value);obj.keyframe_insert(data_path=path,frame=frame)
def native(d):return str(d) if isinstance(d,Path) else d.tolist()
def linear(obj):
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if k.interpolation!='CONSTANT':k.interpolation='LINEAR'
def newmesh(col,name,me):
 o=bpy.data.objects.new(name,me);col.objects.link(o);o['First Wood']=True;return o
def stem_curve(wood):
 # Median profile of the real dormant mesh; selected by height, not
 # serial vertex IDs. At full extension the skin itself is used intact.
 z=np.linspace(wood[:,2].min(),wood[:,2].max(),125)
 top=[]
 for t in z:
  dist=np.abs(wood[:,2]-t);v=wood[dist<=max(np.partition(dist,63)[63],.0025)]
  a=0.5*(v.max(0)+v.min(0));a[2]=t;top.append(a)
 return np.array(top)
def lerp(path,h):
 return np.array([np.interp(h,path[:,2],path[:,i])for i in range(3)]).T
def capture(sc):
 # Freeze the *actual* dormant shell, not its coarse control cage.
 bpy.context.window.scene=sc
 sc.frame_set(1145);dg=bpy.context.evaluated_depsgraph_get()
 read=lambda x:next(o for o in sc.objects if o.name.endswith(x))
 T=next(o for o in sc.objects if o.get('V67 ID')=='trunk')
 A=read('Feather shoots')
 def skin(ob):
  ev=ob.evaluated_get(dg)
  return bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=False,depsgraph=dg),ev.matrix_world.copy()
 tr,arm=skin(T),skin(A);tip=[]
 for it in dg.object_instances:
  if not it.is_instance:continue
  tip.append((bpy.data.meshes.new_from_object(it.object,preserve_all_data_layers=True,depsgraph=dg),it.matrix_world.copy(),it.object.name))
 assert len(tip)==8
 cam=next(o for o in sc.objects if o.name.startswith(('Years •','Nurse •')))
 view=(cam.evaluated_get(dg).matrix_world.copy(),cam.data.ortho_scale,cam.data.lens)
 ground=tr[1].translation.z
 print('capture',sc.name,ground,view[1],ar(tr[0]).shape,len(tip),flush=True)
 return tr,arm,tip,view,ground
def leaves(sc):
 bpy.context.window.scene=sc
 sc.frame_set(1326);dg=bpy.context.evaluated_depsgraph_get();sources={}
 for it in dg.object_instances:
  if it.is_instance and it.object.name.startswith('Blade ') and it.object.name not in sources:
   sources[it.object.name]=bpy.data.meshes.new_from_object(it.object,preserve_all_data_layers=True,depsgraph=dg)
   if len(sources)==8:break
 print('donors',list(sources),flush=True)
 return sources
def birth(f):
 # spring flush, slowing after the first soft extension
 return .099+.901*(.71*ramp(957,1014,f)+.29*ramp(991,1055,f))
def sway(v,f):
 # greater sensitivity at the green tip; drift dies at the inherited
 # rest pose so that the hand-off between study and calendar is exact.
 p=np.array(v,float);w=(1.-ramp(1120,1144,f))*.0035*ramp(.018,.265,p[...,2])
 p[...,0]+=w*(.78*sin(f*.41)+.47*cos(f*.163))
 p[...,1]+=w*(.66*sin(f*.237)+.26*sin(f*.514))
 return p
def width(z,f):
 return .232+.768*ramp(955,1112,f)-.20*ramp(.13,.244,z)*(1.-ramp(1015,1100,f))
def stem(p,axis,top,f):
 if f>=1144:return p.copy()
 z=p[:,2];H=birth(f)*top
 # Tip-forming zone: the old lower nodes stay put. Distal rings
 # approach an apical cap while older rings fill radially.
 turn=.017
 h=z-np.maximum(z-H+turn,0.)+turn*(1.-np.exp(-np.maximum(z-H+turn,0.)/turn))
 h+=ramp(1030,1055,f)*(z-h)
 middle=lerp(axis,z);q=p-middle
 q[:,:2]*=(width(z,f)*(1.-.995*ramp(H-.009,H+.022,z)*(1.-ramp(1030,1055,f))))[:,None]
 return sway(lerp(axis,h)+q,f)
def side(p,axis,top,f):
 if f>=1144:return p.copy()
 root=p[:10].mean(0);u=ramp(1023,1065,f)
 M=p.reshape(28,10,3);C=M.mean(1)
 arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
 v=arc/arc[-1]
 # Existing heel stays at its own node; the growth front runs along the
 # inherited kink, with much younger diameter at the growing tip.
 along=np.minimum(v,u)+np.maximum(v-u,0)*.001*(1-u)
 path=np.array([np.interp(along,v,C[:,a])for a in range(3)]).T
 ratio=(.16+.84*ramp(1014,1096,f))*(1.-.994*ramp(u-.05,u+.05,v)*(1-ramp(1054,1067,f)))
 # Ease the heel into the actual section of the supporting leader while
 # it is still soft. The correction is gone by the dormant boundary.
 correction=np.zeros(3)
 if f<=1096 and f>=1024:
  correction=(_sections[int(f)]-root)*(1-ramp(1060,1096,f))
 return sway((path[:,None,:]+(M-C[:,None,:])*ratio[:,None,None]).reshape(-1,3)+correction,f)
def shapes(o,path,frames):
 raw=ar(o.data)
 basis=o.shape_key_add(name='Existing rest pose',from_mix=False);o.data.shape_keys.use_relative=False
 basis.interpolation='KEY_LINEAR';ks=o.data.shape_keys
 for j,f in enumerate(frames):
  k=o.shape_key_add(name='Day %04d'%f,from_mix=False)
  k.interpolation='KEY_LINEAR'
  k.data.foreach_set('co',path(raw,f).astype('f').ravel())
  key(ks,'eval_time',f,k.frame)
 linear(ks)
def window(o,a=962,b=1144):
 for path in ('hide_render','hide_viewport'):
  for f,k in [(a-1,True),(a,False),(b,False),(b+1,True)]:key(o,path,f,k)
def move(o,f,l,rot,scale):
 key(o,'location',f,l);o.rotation_mode='QUATERNION'
 key(o,'rotation_quaternion',f,rot);key(o,'scale',f,scale)
def leafcolour(m,j,opened,release):
 # Let the same underlying tissue retain its texture, vein reserve,
 # transmission and surface shading. Only the clock and flush tint differ.
 for ix in [0,1,2]:
  mat=m.materials[ix].copy();m.materials[ix]=mat
  mat.name=f'First Wood / {j:02d} / '+mat.name
  tree=mat.node_tree;nodes=tree.nodes;links=tree.links
  for name in ['Autumn per blade','Same autumn as its leaf']:
   if name not in nodes:continue
   old=nodes[name].outputs['Fac']
   node=nodes.new('ShaderNodeValue');node.label='Year 1 / transition';node.location=nodes[name].location+Vector((20.,190.))
   for lk in list(old.links):links.new(node.outputs[0],lk.to_socket)
   for f,val in [(release-16,0.),(release-9,.15),(release-5,.56),(release-2,.91),(release+4,1.)]:
    key(node.outputs[0],'default_value',f,val)
  if ix!=0:continue
  bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
  target=bs.inputs['Base Color'];source=target.links[0].from_socket
  mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='OVERLAY';mix.label='Fresh leaf / bronze to chlorophyll';mix.location=bs.location+Vector((-390.,420.))
  mix.inputs[2].default_value=(.97,.13,.06,1)
  for f,val in [(opened-1,.81),(opened+7,.60),(opened+14,.12),(opened+21,0)]:key(mix.inputs[0],'default_value',f,val)
  links.new(source,mix.inputs[1])
  for l in list(source.links):
   if l.to_node!=mix:links.new(mix.outputs[0],l.to_socket)
def flight_leaf(o,i,axis,top,ground,wood,arm,begin,end,z,az,L,use_side=False):
 from mathutils.bvhtree import BVHTree
 # A physical attachment on the very same animated bark triangles.
 # The stem contains an older dormant axil where a leaf stood last summer.
 side_ring=11 if i==6 else 21
 P=ar(arm if use_side else wood);M=np.array(o.matrix_world)
 faces=[list(p.vertices) for p in (arm if use_side else wood).polygons]
 me=(arm if use_side else wood)
 indices=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',indices)
 indices=indices.reshape(-1,2)
 D=np.array([cos(az),sin(az),0.])
 def root_at(f):
  # Absolute keys are two frames apart. Follow their actual linear
  # interpolation, including on the first millimetres of soft tissue.
  calc=side if use_side else stem
  ev=(calc(P,axis,top,f-1)+calc(P,axis,top,f+1))*.5 if f%2 else calc(P,axis,top,f)
  C=ev.reshape(28,10,3)[side_ring].mean(0) if use_side else sway(lerp(axis,z),f)
  if not use_side:
   pick=indices[(ev[indices[:,0],2]<=z)!=(ev[indices[:,1],2]<=z)]
   if not len(pick):
    pick=indices[np.abs(ev[indices,2]-z).sum(1).argsort()[:12]]
    C=ev[pick].reshape(-1,3).mean(0)
   else:
    a=ev[pick[:,0]];b=ev[pick[:,1]]
    cross=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    C=(cross.min(0)+cross.max(0))*.5
  tree=BVHTree.FromPolygons(ev,faces)
  hit,_,_,_=tree.ray_cast(C+D*.013,-D,.017)
  if hit is None:
   hit=tree.find_nearest(C+.0009*D)[0]
  assert hit is not None,(i,f,z,C)
  return np.asarray(hit)-(.000026+.00020*ramp(begin,begin+12,f))*D
 donor=ar(o.data)
 # Longitudinal folding shares the original lamina, rib, stalk and down.
 # The profile and orchard share physical tissue and the same pigment
 # clock. Only the branch attachment and world transform differ.
 if not o.data.shape_keys or "Folded in the bud" not in o.data.shape_keys.key_blocks:
  if o.data.shape_keys:o.shape_key_clear()
  o.shape_key_add(name='Open / inherited',from_mix=False)
  bud=o.shape_key_add(name='Folded in the bud',from_mix=False)
  t=donor.copy()
  turn=np.sign(t[:,1])*ramp(.006,.028,t[:,0])*1.160
  t[:,1]=donor[:,1]*np.cos(turn)-donor[:,2]*np.sin(turn)
  t[:,2]=donor[:,1]*np.sin(turn)+donor[:,2]*np.cos(turn)
  bud.data.foreach_set('co',t.astype('f').ravel())
  for f,val in [(begin,1.),(begin+4,.836),(begin+12,.216),(begin+18,0.)]:key(bud,'value',f,val)
  leafcolour(o.data,i,begin,end)
 else:
  assert o.data.shape_keys and len(o.data.shape_keys.key_blocks)==2
 size=L/np.max(donor[:,0])
 direction=np.array([cos(az),sin(az),0])
 last=None;sol=0;anchor=root_at(end)
 duration=8+i%3
 for f in range(begin,end+duration+1):
  t=ramp(begin,begin+19+(i%3),f)
  grow=.103+.897*t
  lift=.143+.083*sin(i*7.12)+.065*sin(f*.441+i)+.041*sin(f*.171)
  curl=.087*sin(i*4.1)+.124*sin(f*.212+i)
  angle=1.26*(1-t)+t*lift-.39*ramp(end-13,end,f)
  rot=Quaternion((0,0,1),az+.063*sin(f*.22+i))@Quaternion((0,1,0),-angle)@Quaternion((1,0,0),curl)
  loc=root_at(f) if f<end else anchor.copy()
  scale=np.array([1.,.707+.109*sin(3.81*i),.85])*size*grow
  if f>=end:
   if f==end:departure=rot.copy()
   u=(f-end)/duration;v=ramp(.0,1.,u)
   rot=departure@Quaternion((0.,0.,1.),1.24*v)@Quaternion((1.,0.,0.),(.94*v+.12*sin(2*pi*u))*(1 if i%2 else -1)*pi)
   rot=rot.slerp(Quaternion((0,0,1),az+.97)@Quaternion((1,0,0),pi if i%2 else 0.),float(ramp(.61,1.,u)))
   drift=direction*(.033+.009*(i%3))*v+np.array([-.013,-.012,0])*sin(pi*u)
   floor=.00012-(donor*(np.array(rot.to_matrix())[2]*scale)).sum(1).min()
   loc=anchor+drift
   loc[2]=(1.-v)*anchor[2]+v*floor
   if loc[2]<floor:loc[2]=floor
   sol=floor
  if last is not None and rot.dot(last)<0:rot.negate()
  last=rot.copy()
  move(o,f,loc,rot,scale)
 linear(o)
 window(o,begin,min(1144,end+duration+9+i%3))
 return dict(name=o.name,begin=begin,release=end,settled=end+duration,station_m=z,side=use_side,source=o['Donor'],goal_length_m=L)
def optical(sc,col,saved):
 # Tracking lens from near soil to the parent’s first existing nursery frame.
 mat,scale,lens=saved
 if sc.name.startswith('01'):
  cc=bpy.data.cameras.new('Beneath the hedge');cc.lens=68;cc.sensor_width=36;cc.sensor_fit='HORIZONTAL'
  cc.dof.use_dof=True;cc.dof.aperture_fstop=5.6;cc.clip_start=.003
  cam=newmesh(col,'First Wood • orchard',cc)
  cam.rotation_mode='QUATERNION'
  for f,focus,span,alt in [(962,.022,.096,.51),(970,.034,.128,.48),(980,.057,.172,.41),(1000,.097,.281,.32),(1025,.134,.390,.24),(1058,.143,.425,.21),(1097,.143,.425,.21),(1112,.128,.46,.22),(1130,.125,.5,.18)]:
   aim=Vector((-.012*ramp(966,1024,f),-.009*ramp(976,1046,f),focus))
   d=Vector((-.146,-1.,alt)).normalized()*span*68/36
   key(cam,'location',f,aim+d);key(cam,'rotation_quaternion',f,(-d).to_track_quat('-Z','Y'))
   key(cc.dof,'focus_distance',f,d.length)
  key(cam,'location',1145,mat.translation);key(cam,'rotation_quaternion',1145,mat.to_quaternion())
  key(cc.dof,'focus_distance',1145,mat.translation.length-.011)
  # Continue through all 24 earlier calendars in the same view. The
  # adjustment is a constraint on this *new* camera only; Years stays intact.
  ref=next(cam0 for cam0 in sc.objects if cam0.name.startswith('Years •'))
  c=cam.constraints.new('COPY_TRANSFORMS');c.name='Stay with the same growing crown';c.target=ref
  key(c,'influence',1144,0.);key(c,'influence',1145,1.)
  key(cc.dof,'use_dof',1144,True);key(cc.dof,'use_dof',1145,False)
  camera=cam
 else:
  cc=bpy.data.cameras.new('First Wood • full profile');cc.type='ORTHO';cc.sensor_fit='VERTICAL'
  cam=newmesh(col,'Seedbed • full profile',cc);cam.matrix_world=mat
  B=mat.to_3x3()
  for f,h,anchor in [(962,.164,.688),(970,.221,.687),(986,.408,.675),(1009,.634,.66),(1038,.818,.65),(1079,.861,.65),(1145,.868,.651),(1255,.911,.651),(1326,1.38,.663),(1520,1.52,.677),(1691,2.51,.692),(2056,3.59,.698),(2421,4.42,.707),(2786,5.23,.710),(3516,6.91,.715),(4246,8.56,.715),(4976,10.33,.714),(5706,11.52,.715),(6436,12.39,.719),(7166,13.09,.724),(8261,13.82,.735),(8991,14.15,.737),(9617,14.44,.739),(9904,14.44,.739)]:
   pos=Vector((0.,0.,-.044))+B@Vector(((.5-anchor)*h*752/1482,.419*h,24.6))
   key(cam,'location',f,pos);key(cc,'ortho_scale',f,h)
  camera=cam
 return camera
def scene(sc,grab,donors):
 tr,arm,cases,view,ground=grab
 code=sc.name[:2]
 bpy.context.window.scene=sc
 group=bpy.data.collections.new(code+' / First Wood • the preceding spring')
 original=list(sc.objects)
 sc.collection.children.link(group)
 # The grass under the opening shoot was already taller than its
 # tip. Let this turf come in at its own rate in the prelude alone.
 if code=='01':
  bed=next(o for o in original if o.name.startswith('Hummocks'))
  turf=bed.delta_scale.copy()
  for f,v in [(961,1.),(962,.13),(977,.18),(1012,.31),(1064,.53),(1102,.62),(1144,1.),(1145,1.)]:
   key(bed,'delta_scale',f,(turf.x,turf.y,turf.z*v))
  for ch in bed.animation_data.action.fcurves:
   if ch.data_path=='delta_scale':
    for k in ch.keyframe_points:k.interpolation='LINEAR'
 # One shared visibility window in the former gap between the old
 # seasonal survey and calendar. No previous growth animation is retimed.
 toggle=None;muted=0
 for o in original:
  if o.type!='MESH' or o.hide_render or o.hide_viewport or o.name.startswith(('Hummocks','Orchard floor')):continue
  assert not o.animation_data or (not o.animation_data.action and not any(x.data_path.startswith('hide_')for x in o.animation_data.drivers)),o.name
  if toggle is None:
   for attr in ('hide_render','hide_viewport'):
    for fr,x in ((961,False),(962,True),(1144,True),(1145,False)):key(o,attr,fr,x)
   toggle=o.animation_data.action;toggle.name=code+' / First Wood • return to the almanac'
  else:o.animation_data_create().action=toggle
  muted+=1
 print('Switch',code,muted,flush=True)
 names=[]
 prefix=code+' / First Wood / '
 skin=tr[0];lateral=arm[0];points=ar(skin);axis=stem_curve(points);top=points[:,2].max()
 global _sections
 _sections={}
 indices=np.empty(len(skin.edges)*2,'i');skin.edges.foreach_get('vertices',indices)
 indices=indices.reshape(-1,2)
 z=ar(lateral)[:10,2].mean()
 for f in range(1024,1097):
  ev=stem(points,axis,top,f)
  pick=indices[(ev[indices[:,0],2]<=z)!=(ev[indices[:,1],2]<=z)]
  a=ev[pick[:,0]];b=ev[pick[:,1]]
  section=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
  c=(section.min(0)+section.max(0))*.5
  _sections[f]=c-(sway(c,f)-c)
 frames=list(range(962,1145,2))
 for name,pair,func,start in [('Leader',tr,stem,962),('Lateral',arm,side,1024)]:
  mesh,M=pair
  obj=newmesh(group,prefix+name,mesh);obj.matrix_world=M;window(obj,start)
  # Tint the tender shoot at emergence; let the old textured
  # bark show through progressively. Only the new meshes own the tint.
  m=mesh.materials[0].copy();mesh.materials[0]=m
  m.name=prefix+name+' • first bark'
  for bs in [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']:
   socket=bs.inputs['Base Color']
   if not socket.links:continue
   raw=socket.links[0].from_socket
   tint=m.node_tree.nodes.new('ShaderNodeMixRGB');tint.label='Tender stem to winter bark'
   tint.location=bs.location+Vector((0.,340.));tint.inputs[2].default_value=(.092,.136,.026,1.)
   m.node_tree.links.new(raw,tint.inputs[1]);m.node_tree.links.new(tint.outputs[0],socket)
   for f,v in [(start,.47),(start+18,.31),(1090,0.)]:
    key(tint.inputs[0],'default_value',f,v)
  shapes(obj,lambda p,f:func(p,axis,top,f),frames)
  obj['First winter']=1145;obj['Role']=name
  names.append(obj.name)
  print(name,code,top,flush=True)
 local=tr[1];sheaths=[]
 for j,(mesh,M,name)in enumerate(cases):
  o=newmesh(group,prefix+'Sleeve %02d'%j,mesh)
  old=local.inverted()@M
  anchor=np.array(old.translation)
  loc,rot,mag=old.decompose()
  tip=j>=6;secondary=j==7
  t0=[1010,1026,1055,1010,1026,1055,1035,1033][j]
  if tip:
   t0=1027 if secondary else 962
  for f in [*range(t0,1144,2),1144]:
   if secondary:
    v=side(ar(lateral),axis,top,f).reshape(28,10,3)[-1].mean(0)
    anchor0=ar(lateral)[-10:].mean(0)
    v+=anchor-anchor0
   elif tip:
    h=birth(f)*top
    v=sway(lerp(axis,h),f)+(anchor-lerp(axis,top))*ramp(1020,1055,f)
   else:v=sway(anchor,f)
   u=(.49+.51*ramp(1024,1120,f)) if j==6 else .03+.97*ramp(t0,1111,f)
   move(o,f,local@Vector(v),local.to_quaternion()@rot,mag*u)
  window(o,t0);linear(o);sheaths.append(dict(name=o.name,frame=t0,target=[list(row)for row in M]))
 # Match the earlier age: non-reproductive leaf sites on the leader.
 # The upper shoot bears the first dormant axils. Not a second trunk.
 rows=[]
 dates=[(969,1087,.037,12,.042),(978,1091,.064,149,.052),(985,1095,.091,291,.063),(996,1090,.126,71,.076),(1005,1098,.161,208,.081),(1016,1101,.195,351,.087),(1046,1105,.235,111,.074),(1058,1109,.252,249,.067)]
 # Two of the later leaf sites are on the lateral itself.
 for i,(begin,end,z,a,size) in enumerate(dates):
  name,mesh=list(donors.items())[i]
  o=newmesh(group,prefix+'Leaf %02d'%i,mesh)
  o['Donor']=name;o.parent=None;o['Role']='Leaf'
  row=flight_leaf(o,i,axis,top,ground,skin,lateral,begin,end,z,radians(a),size,i in (6,7))
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='location' and fc.array_index==2:
    for k in fc.keyframe_points:k.co.y+=ground
   if fc.data_path=='location' and fc.array_index<2:
    for k in fc.keyframe_points:k.co.y*=local[fc.array_index][fc.array_index]
  # Put the local rotation into the planting frame (180 deg about Z).
  o.delta_rotation_quaternion=local.to_quaternion()
  rows.append(row)
  print('leaf',code,i,name,flush=True)
 camera=optical(sc,group,view)
 for f,title in [(962,'01 · First shoot'),(978,'01 · New leaves'),(1024,'01 · Side shoot'),(1070,'01 · Full leaf'),(1096,'01 · Falling'),(1144,'01 · Winter rest')]:
  sc.timeline_markers.new(title,frame=f)
 sc['Edition']='First Wood • saucer magnolia'
 sc['First Wood source']=base
 sc['First Wood clock']='962–1144: first shoot through rest. 1145–9904: existing civil day calendar, summers 2–25.'
 sc.frame_preview_start=962;sc.frame_preview_end=9904
 sc.render.use_persistent_data=False
 return dict(camera=camera.name,wood=names,leaves=rows,dormant_sheaths_and_tips=sheaths,switch_count=muted)
s,p=[s for s in bpy.data.scenes if s.name.startswith(('01','04'))]
grabs=[capture(s),capture(p)]
donors=leaves(s)
assert len(donors)==8
report=dict(base=base,parent_commit='bcf4f673cb6f2e997a272b809626d8796750693d')
for sc,grab in zip([s,p],grabs):
 report[sc.name[:2]]=scene(sc,grab,donors)
notes=bpy.data.texts['00  READ ME'];old=notes.as_string();notes.clear()
notes.write('''MAGNOLIA × SOULANGEANA  /  FIRST WOOD
01   The new calendar starts on 962, not on the older survey at 1.
     First Wood: 962–1144; the camera follows Years from 1145 onward.
     Track the first slender shoot, its first lateral, falling leaves and
     the pair of dormant terminal buds that begin the second year.
     The prelude is an interpretation, not a measured germination study.
     Its end forms derive from the exact existing winter at frame 1145.
04   Seedbed frames the whole portrait; Nurse is retained untouched.
     The portrait is an editable Blender study, not a live application.
     The first interval uses its own time scale. After it, one day
     occupies one frame. The older 1–961 survey is separate.
__________________________________________________________________
'''+old)
for sc in [p,s]:
 bpy.context.window.scene=sc
 sc.camera=next(o for o in sc.objects if o.name.startswith('First Wood • orchard' if sc==s else 'Seedbed • full profile'))
 sc.frame_set(1070)
(D/'first-wood.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,default=native)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Magnolia-First-Wood.blend'),compress=True)
