"""Separate source-only future Jacaranda V33 opaque continued-bed author.
No tree or camera redesign, no replacement of the existing animated bed,
no render, no actual native launch by worker. Only add one annulus and a
local material override. Existing native wood/leaf/flower/fruit, soil keys
and all original cameras remain intact. Root reviews bounded native slot.
"""
from pathlib import Path
import hashlib,json,sys
import bpy,numpy as np
M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f'
I='e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85'
REOPEN='e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e'
FIXED='f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981'
KPIN='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
PURE='b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4'
BED='Jacaranda V2 • seamless planted bed'
ANN='Jacaranda V33 • separate opaque exterior loam annulus'
MAT='Jacaranda V33 • local opaque mineral loam continuation'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def read(p):return json.loads(Path(p).read_text())
def ptr(x):return x.as_pointer()if x else None
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def mesh(m):
 v=cols(m.vertices,'co',3);e=cols(m.edges,'vertices',2,'i4');l=cols(m.loops,'vertex_index',1,'i4').reshape(-1)
 starts=cols(m.polygons,'loop_start',1,'i4').reshape(-1);n=cols(m.polygons,'loop_total',1,'i4').reshape(-1)
 off=np.r_[starts,np.array([len(l)],dtype='i4')].astype('i4');assert off[0]==0 and np.array_equal(np.diff(off),n)
 smooth=cols(m.polygons,'use_smooth',1,'?').reshape(-1)
 mat=cols(m.polygons,'material_index',1,'i4').reshape(-1);assert np.max(mat)==0 and np.min(mat)==0
 return v,e,l,off,smooth
def handles(f):
 n=len(f.keyframe_points);ret=np.zeros((n,3,3),dtype='f4')
 for i,k in enumerate(('handle_left','co','handle_right')):ret[:,i,:2]=cols(f.keyframe_points,k,2)
 assert all(x.interpolation=='BEZIER'for x in f.keyframe_points)
 return ret
def curves(obj,count):
 a=obj.animation_data;assert a and a.action and not a.drivers and not a.nla_tracks
 out={};sig=[]
 for f in a.action.fcurves:
  assert len(f.keyframe_points)==count and not f.mute and not f.modifiers
  r=handles(f);k=(f.data_path,f.array_index);assert k not in out;out[k]=r
  sig.append([*k,h(r.tobytes())])
 return out,h(canon(sorted(sig)))
def action_ref(obj):
 a=obj.animation_data
 return (ptr(a.action),len(a.drivers),len(a.nla_tracks))if a else None
def obj_sig(o):
 return dict(data=ptr(o.data),parent=ptr(o.parent),parent_type=o.parent_type,matrix_parent_inverse=tuple(tuple(r)for r in o.matrix_parent_inverse),location=tuple(o.location),rotation_euler=tuple(o.rotation_euler),rotation_quaternion=tuple(o.rotation_quaternion),scale=tuple(o.scale),hide_render=bool(o.hide_render),hide_viewport=bool(o.hide_viewport),action=action_ref(o),key=ptr(o.data.shape_keys)if o.type=='MESH'and o.data else None,key_action=action_ref(o.data.shape_keys)if o.type=='MESH'and o.data and o.data.shape_keys else None,modifiers=tuple(ptr(m)for m in o.modifiers),constraints=tuple(ptr(c)for c in o.constraints),collections=tuple(c.name for c in o.users_collection),material_slots=tuple((m.link,ptr(m.material))for m in o.material_slots))
def shader_sig(mat):
 t=mat.node_tree;assert t
 res={}
 for n in t.nodes:
  vals={}
  for s in n.inputs:
   if not hasattr(s,'default_value'):continue
   v=s.default_value
   if isinstance(v,(bool,int,float,str)):vals[s.identifier]=v
   elif hasattr(v,'__iter__'):vals[s.identifier]=tuple(v)
  p=dict(type=n.bl_idname,inputs=vals)
  if n.bl_idname=='ShaderNodeVectorMath':p['operation']=n.operation
  if n.type=='MAP_RANGE':p['range']=(n.data_type,n.interpolation_type,bool(n.clamp))
  if n.type=='TEX_COORD':p['coordinate_object']=ptr(n.object)
  if n.type=='VALTORGB':p['ramp']=(n.color_ramp.interpolation,n.color_ramp.color_mode,[(float(q.position),tuple(q.color))for q in n.color_ramp.elements])
  res[n.name]=p
 links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links)
 return res,links
def active_surface_nodes(t):
 root=t.nodes['Material Output'];seen=set();stack=[root]
 while stack:
  node=stack.pop()
  if node.name in seen:continue
  seen.add(node.name)
  for s in node.inputs:
   for link in s.links:stack.append(link.from_node)
 return seen
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==3
out,kfile,pfile=map(Path,args)
assert sha(kfile)==KPIN and sha(pfile)==PURE and not out.exists()and not out.is_symlink()and out.parent.is_dir()and not out.with_suffix('.author.json').exists()
K={};exec(compile(kfile.read_bytes(),kfile.name,'exec'),K);q=read(pfile)
assert q['source_master_sha256']==M and q['source_author_sha256']==A and q['source_identity_sha256']==I and q['source_kernel_sha256']==KPIN
assert q['source_stock_receipts']=={'leaf-wood':REOPEN}and 'actual_opaque_bed_candidate_geometry_proof'in q and q['actual_source_camera_plane_hit_failed_frame_count']==0
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I
rpath=P.parent/'independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json';assert sha(rpath)==REOPEN
rp=read(rpath);assert rp['native_master_sha256']==M and rp['native_author_sha256']==A and rp['actual_native_original_wood_absolute_key_payloads_byte_equal_count']==31427
fixed=P.parent/'actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json';assert sha(fixed)==FIXED
f=read(fixed);assert f['native_source_sha256']==M and not f['common_wider_camera_review_required']
au=read(AP);assert au['sha256']==M and au['species']=='Jacaranda cuspidifolia Mart.'
D=bpy.data;S=bpy.context.scene;assert len(S.objects)==9914 and not D.libraries
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==au['full_profile_camera']
assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.pixel_aspect_x,S.render.pixel_aspect_y)==(540,920,100,1.,1.)
g=D.objects[BED];assert g.name==q['actual_source_ground_actor']and not g.parent and not g.animation_data and not g.modifiers and not g.constraints and not g.hide_render and not g.hide_viewport
assert np.array_equal(np.asarray(g.matrix_world),np.eye(4))
assert len(g.users_collection)==1 and D.objects.get(ANN)is None and D.meshes.get(ANN)is None and D.materials.get(MAT)is None
m=g.data;assert m.name==q['actual_source_ground_mesh']and len(m.materials)==1 and g.material_slots[0].link=='DATA'
oldmat=m.materials[0];assert oldmat.name==q['actual_source_ground_material']
v,e,l,off,sm=mesh(m)
for k,a in [('vertex_sha256',v),('edge_vertices_sha256',e),('corner_vertices_sha256',l),('face_offsets_sha256',off),('smooth_face_sha256',sm)]:
 assert K['digest'](a)==q['actual_source_ground_'+k]
key=m.shape_keys;assert key and key.use_relative and len(key.key_blocks)==2
b,pressure=key.key_blocks;assert pressure.relative_key==b
proof=q['actual_source_native_relative_soil_shape_proof'];b0=cols(b.data,'co',3);p1=cols(pressure.data,'co',3)
assert b.name==proof['source_native_relative_shape_key_rows'][0]['name'] and pressure.name==proof['source_native_relative_shape_key_rows'][1]['name']
assert K['digest'](b0)==proof['source_native_relative_shape_key_rows'][0]['positions_sha256']and K['digest'](p1)==proof['source_native_relative_shape_key_rows'][1]['positions_sha256']
assert np.array_equal(b0,v)and np.array_equal(p1[-96:],b0[-96:])and key.animation_data.action
bc,bd=curves(key,5);assert list(bc)==[(proof['source_native_relative_pressure_path'],0)]
bc0=next(iter(bc.values()));assert K['digest'](bc0)==proof['source_native_pressure_curve_5_key_handle_coordinate_sha256']
weights=K['eval_bezier'](bc0.astype('f8'),np.arange(1,841));assert K['digest'](weights)==proof['source_native_pressure_curve_all_840_values_sha256']
# True existing camera curve arrays, no scene step through 840 frames.
cam=S.camera;cd=cam.data;assert not cam.parent and cam.rotation_mode=='XYZ'and cd.type=='ORTHO'and cd.sensor_fit=='AUTO' and cd.shift_x==cd.shift_y==0.
C,cs=curves(cam,55);L,ls=curves(cd,55)
assert cs==q['actual_source_camera_object_curve_sha256'] and ls==q['actual_source_camera_data_curve_sha256']
assert set(C)=={(k,i)for k in ('location','rotation_euler')for i in range(3)}and set(L)=={('ortho_scale',0)}
dates=np.arange(1,841)
loc=np.column_stack([K['eval_bezier'](C['location',i].astype('f8'),dates)for i in range(3)])
rot=np.column_stack([K['eval_bezier'](C['rotation_euler',i].astype('f8'),dates)for i in range(3)])
ortho=K['eval_bezier'](L['ortho_scale',0].astype('f8'),dates)
plane=float(v[-1,2]);ray=[K['projection'](loc[i],rot[i],ortho[i],540,920,float(cd.clip_start),float(cd.clip_end),plane)for i in range(840)]
for i,x in enumerate(ray):x['source_frame']=i+1
assert all(x['all_sample_rays_hit_plane_in_clip']for x in ray)
# Exact actual source geometry and fixed native camera. Floating64
# descriptive ray hash may depend on math library; the actual float32
# continuation payload and topology hashes must equal the independent pure source.
fc=f['fixed_camera'];r=K['matrix_projection'](fc['matrix_world'],fc['ortho_scale_m'],*fc['portrait_dimensions'],fc['clip_start_m'],fc['clip_end_m'],plane);r['source_frame']=474
assert r['all_sample_rays_hit_plane_in_clip']
AV,AF,AS,geo=K['plan'](v,e,l,off,sm,p1,ray+[r])
expected=q['actual_opaque_bed_candidate_geometry_proof']
for k in ('actual_separate_annulus_vertex_sha256','actual_separate_annulus_corner_vertices_sha256','actual_separate_annulus_face_offsets_sha256','actual_separate_annulus_smooth_face_sha256','source_original_basis_positions_sha256','source_original_animated_pressure_key_positions_sha256','actual_exact_seam_positions_sha256','appended_ring_radii_m','appended_vertices','appended_faces'):
 assert geo[k]==expected[k],k
assert geo['existing_bed_mesh_and_shape_key_action_never_replaced']and geo['minimum_actual_candidate_boundary_margin_m']>=8. and geo['source_ray_samples']==7569
# Source graph is actual old copied shader. Object-space noise remains
# exactly continuous between identity-world objects, unlike Generated.
old_shader=shader_sig(oldmat);node_rows,links=old_shader
assert links==sorted(tuple(x)for x in q['actual_original_ground_material_links'])
assert node_rows['Texture Coordinate']['coordinate_object']is None
assert node_rows['Vector Math']['operation']=='MULTIPLY'and node_rows['Vector Math.001']['operation']=='MULTIPLY'and node_rows['Vector Math.002']['operation']=='LENGTH'
assert node_rows['Map Range']['range']==('FLOAT','SMOOTHSTEP',True)
assert node_rows['Principled BSDF']['inputs']['Alpha']==1. and node_rows['Principled BSDF']['inputs']['Transmission Weight']==0.
ramp=node_rows['Color Ramp']['ramp'][2]
assert np.array_equal(np.asarray([x[1]for x in ramp]),np.asarray([x['rgba']for x in q['actual_original_ground_material_nodes']['Color Ramp']['color_band']]))
assert abs(node_rows['Bump']['inputs']['Strength']-.27)<1.e-7
sky=next(x for x in S.world.node_tree.nodes if x.type=='BACKGROUND').inputs['Color'].default_value
assert np.array_equal(np.asarray(sky),np.asarray(q['actual_source_world_sky_inputs']['Color']))
material_plan=K['material_plan']([list(x[1])for x in ramp],list(sky))
assert np.allclose(material_plan['proposed_far_opaque_tint_linear_RGBA'],q['actual_opaque_material_candidate_proposal']['proposed_far_opaque_tint_linear_RGBA'],atol=1.e-12,rtol=0)
# One material override and one exterior-only new object; no old data
# pointers or shape-key/action data may change. Snapshot existing actors,
# previous hidden floor flags, original world/cam and ground current pose.
entry=S.frame_current;world=ptr(S.world);names=set(x.name for x in S.objects)
prior={o.name:obj_sig(o)for o in S.objects};oldkeys=ptr(key);oldaction=ptr(key.animation_data.action);oldmesh=ptr(m);key_state=(b.name,pressure.name,ptr(pressure.relative_key),float(b.value),float(pressure.value))
old_cam_action=cs;old_cam_data_action=ls
old_actions={ptr(x)for x in D.actions if x.users>0}
def eval_bed():
 dg=bpy.context.evaluated_depsgraph_get();o=g.evaluated_get(dg)
 return cols(o.data.vertices,'co',3).copy()
evaluated_before=eval_bed()
# Actual original material stays unchanged on the original mesh.
newmat=oldmat.copy();newmat.name=MAT
assert shader_sig(newmat)==old_shader
nt=newmat.node_tree;n=nt.nodes;links0=nt.links
outnode=n['Material Output'];node=n['Principled BSDF'];bump=n['Bump'];rampnode=n['Color Ramp']
orig_strength=float(bump.inputs['Strength'].default_value)
# Stop the old radial transparency from being reachable. Keep its
# original nodes inspectable in the isolated copied material.
for link in list(outnode.inputs['Surface'].links):links0.remove(link)
links0.new(node.outputs['BSDF'],outnode.inputs['Surface'])
# Same diffuse soil albedo and bump at local roots. Use genuine camera
# viewing distance and a radial root-protection mask for a soft mineral
# contrast change far away, never an alpha fade. This is an artistic
# ground attenuation proposal, not an atmospheric transport simulation.
def map_range(name,a,b,c,d,source):
 x=n.new('ShaderNodeMapRange');x.name=name;x.label=name;x.data_type='FLOAT';x.clamp=True;x.interpolation_type='SMOOTHSTEP'
 for k,val in [('From Min',a),('From Max',b),('To Min',c),('To Max',d)]:x.inputs[k].default_value=val
 links0.new(source,x.inputs['Value']);return x.outputs['Result']
rootmask=map_range('Preserve old native near ground',5.5,13.,0.,1.,n['Vector Math.002'].outputs['Value'])
view=n.new('ShaderNodeCameraData');view.name='Opaque distant ground view distance'
far=map_range('Opaque soil distance contrast',25.,92.,0.,.62,view.outputs['View Distance'])
w=n.new('ShaderNodeMath');w.name='Ground distance times root-safe mask';w.operation='MULTIPLY'
links0.new(rootmask,w.inputs[0]);links0.new(far,w.inputs[1])
mix=n.new('ShaderNodeMixRGB');mix.name='Opaque mineral color to distant soft neutral soil';mix.blend_type='MIX'
mix.inputs[2].default_value=material_plan['proposed_far_opaque_tint_linear_RGBA'];links0.new(w.outputs['Value'],mix.inputs[0]);links0.new(rampnode.outputs['Color'],mix.inputs[1])
for link in list(node.inputs['Base Color'].links):links0.remove(link)
links0.new(mix.outputs['Color'],node.inputs['Base Color'])
ba=n.new('ShaderNodeMath');ba.name='Distant micro-normal attenuation';ba.operation='MULTIPLY';ba.inputs[1].default_value=.65;links0.new(w.outputs['Value'],ba.inputs[0])
bb=n.new('ShaderNodeMath');bb.name='Retain local soil relief strength';bb.operation='SUBTRACT';bb.inputs[0].default_value=1.;links0.new(ba.outputs['Value'],bb.inputs[1])
bw=n.new('ShaderNodeMath');bw.name='Original local bump times distance contrast';bw.operation='MULTIPLY';bw.inputs[1].default_value=orig_strength;links0.new(bb.outputs['Value'],bw.inputs[0]);links0.new(bw.outputs['Value'],bump.inputs['Strength'])
active=active_surface_nodes(nt)
assert 'Transparent BSDF'not in active and 'Mix Shader'not in active and 'Map Range'not in active and 'Principled BSDF'in active
assert len(outnode.inputs['Surface'].links)==1 and outnode.inputs['Surface'].links[0].from_node==node
assert node.inputs['Alpha'].default_value==1. and node.inputs['Transmission Weight'].default_value==0. and not node.inputs['Alpha'].is_linked and not node.inputs['Transmission Weight'].is_linked
assert shader_sig(oldmat)==old_shader
# Original source geometry and native relative pressure key untouched.
g.material_slots[0].link='OBJECT';g.material_slots[0].material=newmat
assert g.data==m and m.materials[0]==oldmat and g.material_slots[0].material==newmat
# Exterior annulus only, exact duplicated seam coordinates with both
# original relative states. No seam cap, overlapping floor or actor hide.
annmesh=D.meshes.new(ANN);annmesh.from_pydata(AV.tolist(),[],AF);annmesh.update(calc_edges=True)
annmesh.materials.append(newmat);annmesh.polygons.foreach_set('use_smooth',AS);annmesh.update(calc_edges=True)
assert not annmesh.validate(verbose=False,clean_customdata=False)
ann=D.objects.new(ANN,annmesh);g.users_collection[0].objects.link(ann)
assert np.array_equal(np.asarray(ann.matrix_world),np.eye(4))and not ann.parent and not ann.animation_data and not ann.modifiers and not ann.constraints and not ann.hide_render and not ann.hide_viewport
av,ae,al,ao,as0=mesh(annmesh)
for k,x in [('actual_separate_annulus_vertex_sha256',av),('actual_separate_annulus_corner_vertices_sha256',al),('actual_separate_annulus_face_offsets_sha256',ao),('actual_separate_annulus_smooth_face_sha256',as0)]:assert K['digest'](x)==expected[k]
assert len(av)==480 and len(annmesh.polygons)==384 and len(ae)==864 and np.array_equal(av[:96],b0[-96:])and np.array_equal(av[:96],p1[-96:])
assert ann.material_slots[0].material==newmat and annmesh.materials[0]==newmat and not annmesh.shape_keys
bpy.context.view_layer.update()
assert np.array_equal(evaluated_before,eval_bed()) # real evaluated current contact surface
# All existing data/parents/actions/transforms unchanged except exact
# object-level ground material assignment. Both previous hidden objects
# remain hidden by their original flags.
assert len(S.objects)==9915 and set(o.name for o in S.objects)-names=={ANN}
for o in S.objects:
 if o.name==ANN:continue
 prior_row=prior[o.name];after=obj_sig(o)
 if o.name==BED:
  assert after['material_slots']==(('OBJECT',ptr(newmat)),);after['material_slots']=prior_row['material_slots']
 assert after==prior_row,o.name
assert ptr(m)==oldmesh and ptr(key)==oldkeys and ptr(key.animation_data.action)==oldaction
for aa,bb0 in zip(mesh(m),(v,e,l,off,sm)):assert np.array_equal(aa,bb0)
assert np.array_equal(cols(b.data,'co',3),b0)and np.array_equal(cols(pressure.data,'co',3),p1)and key_state==(b.name,pressure.name,ptr(pressure.relative_key),float(b.value),float(pressure.value))
assert curves(key,5)[1]==bd and curves(S.camera,55)[1]==old_cam_action and curves(S.camera.data,55)[1]==old_cam_data_action
assert {ptr(x)for x in D.actions if x.users>0}==old_actions and ptr(S.world)==world and shader_sig(oldmat)==old_shader
assert S.frame_current==entry and( S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera==cam
assert sha(P)==M and sha(AP)==A and sha(IP)==I
receipt=dict(scope='Separate native ground-presentation study only, not tree geometry, phenology, camera change, native optical acceptance or app completion. Real original bed and all original relief keys/actions remain in place. Additive exterior annulus and copied opaque object-level material override, no transparency or actor hiding.',source_master_sha256=M,source_author_sha256=A,source_identity_sha256=I,source_stock_leaf_wood_sha256=REOPEN,source_fixed_native_camera_plan_sha256=FIXED,source_kernel_sha256=KPIN,source_actual_pure_proof_sha256=PURE,actual_original_scene_actors=9914,actual_existing_actors_unchanged_except_one_material_override=True,actual_added_exterior_actor=ANN,actual_scene_objects_after=9915,actual_original_ground_mesh_and_two_relative_keys_ptrs_and_payloads_exact=True,actual_source_5_key_native_pressure_action_exact=True,actual_current_evaluated_native_ground_positions_exact=True,actual_original_ground_material_node_graph_byte_value_links_exact=True,actual_original_source_world_camera_and_action_curves_exact=True,actual_original_source_other_actor_data_parent_action_refs_exact=True,actual_original_hidden_floor_flags_exact=True,actual_original_all_source_cameras_unchanged=True,actual_new_source_geometry=geo,actual_new_opaque_material=material_plan,actual_new_active_surface_nodes=sorted(active),actual_original_bed_and_new_annulus_same_material=True,actual_all_original_actors_retained=True,actual_zero_source_actor_omissions=True,actual_authoring_no_render=True)
au['local_opaque_continued_ground_study']=receipt;au['master']=out.name;au['status']+=' Separate opaque continued-bed study'
D.texts.new('Separate exact native opaque continued ground study').write(json.dumps(receipt,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
au['sha256']=sha(out);au['nbytes']=out.stat().st_size
with out.with_suffix('.author.json').open('x')as f0:f0.write(json.dumps(au,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL NATIVE EXACT OPAQUE CONTINUED BED AUTHOR',au['sha256'],au['nbytes'],flush=True)
