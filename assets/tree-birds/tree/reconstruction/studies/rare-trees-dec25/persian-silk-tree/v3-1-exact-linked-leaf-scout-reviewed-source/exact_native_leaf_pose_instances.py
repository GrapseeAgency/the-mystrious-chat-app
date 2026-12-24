"""Exact one-pose native leaf instancing. All actors stay at their original pose; none are hidden or discarded."""
import bpy,hashlib,json,collections
import numpy as np

def jsonbytes(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def sha_bytes(x):return hashlib.sha256(x).hexdigest()
def update(h,k,data):h.update(jsonbytes([k,len(data)]));h.update(data)
def take(seq,prop,kind,n,h,key):
 a=np.empty(len(seq)*n,dtype=kind)
 seq.foreach_get(prop,a)
 if a.dtype.kind=='f':assert np.isfinite(a).all()
 update(h,key,a.tobytes())
def materials(m):return [x.name_full if x is not None else None for x in m.materials]
# Actual V3.1 leaves use constant diffuse/translucent material graphs; no
# coordinate-dependent shader or geometry attribute lookup may enter this adapter.
def material_graph_ok(m):
 assert m is not None and m.use_nodes and m.node_tree is not None
 nodes=m.node_tree.nodes
 permitted={'BSDF_PRINCIPLED','BSDF_TRANSLUCENT','MIX_SHADER','OUTPUT_MATERIAL'}
 assert len(nodes)>=2 and all(n.type in permitted for n in nodes)
 for l in m.node_tree.links:
  assert l.from_node.type in permitted and l.to_node.type in permitted
  assert l.from_socket.type=='SHADER' and l.to_socket.type=='SHADER'
 for n in nodes:
  if n.type=='OUTPUT_MATERIAL':
   assert not n.inputs['Displacement'].is_linked and not n.inputs['Volume'].is_linked
def fingerprint(mesh):
 # All evaluated renderer-facing local geometry, including actual attributes,
 # corner normals, polygon winding, smooth flags, materials and triangulation.
 h=hashlib.sha256()
 update(h,'sizes-materials-normal-domain',jsonbytes([len(mesh.vertices),len(mesh.edges),len(mesh.loops),len(mesh.polygons),materials(mesh),mesh.normals_domain,mesh.has_custom_normals]))
 take(mesh.vertices,'co',np.float32,3,h,'vertex_xyz')
 take(mesh.edges,'vertices',np.int32,2,h,'edge_endpoint_indices')
 take(mesh.loops,'vertex_index',np.int32,1,h,'corner_vertex_indices')
 take(mesh.loops,'edge_index',np.int32,1,h,'corner_edge_indices')
 for k in ('loop_start','loop_total','material_index'):
  take(mesh.polygons,k,np.int32,1,h,'polygon_'+k)
 take(mesh.polygons,'use_smooth',np.bool_,1,h,'polygon_smooth')
 attrs={'FLOAT':('value',np.float32,1),'INT':('value',np.int32,1),'INT8':('value',np.int32,1),'BOOLEAN':('value',np.bool_,1),'FLOAT_VECTOR':('vector',np.float32,3),'FLOAT2':('vector',np.float32,2),'FLOAT_COLOR':('color',np.float32,4),'BYTE_COLOR':('color',np.float32,4),'INT32_2D':('value',np.int32,2)}
 for a in sorted(mesh.attributes,key=lambda x:(x.name,x.domain,x.data_type)):
  assert a.data_type in attrs, ('unreviewed attribute',a.name,a.data_type)
  prop,kind,n=attrs[a.data_type];take(a.data,prop,kind,n,h,'attribute:'+a.name+':'+a.domain+':'+a.data_type)
 assert not mesh.uv_layers and not mesh.color_attributes
 take(mesh.corner_normals,'vector',np.float32,3,h,'corner_normal_xyz')
 mesh.calc_loop_triangles()
 for k,n in [('vertices',3),('loops',3),('polygon_index',1)]:
  take(mesh.loop_triangles,k,np.int32,n,h,'triangle_'+k)
 return h.hexdigest()

def object_state(o,e):
 # Preserve every actual actor and original object identity, including
 # small-but-not-zero scales and all ray visibility attributes.
 mat=[(m.link,m.material.name_full if m.material else None)for m in o.material_slots]
 props=('hide_render','hide_viewport','visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow','is_holdout','is_shadow_catcher')
 return dict(name=o.name_full,matrix_world=[list(row)for row in e.matrix_world],scale=list(e.scale),ray_and_visibility={k:getattr(e,k)for k in props},material_slots=mat,collections=sorted(c.name_full for c in o.users_collection),parent=o.parent.name_full if o.parent else None,instance_type=o.instance_type,action=o.animation_data.action.name_full if o.animation_data and o.animation_data.action else None,color=list(o.color),pass_index=o.pass_index)
def share_exact_leaf_pose(S,A):
 assert S.render.use_motion_blur is False, 'Do not freeze deformation under an open shutter'
 assert S.frame_subframe==0.0
 names=[v['name']for v in A['leaf_anchor_witnesses']]
 assert len(names)==len(set(names))==A['summary']['real_compound_leaf_count']==3081
 name_set=set(names)
 leafs=[bpy.data.objects[n]for n in names]
 bymesh=collections.defaultdict(list)
 for o in leafs:
  assert o.type=='MESH' and o.data.shape_keys is not None and o.data.shape_keys.use_relative
  assert o.data.name_full.startswith('Native twice-divided compound leaf')
  assert not o.modifiers and not o.constraints and not o.parent and o.instance_type=='NONE'
  assert not o.vertex_groups and not o.particle_systems
  assert o.animation_data and o.animation_data.action
  assert not o.animation_data.drivers
  assert all(m.link=='DATA' for m in o.material_slots)
  bymesh[o.data.name_full].append(o)
 assert len(bymesh)==7 and len({o.data.as_pointer()for o in leafs})==7
 for n in bymesh:
  for m in bpy.data.meshes[n].materials:material_graph_ok(m)
 # The seven stock hidden morphology template actors retain their original
 # animated datablocks. No other source user is omitted or modified.
 other_users=[o for o in S.objects if o.type=='MESH' and o.data.name_full in bymesh and o.name not in name_set]
 assert len(other_users)==7
 assert all(o.name.startswith('Leaf morphology template ') and o.hide_render and o.hide_viewport for o in other_users)
 other_names={o.name for o in S.objects}-name_set
 before_objects=set(o.name for o in S.objects)
 g=bpy.context.evaluated_depsgraph_get()
 def unmodified_nonleaf_rows(graph):
  cache={};rows={}
  for name in sorted(other_names):
   o=bpy.data.objects[name];e=o.evaluated_get(graph)
   r=object_state(o,e)
   r['source_data_name']=o.data.name_full if o.data else None
   if o.type=='MESH':
    m=e.data;k=m.as_pointer()
    if k not in cache:
     t=hashlib.sha256()
     update(t,'local_sizes_materials',jsonbytes([len(m.vertices),len(m.edges),len(m.loops),len(m.polygons),materials(m)]))
     take(m.vertices,'co',np.float32,3,t,'local_vertex_xyz')
     cache[k]=t.hexdigest()
    r['actual_local_vertex_fingerprint_sha256']=cache[k]
   rows[name]=r
  return rows
 other_before=unmodified_nonleaf_rows(g)
 before={};src={};digest_cache={};groups={};prototype_candidates={}
 def for_eval(m,cache):
  key=m.as_pointer()
  if key not in cache:cache[key]=fingerprint(m)
  return cache[key]
 for source,objs in sorted(bymesh.items()):
  dig=None
  for o in objs:
   e=o.evaluated_get(g);d=for_eval(e.data,digest_cache)
   if dig is None:dig=d
   assert d==dig, ('evaluated morphologies differ within a source group',source,o.name)
   assert e.type=='MESH'
   before[o.name]=object_state(o,e);src[o.name]=d
  groups[source]=dict(actual_occurrences=len(objs),fingerprint_sha256=dig,source_mesh=source)
  prototype_candidates[source]=objs[0].name
 # Use evaluated native copy, not a reconstructed, decimated, or approximated mesh.
 prototypes={}
 for source,who in sorted(prototype_candidates.items()):
  e=bpy.data.objects[who].evaluated_get(g)
  m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=g)
  assert m is not None and m.shape_keys is None and fingerprint(m)==groups[source]['fingerprint_sha256']
  assert materials(m)==materials(bpy.data.meshes[source])
  prototypes[source]=m
 first_cache_count=len(digest_cache)
 # No actor transform, visibility, material, camera or clock alteration. Only
 # the seven evaluated render copies become immutable linked mesh instancers.
 for source,objs in bymesh.items():
  m=prototypes[source]
  for o in objs:o.data=m
 bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 post={};after_cache={}
 assert before_objects==set(o.name for o in S.objects)
 assert other_names==set(o.name for o in S.objects)-name_set
 other_after=unmodified_nonleaf_rows(g);assert other_before==other_after, 'untouched non-leaf evaluated pose changed'
 assert len({o.data.as_pointer()for o in leafs})==7
 assert all(o.hide_render and o.hide_viewport and o.data.shape_keys is not None for o in other_users)
 for o in leafs:
  assert o.data.shape_keys is None and not o.is_modified(S,'RENDER')
  e=o.evaluated_get(g)
  d=for_eval(e.data,after_cache)
  assert d==src[o.name], ('evaluated mesh changed after linked assignment',o.name)
  row=object_state(o,e)
  assert before[o.name]==row, ('actor pose, material, visibility or identity changed',o.name)
  post[o.name]=row
 assert before==post
 rows_before=dict(sorted((n,[src[n],before[n]])for n in names))
 rows_after=dict(sorted((n,[src[n],post[n]])for n in names))
 assert sha_bytes(jsonbytes(rows_before))==sha_bytes(jsonbytes(rows_after))
 return dict(frame=S.frame_current,all_source_leaves_retained=len(leafs),new_exact_immutable_linked_native_prototypes=len(prototypes),all_source_actors_retained=len(before_objects),
  source_evaluated_mesh_pointers_observed=first_cache_count,post_share_evaluated_mesh_pointers_observed=len(after_cache),all_occurrence_geometry_and_object_state_sha256=sha_bytes(jsonbytes(rows_before)),
  all_occurrence_post_geometry_and_object_state_sha256=sha_bytes(jsonbytes(rows_after)),shape_key_template_actors_untouched=len(other_users),
  exact_geometry_fingerprint_checks=['float32 local vertex coordinates','edge and corner indices','face start/count/material/smooth flags','all supported geometry attributes','per-corner normals','native triangle vertex/corner/face mapping','material ID and object-slot linkage','all object matrix values/live visibility/surface flags'],
  unmodified_nonleaf_actor_count=len(other_names),unmodified_nonleaf_pre_pose_sha256=sha_bytes(jsonbytes(other_before)),unmodified_nonleaf_post_pose_sha256=sha_bytes(jsonbytes(other_after)),
  source_actor_hides_added=0,source_actor_omissions=0,small_nonzero_geometry_omitted=0,source_mesh_or_material_content_changed=False,
  all_pose_and_geometry_checks_passed=True,groups=[groups[x]for x in sorted(groups)],native_render_scope='Single integer exact source pose, no motion blur. Original actor identities and every actor preserved; no saved blend, approximation or culling. Cycles acceleration structure/Monte Carlo image may differ; no claim of byte-identical unoptimized pixels.')
