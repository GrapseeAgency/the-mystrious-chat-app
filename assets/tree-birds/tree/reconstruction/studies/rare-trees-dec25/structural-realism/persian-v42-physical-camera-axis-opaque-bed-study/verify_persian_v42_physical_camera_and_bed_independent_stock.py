"""Future independent stock readback of actual authored Persian physical
camera and opaque bed derivative. No save, render, hiding or camera edits.
Actual new master/author hashes must be supplied from real native author
and separately root-reviewed. Phase keys or one age framing group.
"""
from pathlib import Path
import hashlib,json,sys
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OLD_MASTER='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
OLD_AUTHOR='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
PURE='386bc1514815872c1a22a3731a1de755844f30e50cb0f29c9f4ef1162de1fc26'
OLD_PROOF='a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad'
RINGS='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
BED='Silk V3 • seamless planted bed';ANN='Silk V4.2 • separate opaque exterior loam annulus';NEWCAM='Silk V4.2 • corrected portrait physical camera axis'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cols(c,k,n,t='f4'):
 a=np.empty(len(c)*n,dtype=t);c.foreach_get(k,a);return a.reshape(-1,n)
def fcurve(o,path,i):
 a=o.animation_data;assert a and a.action
 f=a.action.fcurves.find(path,index=i);assert f and not f.mute
 return f
def controls(f,n):
 assert len(f.keyframe_points)==n and not f.modifiers and all(x.interpolation=='BEZIER'for x in f.keyframe_points)
 a=np.zeros((n,3,3),dtype='f4')
 for j,k in enumerate(('handle_left','co','handle_right')):a[:,j,:2]=cols(f.keyframe_points,k,2)
 return a
def curvehash(o,n):
 a=o.animation_data;assert a and a.action and not a.drivers and not a.nla_tracks
 rows=[]
 for f in a.action.fcurves:rows.append([f.data_path,f.array_index,h(controls(f,n).tobytes())])
 return h(canon(sorted(rows)))
def vectors(o,path):
 return np.column_stack([np.asarray([fcurve(o,path,i).evaluate(float(f))for f in range(1,841)],dtype='f8')for i in range(3)])
def mesh(m):
 v=cols(m.vertices,'co',3);e=cols(m.edges,'vertices',2,'i4');l=cols(m.loops,'vertex_index',1,'i4').reshape(-1)
 off=np.r_[cols(m.polygons,'loop_start',1,'i4').reshape(-1),np.array([len(l)],dtype='i4')].astype('i4')
 s=cols(m.polygons,'use_smooth',1,'?').reshape(-1)
 assert np.array_equal(np.diff(off),cols(m.polygons,'loop_total',1,'i4').reshape(-1))
 return v,e,l,off,s
def compare_mesh(m,q,ann=False):
 v,e,l,o,s=mesh(m)
 if ann:fields=('actual_separate_annulus_vertex_sha256',None,'actual_separate_annulus_corner_vertices_sha256','actual_separate_annulus_face_offsets_sha256','actual_separate_annulus_smooth_face_sha256')
 else:fields=('actual_source_ground_vertex_sha256','actual_source_ground_edge_vertices_sha256','actual_source_ground_corner_vertices_sha256','actual_source_ground_face_offsets_sha256','actual_source_ground_smooth_face_sha256')
 for k,x in zip(fields,(v,e,l,o,s)):
  if k:assert h(x.tobytes())==q[k],k
 return v
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==7
phase,mh,ah,pp,oldpp,rings,out=args;assert phase in ('keys','early','flower','rest')
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');out=Path(out)
assert sha(P)==mh and sha(AP)==ah and sha(Path(pp))==PURE and sha(Path(oldpp))==OLD_PROOF and sha(Path(rings))==RINGS
assert out.parent.is_dir()and not out.exists()and not out.is_symlink()
a=read(AP);p=read(Path(pp));old=read(Path(oldpp));r=a['physical_camera_axis_and_opaque_ground_study']
assert a['sha256']==mh and a['nbytes']==P.stat().st_size and a['species']=='Albizia julibrissin Durazz.'
assert r['source_master_sha256']==OLD_MASTER and r['source_author_sha256']==OLD_AUTHOR and r['source_actual_corrected_ray_and_ground_proof_sha256']==PURE
assert r['actual_original_scene_actors']==5203 and r['actual_scene_objects_after']==5205 and r['actual_original_all_existing_actors_unchanged_except_original_ground_material_override']
assert r['actual_original_bed_mesh_and_both_pressure_keys_unchanged']and r['actual_zero_source_actor_omissions']and r['actual_authoring_no_render']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current;assert not D.libraries and len(S.objects)==5205 and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.camera.name==a['full_profile_camera']==NEWCAM and old['actual_source_profile_camera_name']==a['original_full_profile_camera_before_physical_axis_correction']
new=S.camera;original=D.objects[a['original_full_profile_camera_before_physical_axis_correction']]
assert new.data==original.data and new.animation_data.action!=original.animation_data.action and new.data.type=='ORTHO'
assert new.data.shift_x==new.data.shift_y==0. and new.data.sensor_fit=='AUTO'
assert curvehash(original,55)==old['actual_source_camera_object_curve_sha256'] and curvehash(original.data,55)==old['actual_source_camera_data_curve_sha256']
camera_proof=p['actual_corrected_camera_framing_and_ground_ray_proof']
for row in camera_proof['native_corrected_location_key_arrays']:
 i=row['component'];fo=fcurve(original,'location',i);fn=fcurve(new,'location',i)
 assert h(controls(fo,55).tobytes())==row['original_actual_location_handles_sha256']
 assert h(controls(fn,55).tobytes())==row['corrected_native_float32_location_handles_sha256']
 assert all(k.handle_left_type=='FREE'and k.handle_right_type=='FREE'for k in fn.keyframe_points)
for i in range(3):assert np.array_equal(controls(fcurve(original,'rotation_euler',i),55),controls(fcurve(new,'rotation_euler',i),55))
g=D.objects[BED];ann=D.objects[ANN];m=g.data
assert g.name==old['actual_source_ground_actor'] and m.name==old['actual_source_ground_mesh']
assert not g.hide_render and not g.hide_viewport and not ann.hide_render and not ann.hide_viewport
assert g.material_slots[0].link=='OBJECT'and g.material_slots[0].material==ann.material_slots[0].material and m.materials[0].name==old['actual_source_ground_material']
old_shader=m.materials[0].node_tree
assert sorted((x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier)for x in old_shader.links)==sorted(tuple(x)for x in old['actual_original_ground_material_links'])
nt=g.material_slots[0].material.node_tree;outnode=nt.nodes['Material Output'];assert len(outnode.inputs['Surface'].links)==1 and outnode.inputs['Surface'].links[0].from_node==nt.nodes['Principled BSDF']
seen=set();stack=[outnode]
while stack:
 n=stack.pop()
 if n.name in seen:continue
 seen.add(n.name)
 for s in n.inputs:
  for link in s.links:stack.append(link.from_node)
assert 'Transparent BSDF'not in seen and 'Mix Shader'not in seen
assert nt.nodes['Principled BSDF'].inputs['Alpha'].default_value==1. and nt.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value==0.
b=compare_mesh(m,old);v=compare_mesh(ann.data,p['actual_corrected_opaque_exterior_annulus_geometry_proof'],True)
assert len(b)==3937 and len(v)==480 and len(ann.data.polygons)==384 and len(ann.data.edges)==864
k=m.shape_keys;keys=k.key_blocks;assert k.use_relative and len(keys)==2 and keys[1].relative_key==keys[0]
soil=old['actual_source_native_relative_soil_shape_proof']
for kb,row in zip(keys,soil['source_native_relative_shape_key_rows']):
 x=cols(kb.data,'co',3);assert kb.name==row['name']and h(x.tobytes())==row['positions_sha256']and np.array_equal(x[-96:],v[:96])
assert h(controls(fcurve(k,soil['source_native_relative_pressure_path'],0),5).tobytes())==soil['source_native_pressure_curve_5_key_handle_coordinate_sha256']
coords0=cols(keys[0].data,'co',3);coords1=cols(keys[1].data,'co',3);maxsoil=float(max(np.max(coords0[:,2]),np.max(coords1[:,2])))
# Independent native FCurve evaluation without assuming the author data.
from mathutils import Euler
ol=vectors(original,'location');nl=vectors(new,'location');orr=vectors(original,'rotation_euler');nr=vectors(new,'rotation_euler')
assert np.array_equal(orr,nr)
ortho=np.array([fcurve(original.data,'ortho_scale',0).evaluate(float(f))for f in range(1,841)],dtype='f8')
width,height=S.render.resolution_x,S.render.resolution_y;assert (width,height,S.render.resolution_percentage)==(540,920,100)
lo=float('inf');hi=0.;maxpx=0.;radius=p['actual_source_plant_clip_bound']['actual_global_conservative_world_vertex_radius_m'];clip0=float(new.data.clip_start);clip1=float(new.data.clip_end);near=float('inf')
for i in range(840):
 R=np.asarray(Euler(orr[i],'XYZ').to_matrix(),dtype='f8');d=-R[:,2];local=R.T@(nl[i]-ol[i]);maxpx=max(maxpx,float(np.max(np.abs(local[:2]))*height/ortho[i]))
 assert abs(local[2]-9.75)<5.e-5
 lowz=nl[i,2]-ortho[i]*.5*abs(R[2,1])-ortho[i]*width/height*.5*abs(R[2,0])+clip0*d[2]
 near=min(near,float(lowz-maxsoil));dep=float(-d@nl[i]);lo=min(lo,dep-radius);hi=max(hi,dep+radius)
assert maxpx<.02 and near>=.2499 and lo>clip0 and hi<clip1
actors={w['native_object']:('wood',w)for w in a['stable_axis_history']}
for kind,field in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
 for w in a[field]:
  assert w['name']not in actors;actors[w['name']]=(kind,w)
assert len(actors)==5183
for name,(kind,w)in actors.items():
 o=D.objects[name]
 if kind=='wood':assert not o.parent and not o.constraints and not o.modifiers
 else:assert o.parent==D.objects[a['stable_axis_history'][w['axis']]['native_object']] and o.parent_type=='OBJECT'
result=dict(scope='Independent actual stock readback of native corrected camera and opaque continuation. No native render or source edit. Camera ray geometry and projection checks are not rendered realism or a guarantee original framing was uncropped.',phase=phase,actual_native_master_sha256=mh,actual_native_author_sha256=ah,source_actual_pure_camera_ground_proof_sha256=PURE,actual_source_original_camera_object_preserved=True,actual_source_camera_optics_shared_unchanged=True,actual_native_all_840_location_rotation_and_aperture_controls_verified=True,actual_native_all_840_projection_shift_pixels_max=maxpx,actual_native_all_840_min_near_clearance_above_existing_soil_m=near,actual_native_all_840_conservative_source_plant_depth_m=[lo,hi],actual_source_original_bed_mesh_two_pressure_keys_and_action_exact=True,actual_source_original_and_corrected_ground_seam_exact=True,actual_original_material_graph_retained_with_new_opaque_override=True,actual_native_plant_actors=len(actors),actual_native_objects_total=len(S.objects))
if phase=='keys':
 total=0
 with np.load(rings,allow_pickle=False)as z:
  for i,w in enumerate(a['stable_axis_history']):
   o=D.objects[w['native_object']];key=o.data.shape_keys;d=z[f'axis_{i:04d}_dates'];r0=z[f'axis_{i:04d}_rings']
   assert key and not key.use_relative and len(key.key_blocks)==len(d)
   for j,kb in enumerate(key.key_blocks):assert np.array_equal(cols(kb.data,'co',3),r0[j].reshape(-1,3))
   assert np.array_equal(cols(o.data.vertices,'co',3),r0[0].reshape(-1,3))
   total+=len(d)
 assert total==22731;result['actual_original_absolute_wood_key_payloads_exact']=total
else:
 ds={'early':(1,30,175),'flower':(343,451,534),'rest':(630,738,840)}[phase]
 records=[]
 def hidden(o,f):
  r=fcurve(o,'hide_render',0).evaluate(float(f))>=.5;t=fcurve(o,'hide_viewport',0).evaluate(float(f))>=.5
  assert r==t;return bool(r)
 for f in ds:
  S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  co=original.evaluated_get(dg);cn=new.evaluated_get(dg);mo=np.asarray(co.matrix_world,dtype='f8');mn=np.asarray(cn.matrix_world,dtype='f8')
  R=mo[:3,:3];assert np.max(np.abs(R-mn[:3,:3]))<2.e-6
  dims=np.asarray([(co.data.ortho_scale*width/height),(co.data.ortho_scale)],dtype='f8')
  assert abs(cn.data.ortho_scale-co.data.ortho_scale)<1.e-7
  # For actual evaluated visible plant actors use every actual evaluated
  # world-space AABB corner; no previous framing crop is silently erased.
  xx=[];yy=[];skip=0;actual_visible=0
  for name,(kind,w)in actors.items():
   o=D.objects[name]
   if hidden(o,f)or(o.parent is not None and hidden(o.parent,f)):skip+=1;continue
   ev=o.evaluated_get(dg);mat=np.asarray(ev.matrix_world,dtype='f8')
   if np.max(np.abs(mat[:3,:3]))<1.e-10:skip+=1;continue
   B=np.asarray(ev.bound_box,dtype='f8');assert B.shape==(8,3)and np.isfinite(B).all()
   world=B@mat[:3,:3].T+mat[:3,3]
   q0=(world-mo[:3,3])@R;q1=(world-mn[:3,3])@mn[:3,:3]
   assert np.all((-q1[:,2])>=cn.data.clip_start)and np.all((-q1[:,2])<=cn.data.clip_end)
   xx.append(q0[:,:2]/dims+.5);yy.append(q1[:,:2]/dims+.5);actual_visible+=1
  assert actual_visible+skip==5183 and actual_visible>0
  X=np.concatenate(xx,axis=0);Y=np.concatenate(yy,axis=0);pixel=float(np.max(np.abs((X-Y)*[width,height])))
  assert pixel<.02
  lowX=X.min(0);highX=X.max(0);lowY=Y.min(0);highY=Y.max(0)
  # Independently ray-cast actual evaluated bed AND exterior annulus
  # from each of nine real corrected camera frame sample starts. Do not
  # hide any actors. Direct BVHs test the actual ground beneath actors,
  # not whether a close branch happens to occlude it in the film.
  gb=BVHTree.FromObject(g,dg);ab=BVHTree.FromObject(ann,dg);assert gb and ab
  assert np.array_equal(np.asarray(g.matrix_world),np.eye(4))and np.array_equal(np.asarray(ann.matrix_world),np.eye(4))
  frame=cn.data.view_frame(scene=S);sx=max(float(v.x)for v in frame);sy=max(float(v.y)for v in frame)
  assert abs(sx-dims[0]*.5)<2.e-5 and abs(sy-dims[1]*.5)<2.e-5
  direction=(cn.matrix_world.to_3x3()@Vector((0,0,-1))).normalized();hits=[]
  for x in (-sx,0.,sx):
   for y in (-sy,0.,sy):
    org=cn.matrix_world@Vector((x,y,-float(cn.data.clip_start)))
    assert org.z-maxsoil>=.2499
    r0=gb.ray_cast(org,direction,float(cn.data.clip_end));r1=ab.ray_cast(org,direction,float(cn.data.clip_end))
    cs=[(label,z)for label,z in [('original_native_bed',r0),('opaque_exterior_annulus',r1)]if z[0]is not None]
    assert cs, (f,x,y)
    lab,hit=min(cs,key=lambda z:z[1][3]);assert hit[3]>=0 and hit[3]<=cn.data.clip_end
    hits.append(dict(camera_frame_xy=[x,y],actual_ray_start_z_m=float(org.z),actual_nearest_ground_component=lab,actual_hit_world_xyz_m=list(hit[0]),actual_forward_hit_distance_m=hit[3]))
  records.append(dict(native_source_frame=f,actual_visible_native_plant_actor_count=actual_visible,source_hidden_or_zero_actor_count=skip,actual_source_non_omitted_actor_accounting_count=actual_visible+skip,actual_source_projected_native_visible_bbox_normalized=[lowX.tolist(),highX.tolist()],actual_corrected_projected_native_visible_bbox_normalized=[lowY.tolist(),highY.tolist()],actual_prior_camera_bbox_crop_existing=bool(np.min(lowX)<0. or np.max(highX)>1.),actual_corrected_camera_bbox_crop_existing=bool(np.min(lowY)<0. or np.max(highY)>1.),actual_max_same_evaluated_plant_corner_projection_shift_pixels=pixel,actual_real_ground_BVH_all_nine_forward_hits=hits))
 result['actual_same_native_source_plant_projection_and_ground_ray_rows']=records
 S.frame_set(entry);bpy.context.view_layer.update()
assert sha(P)==mh and sha(AP)==ah and S.camera==new and len(S.objects)==5205
with out.open('x')as f: f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('INDEPENDENT ACTUAL PERSIAN PHYSICAL CAMERA AND BED PROOF',phase,sha(out),flush=True)
