"""Rhodo V2.3 frame 365 only, temporary native instancing of identical corollas.

Do NOT save a scene. No geometry bake, color change, simplification, culling,
material rewrite or per-site developmental quantization. One native original
mesh+unmodified Geometry Nodes group per actual exact evaluated fraction;
one real collection instance at every original flower seat. This preserves
Generated texture coordinates through the actual same original mesh and
modifier, rather than baking them into a new mesh with altered ORCO.
No direct execution; root's distinct, exact supervised scout only.
"""
import hashlib,json,struct,collections
from array import array
import bpy
from mathutils import Matrix

SOURCE='73bc30f363a4efe5cd6734b6175c37d7a0c52933607c2ea83744e2ebbc1dacd0'
GROUP='V2 living petal surface | folded to open'
VIS=('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow')
def bits(f):return struct.pack('<f',float(f))
def mat_values(m):return tuple(float(x) for r in m for x in r)
def mats(o):return tuple((q.material.name if q.material else None,q.link) for q in o.material_slots)
def digest_array(h,coll,prop,code,width=1):
 vals=array(code,[0])*(len(coll)*width);coll.foreach_get(prop,vals);h.update(vals.tobytes())

def mesh_witness(m):
 # Same native evaluated mesh, no destructive to_mesh/apply operation. Geometry
 # fingerprint includes local vertex floats, edges, every polygon's loops and
 # material/smoothing, and the source's morph attribute where evaluation exposes
 # it. Normals are determined by exact geometry and original smooth faces; no
 # custom normals or UVs occur in this authored source.
 assert isinstance(m,bpy.types.Mesh) and not m.has_custom_normals and len(m.uv_layers)==0
 h=hashlib.sha256()
 table=(len(m.vertices),len(m.edges),len(m.loops),len(m.polygons))
 h.update(struct.pack('<4I',*table))
 digest_array(h,m.vertices,'co','f',3)
 digest_array(h,m.edges,'vertices','i',2)
 digest_array(h,m.loops,'vertex_index','i')
 digest_array(h,m.loops,'edge_index','i')
 for n in ('loop_start','loop_total','material_index'):digest_array(h,m.polygons,n,'i')
 h.update(bytes(int(q.use_smooth) for q in m.polygons))
 materials=tuple(x.name if x else None for x in m.materials)
 attrs=sorted((x.name,x.data_type,x.domain) for x in m.attributes)
 h.update(json.dumps((materials,attrs),ensure_ascii=True,separators=(',',':')).encode())
 ca=m.attributes.get('closed_bud_position')
 if ca:
  assert ca.data_type=='FLOAT_VECTOR' and ca.domain=='POINT' and len(ca.data)==table[0]
  digest_array(h,ca.data,'vector','f',3)
 return dict(sha256=h.hexdigest(),vertices=table[0],edges=table[1],loops=table[2],faces=table[3])

def validate_group(group):
 # Exact formula closed + (open - closed) * supplied native fraction, only
 # original named POINT attribute and Position; no Object Info/time/random
 # dependency or per-object field input. All nine links are checked.
 assert group.name==GROUP and len(group.nodes)==8 and len(group.links)==9
 nodes=list(group.nodes)
 def single(t,op=None):
  q=[n for n in nodes if n.bl_idname==t and (op is None or n.operation==op)]
  assert len(q)==1;return q[0]
 i=single('NodeGroupInput');o=single('NodeGroupOutput');p=single('GeometryNodeInputPosition')
 c=single('GeometryNodeInputNamedAttribute');assert c.data_type=='FLOAT_VECTOR' and c.inputs['Name'].default_value=='closed_bud_position'
 d=single('ShaderNodeVectorMath','SUBTRACT');s=single('ShaderNodeVectorMath','SCALE')
 a=single('ShaderNodeVectorMath','ADD');sp=single('GeometryNodeSetPosition')
 expected=[(p.outputs['Position'],d.inputs[0]),(c.outputs['Attribute'],d.inputs[1]),
  (d.outputs[0],s.inputs[0]),(i.outputs['Open fraction'],s.inputs['Scale']),
  (c.outputs['Attribute'],a.inputs[0]),(s.outputs[0],a.inputs[1]),
  (i.outputs['Geometry'],sp.inputs['Geometry']),(a.outputs[0],sp.inputs['Position']),
  (sp.outputs['Geometry'],o.inputs['Geometry'])]
 assert {(x.as_pointer(),y.as_pointer()) for x,y in expected}=={(l.from_socket.as_pointer(),l.to_socket.as_pointer()) for l in group.links}
 assert sp.inputs['Selection'].default_value is True and tuple(sp.inputs['Offset'].default_value)==(0.,0.,0.)

def shared_corollas(scene,stored,source_sha):
 assert source_sha==SOURCE and scene.frame_current==365 and scene['taxon']=='Rhododendron arboreum Sm.'
 assert not scene.render.use_motion_blur and len(stored['sites'])==4618
 before_obj={o.name:bool(o.hide_render) for o in scene.objects}
 originals=sorted((o for o in scene.objects if o.name.startswith('Open flower ')),key=lambda o:o.name)
 assert len(originals)==524
 dg=bpy.context.evaluated_depsgraph_get()
 groups={};snapshots=[];blueprints={}
 group=bpy.data.node_groups[GROUP];validate_group(group)
 group_signatures={}
 for obj in originals:
  ev=obj.evaluated_get(dg);i=int(obj.name.split()[-1]);site=stored['sites'][i];assert site['flower']
  source=obj.data;assert source.name=='rhododendron-arboreum | flower anatomy %d'%site['variant']
  assert len(obj.modifiers)==len(ev.modifiers)==1 and obj.type==ev.type=='MESH'
  assert obj.parent and obj.parent.name.startswith('Shoot seat %04d |'%i) and obj.parent_type=='OBJECT' and not obj.children and not obj.constraints
  assert not obj.hide_viewport and not obj.hide_get() and not obj.is_holdout and not obj.is_shadow_catcher
  assert all(bool(getattr(obj,n)) for n in VIS) and all(q.link=='DATA' for q in obj.material_slots)
  assert not obj.data.shape_keys and obj.data.animation_data is None
  assert obj.instance_type=='NONE' and len(obj.users_collection)==1
  assert tuple(obj.delta_location)==(0.,0.,0.) and tuple(obj.delta_scale)==(1.,1.,1.)
  assert tuple(obj.delta_rotation_euler)==(0.,0.,0.) and tuple(obj.delta_rotation_quaternion)==(1.,0.,0.,0.)
  assert obj.rotation_mode=='XYZ'
  # No material depends on Object Info, instance random/index or external
  # object coordinates. All original slots retained. Object/Generated remain
  # the same native evaluated prototype and exact original world matrix.
  for ma in source.materials:
   if ma is None:continue
   assert ma.use_nodes and not any(n.bl_idname in ('ShaderNodeObjectInfo','ShaderNodeParticleInfo','ShaderNodeInstancer','ShaderNodeGroup') for n in ma.node_tree.nodes)
   assert not any(n.bl_idname=='ShaderNodeTexCoord' and (n.object is not None or n.from_instancer) for n in ma.node_tree.nodes)
  mod=obj.modifiers['Botanical petal unfold'];em=ev.modifiers['Botanical petal unfold'];sock=obj['corolla_open_socket']
  assert mod.type==em.type=='NODES' and mod.node_group==group and mod.show_viewport and mod.show_render and sock==ev['corolla_open_socket']
  assert not bool(mod.get(sock+'_use_attribute',False)) and not bool(em.get(sock+'_use_attribute',False))
  frac=float(em[sock]);packed=bits(frac);assert 0.<=frac<=1.000001
  key=(source.name,packed.hex())
  assert ev.hide_render==obj.hide_render and mats(ev)==mats(obj)
  assert tuple(ev.location)==tuple(obj.location) and tuple(ev.rotation_euler)==tuple(obj.rotation_euler) and tuple(ev.scale)==tuple(obj.scale)
  assert mat_values(ev.matrix_world)==mat_values(obj.matrix_world)
  # Compare actual native evaluated geometry of every visible original, and
  # one reference for each exact hidden group. The closed/hidden members share
  # exactly this same context-independent verified field and original mesh.
  if key not in group_signatures or not ev.hide_render:
   sig=mesh_witness(ev.data)
   if key in group_signatures:assert sig==group_signatures[key],('same exact native group differs',key)
   else:group_signatures[key]=sig
  if key not in groups:
   groups[key]=[];blueprints[key]=(source,sock,frac)
  q=dict(name=obj.name,key=key,source=source.name,hide=bool(ev.hide_render),world=mat_values(ev.matrix_world),parent=ev.parent.original.name,col=obj.users_collection[0].name,location=tuple(ev.location),euler=tuple(ev.rotation_euler),scale=tuple(ev.scale),inverse=ev.matrix_parent_inverse.copy(),slots=mats(ev))
  groups[key].append(q);snapshots.append(q)
 assert len({k[0] for k in groups})==8 and len(snapshots)==524 and len({q['name'] for q in snapshots})==524
 visible=sum(not q['hide'] for q in snapshots);visible_groups=sum(any(not q['hide'] for q in gg) for gg in groups.values())
 assert visible==186,('actual visible f365 instances differ from exact clock',visible)
 # Source census 90 total and 82 visible exact groups. Actual Blender float
 # evaluation is authoritative; allow only genuine exact bit groups and
 # require substantial reduction, never quantize to force that reduction.
 assert len(groups)<=120 and visible_groups<visible*.66,('insufficient exact instancing benefit',len(groups),visible_groups)
 # Prototypes are linked ONLY into unlinked private collections; each one
 # carries the identical original mesh and identical real modifier/socket.
 # No new scene geometry beyond the original 524 instanced corollas.
 proto_by_key={};proto_names={}
 for n,key in enumerate(sorted(groups)):
  source,sock,frac=blueprints[key]
  col=bpy.data.collections.new('V23 f365 shared actual corolla %03d'%n)
  assert tuple(col.instance_offset)==(0.,0.,0.)
  proto=bpy.data.objects.new('V23 f365 native corolla prototype %03d'%n,source)
  col.objects.link(proto);assert proto.parent is None and mat_values(proto.matrix_basis)==mat_values(Matrix.Identity(4)) and not proto.hide_render
  m=proto.modifiers.new('Botanical petal unfold','NODES');m.node_group=group;m[sock]=frac
  assert bits(m[sock]).hex()==key[1] and proto.data==source and mats(proto)==groups[key][0]['slots']
  assert len(col.objects)==1 and len(col.children)==0
  proto_by_key[key]=col;proto_names[proto.name]=key
 # Rebuild only the 524 flower object representations, in TEMPORARY in-memory
 # scene. The source .blend and all original mesh prototypes/keys on disk stay
 # untouched. Same site/object name, original parent and local pose, render
 # flag and all geometry by instancing. No other object's model is changed.
 for obj in originals:bpy.data.objects.remove(obj,do_unlink=True)
 del originals
 for q in snapshots:
  empty=bpy.data.objects.new(q['name'],None);assert empty.name==q['name']
  empty.instance_type='COLLECTION';empty.instance_collection=proto_by_key[q['key']]
  empty.parent=scene.objects[q['parent']];empty.matrix_parent_inverse=q['inverse']
  empty.rotation_mode='XYZ';empty.location=q['location'];empty.rotation_euler=q['euler'];empty.scale=q['scale'];empty.hide_render=q['hide'];empty.hide_viewport=False
  bpy.data.collections[q['col']].objects.link(empty)
 # One dependency update after the batch. Every original source name/flag
 # exists, and every actual DAG instance is checked against the exact prior
 # source-local mesh and world transform. No fake flower-free root shot.
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 assert scene.frame_current==365 and set(o.name for o in scene.objects)==set(before_obj) and all(scene.objects[n].hide_render==v for n,v in before_obj.items())
 lookup={q['name']:q for q in snapshots};observed={};post={}
 for inst in dg.object_instances:
  if not inst.is_instance:continue
  ob=inst.object;original=ob.original.name
  if original not in proto_names:continue
  k=proto_names[original];assert inst.parent and inst.parent.original.name in lookup
  nm=inst.parent.original.name;q=lookup[nm]
  assert nm not in observed and k==q['key'] and mat_values(inst.matrix_world)==q['world']
  # The original local object frame and prototype field are kept, so native
  # Generated & Object coordinate sources and all actual topology survive.
  assert ob.type=='MESH' and mats(ob)==q['slots']
  if k not in post:
   post[k]=mesh_witness(ob.data);assert post[k]==group_signatures[k],('actual instanced corolla geometry differs',k)
  observed[nm]=k
 assert set(observed)==set(lookup) and set(post)==set(groups),('some real corolla geometry instance absent',len(observed),len(post))
 assert all(scene.objects[n].hide_render==lookup[n]['hide'] for n in observed)
 counts=[dict(source_mesh=k[0],actual_fraction_float32_hex=k[1],instances=len(v),visible_instances=sum(not q['hide'] for q in v),geometry=post[k]) for k,v in sorted(groups.items())]
 proof=dict(method='Exact original native mesh+unchanged Geometry Nodes field, one unlinked collection per actual fraction bit group; native collection instance at every original world transform',source_frame=365,original_native_corolla_objects=524,original_visible_corollas=visible,original_hidden_corollas=524-visible,exact_native_corolla_groups=len(groups),exact_visible_native_corolla_groups=visible_groups,verified_actual_collection_instances=len(observed),exact_native_geometries_verified=len(post),exact_world_matrices=True,original_visibility_unchanged=True,source_geometry_and_modifier_inputs_unchanged=True,original_material_slots_and_coordinate_sources_unchanged=True,no_vertex_reduction=True,no_culling=True,no_scene_save=True,group_fingerprints_sha256=hashlib.sha256(json.dumps(counts,sort_keys=True,separators=(',',':')).encode()).hexdigest(),groups=counts)
 print('EXACT_LINKED_COROLLA_GEOMETRY '+json.dumps({k:v for k,v in proof.items() if k!='groups'},separators=(',',':')),flush=True)
 return proof
