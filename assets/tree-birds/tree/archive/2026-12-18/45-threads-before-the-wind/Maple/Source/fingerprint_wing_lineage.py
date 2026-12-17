"""Read-only stored lineage, camera and timeline fingerprints of one exact Blender master."""
import bpy,json,sys,hashlib,numpy as np
from pathlib import Path
D=bpy.data
p=Path(D.filepath)
o=Path(sys.argv[-1])
def enc(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,default=str).encode()
def H():return hashlib.sha256()
m=H();mesh_count=0;vertex_count=0
for q in sorted(D.objects,key=lambda x:x.name):
    value=[q.name,q.type,q.parent.name if q.parent else None,q.data.name if q.data else None,
           list(q.location),list(q.rotation_quaternion),list(q.rotation_euler),list(q.scale),q.rotation_mode, q.get('source_organ_id'),q.get('source_parent_id')]
    value.extend([q.parent_type,list(q.parent_vertices),list(q.matrix_parent_inverse),q.hide_render,
      [(c.name,c.type,c.influence,c.mute,getattr(getattr(c,'target',None),'name',None))for c in q.constraints],
      [(f.name,f.type,f.show_viewport,f.show_render,getattr(getattr(f,'object',None),'name',None),getattr(getattr(f,'node_group',None),'name',None))for f in q.modifiers]])
    m.update(enc(value))
    if q.type=='LATTICE' and q.data.shape_keys:
        for k in q.data.shape_keys.key_blocks:
            m.update(enc([k.name,k.relative_key.name]));v=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',v);m.update(v.tobytes())
    if q.type!='MESH':continue
    mesh_count+=1;x=q.data
    vertex_count+=len(x.vertices)
    co=np.empty(len(x.vertices)*3,'<f4');x.vertices.foreach_get('co',co);m.update(co.tobytes())
    loops=np.empty(len(x.loops),'<i4');x.loops.foreach_get('vertex_index',loops);m.update(loops.tobytes())
    m.update(enc([n.name if n else None for n in x.materials]))
    if x.shape_keys:
        for k in x.shape_keys.key_blocks:
            m.update(enc(k.name));v=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',v);m.update(v.tobytes())
K=D.texts.get('Maple | Threads Before the Wind · Native tissue ledger')
extra_clocks=json.loads(K.as_string())['clocks']if K else None
if extra_clocks:
 group=D.node_groups[extra_clocks['added_group']]
 assert group.type=='SHADER' and group.name=='Maple | Threads Before the Wind · Exact membrane samples'
 assert group.animation_data.action.name==extra_clocks['added_action']
 assert extra_clocks['added_action'].startswith('Maple | Threads Before the Wind · Inherited fruit colour')
A=H();counts=[0,0]
for b in sorted(D.actions,key=lambda x:x.name):
    if extra_clocks and b.name==extra_clocks['added_action']:
        assert len(b.fcurves)==9;continue
    A.update(enc(b.name))
    for f in b.fcurves:
        counts[0]+=1
        A.update(enc([f.data_path,f.array_index,f.extrapolation]))
        for k in f.keyframe_points:
            counts[1]+=1;A.update(enc([list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation,k.easing]))
C={};views=0
for s in sorted(D.scenes,key=lambda x:x.name):
    cameras=[]
    seq=s.sequence_editor
    for c in sorted([x for x in s.objects if x.type=='CAMERA'],key=lambda x:x.name):
        q=c.data
        cameras.append([c.name,q.type,q.lens,q.ortho_scale,q.shift_x,q.shift_y,q.clip_start,q.clip_end,q.dof.use_dof,q.dof.focus_distance,q.dof.aperture_fstop])
    views+=len(cameras)
    C[s.name]=dict(cameras=cameras,frame_start=s.frame_start,frame_end=s.frame_end,selected_camera=s.camera.name if s.camera else None,
        view_layers=[(q.name,q.use)for q in s.view_layers],bounds=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.fps],
        markers=[(t.name,t.frame)for t in s.timeline_markers],
        original_strips=[(q.name,q.scene.name,q.scene_camera.name if q.scene_camera else None,q.frame_final_start,q.frame_final_end,q.scene_input)for q in seq.sequences_all if q.type=='SCENE']if seq else [])
assert views==72
# Verify candidate additive shading by restoring its one old link in the
# readback fingerprint only. Native masters / source graphs are not edited.
NS='Maple | Threads Before the Wind · '
MAT='Acer | raised wing rib'
ATTR='_nothing_excluded_from_the_original_leaf_stations'
def val(z):
 if z is None or isinstance(z,(str,int,float,bool)):return z
 if hasattr(z,'name_full'):return z.name_full
 try:return [val(a)for a in z]
 except:return type(z).__name__
S=H()
for mat in sorted(D.materials,key=lambda r:r.name):
 q=mat.node_tree
 if not q:continue
 ns=[];old=[n for n in q.nodes if not n.name.startswith(NS)]
 for b in old:
  row=[b.name,b.bl_idname,b.label,tuple(b.location),b.mute,[(x.identifier,val(getattr(x,'default_value',None)))for x in b.inputs]]
  row.append([getattr(b,k,None)for k in ('operation','attribute_name','attribute_type','interpolation_type','noise_dimensions','blend_type','uv_map')])
  if b.type=='VALTORGB':row.append([(x.position,tuple(x.color))for x in b.color_ramp.elements]);row.append([b.color_ramp.color_mode,b.color_ramp.interpolation])
  ns.append(row)
 ed=[(x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier)for x in q.links if not (x.from_node.name.startswith(NS) or x.to_node.name.startswith(NS))]
 extra=[x for x in q.nodes if x.name.startswith(NS)]
 if extra:
  assert mat.name==MAT and len(extra)==13
  raw=json.loads(D.texts[NS+'Native tissue ledger'].as_string());ed.extend(tuple(q['from_before']+q['to'])for q in raw['replaced_edges'])
 S.update(enc([mat.name,ns,sorted(ed)]))
P0=H()
g0=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
bank=D.scenes['Maple | Between the Lobes'].objects
for d in g0['actors']:
 z=bank[d['actor']].data
 for a in sorted(z.attributes,key=lambda x:x.name):
  if a.name==ATTR:continue
  P0.update(enc([z.name,a.name,a.domain,a.data_type,len(a.data)]))
  if not len(a.data):continue
  y=a.data[0]
  for n in ('value','vector','color','byte_color'):
   if not hasattr(y,n):continue
   v=getattr(y,n);width=len(v)if hasattr(v,'__len__')else 1
   typ=np.bool_ if isinstance(v,bool) else '<i4' if isinstance(v,int) else '<f4'
   arr=np.empty(len(a.data)*width,typ);a.data.foreach_get(n,arr);P0.update(arr.tobytes());break
G=H();graphs=sorted((x for x in D.node_groups if x.name!=NS+'Exact membrane samples'),key=lambda x:x.name)
for g in graphs:
 i=[[n.name,n.bl_idname,n.mute,[getattr(k,'name',None)for k in n.inputs],[getattr(k,'name',None)for k in n.outputs]]for n in g.nodes]
 wire=[[l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier]for l in g.links]
 G.update(enc([g.name,i,wire]))
with p.open('rb')as q:master=hashlib.file_digest(q,'sha256').hexdigest()
o.write_text(json.dumps(dict(source_sha256=master,original_object_count=len(D.objects),original_mesh_data_for_objects=mesh_count,
     original_vertex_observations=vertex_count,original_basis_transforms_mesh_and_shape_key_sha256=m.hexdigest(),
     original_animation_fcurves=counts[0],original_animation_keys=counts[1],original_actions_and_keyframes_sha256=A.hexdigest(),
     original_camera_count=views,original_geometry_graph_count=len(graphs),original_normalized_material_graphs_sha256=S.hexdigest(),original_seasonal_station_attributes_sha256=P0.hexdigest(),original_geometry_graph_topology_sha256=G.hexdigest(),original_camera_timeline_sha256=hashlib.sha256(enc(C)).hexdigest(),scenes={name:(d['frame_start'],d['frame_end'],d['original_strips'])for name,d in C.items()}),ensure_ascii=False,indent=2))
print('STORED LINEAGE',master,mesh_count,counts,views,flush=True)
