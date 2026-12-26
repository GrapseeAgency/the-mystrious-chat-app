"""Future one separately root-authorized in-memory read-only original-root
Geometry Nodes topology switch pilot. Requires actual full physical source
proof and actual exact stock current root source. No native save or
render; no old master edits. Root old original scene/mesh/shape/action
preserved, new true same material rooted topology only for one actor.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
import bpy
from mathutils import Matrix

def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def sig(o,exclude=()):
 ad=o.animation_data
 if ad is None:return None
 assert not ad.drivers and not ad.nla_tracks
 if ad.action is None:return None
 z=[]
 for f in ad.action.fcurves:
  if f.data_path in exclude:continue
  k=f.keyframe_points;z.append((f.data_path,f.array_index,hd(cols(k,'co',2)),hd(cols(k,'handle_left',2)),hd(cols(k,'handle_right',2)),[(x.interpolation,x.handle_left_type,x.handle_right_type,x.easing,x.amplitude,x.back,x.period)for x in k],f.extrapolation,len(f.modifiers),f.mute))
 return hs([ad.action.name,sorted(z)])
def mf(m):return [tuple(f.vertices)for f in m.polygons]
def payload(m):
 return hs([hd(cols(m.vertices,'co',3)),mf(m),hd(cols(m.polygons,'material_index',1,'i4')),hd(cols(m.polygons,'use_smooth',1,'?')),[x.name for x in m.materials]])
def root_abs(o,D):
 q=o.data.shape_keys;assert q and not q.use_relative and len(q.key_blocks)==len(D);v=np.stack([cols(k.data,'co',3)for k in q.key_blocks]);assert all(k.interpolation=='KEY_LINEAR'for k in q.key_blocks);f=q.animation_data.action.fcurves.find('eval_time');p=cols(f.keyframe_points,'co',2);assert np.array_equal(p[:,0],D.astype('f4'))and np.max(abs(p[:,1]-[k.frame for k in q.key_blocks]))<1.e-4 and all(k.interpolation=='LINEAR'for k in f.keyframe_points);return v
def main():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==13
 sp,base,parent_author,parent_author_pin,stock,stock_pin,plan,plan_pin,gate,gate_pin,field,field_pin,out=args;base,parent_author,stock,plan,gate,field,out=map(Path,(base,parent_author,stock,plan,gate,field,out));assert not out.exists()and out.parent.is_dir()
 assert tuple(sha(p)for p in (parent_author,stock,plan,gate,field))==(parent_author_pin,stock_pin,plan_pin,gate_pin,field_pin)
 P=read(plan);E=read(field);R=read(gate);N=read(stock);A=read(parent_author);M=Path(bpy.data.filepath);master=sha(M);assert P['species_slug']==E['species_slug']==R['species_slug']==sp and E['exact_focal_plan_sha256']==R['exact_source_candidate_plan_sha256']==plan_pin
 assert R['actual_complete_existing_root_single_lateral_half_date_proof']and (R.get('actual_source_whole_old_wood_and_skin_edge_ground_gate_pass')or R.get('actual_source_all_requested_half_dates_pass'))and R['actual_source_other_organs_contact_unverified'] and R['actual_source_separate_new_lateral_vs_other_new_laterals_unverified']
 case=E['source_upstream_root_geometry_case'];axis=E['actual_existing_owner_axis'];assert case==R['source_root_upstream_geometry_case']and axis==R['actual_existing_root_owner_axis']and E['exact_new_native_full_absolute_key_vertex_payload_sha256']==R['exact_candidate_full_native_absolute_key_vertex_payload_sha256']and E['exact_new_only_native_source_absolute_key_payload_sha256']==R['actual_separately_new_fully_welded_root_geometry_source_key_rows_sha256']
 if case=='original':
  assert master==P['source_exact_native_master_sha256']and parent_author_pin==P['source_native_author_sha256']
  stock_expected='1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60'if sp=='jac'else'a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4';assert stock_pin==stock_expected
 else:
  assert case=='separate_crest_and_cap_source' and A['exact_root_crest_plan_sha256']==P['exact_separate_root_crest_source_plan_sha256'] and A['exact_upper_source_plan_sha256'] is None
  # A future merged V5 upper geometry must have new world clearance
  # proof; this existing crest+cap-only source never speculates about it.
  assert N['native_master_sha256']==master and N['native_author_sha256']==parent_author_pin and N['actual_all_native_topology_and_absolute_shape_key_date_clocks_exact'] and N['actual_native_original_relative_soil_and_pressure_action_exact']
  assert N['actual_all_other_wood_key_payloads_and_native_base_meshes_exact'] and A['exact_original_wood_archive_sha256']==P['exact_actual_original_ring_archive_sha256']
 scene=bpy.context.scene;assert (scene.frame_start,scene.frame_end,scene.render.fps)==(1,840,24)and not bpy.data.libraries
 # Actual old existing source ground plane full mesh + relative shape
 # pressure keys are compared to exact same pure readable geometry.
 folder=base/'structural-realism/actual-welded-lateral-root-emergence-source-study';gp=folder/'exact-original-ground-payload-attempt1'/(sp+'.json');assert sha(gp)==P['exact_ground_payload_sha256'];G=read(gp);S=bpy.data.meshes[G['actual_source_original_ground_mesh']];keys=S.shape_keys;assert keys.use_relative and len(keys.key_blocks)==2
 assert np.array_equal(cols(keys.key_blocks[0].data,'co',3),np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4'))and np.array_equal(cols(keys.key_blocks[1].data,'co',3),np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4'))
 f=keys.animation_data.action.fcurves[0];xy=np.stack([cols(f.keyframe_points,x,3)if False else cols(f.keyframe_points,x,2)for x in ('handle_left','co','handle_right')],axis=1);g0=np.asarray(G['actual_old_ground_pressure_bezier_control_points'],dtype='f4');assert np.array_equal(xy,g0[:,:,:2])and all(k.interpolation=='BEZIER'for k in f.keyframe_points)
 leaf=bpy.data.objects['%03d • root toe'%axis];assert leaf.type=='MESH'and leaf.parent is None and not leaf.constraints and not leaf.modifiers and np.array_equal(np.asarray(leaf.matrix_world),np.eye(4));m=leaf.data;oldfaces=mf(m);assert len(oldfaces)==134 and len(m.vertices)==143 and not m.uv_layers and not m.color_attributes
 assert not any(a.name not in {'position','.edge_verts','.corner_vert','.corner_edge','sharp_face','sharp_edge','material_index'} for a in m.attributes),(m.name,[a.name for a in m.attributes]);D=np.asarray(E['actual_old_original_native_source_key_dates'],dtype='f4');V=root_abs(leaf,D);assert hd(V.reshape(len(D),13,11,3))==E['exact_old_original_root_vertices_float32_archive_sha256'];new=np.asarray(E['actual_new_only_local_native_source_absolute_key_xyz_m'],dtype='f4');assert hd(new)==E['exact_new_only_native_source_absolute_key_payload_sha256'];v=np.concatenate([V,new],axis=1);assert hd(v)==E['exact_new_native_full_absolute_key_vertex_payload_sha256']
 fidx=E['actual_original_removed_face_index'];assert list(oldfaces[fidx])==E['actual_original_shared_socket_quad_boundary_ids'];F=[tuple(x)for x in E['actual_native_exact_root_helper_face_lists']];assert F[:len(oldfaces)-1]==oldfaces[:fidx]+oldfaces[fidx+1:];assert len(m.materials)==1
 old_sig=payload(m);old_shape=sig(m.shape_keys);old_action=sig(leaf);assert leaf.animation_data.action.users==1
 old_smooth=[bool(x.use_smooth)for x in m.polygons];old_mat=[x.material_index for x in m.polygons];old_smooth=old_smooth[:fidx]+old_smooth[fidx+1:];old_mat=old_mat[:fidx]+old_mat[fidx+1:]
 sw=E['actual_tiny_root_source_fully_buried_switch_frame'];focus=[sw-1,sw,315,401,474 if sp=='jac'else 738,840];focus=sorted(set([f for f in focus if f>=1]))
 def frame(f):scene.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
 def ev(o,dg):
  e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
  try:return cols(m.vertices,'co',3),mf(m),[x.name for x in m.materials],np.asarray(e.matrix_world,dtype='f8'),bool(e.hide_render),bool(e.hide_viewport),np.asarray(scene.camera.matrix_world,dtype='f8'),float(scene.camera.data.ortho_scale)
  finally:e.to_mesh_clear()
 old={f:ev(leaf,frame(f))for f in focus};name='Living true welded lateral root local geometry • %03d'%axis;assert name not in bpy.data.objects and name not in bpy.data.meshes and name not in bpy.data.node_groups
 h=bpy.data.meshes.new(name);h.from_pydata(v[0].tolist(),[],F);h.update();assert mf(h)==F and np.array_equal(cols(h.vertices,'co',3),v[0]);h.materials.append(m.materials[0]);
 for j,q in enumerate(h.polygons):
  q.material_index=old_mat[j]if j<len(old_mat)else m.polygons[fidx].material_index;q.use_smooth=old_smooth[j]if j<len(old_smooth)else j!=len(F)-1
 helper=bpy.data.objects.new(name,h);scene.collection.objects.link(helper);helper.matrix_world=Matrix.Identity(4);helper.hide_render=True;helper.hide_set(True)
 for j,q in enumerate(v):
  key=helper.shape_key_add(name='Exact living lateral root material key '+str(int(D[j])),from_mix=False)
  if j==0:h.shape_keys.use_relative=False
  key.interpolation='KEY_LINEAR';key.data.foreach_set('co',q.reshape(-1));assert np.array_equal(cols(key.data,'co',3),q)
 for f,key in zip(D,h.shape_keys.key_blocks):h.shape_keys.eval_time=key.frame;h.shape_keys.keyframe_insert('eval_time',frame=float(f))
 fc=h.shape_keys.animation_data.action.fcurves.find('eval_time');
 for z in fc.keyframe_points:z.interpolation='LINEAR'
 assert hd(root_abs(helper,D))==hd(v)
 ng=bpy.data.node_groups.new(name,'GeometryNodeTree');ng.is_modifier=True;ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');obj=ng.interface.new_socket(name='Actual welded new root geometry',in_out='INPUT',socket_type='NodeSocketObject');gate0=ng.interface.new_socket(name='Physically buried lateral root has emerged',in_out='INPUT',socket_type='NodeSocketBool');ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=ng.nodes;l=ng.links;ip=n.new('NodeGroupInput');op=n.new('NodeGroupOutput');q=n.new('GeometryNodeObjectInfo');q.transform_space='RELATIVE';q.inputs['As Instance'].default_value=False;ss=n.new('GeometryNodeSwitch');ss.input_type='GEOMETRY';l.new(ip.outputs[obj.name],q.inputs['Object']);l.new(ip.outputs[gate0.name],ss.inputs['Switch']);l.new(ip.outputs['Geometry'],ss.inputs['False']);l.new(q.outputs['Geometry'],ss.inputs['True']);l.new(ss.outputs['Output'],op.inputs['Geometry'])
 mod=leaf.modifiers.new(name,'NODES');mod.node_group=ng;mod[obj.identifier]=helper;mod[gate0.identifier]=False;path=mod.path_from_id()+'["'+gate0.identifier+'"]';ac=leaf.animation_data.action;assert ac.fcurves.find(path,index=0)is None;f=ac.fcurves.new(path,index=0,action_group=name);k0=f.keyframe_points.insert(1.,0.);k0.interpolation='CONSTANT';k1=f.keyframe_points.insert(float(sw),1.);k1.interpolation='CONSTANT';f.update();assert sig(leaf,(path,))==old_action
 result=[]
 for f0 in focus:
  x,ff,mats,wm,a,b,c,scale=old[f0];y,ff2,mats2,wm2,a2,b2,c2,scale2=ev(leaf,frame(f0));assert mats==mats2 and np.array_equal(wm,wm2)and (a,b)==(a2,b2)and np.array_equal(c,c2)and scale==scale2
  if f0<sw:assert np.array_equal(x,y)and ff==ff2;err=0.
  else:
   j=min(len(D)-2,max(0,int(np.searchsorted(D,f0,side='right')-1)));z=(f0-D[j])/(D[j+1]-D[j]);want=v[j].astype('f8')*(1-z)+v[j+1].astype('f8')*z;err=float(np.max(abs(y-want)));assert err<=3.e-7 and np.max(abs(y[:143].astype('f8')-x))<=3.e-7 and ff2==F
  assert payload(m)==old_sig and sig(m.shape_keys)==old_shape and sig(leaf,(path,))==old_action
  result.append(dict(source_frame=f0,actual_old_unmodified_root_vertices_sha256=hd(x),actual_after_native_closed_helper_vertices_sha256=hd(y),actual_native_local_position_error_m=err,actual_existing_native_root_action_camera_world_visibility_exact=True,actual_old_original_mesh_shape_key_pointer_and_payload_exact=True))
 assert sha(M)==master and sha(parent_author)==parent_author_pin and sha(stock)==stock_pin;assert not out.exists()
 with out.open('x',encoding='utf-8')as f:json.dump(dict(scope='One true native in-memory root welded lateral geometry pilot, original old root object/data/action retained, old/native helper geometry and actual camera/owner source samples. No save/render, not full source/visual/collision acceptance or other-organ certification.',species_slug=sp,actual_input_native_master_sha256=master,actual_input_native_author_sha256=parent_author_pin,exact_actual_input_stock_sha256=stock_pin,exact_actual_full_root_source_proof_sha256=gate_pin,exact_actual_focal_geometry_payload_sha256=field_pin,exact_actual_native_pilot_source_sha256=sha(Path(__file__)),actual_existing_actor=leaf.name,actual_source_root_geometry_case=case,actual_native_source_pilot_pose_rows=result,actual_native_no_save_no_render=True),f,ensure_ascii=False,separators=(',',':'))
if __name__=='__main__':main()
