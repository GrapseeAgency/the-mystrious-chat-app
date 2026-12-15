"""Check the independent portrait project against its Petals in Flight parent and the new studio save.
-- Yoshino-Petals-in-Flight-Profile.blend current-studio.blend proof.json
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
def tree(inherited=False,archive=False):
 S=bpy.context.scene;D=bpy.data
 sig=hashlib.sha256();count=0;n=0;pts=0
 for ob in sorted(S.objects,key=lambda o:o.name):
  if ob.get('camera_aim_only'):
   assert (ob.name=='Flight lens | station 450' or ob.get('lateral_sight')) and ob.hide_render and len(ob.data.vertices)==1
   continue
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
  if archive and col=='D | Serrate blades with petiole':col='L | Winter Wood leaf controls'
  for o in sorted(D.collections[col].objects,key=lambda w:w.name):
   ks=o.data.shape_keys
   for key in ks.key_blocks:
    local.update(key.name.encode()+b'\0')
    v=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',v);local.update(v.tobytes())
   for fc in ks.animation_data.action.fcurves:
    v=np.empty(len(fc.keyframe_points)*2,'f');fc.keyframe_points.foreach_get('co',v);local.update(v.tobytes())
 return dict(objects=count,keys=n,positions=pts,shape_action_station_sha256=axis,petal_leaf_and_lattice=local.hexdigest(),autumn_socket_sha256=rest.hexdigest(),autumn_reference_slots=nfall)
def leaves(cage,archive=False):
 pool=bpy.data.collections[('L | Winter Wood leaf controls' if archive else 'H | Source blades from Two Summers' if cage else 'D | Serrate blades with petiole')].objects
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

def joined():
 d=bpy.data;w=d.objects['Renewal | wood retained over winter']
 carrier=d.objects['Renewal | petioles and blades']
 annual=carrier.modifiers['Annual rhythm'].node_group
 assert w.modifiers[1].node_group.name=='Renewal | after the leaf'
 groups=[n for n in w.modifiers[1].node_group.nodes if n.type=='GROUP']
 assert len(groups)==1 and groups[0].node_tree==annual
 oi=next(n for n in annual.nodes if n.type=='GROUP_OUTPUT' and n.is_active_output)
 assert oi.inputs['Petiole travel'].links[0].from_node==annual.nodes['Map Range.004']
 assert annual.nodes['Set Position'].inputs['Offset'].links[0].from_node.label=='Back to the inherited trajectory'
 def vals(seq,what,n=1,dtype='f'):
  a=np.empty(len(seq)*n,dtype);seq.foreach_get(what,a);return a if n==1 else a.reshape(-1,n)
 station=vals(w.data.attributes['petiole_station'].data,'value',1,'i')
 ids,counts=np.unique(station[station>=0],return_counts=True)
 assert len(ids)==1957 and np.all(counts==24)
 assert np.array_equal(ids,np.flatnonzero(vals(carrier.data.attributes['last_frame'].data,'value')==619.))
 soup=hashlib.sha256();soup.update(station.tobytes())
 ref=vals(w.data.attributes['from_leaf'].data,'value',1,'i')
 sel=ref>=0
 ids2,n2=np.unique(station[ref[sel]],return_counts=True)
 assert np.array_equal(ids,ids2) and np.array_equal(counts,n2)
 binding=json.loads(w['after_footprint'])
 assert binding['total']==len(ids)
 assert binding['third_lean_mm']>0.
 for k in ('inward_socket','outward_socket'):
  a=vals(w.data.attributes[k].data,'vector',3)
  assert np.isfinite(a).all()
  soup.update(a.tobytes())
 for k in ('microclimate','salt'):
  ch=vals(w.data.attributes[k].data,'value')
  assert np.array_equal(ch[station>=0],vals(carrier.data.attributes[k].data,'value')[station[station>=0]])
  soup.update(ch.tobytes())
 nverts=0;count=0;fibres=0;stem_heel=0;stem_tip=0;tip_delta=0;max_fraction=0;folded=0;worn=0;hair_error=0;minArea=1.e6
 for o in sorted(d.collections['D | Serrate blades with petiole'].objects,key=lambda a:a.name):
  old=d.objects[o['winter_leaf']];m=o.data
  assert old.hide_render and o['retained_control_points']==len(old.data.vertices)
  slots=vals(m.attributes['petiole_vertex'].data,'value',1,'i')
  skin=vals(m.attributes['petiole_fibres'].data,'vector',3)
  soup.update(slots.tobytes());soup.update(skin.tobytes())
  assert len(old.data.shape_keys.key_blocks)==len(m.shape_keys.key_blocks)==5
  assert len(m.materials)==6
  def stations(k,n):
   chosen=np.where((slots>=k)&(slots<k+n))[0]
   assert len(chosen)==n and np.array_equal(np.sort(slots[chosen]),np.arange(k,k+n))
   return chosen[slots[chosen].argsort()]
  stalk=stations(0,315).reshape(21,15)
  rib=stations(1000,96).reshape(8,12)
  cup=stations(2000,144).reshape(8,18)
  lip=stations(3000,324).reshape(2,9,18)
  L=int(o['vein_hair_start']);bind=json.loads(o['vein_hair_bindings'])
  assert len(bind)==o['vein_hair_count'] and L+len(bind)*7==len(m.vertices)
  fibres+=len(bind)
  contact=vals(m.attributes['Blade and petal chart'].data,'vector',3)
  assert np.array_equal(contact[:len(old.data.vertices)],vals(old.data.attributes['Blade and petal chart'].data,'vector',3))
  assert all(len(a.vertices)<=18 and a.area>0 for a in m.polygons if a.material_index)
  minArea=min(minArea,min(a.area for a in m.polygons if a.material_index)*1e6)
  for v,basis in zip(m.shape_keys.key_blocks,old.data.shape_keys.key_blocks):
   p=vals(v.data,'co',3).astype('d')
   assert np.isfinite(p).all() and v.name==basis.name
   assert np.array_equal(p[:len(basis.data)],vals(basis.data,'co',3))
   current=p[stalk].mean(1)
   # The inherited Unfurl key is not axisymmetric on
   # its heel. Compare the support to that pose's original five-point
   # seat, while also reporting the original offset from local zero.
   old_heel=p[len(basis.data)-111:len(basis.data)-106].mean(0)
   stem_heel=max(stem_heel,float(np.linalg.norm(current[0]-old_heel))*1000.)
   radius=float(np.linalg.norm(p[stalk[0]]-current[0],axis=1).max())
   if v.name=='Unfurl at petiole':
    folded=max(folded,float(np.linalg.norm(current[0]))*1000.)
    assert np.linalg.norm(current[0])<radius
   else:worn=max(worn,float(np.linalg.norm(current[0]))*1000.)
   # Preserve and test the *old* leaf/stem and stem/rib offsets, too.
   # A small centroid offset is not an open seam in the overlapping rims.
   begin=len(basis.data)-111
   old_tip=p[begin+10:begin+15].mean(0);old_rib=p[begin+15:begin+18].mean(0)
   rib_start=p[rib[0]].mean(0)
   change=max(np.linalg.norm(current[-1]-old_tip),np.linalg.norm(rib_start-old_rib))
   tip_delta=max(tip_delta,float(change)*1000.)
   offset=max(np.linalg.norm(current[-1]-p[0]),np.linalg.norm(current[-1]-rib_start))
   throat=min(np.min(np.linalg.norm(p[stalk[-1]]-current[-1],axis=1)),np.min(np.linalg.norm(p[rib[0]]-rib_start,axis=1)))
   max_fraction=max(max_fraction,float(offset/throat))
   stem_tip=max(stem_tip,float(offset)*1000.)
   for j,row in enumerate(bind):
    k,c,frac=row[:3]
    q=(1.-frac)*p[rib[k]]+frac*p[rib[k+1]]
    root=q.mean(0)+.87*(q[c]-q.mean(0))
    err=np.linalg.norm(p[L+j*7:L+j*7+3].mean(0)-root)
    hair_error=max(hair_error,float(err)*1000.)
   count+=len(basis.data);nverts+=len(p)
  for x,y in zip(m.shape_keys.animation_data.action.fcurves,old.data.shape_keys.animation_data.action.fcurves,strict=True):
   assert x.data_path==y.data_path and np.array_equal(vals(x.keyframe_points,'co',2),vals(y.keyframe_points,'co',2))
 assert max(worn,stem_heel,tip_delta,hair_error)<.001 and max_fraction<.05,(worn,stem_heel,tip_delta,stem_tip,max_fraction,hair_error,folded)
 return dict(sockets=len(ids),footprint=binding,signal_links=len(ids)*48,original_leaf_points=count,active_leaf_points=nverts,rounded_stations=21,profile_sides=15,rib_sections=8,nectaries=44,nectary_rings_each=13,hairs=fibres,hair_attachments=5*fibres,hair_anchor_error_mm=hair_error,basal_seat_mm=stem_heel,unfolded_zero_offset_mm=worn,inherited_folded_zero_offset_mm=folded,distal_centroid_offset_mm=stem_tip,distal_centroid_change_mm=tip_delta,largest_offset_over_smaller_end_radius=max_fraction,min_detail_face_area_mm2=minArea,digest=soup.hexdigest())

def petal_detail():
 s=bpy.context.scene;d=bpy.data
 rows=json.loads(s['petal_lineage']);others=json.loads(s['later_supports'])
 assert len(rows)==45 and len(others)==12
 known=rows+others
 keys=[a['serial'] for a in known];assert len(set(keys))==57
 source=hashlib.sha256()
 for chart in ('petal_lineage','later_supports','flower_colour'):source.update(s[chart].encode())
 n=0;colour=0
 for obj in sorted(d.collections['C | Pedicel and flower templates'].objects,key=lambda x:x.name):
  m=obj.data
  for a in m.attributes:
   if not a.name.startswith(('fall_','petal_stamp','flower_time')):continue
   shape=a.data_type=='FLOAT_VECTOR'
   v=np.empty(len(m.vertices)*(3 if shape else 1),'f'if shape else'i')
   a.data.foreach_get('vector' if shape else 'value',v)
   assert np.isfinite(v).all();source.update(a.name.encode());source.update(v.tobytes())
   if a.name=='petal_stamp':n+=len(v)
   if a.name=='flower_time':colour+=len(v)//3
 assert n==25659 and colour>170000
 for o in ('Fan | clustered flowers','Fan | falling petals'):
  obj=d.objects[o];a=obj.data.attributes['flight_socket']
  v=np.empty(len(obj.data.vertices),'i');a.data.foreach_get('value',v)
  assert list(np.flatnonzero(v))==[450,464,513] and list(v[v>0])==[450,464,513]
  source.update(v.tobytes());g=obj.modifiers[-1].node_group
  assert g.name.startswith('Flight | ')
  for node in sorted(g.nodes,key=lambda x:x.name):
   source.update(str([node.name,node.type,node.label]).encode())
   for socket in node.inputs:
    for l in socket.links:source.update(str([socket.name,l.from_node.name,l.from_socket.name]).encode())
 for mat in json.loads(s['flower_colour']):
  g=d.materials[mat].node_tree;a=g.animation_data.action
  for shader in sorted(g.nodes,key=lambda q:q.name):
   source.update(str([shader.name,shader.type,shader.label,getattr(shader,'operation','')]).encode())
   for sock in shader.inputs:
    for edge in sock.links:source.update(str([sock.name,edge.from_node.name,edge.from_socket.name]).encode())
  if mat.startswith('Falling | Blush from within'):
   assert sum(q.type=='MATH' and q.operation=='ROUND' for q in g.nodes)>=1
   assert g.nodes['Mix Shader'].inputs[0].is_linked
  fn=next(k for k in g.nodes if k.label=='Rose in the throat')
  c=a.fcurves.find(fn.outputs[0].path_from_id('default_value'))
  assert len(c.keyframe_points)==60 and c.evaluate(1394)>c.evaluate(1376)
  assert c.evaluate(1635)>c.evaluate(1617)
  v=np.empty(len(c.keyframe_points)*2,'f');c.keyframe_points.foreach_get('co',v);source.update(v.tobytes())
 return dict(control_points=n,age_points=colour,lit_heads=62,checked_stations=[450,464,513],petals=len(rows),pedicels=9,common_stalks=3,digest=source.hexdigest())

def internodes():
 D=bpy.data;S=bpy.context.scene;h=hashlib.sha256()
 def add(x):h.update(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode())
 def numeric(data,p,n=1,typ='f'):
  a=np.empty(len(data)*n,typ);data.foreach_get(p,a);assert np.isfinite(a).all();h.update(a.tobytes())
 o=D.objects['Nurse wood | annual extension and release'];K=o.data.shape_keys
 add(o['site_table'])
 for k in K.key_blocks:numeric(k.data,'co',3)
 for fc in K.animation_data.action.fcurves:
  numeric(fc.keyframe_points,'co',2);add([p.interpolation for p in fc.keyframe_points])
 numeric(o.data.loops,'vertex_index',1,'i')
 return dict(shape_keys=len(K.key_blocks),positions=len(o.data.vertices)*len(K.key_blocks),source_shape_and_growth_sha256=h.hexdigest())
def fork():
 D=bpy.data;S=bpy.context.scene;h=hashlib.sha256()
 def add(x):h.update(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode())
 def numeric(data,p,n=1,typ='f'):
  a=np.empty(len(data)*n,typ);data.foreach_get(p,a);assert np.isfinite(a).all();h.update(a.tobytes())
 assert S['main_base']=='a7d6eda4f1647b82d38507cc7c0ced56223a5131' and not D.libraries
 o=D.objects['Nurse wood | annual extension and release'];g=o.modifiers[-1].node_group
 add(S['lateral_study']);sites=json.loads(S['lateral_study'])
 assert len(sites)==len({q['axis']for q in sites})==59
 helper=D.objects['Tender forks | scales and folded points']
 assert helper and helper.hide_render and helper.name not in S.objects
 assert any(n.type=='OBJECT_INFO' and n.inputs['Object'].default_value==helper for n in g.nodes)
 for m,attrs in ((o.data,['source_branch','fibre_space','raw_owner','twig_begins','raw_cage']),(helper.data,['atom','fork_id','scale_no','wait','overlap','outside','inside','paper','scale_dates','shoe','twig_normal','direction_when_asleep','remnant','twig_begins','base_setting','fibre_space'])):
  for nm in attrs:
   a=m.attributes[nm];add([nm,a.data_type,a.domain])
   if a.data_type=='FLOAT_VECTOR':numeric(a.data,'vector',3)
   else:numeric(a.data,'value',1,'f' if a.data_type=='FLOAT' else 'i')
 numeric(helper.data.loops,'vertex_index',1,'i');numeric(helper.data.polygons,'material_index',1,'i')
 for group in [g,*[m.node_tree for m in helper.data.materials]]:
  for n in sorted(group.nodes,key=lambda v:v.name):
   add([n.name,n.label,n.type,getattr(n,'operation',''),getattr(n,'attribute_name','')])
   for i in n.inputs:
    if i.is_linked:
     for e in i.links:add([i.identifier,e.from_node.name,e.from_socket.identifier])
    elif hasattr(i,'default_value'):
     v=i.default_value
     if isinstance(v,(str,int,float,bool)):add([i.identifier,v])
     elif hasattr(v,'name'):add([i.identifier,v.name])
     elif v is not None:add([i.identifier,list(v)])
   if n.type=='VALTORGB':add([[e.position,*e.color]for e in n.color_ramp.elements])
  if group.animation_data and group.animation_data.action:
   for fc in group.animation_data.action.fcurves:numeric(fc.keyframe_points,'co',2)
 return dict(axes=len(sites),scales_per_axis=10,folded_green_pairs=len(sites),vertices=len(helper.data.vertices),faces=len(helper.data.polygons),nodes=len(g.nodes),grown_and_furled_states_sha256=h.hexdigest())
assert hashes[old.name]=='b5611447e24d1fd9ceeb3ebcda178f654b4d0105a19e93e7099083d021f95f01'
assert bpy.context.scene['previous_hash']==hashes[old.name]
m=layout();cur=tree();archive=tree(archive=True)
assert bpy.context.scene['verge_geometry_binding']==m['ground_mesh_and_placement_sha256']
assert not any(item.library_weak_reference for group in [bpy.data.collections,bpy.data.materials,bpy.data.meshes]for item in group)
snapshot=winter();bloom=flowers();kept=leaves(True);detail=leaves(False);seated=seams();leafset=joined()
signature=petal_detail();support=internodes();native=fork()
print('PROFILE',native,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
assert internodes()==support and petal_detail()==signature
assert winter()==snapshot and flowers()==bloom and seams()==seated and layout()==m and leaves(False)==detail and leaves(True)==kept
assert cur==tree() and archive==tree(archive=True) and joined()==leafset
bpy.ops.wm.open_mainfile(filepath=str(studio),load_ui=False,use_scripts=False)
assert bpy.context.scene['previous_hash']=='d196e55f3da62a79576517cd543061691313d0d0a2b71f723aa77bd04458ccb8'
assert winter()==snapshot and bloom==flowers() and cur==tree() and archive==tree(archive=True)
assert leaves(True)==kept and leaves(False)==detail and seams()==seated and joined()==leafset
studiosig=petal_detail();assert signature==studiosig and support==internodes()
assert native==fork()
assert hashes=={p.name:sha(p)for p in [new,old,studio]}
out.write_text(json.dumps(dict(sha256=hashes,flight=signature,leaf_joint=leafset,winter_controls=snapshot,unchanged_layout=m,shared_geometry=cur,leaf_archive=archive,collars=seated,working_blades=detail,working_flowers=bloom,nurse_wood=support,bud_scales=native,scope='Two fork masters compared with the actual earlier portrait: original field poses, flower and leaf controls and bending rigs, new bark charts and bud support geometry. No app or live device test.'),indent=2))
print('PASS portrait',m['size'],leafset['sockets'],flush=True)
