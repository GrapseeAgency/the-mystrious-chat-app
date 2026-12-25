"""Independent exact stock readback of the actual Jacaranda opaque-bed author.
No authored geometry edits, source save, rendering or physical-photo claim.
The previous exact source and all its wood/organ/calendar semantic digests
must survive, as must both real soil relief keys and copied opaque shader.
"""
from pathlib import Path
import json,hashlib,sys,math
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f'
A='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf'
OLD='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
OLDA='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f'
OLDI='e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85'
STOCK='e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e'
PURE='4cb3eccdebafd449a58d97488a0f78b4c1d695f491ed0c3f10711bb5c8ca0f35'
PROOF='b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4'
KERNEL='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
AUTHOR_HELPER='05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b'
STOCK_HELPER='ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453'
FIXED='f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981'
BED='Jacaranda V2 • seamless planted bed'
ANN='Jacaranda V33 • separate opaque exterior loam annulus'
MAT='Jacaranda V33 • local opaque mineral loam continuation'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def prelude(path,pin,marker):
 assert sha(path)==pin
 t=path.read_text();assert t.count(marker)==1
 n={'__name__':'exact_reviewed_native_helper_definitions'}
 exec(compile(t.split(marker)[0],path.name,'exec'),n);return n
def ground(S,D,au,q,K,H,plan):
 g=D.objects[BED];a=D.objects[ANN];m=g.data;am=a.data
 assert g.name==q['actual_source_ground_actor']and m.name==q['actual_source_ground_mesh']and am.name==ANN
 for o in(g,a):
  assert not o.parent and not o.animation_data and not o.modifiers and not o.constraints and not o.hide_render and not o.hide_viewport
  assert np.array_equal(np.asarray(o.matrix_world),np.eye(4)) and len(o.material_slots)==1
 assert g.users_collection[:]==a.users_collection[:]
 oldmat=m.materials[0];newmat=D.materials[MAT]
 assert oldmat.name==q['actual_source_ground_material']and g.material_slots[0].link=='OBJECT'and g.material_slots[0].material==newmat and am.materials[0]==newmat and a.material_slots[0].material==newmat
 assert len(m.materials)==len(am.materials)==1 and not am.shape_keys
 v,e,l,off,sm=H['mesh'](m)
 for k,z in [('vertex_sha256',v),('edge_vertices_sha256',e),('corner_vertices_sha256',l),('face_offsets_sha256',off),('smooth_face_sha256',sm)]:
  assert K['digest'](z)==q['actual_source_ground_'+k],k
 key=m.shape_keys;assert key and key.use_relative and len(key.key_blocks)==2
 b,p=key.key_blocks;assert p.relative_key==b
 qp=q['actual_source_native_relative_soil_shape_proof'];kb=H['cols'](b.data,'co',3);kp=H['cols'](p.data,'co',3)
 for n,z,w in [(b,kb,qp['source_native_relative_shape_key_rows'][0]),(p,kp,qp['source_native_relative_shape_key_rows'][1])]:
  assert n.name==w['name']and K['digest'](z)==w['positions_sha256']
  assert [float(n.slider_min),float(n.slider_max)]==w['native_slider_range']
 assert np.array_equal(kb,v)and np.array_equal(kb[-96:],kp[-96:])
 C,_=H['curves'](key,5)
 assert list(C)==[(qp['source_native_relative_pressure_path'],0)]
 z=next(iter(C.values()));assert K['digest'](z)==qp['source_native_pressure_curve_5_key_handle_coordinate_sha256']
 val=K['eval_bezier'](z.astype('f8'),np.arange(1,841))
 assert K['digest'](val)==qp['source_native_pressure_curve_all_840_values_sha256']
 av,ae,al,ao,as0=H['mesh'](am);qg=q['actual_opaque_bed_candidate_geometry_proof']
 assert av.shape==(480,3)and ae.shape==(864,2)and len(am.polygons)==384
 assert np.array_equal(av[:96],kb[-96:])and np.array_equal(av[:96],kp[-96:])
 for k,z in [('actual_separate_annulus_vertex_sha256',av),('actual_separate_annulus_corner_vertices_sha256',al),('actual_separate_annulus_face_offsets_sha256',ao),('actual_separate_annulus_smooth_face_sha256',as0)]:
  assert K['digest'](z)==qg[k]
 oldnodes,oldlinks=H['shader_sig'](oldmat);newnodes,newlinks=H['shader_sig'](newmat)
 assert oldlinks==sorted(tuple(x)for x in q['actual_original_ground_material_links'])
 assert oldnodes['Texture Coordinate']['coordinate_object']is None
 for name in('Texture Coordinate','Geometry','Noise Texture','Noise Texture.001','Color Ramp','Vector Math','Vector Math.001','Vector Math.002'):
  assert newnodes[name]==oldnodes[name],name
 assert oldnodes['Vector Math']['operation']==oldnodes['Vector Math.001']['operation']=='MULTIPLY'and oldnodes['Vector Math.002']['operation']=='LENGTH'
 actual_old_ramp=oldnodes['Color Ramp']['ramp'][2]
 assert np.array_equal(np.asarray([x[1]for x in actual_old_ramp]),np.asarray([x['rgba']for x in q['actual_original_ground_material_nodes']['Color Ramp']['color_band']]))
 assert abs(oldnodes['Bump']['inputs']['Strength']-.27)<1.e-7
 nt=newmat.node_tree;n=nt.nodes;surf=n['Material Output'].inputs['Surface'];node=n['Principled BSDF']
 active=H['active_surface_nodes'](nt)
 assert sorted(active)==au['local_opaque_continued_ground_study']['actual_new_active_surface_nodes']
 assert 'Transparent BSDF'not in active and 'Mix Shader'not in active and 'Map Range'not in active
 assert len(surf.links)==1 and surf.links[0].from_node==node
 assert node.inputs['Alpha'].default_value==1. and node.inputs['Transmission Weight'].default_value==0. and not node.inputs['Alpha'].is_linked and not node.inputs['Transmission Weight'].is_linked
 for name,values in [('Preserve old native near ground',(5.5,13.,0.,1.)),('Opaque soil distance contrast',(25.,92.,0.,.62))]:
  n0=n[name];assert n0.data_type=='FLOAT'and n0.interpolation_type=='SMOOTHSTEP'and n0.clamp
  assert np.allclose([n0.inputs[k].default_value for k in ('From Min','From Max','To Min','To Max')],values,atol=1.e-7,rtol=0)
 mix=n['Opaque mineral color to distant soft neutral soil'];assert np.allclose(mix.inputs[2].default_value,q['actual_opaque_material_candidate_proposal']['proposed_far_opaque_tint_linear_RGBA'],atol=1.e-7,rtol=0)
 assert mix.blend_type=='MIX'and node.inputs['Base Color'].links[0].from_node==mix
 assert n['Bump'].inputs['Strength'].links[0].from_node==n['Original local bump times distance contrast']
 assert abs(n['Original local bump times distance contrast'].inputs[1].default_value-.27)<1.e-7
 assert n['Texture Coordinate'].object is None
 for name in q['actual_source_hidden_prior_floor_restrict_flags']:
  o=D.objects[name];assert o.hide_render and o.hide_viewport
 cam=S.camera;cd=cam.data
 C,cs=H['curves'](cam,55);L,ls=H['curves'](cd,55)
 assert cs==q['actual_source_camera_object_curve_sha256']and ls==q['actual_source_camera_data_curve_sha256']
 sky=next(x for x in S.world.node_tree.nodes if x.type=='BACKGROUND').inputs['Color'].default_value
 assert np.array_equal(np.asarray(sky),np.asarray(q['actual_source_world_sky_inputs']['Color']))
 # Real evaluated polygon BVH at fixed f474 and exact original whole
 # camera. This is not a hypothetical reference-plane-only intersection.
 S.frame_set(474);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 verts=[];faces=[];trees=[]
 for o in(g,a):
  eo=o.evaluated_get(dg);me=eo.data;assert not eo.hide_render and not eo.hide_viewport
  vv=H['cols'](me.vertices,'co',3);poly=[tuple(x.vertices)for x in me.polygons]
  assert np.array_equal(vv,kp if o==g else av)
  trees.append(BVHTree.FromPolygons([Vector(x)for x in vv],poly,all_triangles=False))
 fc=plan['fixed_camera'];assert fc['shift_x']==fc['shift_y']==0. and fc['portrait_dimensions']==[360,612]
 w=K['matrix_projection'](fc['matrix_world'],fc['ortho_scale_m'],360,612,fc['clip_start_m'],fc['clip_end_m'],float(v[-1,2]))
 assert w['all_sample_rays_hit_plane_in_clip']
 mat=np.asarray(fc['matrix_world']);d=np.asarray(w['ray_direction']);rayrows=[]
 for x in w['samples']:
  u,vv=x['local_frame_xy_m'];ray_o=mat[:3,3]+mat[:3,0]*u+mat[:3,1]*vv;near=float(fc['clip_start_m']);far=float(fc['clip_end_m'])
  origin=Vector(ray_o+d*near);rd=Vector(d).normalized();hits=[]
  for i,t in enumerate(trees):
   loc,norm,index,dist=t.ray_cast(origin,rd,far-near)
   if loc is not None:hits.append((float(dist)+near,i,loc,norm,index))
  assert hits
  dist,i,loc,norm,index=min(hits,key=lambda x:x[0]);assert near<=dist<=far and norm.z>0.
  rayrows.append(dict(sample_local_xy_m=[u,vv],hit_surface=(BED,ANN)[i],distance_m=dist,world_hit=[float(j)for j in loc],normal_z=float(norm.z),face_index=int(index)))
 assert len(rayrows)==9
 return dict(actual_original_ground_mesh_and_key_payload_hashes_exact=True,actual_original_5_key_pressure_all_840_values_exact=True,actual_annulus_mesh_and_both_native_seams_exact=True,actual_old_ground_node_links_and_local_copied_texture_nodes_exact=True,actual_camera_all_native_curve_handles_exact=True,actual_active_opaque_surface_nodes=sorted(active),actual_old_hidden_floor_flags_retained=True,actual_source_evaluated_f474_bed_matches_exact_pressure_key=True,actual_f474_nine_forward_evaluated_triangle_bvh_hits=rayrows,actual_one_new_exterior_annulus=True)
def main():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==10
 out,old,old_author,identity,stock,pure,qpath,kpath,ah,sh=map(Path,args)
 assert not out.exists()and not out.is_symlink()and out.parent.is_dir()
 P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json')
 for p,d in [(P,M),(AP,A),(old,OLD),(old_author,OLDA),(identity,OLDI),(stock,STOCK),(pure,PURE),(qpath,PROOF),(kpath,KERNEL),(ah,AUTHOR_HELPER),(sh,STOCK_HELPER)]:assert sha(p)==d,p.name
 au=read(AP);prev=read(old_author);rp=read(stock);pr=read(pure);q=read(qpath)
 assert au['sha256']==M and au['nbytes']==P.stat().st_size and au['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional'in au['status']
 for key in ('stable_axis_history','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','supported_juvenile_emergence_revision','gradual_dry_leaf_decline_revision','first_displayed_reproductive_crop_revision','structural_living_junction_revision'):
  assert au[key]==prev[key],key
 loc=au['local_opaque_continued_ground_study'];assert loc['source_master_sha256']==OLD and loc['source_author_sha256']==OLDA and loc['source_stock_leaf_wood_sha256']==STOCK
 assert loc['actual_zero_source_actor_omissions']and loc['actual_added_exterior_actor']==ANN and loc['actual_original_all_source_cameras_unchanged']
 assert pr['actual_native_v33_master_sha256']==OLD and rp['native_master_sha256']==OLD
 H=prelude(ah,AUTHOR_HELPER,"\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==3")
 N=prelude(sh,STOCK_HELPER,"\nargs=sys.argv[sys.argv.index('--')+1:];assert len(args)==5")
 K={};exec(compile(kpath.read_bytes(),kpath.name,'exec'),K)
 S=bpy.context.scene;D=bpy.data;assert len(S.objects)==9915 and len(D.objects)>=9915 and not D.libraries
 assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==au['full_profile_camera']
 assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.pixel_aspect_x,S.render.pixel_aspect_y)==(540,920,100,1.,1.)
 camera=N['cam_sha'](S);assert camera==rp['actual_native_camera_native_action_sha256']
 W=au['stable_axis_history'];nodes={w['id']:D.objects[w['native_object']]for w in W};assert len(nodes)==802
 woods={};key_h=hashlib.sha256();nk=0
 for i,w in enumerate(W):
  o=nodes[i];assert o.parent is None and o.type=='MESH'and not o.modifiers and not o.constraints
  woods[o.name]=N['rec'](o,N['channels'](o));key=o.data.shape_keys;assert key and not key.use_relative
  for bb in key.key_blocks:
   z=N['cols'](bb.data,'co',3);key_h.update(N['j']([i,bb.name,len(z),N['h'](z.tobytes())]));nk+=1
 wd=N['digest_rows'](woods);assert nk==31427 and key_h.hexdigest()==pr['actual_native_wood_key_payload_group_sha256']and wd==pr['actual_native_v33_actor_group_sha256']['wood']
 groups={'wood':wd};donor_groups={};counts={'wood':802}
 for kind,key,count in [('leaf','leaf_anchor_witnesses',6128),('flower','flower_anchor_witnesses',2644),('fruit','fruit_anchor_witnesses',320)]:
  vals={};donors={}
  for w in au[key]:
   o=D.objects[w['name']];assert o.type=='MESH'and o.parent==nodes[w['axis']]and o.parent_type=='OBJECT' and not o.modifiers and not o.constraints
   assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
   vals[o.name]=N['rec'](o,N['channels'](o))
   if o.data.name not in donors:donors[o.data.name]=N['geom'](o.data)
  groups[kind]=N['digest_rows'](vals);donor_groups[kind]=N['digest_rows'](donors);counts[kind]=len(vals)
  assert counts[kind]==count and groups[kind]==pr['actual_native_v33_actor_group_sha256'][kind]and donor_groups[kind]==pr['actual_native_v33_shared_organ_geometry_sha256'][kind]
  if kind=='leaf':assert len(donors)==7
 assert sum(counts.values())==9894
 fixed=old.parent/'actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json';assert sha(fixed)==FIXED
 plan=read(fixed);assert plan['native_source_sha256']==OLD and plan['actual_common_whole_plant_bbox_with_margin']
 gp=ground(S,D,au,q,K,H,plan)
 assert sha(P)==M and sha(AP)==A and sha(old)==OLD and sha(old_author)==OLDA and len(S.objects)==9915
 r=dict(scope='Exact actual independent stock reopened opaque-continued-bed study only. No source save, render, final visual quality or taxon certification.',native_master_sha256=M,native_author_sha256=A,exact_previous_master_sha256=OLD,exact_previous_author_sha256=OLDA,exact_previous_stock_sha256=STOCK,exact_previous_pure_geometry_trajectory_sha256=PURE,exact_previous_fixed_camera_plan_sha256=FIXED,exact_ground_pure_source_proof_sha256=PROOF,native_stock=bpy.app.version_string,actual_native_scene_objects=len(S.objects),actual_native_wood_absolute_payload_count=nk,actual_native_wood_key_group_sha256=key_h.hexdigest(),actual_original_all_9894_native_actor_and_organ_curve_groups_exact=groups,actual_original_shared_organ_geometry_groups_exact=donor_groups,actual_native_actor_counts=counts,actual_original_camera_native_action_sha256=camera,actual_native_ground_geometry_and_material_proof=gp,actual_previous_growth_and_leaf_flower_fruit_receipt_source_rows_exact=True,actual_no_source_save_and_no_render=True)
 with out.open('x',encoding='utf-8')as f:f.write(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print('EXACT ACTUAL JAC OPAQUE-BED INDEPENDENT NATIVE STOCK',sha(out),flush=True)
if __name__=='__main__':main()
