"""Check the independent portrait project against its A Flower Opens parent and the new studio save.
-- Yoshino-A-Flower-Opens-Profile.blend current-studio.blend proof.json
"""
import bpy,json,hashlib,sys
import numpy as np
from pathlib import Path
old,studio,out=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
new=Path(bpy.data.filepath).resolve()
assert out.suffix=='.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={p.name:sha(p)for p in [new,old,studio]}
def garden():
 S=bpy.context.scene;D=bpy.data
 bpy.context.view_layer.update()
 root=D.objects['Verge | placement only']
 result=hashlib.sha256()
 def tap(x):result.update(json.dumps(x,separators=(',',':')).encode())
 for o in sorted(root.children_recursive,key=lambda item:item.name):
  m=o.data
  tap([o.name,o.parent.name,sorted(c.name for c in o.users_collection),o.hide_render,[list(r)for r in o.matrix_world]])
  if o.type!='MESH':continue
  tap([m.name,len(m.vertices),len(m.loops),len(m.polygons),[k.name if k else '' for k in m.materials]])
  for seq,key,n,t in [(m.vertices,'co',3,'f'),(m.loops,'vertex_index',1,'i'),(m.polygons,'material_index',1,'i')]:
   a=np.empty(n*len(seq),t);seq.foreach_get(key,a);result.update(a.tobytes())
 return result.hexdigest()
def layout():
 S=bpy.context.scene;D=bpy.data
 assert S.camera.name=='Profile | 390 × 844' and not D.libraries
 assert S['grass_source_sha256']=='741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476'
 assert not [f for f in D.fonts if f.filepath and f.filepath!='<builtin>' and not f.packed_file]
 assert not [f for f in D.images if f.filepath and not f.packed_file]
 labels=[o for o in D.objects if o.name.startswith('Label |')]
 assert len(labels)>=15 and all(o.type=='MESH' for o in labels)
 p=D.objects['Verge | placement only'];camera=S.camera
 return dict(ground_mesh_and_placement_sha256=garden(),size=[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],verge_source=S['grass_source_sha256'],ground_position=list(p.location),ground_scale=list(p.scale),labels=len(labels),native_camera=camera.name,camera_position=list(camera.location),camera_angle=list(camera.rotation_euler),ortho_scale=camera.data.ortho_scale,external_libraries=len(D.libraries))
def tree(inherited=False):
 S=bpy.context.scene;D=bpy.data
 sig=hashlib.sha256();count=0;n=0;pts=0
 for ob in sorted(S.objects,key=lambda o:o.name):
  if ob.name=='Bole | living branch collars':continue
  if not any(m.type=='LATTICE'and m.object.name=='Wind | prevailing breeze and crown habit' for m in ob.modifiers):continue

  count+=1;sig.update(ob.name.encode()+b'\0')
  if ob.data.shape_keys:
   ks=ob.data.shape_keys
   for k in ks.key_blocks:
    n+=1;pts+=len(k.data)
    a=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',a)
    assert np.isfinite(a).all();sig.update(a.tobytes())
   if ks.animation_data and ks.animation_data.action:
    for fc in ks.animation_data.action.fcurves:
     a=np.empty(len(fc.keyframe_points)*2,'f');fc.keyframe_points.foreach_get('co',a);sig.update(a.tobytes())
  if 'first_frame' in ob.data.attributes or 'shoot_id' in ob.data.attributes:
   for attr in ['first_frame','last_frame','size_m','microclimate','salt','organ_index','parent_index','natural_roll','young_spur_index','internode','fan_axis','shoot_id','node_id','tip_rotation','bud_size']:
    if attr not in ob.data.attributes:continue
    typ=ob.data.attributes[attr];vec=typ.data_type=='FLOAT_VECTOR'
    a=np.empty(len(typ.data)*(3 if vec else 1),'i'if typ.data_type=='INT'else 'f')
    typ.data.foreach_get('vector' if vec else 'value',a);sig.update(a.tobytes())
 assert count==1557
 if inherited:return dict(objects=count,keys=n,positions=pts,inherited_key_positions_and_attributes=sig.hexdigest())
 assert count==S['field_members']
 axis=sig.hexdigest()
 rest=hashlib.sha256();nfall=0
 for name in ('Fan | alternate blades','04 • Leaf fans','Renewal | petioles and blades'):
  k=D.objects[name].data.attributes['autumn_socket'].data
  v=np.empty(3*len(k),'f');k.foreach_get('vector',v);rest.update(v.tobytes());nfall+=len(k)
 assert nfall==50840
 local=hashlib.sha256()
 for col in (('I | Flower cages from Bark and Wood' if S.get('throat_revision') else 'C | Pedicel and flower templates'),'D | Serrate blades with petiole','09 | Shared crown and wind controls'):
  for o in sorted(D.collections[col].objects,key=lambda w:w.name):
   ks=o.data.shape_keys
   for key in ks.key_blocks:
    local.update(key.name.encode()+b'\0')
    v=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',v);local.update(v.tobytes())
   for fc in ks.animation_data.action.fcurves:
    v=np.empty(len(fc.keyframe_points)*2,'f');fc.keyframe_points.foreach_get('co',v);local.update(v.tobytes())
 return dict(objects=count,keys=n,positions=pts,shape_action_station_sha256=axis,petal_leaf_and_lattice=local.hexdigest(),autumn_socket_sha256=rest.hexdigest(),autumn_reference_slots=nfall)
def leaves(cage):
 pool=bpy.data.collections[('H | Source blades from Two Summers' if cage else 'D | Serrate blades with petiole')].objects
 assert len(pool)==22
 sign=hashlib.sha256();n=0
 for o in sorted(pool,key=lambda o:o.name):
  data=o.data
  for k in data.shape_keys.key_blocks:
   a=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',a);sign.update(a.tobytes());n+=len(k.data)
  for q in data.shape_keys.animation_data.action.fcurves:
   a=np.empty(len(q.keyframe_points)*2,'f');q.keyframe_points.foreach_get('co',a);sign.update(a.tobytes())
  p=np.empty(len(data.loops),'i');data.loops.foreach_get('vertex_index',p);sign.update(p.tobytes())
  idx=np.empty(len(data.polygons),'i');data.polygons.foreach_get('material_index',idx);sign.update(idx.tobytes())
 return dict(source_blades=len(pool),keyed_positions=n,leaf_control_sha256=sign.hexdigest())
def seams():
 p=bpy.data.objects['Bole | living branch collars'];ks=p.data.shape_keys;sig=hashlib.sha256()
 sig.update(p['seat_history'].encode())
 for name in ('cut_origin','cut_axis','cut_chart'):
  a=p.data.attributes[name];kind=name=='cut_origin'
  v=np.empty(len(a.data)*(1 if kind else 3),'i'if kind else 'f')
  a.data.foreach_get('value'if kind else'vector',v);sig.update(v.tobytes())
 for key in ks.key_blocks:
  a=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',a);sig.update(a.tobytes())
 for fc in ks.animation_data.action.fcurves:
  x=np.empty(len(fc.keyframe_points)*2,'f');fc.keyframe_points.foreach_get('co',x);sig.update(x.tobytes())
 for face in p.data.polygons:sig.update(np.asarray(face.vertices,'i').tobytes())
 return dict(total_keys=len(ks.key_blocks),positions=len(p.data.vertices)*len(ks.key_blocks),seat_mesh_sha256=sig.hexdigest())
def flowers():
 pool=bpy.data.collections['C | Pedicel and flower templates'].objects
 assert len(pool)==21
 sign=hashlib.sha256();n=0;heads=0
 for o in sorted(pool,key=lambda o:o.name):
  data=o.data;sign.update(o['floret_map'].encode())
  heads+=len(json.loads(o['floret_map']))
  for k in data.shape_keys.key_blocks:
   a=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',a);assert np.isfinite(a).all();sign.update(a.tobytes());n+=len(k.data)
  for q in data.shape_keys.animation_data.action.fcurves:
   a=np.empty(len(q.keyframe_points)*2,'f');q.keyframe_points.foreach_get('co',a);sign.update(a.tobytes())
  for seq,key,kind,d in [(data.loops,'vertex_index','i',1),(data.polygons,'material_index','i',1),(data.attributes['floral_zone'].data,'value','i',1),(data.attributes['Blade and petal chart'].data,'vector','f',3),(data.attributes['crease_edge'].data,'value','f',1)]:
   p=np.empty(len(seq)*d,kind);seq.foreach_get(key,p);sign.update(p.tobytes())
 assert heads==62
 return dict(templates=len(pool),heads=heads,keyed_positions=n,flower_surface_sha256=sign.hexdigest())
def winter():
 d=bpy.data; wood=d.objects['Renewal | wood retained over winter']; assert wood.modifiers[0].name=='Cambium | bud necks'
 sig=hashlib.sha256();keys=0;points=0
 pool=sorted(d.collections['J | Dormant scales and first folds'].objects,key=lambda x:x.name)
 for o in pool:
  ks=o.data.shape_keys;assert len(ks.key_blocks)==5 and len(o.data.vertices)==6036
  for k in ks.key_blocks:
   keys+=1;a=np.empty(3*len(k.data),'f');k.data.foreach_get('co',a);assert np.isfinite(a).all();points+=len(k.data)
   sig.update(a.tobytes())
  for fc in ks.animation_data.action.fcurves:
   controls=np.empty(len(fc.keyframe_points)*2,'f');fc.keyframe_points.foreach_get('co',controls);sig.update(controls.tobytes())
  for collection,name,n,dtype in [(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'material_index',1,'i'),(o.data.attributes['fold_map'].data,'vector',3,'f')]:
   a=np.empty(len(collection)*n,dtype);collection.foreach_get(name,a);sig.update(a.tobytes())
 assert keys==40 and points==241440
 for obj,fields in [(wood,['scale_seat','growth_window','young_skin','petiole_scar','year_end','older_segment','apex_clock','apex_axis_0','apex_axis_1']),*[(d.objects['Renewal | resting tips '+str(i)],['scale_family','budbreak']) for i in (1,2)]]:
  for name in fields:
   attr=obj.data.attributes[name];vec=attr.data_type=='FLOAT_VECTOR';a=np.empty(len(attr.data)*(3 if vec else 1),'i' if attr.data_type=='INT' else 'f')
   attr.data.foreach_get('vector' if vec else 'value',a);assert np.isfinite(a).all()
   sig.update(a.tobytes())
 tip=d.objects[bpy.context.scene['emerging_fold']]
 assert len(tip.data.vertices)==1620
 for seq,attr,dim,kind in ((tip.data.vertices,'co',3,'f'),(tip.data.loops,'vertex_index',1,'i'),(tip.data.polygons,'material_index',1,'i')):
  y=np.empty(dim*len(seq),kind);seq.foreach_get(attr,y);sig.update(y.tobytes())
 return dict(advancing_tip_positions=len(tip.data.vertices),keys=keys,positions=points,new_control_sha256=sig.hexdigest(),map=json.loads(wood['winter_skin']))
snapshot=winter()
bloom=flowers()
kept=leaves(True);detail=leaves(False);seated=seams()
assert bpy.context.scene['previous_hash']==hashes[old.name]
m=layout();current=tree();orig=tree(True)
assert bpy.context.scene['verge_geometry_binding']==m['ground_mesh_and_placement_sha256']
assert not any(item.library_weak_reference for group in [bpy.data.collections,bpy.data.materials,bpy.data.meshes]for item in group)
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
assert flowers()==bloom and seams()==seated and layout()==m and leaves(False)==detail and leaves(True)==kept and tree()==current
assert tree(True)==orig
bpy.ops.wm.open_mainfile(filepath=str(studio),load_ui=False,use_scripts=False)
assert winter()==snapshot and bloom==flowers() and current==tree() and orig==tree(True) and leaves(True)==kept and leaves(False)==detail and seams()==seated
assert hashes=={p.name:sha(p)for p in [new,old,studio]}
out.write_text(json.dumps(dict(sha256=hashes,winter_controls=snapshot,unchanged_layout=m,shared_geometry=current,retained_leaf_controls=kept,retained_geometry=orig,collars=seated,working_blades=detail,working_flowers=bloom,scope='Studio and portrait share petal, leaf, lattice, wood and organ shape-key positions, key-time tracks and principal organ attributes. Inherited wood and station positions, their time curves and attributes also match the original A Flower Opens profile. Ground topology, material assignments, placement, camera and label count match the former portrait. This is static portrait composition, not a mobile runtime.'),indent=2))
print('PASS portrait',m,current)
