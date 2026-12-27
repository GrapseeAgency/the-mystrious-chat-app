"""Root-only distinct actual native Silk artistic ecology stage after
independently stocked integrated cortical bark master. Preserve original
root/wood/organ source geometry/actions, actual old terrain and grass
meshes/clocks. Root-specific physically scaled cortex normal relief +
humic loam material, one new true individual blade geometry actor with
exact old terrain pressure clock copied, independent gradual growth.
Native independent stock/optics required; no final art claim."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import readfc,set_points
from native_actual_silk_early_apical_bud_local_delta_v2 import graph
from build_actual_silk_root_cortical_relief_material_v1 import build as relief,ROOTMAT
from build_actual_silk_ecological_soil_and_grass_materials_v2 import build_soil,build_blades,SOIL,GRASS,ATTR
from author_actual_silk_cortical_bark_v2 import MAT
NAME='Actual Silk ecological understory | rooted blades'
BASIS='Actual young rooted blade basis'
PRESS='Actual original bed pressure on rooted blades'
GROW='Actual gradual living blade expansion'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def fc_sig(f):
 return dict(actual_co_sha256=hd(coords(f.keyframe_points,'co',2)),actual_handle_left_sha256=hd(coords(f.keyframe_points,'handle_left',2)),actual_handle_right_sha256=hd(coords(f.keyframe_points,'handle_right',2)),actual_interpolation=[x.interpolation for x in f.keyframe_points],actual_handle_left_types=[x.handle_left_type for x in f.keyframe_points],actual_handle_right_types=[x.handle_right_type for x in f.keyframe_points],actual_extrapolation=f.extrapolation)
def obj_sig(o):
 a=o.animation_data.action if o.animation_data else None
 return dict(name=o.name,data=o.data.name if o.data else None,parent=o.parent.name if o.parent else None,action=a.name if a else None,material_slots=len(o.material_slots)if o.type=='MESH'else 0,source_collection_names=sorted(c.name for c in o.users_collection))
def old_ground_verify(O,on):
 rows=[]
 with np.load(on,allow_pickle=False)as z:
  for r in O['rows']:
   o=bpy.data.objects[r['actor']];m=o.data;k=r['archive_tag'];assert m.name==r['mesh'] and o.parent is None and np.array_equal(np.asarray(o.matrix_world,dtype='f8'),np.eye(4))
   assert np.array_equal(coords(m.vertices,'co',3),z[k+'_positions'])
   c=z[k+'_corners'];off=z[k+'_offsets'];assert [tuple(f.vertices)for f in m.polygons]==[tuple(c[off[j]:off[j+1]])for j in range(len(off)-1)]
   if r['actual_material_index_sha256']:assert hd(np.asarray([f.material_index for f in m.polygons],dtype='i4'))==r['actual_material_index_sha256']
   if r['actual_shape_keys']:
    assert m.shape_keys and len(m.shape_keys.key_blocks)==len(r['actual_shape_keys'])
    for b,x in zip(m.shape_keys.key_blocks,r['actual_shape_keys']):assert b.name==x['name']and hd(coords(b.data,'co',3))==x['sha256']
    a=m.shape_keys.animation_data.action;assert len(a.fcurves)==len(r['actual_shape_action_curves'])
    for x in r['actual_shape_action_curves']:
     f=a.fcurves.find(x['path']);assert hd(coords(f.keyframe_points,'co',2))==x['sha256']
   rows.append(dict(actor=o.name,actual_old_mesh=m.name,actual_old_raw_mesh_sha256=r['actual_positions_sha256'],actual_old_shape_key_count=len(r['actual_shape_keys']),actual_old_material_slots=[x.name for x in m.materials]))
 return rows
def main(mode,master,ms,rs,plan,ps,full,fs,out,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_SILK_ROOT_CORTEX_GROUND_ECOLOGY_'+mode.upper()+'_ONLY'and sha(master)==ms and Path(bpy.data.filepath).resolve()==master and sha(plan)==ps and sha(full)==fs and not out.exists()
 P=json.loads(plan.read_bytes());F0=json.loads(full.read_bytes());assert P['actual_full_root_swept_exclusion_and_slab_pass']and F0['actual_full_source_face_swept_root_mineral_slab_pass']and F0['actual_new_source_sha256']==ps and F0['actual_actual_source_faces']==18970
 n=plan.parent/'actual-silk-ecological-groundcover-source-v1.npz';assert sha(n)==P['actual_source_numeric_archive_sha256'];z=np.load(n,allow_pickle=False);V=z['basis'];Y=z['growth'];Q=z['pressure'];F=z['faces'];A=z['foliar_attribute'];assert len(V)==34146 and len(F)==18970 and len(A)==len(V)
 op=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';assert sha(op)==P['actual_old_ground_ecology_sha256'];O=json.loads(op.read_bytes());on=op.parent/'actual-silk-ground-ecology-numeric-v3.npz';assert sha(on)==O['actual_numeric_archive_sha256']
 a=json.loads(master.with_suffix('.author.json').read_bytes());assert a['sha256']==ms;hist=a['stable_axis_history'];assert len(hist)==576
 root=bpy.data.objects[hist[0]['native_object']];bed=bpy.data.objects['Silk V3 • seamless planted bed'];oldgrass=bpy.data.objects['Native uneven grass and shallow pebbles'];S=bpy.context.scene
 oldbed_mat=bpy.data.materials['Silk V3 • rooted seamless loam'];oldroot_mat=bpy.data.materials[MAT]
 nativeold=old_ground_verify(O,on);oldpressure=bed.data.shape_keys.animation_data.action;assert len(oldpressure.fcurves)==1;oldfc=oldpressure.fcurves[0];old_sig=fc_sig(oldfc)
 assert oldfc.data_path=='key_blocks["Gradual soil relief beside expanding true roots"].value'and old_sig['actual_co_sha256']=='d2ec555a4a62c3ebb2dc359d71549bc2514a7cb715e446d8fe6456a9071f7e90'
 # Verify exact all original parent actor identity routes and no data replacement.
 before={o.name:obj_sig(o)for o in S.objects if o.name!=NAME}
 if mode=='author':
  r=D/'actual-silk-integrated-cortical-bark-native-stock-v1/actual-integrated-cortical-bark-stock-receipt.json';assert sha(r)==rs;R=json.loads(r.read_bytes());assert R['actual_native_master_sha256']==ms and R['actual_integrated_cortical_bark_stock_pass']
  assert root.data.materials[0]==oldroot_mat and bed.data.materials[0]==oldbed_mat and NAME not in bpy.data.objects
  rm=relief(root);sm=build_soil(bed);gm=build_blades()
  mesh=bpy.data.meshes.new(NAME);mesh.from_pydata(V.tolist(),[],F.tolist());mesh.update();mesh.materials.append(gm)
  for f in mesh.polygons:f.use_smooth=True
  at=mesh.attributes.new(ATTR,'FLOAT_VECTOR','POINT');at.data.foreach_set('vector',A.reshape(-1))
  grass=bpy.data.objects.new(NAME,mesh);S.collection.objects.link(grass);grass.shape_key_add(name=BASIS,from_mix=False);k=grass.shape_key_add(name=PRESS,from_mix=False);k.data.foreach_set('co',Q.reshape(-1));k=grass.shape_key_add(name=GROW,from_mix=False);k.data.foreach_set('co',Y.reshape(-1))
  sk=mesh.shape_keys;sk.animation_data_create();act=oldpressure.copy();act.name='Actual soil pressure + local blade growth';sk.animation_data.action=act
  f=act.fcurves[0];assert fc_sig(f)==old_sig;f.data_path=f'key_blocks["{PRESS}"].value'
  grow=act.fcurves.new(f'key_blocks["{GROW}"].value',index=0);set_points(grow,np.asarray(P['actual_growth_weight_source_clock'],dtype='f4'),'LINEAR')
 else:
  r=master.parent/'actual-silk-root-cortex-ground-ecology-author-receipt.json';assert sha(r)==rs;R=json.loads(r.read_bytes());assert R['actual_saved_master_sha256']==ms and R['actual_native_ecological_artist_author_pass']
  rm=root.data.materials[0];sm=bed.data.materials[0];grass=bpy.data.objects[NAME];mesh=grass.data;gm=mesh.materials[0];sk=mesh.shape_keys
  assert graph(rm.node_tree)==R['actual_root_relief_node_graph_sha256']and graph(sm.node_tree)==R['actual_soil_node_graph_sha256']and graph(gm.node_tree)==R['actual_new_grass_node_graph_sha256']
 assert root.data.materials[0]==rm and rm.name==ROOTMAT and bed.data.materials[0]==sm and sm.name==SOIL and oldbed_mat.use_fake_user and gm.name==GRASS and grass.parent is None and not grass.modifiers and mesh.name==NAME
 assert before=={o.name:obj_sig(o)for o in S.objects if o.name!=NAME}
 if mode=='stock':assert before==R['actual_original_actor_identity_routes']
 assert np.array_equal(coords(mesh.vertices,'co',3),V)and [tuple(f.vertices)for f in mesh.polygons]==[tuple(x)for x in F]and np.array_equal(coords(mesh.attributes[ATTR].data,'vector',3),A)
 assert sk.use_relative and [b.name for b in sk.key_blocks]==[BASIS,PRESS,GROW]and all(np.array_equal(coords(b.data,'co',3),x)for b,x in zip(sk.key_blocks,(V,Q,Y)))
 act=sk.animation_data.action;assert len(act.fcurves)==2;f=act.fcurves.find(f'key_blocks["{PRESS}"].value');assert fc_sig(f)==old_sig and fc_sig(oldfc)==old_sig
 grow=act.fcurves.find(f'key_blocks["{GROW}"].value');assert np.array_equal(readfc(grow,'LINEAR'),np.asarray(P['actual_growth_weight_source_clock'],dtype='f4'))
 frame0=S.frame_current;rows=[]
 for k in (1.,43.5,108.,220.5,245.,338.,451.,738.,840.):
  S.frame_set(int(k),subframe=k-int(k));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=grass.evaluated_get(dg);me=ev.to_mesh()
  try:
   w=float(oldfc.evaluate(k));g=float(grow.evaluate(k));assert abs(float(f.evaluate(k))-w)<1e-8 and 0<=w<=1.000001 and 0<=g<=1.000001
   want=V.astype('f8')+w*(Q.astype('f8')-V)+g*(Y.astype('f8')-V);got=coords(me.vertices,'co',3);err=float(np.max(np.abs(got.astype('f8')-want)));assert got.shape==want.shape and err<5e-6,(k,err)
   rows.append(dict(frame=k,actual_original_soil_pressure_weight=w,actual_new_independent_blade_growth_weight=g,actual_native_new_grass_source_max_world_residual_m=err))
  finally:ev.to_mesh_clear()
 S.frame_set(frame0);assert fc_sig(oldfc)==old_sig
 verify=old_ground_verify(O,on)
 for b0,b1 in zip(nativeold,verify):assert {k:v for k,v in b0.items()if k!='actual_old_material_slots'}=={k:v for k,v in b1.items()if k!='actual_old_material_slots'}
 assert oldgrass.data.materials[0].name=='Dry ground blades, low saturation'and oldgrass.data.materials[1].name=='Quartz and weathered small pebbles'
 report=dict(scope='Actual native Silk physical-scale root cortex relief shader, organic loam active bed material copy, one actual new individual curved rooted blade mesh with original terrain pressure action exact duplicate handles and separately gradual blade growth. Original root/wood/organ actions/routes and old grass/soil source meshes untouched; no final art.',actual_ecological_source_sha256=ps,actual_full_face_source_sha256=fs,actual_old_ground_source_sha256=sha(op),actual_original_actor_identity_routes=before,actual_root_relief_node_graph_sha256=graph(rm.node_tree),actual_soil_node_graph_sha256=graph(sm.node_tree),actual_new_grass_node_graph_sha256=graph(gm.node_tree),actual_original_ground_pressure_curve_signature=old_sig,actual_new_native_individual_blades=P['actual_new_individual_blades'],actual_new_native_grass_vertices=len(V),actual_new_native_grass_faces=len(F),actual_actual_source_pose_samples=rows,actual_original_ground_meshes_preserved=verify,actual_final_artistic_acceptance_held=True)
 if mode=='stock':out.write_text(json.dumps(dict(**report,actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_native_ecological_artist_stock_pass=True),indent=2)+'\n');return
 a['distinct_actual_silk_root_cortex_ground_ecology_v1']=report;a['master']=out.name;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');(out.parent/'actual-silk-root-cortex-ground-ecology-author-receipt.json').write_text(json.dumps(dict(**report,actual_native_parent_sha256=ms,actual_native_prior_stock_sha256=rs,actual_saved_master_sha256=sha(out),actual_saved_master_bytes=out.stat().st_size,actual_saved_author_sha256=sha(out.with_suffix('.author.json')),actual_native_ecological_artist_author_pass=True),indent=2)+'\n')
if __name__=='__main__':
 mode,m,h,r,p,ps,f,fs,o,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(m).resolve(),h,r,Path(p).resolve(),ps,Path(f).resolve(),fs,Path(o).resolve(),permit)
