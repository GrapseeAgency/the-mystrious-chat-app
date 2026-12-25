"""Separate future Persian V4.2 camera-axis and opaque-ground author.
No native worker execution. Original camera object/data/curves and old
animated bed are preserved. New copied camera translates only along its
original optical axis, one exterior-only annulus, local opaque material
override. Existing biology, all original profile and macro views and
source actors remain, except derivative active profile camera selection.
"""
from pathlib import Path
import hashlib,json,sys
import bpy,numpy as np
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
I='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
STOCK=dict(keys='7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2',young='e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715',emergence='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627',season='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')
KPIN='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
PRIOR='a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad'
PURE='386bc1514815872c1a22a3731a1de755844f30e50cb0f29c9f4ef1162de1fc26'
CPIN='4045622c0810f9d0032a6856ade0f1ec1118c5cee4dada9784d27b15d32917a2'
BED='Silk V3 • seamless planted bed'
ANN='Silk V4.2 • separate opaque exterior loam annulus'
MAT='Silk V4.2 • local opaque mineral loam continuation'
NEWCAM='Silk V4.2 • corrected portrait physical camera axis'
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
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
out,kfile,cpfile,oldfile,pfile=map(Path,args)
assert sha(kfile)==KPIN and sha(cpfile)==CPIN and sha(oldfile)==PRIOR and sha(pfile)==PURE
assert not out.exists()and not out.is_symlink()and out.parent.is_dir()and not out.with_suffix('.author.json').exists()
K={};exec(compile(kfile.read_bytes(),kfile.name,'exec'),K)
C0={};exec(compile(cpfile.read_bytes(),cpfile.name,'exec'),C0)
q=read(oldfile);corrected_proof=read(pfile)
assert q['source_master_sha256']==M and q['source_author_sha256']==A and q['source_identity_sha256']==I and q['source_kernel_sha256']==KPIN
assert corrected_proof['source_master_sha256']==M and corrected_proof['source_author_sha256']==A and corrected_proof['source_identity_sha256']==I
assert corrected_proof['source_stock_receipts']==STOCK and corrected_proof['source_physical_camera_correction_kernel_sha256']==CPIN and corrected_proof['prior_exact_ground_and_camera_limit_proof_sha256']==PRIOR
assert corrected_proof['actual_all_prior_native_ground_camera_and_shape_proof_rows_reproduced'] and q['actual_source_camera_origin_below_plane_frame_count']==498
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I
for phase,d in STOCK.items():
 rpath=P.parent/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
 assert sha(rpath)==d;rp=read(rpath);assert rp['native_master_sha256']==M and rp['native_author_sha256']==A and rp['neutral_identity_sha256']==I and rp['source_object_count']==5203
au=read(AP);assert au['sha256']==M and au['species']=='Albizia julibrissin Durazz.'
D=bpy.data;S=bpy.context.scene;assert len(S.objects)==5203 and not D.libraries
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==au['full_profile_camera']
assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.pixel_aspect_x,S.render.pixel_aspect_y)==(540,920,100,1.,1.)
g=D.objects[BED];assert g.name==q['actual_source_ground_actor']and not g.parent and not g.animation_data and not g.modifiers and not g.constraints and not g.hide_render and not g.hide_viewport
assert np.array_equal(np.asarray(g.matrix_world),np.eye(4))
assert len(g.users_collection)==1 and D.objects.get(ANN)is None and D.objects.get(NEWCAM)is None and D.meshes.get(ANN)is None and D.materials.get(MAT)is None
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
assert [x['source_frame']for x in ray if not x['all_sample_rays_hit_plane_in_clip']]==list(range(343,841))
max_ground=float(max(np.max(b0[:,2]),np.max(p1[:,2])))
world_radius=corrected_proof['actual_source_plant_clip_bound']['actual_global_conservative_world_vertex_radius_m']
new_keys,corrected_rays,cam_proof=C0['correction'](K,{k:a.astype('f8')for k,a in C.items()},{k:a.astype('f8')for k,a in L.items()},ray,plane,max_ground,world_radius)
pc=corrected_proof['actual_corrected_camera_framing_and_ground_ray_proof']
for x,y in zip(cam_proof['native_corrected_location_key_arrays'],pc['native_corrected_location_key_arrays']):
 assert x['component']==y['component'] and x['original_actual_location_handles_sha256']==y['original_actual_location_handles_sha256'] and x['corrected_native_float32_location_handles_sha256']==y['corrected_native_float32_location_handles_sha256']
assert cam_proof['actual_proposed_optical_axis_backward_distance_m']==9.75
assert cam_proof['actual_all_840_camera_projection_shift_pixels_max']<.02 and cam_proof['actual_corrected_min_near_plane_clearance_above_highest_soil_m']>=.24999 and cam_proof['actual_all_plant_vertices_conservatively_inside_corrected_camera_clip']
AV,AF,AS,geo=K['plan'](v,e,l,off,sm,p1,corrected_rays)
expected=corrected_proof['actual_corrected_opaque_exterior_annulus_geometry_proof']
for k in ('actual_separate_annulus_vertex_sha256','actual_separate_annulus_corner_vertices_sha256','actual_separate_annulus_face_offsets_sha256','actual_separate_annulus_smooth_face_sha256','source_original_basis_positions_sha256','source_original_animated_pressure_key_positions_sha256','actual_exact_seam_positions_sha256','appended_ring_radii_m','appended_vertices','appended_faces'):
 assert geo[k]==expected[k],k
assert geo['existing_bed_mesh_and_shape_key_action_never_replaced']and geo['minimum_actual_candidate_boundary_margin_m']>=8. and geo['source_ray_samples']==7560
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
assert np.allclose(material_plan['proposed_far_opaque_tint_linear_RGBA'],corrected_proof['actual_opaque_material_proposal']['proposed_far_opaque_tint_linear_RGBA'],atol=1.e-12,rtol=0)
# One material override and one exterior-only new object; no old data
# pointers or shape-key/action data may change. Snapshot existing actors,
# previous hidden floor flags, original world/cam and ground current pose.
entry=S.frame_current;S.frame_set(entry);bpy.context.view_layer.update()
world=ptr(S.world);names=set(x.name for x in S.objects)
prior={o.name:obj_sig(o)for o in S.objects};oldkeys=ptr(key);oldaction=ptr(key.animation_data.action);oldmesh=ptr(m);key_state=(b.name,pressure.name,ptr(pressure.relative_key),float(b.value),float(pressure.value))
old_cam_action=cs;old_cam_data_action=ls;old_camera_action_ptr=ptr(cam.animation_data.action);old_camera_data_ptr=ptr(cd)
old_actions={ptr(x)for x in D.actions if x.users>0}
def eval_bed():
 dg=bpy.context.evaluated_depsgraph_get();o=g.evaluated_get(dg)
 return cols(o.data.vertices,'co',3).copy()
evaluated_before=eval_bed()
old_camera_matrix=np.asarray(cam.matrix_world,dtype='f8').copy()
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
# Add a separate camera object sharing the exact original optics data,
# but with an isolated copy of its source object action. Source old
# object action is never edited. Explicit FREE location handles on the
# new copy keep the exact translated Beziers instead of recomputing
# automatic handles; interpolation, handle x times, rotation and
# aperture trajectories remain exactly source-compatible.
newcam=cam.copy();newcam.name=NEWCAM;assert ptr(newcam.data)==old_camera_data_ptr
assert len(cam.users_collection)==1
cam.users_collection[0].objects.link(newcam)
orig_action=cam.animation_data.action;act=orig_action.copy();act.name='Silk V4.2 physical optical-axis translation • copied object action'
newcam.animation_data.action=act
if hasattr(act,'slots')and len(act.slots):
 source_slot=cam.animation_data.action_slot;assert source_slot is not None
 slots=[x for x in act.slots if x.identifier==source_slot.identifier];assert len(slots)==1
 newcam.animation_data.action_slot=slots[0]
for fcurve in act.fcurves:
 if fcurve.data_path!='location':continue
 i=fcurve.array_index;target=new_keys[i]
 assert len(fcurve.keyframe_points)==55 and np.array_equal(handles(fcurve),C['location',i])
 for k in fcurve.keyframe_points:k.handle_left_type='FREE';k.handle_right_type='FREE'
 for j,k in enumerate(('co','handle_left','handle_right')):
  jj={'co':1,'handle_left':0,'handle_right':2}[k]
  fcurve.keyframe_points.foreach_set(k,target[:,jj,:2].reshape(-1).copy())
 fcurve.update()
 assert np.array_equal(handles(fcurve),target)
# Native FCurve values at all original dates independently agree with
# proposed pure curves, and exact corrected control payloads remain.
NC,NH=curves(newcam,55)
assert set(NC)==set(C)
for k in NC:
 if k[0]=='rotation_euler':assert np.array_equal(NC[k],C[k])
 else:assert np.array_equal(NC[k],new_keys[k[1]])
assert curves(cam,55)[1]==old_cam_action and ptr(cam.animation_data.action)==old_camera_action_ptr
assert ptr(newcam.data)==old_camera_data_ptr and curves(newcam.data,55)[1]==old_cam_data_action
def native_values(o,path,i):
 f=o.animation_data.action.fcurves.find(path,index=i);assert f
 return np.asarray([f.evaluate(float(n))for n in range(1,841)],dtype='f8')
nloc=np.column_stack([native_values(newcam,'location',i)for i in range(3)])
oloc=np.column_stack([native_values(cam,'location',i)for i in range(3)])
nrot=np.column_stack([native_values(newcam,'rotation_euler',i)for i in range(3)])
orot=np.column_stack([native_values(cam,'rotation_euler',i)for i in range(3)])
assert np.array_equal(nrot,orot)
actual_ortho=native_values(cd,'ortho_scale',0);assert np.max(np.abs(actual_ortho-ortho))<5.e-5
assert np.max(np.abs(nloc-np.asarray([r['matrix_world']for r in corrected_rays])[:,:3,3]))<5.e-5
# Native direct FCurve evaluated source camera-pair projection shifts,
# then exact actual matrix at scene entry.
maxpix=0.;near=float('inf');mind=float('inf');maxd=0.
for i in range(840):
 a0=K['projection'](oloc[i],orot[i],actual_ortho[i],540,920,float(cd.clip_start),float(cd.clip_end),plane)
 a1=K['projection'](nloc[i],nrot[i],actual_ortho[i],540,920,float(cd.clip_start),float(cd.clip_end),plane)
 assert a1['all_sample_rays_hit_plane_in_clip']
 mm=np.asarray(a0['matrix_world']);d0=np.asarray(a1['ray_direction']);delta=mm[:3,:3].T@(nloc[i]-oloc[i])
 maxpix=max(maxpix,float(np.max(np.abs(delta[:2]))*920/actual_ortho[i]))
 near=min(near,a1['minimum_origin_z_m']+d0[2]*float(cd.clip_start)-max_ground)
 dep=float(-d0@nloc[i]);mind=min(mind,dep-world_radius);maxd=max(maxd,dep+world_radius)
assert maxpix<.02 and near>=.2499 and mind>float(cd.clip_start)and maxd<float(cd.clip_end)
# Re-evaluate current native scene once, then select the corrected active
# camera. The original scene camera object and its full action remain
# accessible. All previous native actor states unchanged at this frame.
S.frame_set(entry);bpy.context.view_layer.update()
new_matrix=np.asarray(newcam.matrix_world,dtype='f8');old_matrix=np.asarray(cam.matrix_world,dtype='f8')
assert np.max(np.abs(old_matrix-old_camera_matrix))<3.e-6 and np.max(np.abs(new_matrix[:3,:3]-old_matrix[:3,:3]))<2.e-6
delta=old_matrix[:3,:3].T@(new_matrix[:3,3]-old_matrix[:3,3])
assert np.max(np.abs(delta[:2]))<5.e-5 and abs(delta[2]-9.75)<5.e-5
S.camera=newcam
bpy.context.view_layer.update()
assert np.array_equal(evaluated_before,eval_bed()) # real evaluated current contact surface
# All existing data/parents/actions/transforms unchanged except exact
# object-level ground material assignment. Both previous hidden objects
# remain hidden by their original flags.
assert len(S.objects)==5205 and set(o.name for o in S.objects)-names=={ANN,NEWCAM}
for o in S.objects:
 if o.name in (ANN,NEWCAM):continue
 prior_row=prior[o.name];after=obj_sig(o)
 if o.name==BED:
  assert after['material_slots']==(('OBJECT',ptr(newmat)),);after['material_slots']=prior_row['material_slots']
 assert after==prior_row,o.name
assert ptr(m)==oldmesh and ptr(key)==oldkeys and ptr(key.animation_data.action)==oldaction
for aa,bb0 in zip(mesh(m),(v,e,l,off,sm)):assert np.array_equal(aa,bb0)
assert np.array_equal(cols(b.data,'co',3),b0)and np.array_equal(cols(pressure.data,'co',3),p1)and key_state==(b.name,pressure.name,ptr(pressure.relative_key),float(b.value),float(pressure.value))
assert curves(key,5)[1]==bd and curves(cam,55)[1]==old_cam_action and curves(cam.data,55)[1]==old_cam_data_action and ptr(cam.animation_data.action)==old_camera_action_ptr
assert {ptr(x)for x in D.actions if x.users>0}==old_actions|{ptr(act)} and ptr(S.world)==world and shader_sig(oldmat)==old_shader
assert S.frame_current==entry and( S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera==newcam
assert sha(P)==M and sha(AP)==A and sha(IP)==I
receipt=dict(scope='Separate Persian V4.2 physically corrected orthographic camera and opaque continued-bed native author. No tree biology, growth frame, existing camera data/action or original bed geometry change. New camera copy translates along source optical axis; no tilt, zoom or crop. No native optical acceptance yet.',source_master_sha256=M,source_author_sha256=A,source_identity_sha256=I,source_stock_receipts=STOCK,source_ground_kernel_sha256=KPIN,source_camera_axis_kernel_sha256=CPIN,source_prior_ground_camera_limit_proof_sha256=PRIOR,source_actual_corrected_ray_and_ground_proof_sha256=PURE,actual_original_scene_actors=5203,actual_scene_objects_after=5205,actual_added_camera_object=NEWCAM,actual_added_exterior_actor=ANN,actual_preserved_original_camera_object=cam.name,actual_preserved_original_camera_action_digest=old_cam_action,actual_preserved_shared_camera_data_action_digest=old_cam_data_action,actual_copied_camera_location_BEZIER_handles_explicit_free_to_pin_exact_translation=True,actual_new_camera_native_source_object_action_digest=NH,actual_new_camera_original_ortho_rotation_keys_unchanged=True,actual_original_all_existing_actors_unchanged_except_original_ground_material_override=True,actual_original_bed_mesh_and_both_pressure_keys_unchanged=True,actual_current_evaluated_native_bed_positions_exact=True,actual_original_ground_material_node_graph_byte_value_links_exact=True,actual_original_source_world_and_camera_data_and_actions_exact=True,actual_original_source_other_actor_data_parent_action_refs_exact=True,actual_original_hidden_floor_flags_exact=True,actual_native_all_840_corrected_FCurve_projection_shift_pixels_max=maxpix,actual_native_all_840_corrected_near_clearance_above_existing_soil_m=near,actual_native_all_840_conservative_plant_clip_depth_interval_m=[mind,maxd],actual_native_entry_original_camera_matrix=old_matrix.tolist(),actual_native_entry_corrected_camera_matrix=new_matrix.tolist(),actual_original_source_plant_radius_bound_m=world_radius,actual_corrected_ground_geometry=geo,actual_new_opaque_material=material_plan,actual_active_opaque_surface_nodes=sorted(active),actual_original_bed_and_new_annulus_same_material=True,actual_zero_source_actor_omissions=True,actual_authoring_no_render=True)
au['physical_camera_axis_and_opaque_ground_study']=receipt;au['original_full_profile_camera_before_physical_axis_correction']=cam.name;au['full_profile_camera']=newcam.name;au['master']=out.name;au['status']+=' Separate physical camera-axis opaque ground study'
D.texts.new('Separate physical source camera-axis and opaque continued ground study').write(json.dumps(receipt,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
au['sha256']=sha(out);au['nbytes']=out.stat().st_size
with out.with_suffix('.author.json').open('x')as f0:f0.write(json.dumps(au,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL NATIVE PHYSICAL CAMERA AXIS AND OPAQUE GROUND AUTHOR',au['sha256'],au['nbytes'],flush=True)
