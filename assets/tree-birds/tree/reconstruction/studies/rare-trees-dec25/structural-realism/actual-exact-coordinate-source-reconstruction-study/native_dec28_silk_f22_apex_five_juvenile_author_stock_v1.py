"""Fresh editable static actual Silk f22 five juvenile source and rounded apex.
Original clocks/camera/ground unchanged; fifth parent material-station motion
separate from the original actor action. No full lifecycle/historical claim.
Author and independently reopened stock only; no render."""
from pathlib import Path
import importlib.util,json,hashlib,sys
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;R=D.parent.parent
I=D/'dec28-silk-f22-apex-five-juvenile-native-source-v2';P=I/'silk-f22-apex-five-juvenile-native-source.npz';Jp=I/'silk-f22-apex-five-juvenile-native-source-receipt.json'
PS='e03460dfc73cb02cad58c1626b194eb8070cc14e8c40f2b0612c809fec88934e';JS='1ef3219d3e72602682e858f6be53f498bf12cd61d27e3a36f0c9f479ad356fdc'
PRE=D/'native_dec28_silk_joint_static_f22_author_stock_v1.py';PREH='e18c0085ae4f1b699167d3aa4a3d61e2754d8c0f88ab0be13751d5d19b885a88'
OLD=D/'dec28-silk-joint-static-f22-native-input-v1/joint-static-f22-native-source-receipt.json';OLDH='c8d67829a797c86174ce01bd9222e8e9678776fcb7e8d024d6a0b8dcb68e23b0'
MOT=D/'DEC28-SILK-FIFTH-ORIGINAL-MATERIAL-PARENT-MOTION-PATH-v2.json';MOTH='b24b1fbae74cd7dc523239ef92426ec948b10d24579186ea61bf396b63d1fdd9'
ROOT='000 | actual rooted Silk living apex f22';GROUND='Exact original Silk planted loam';AFF='Positive original young height field';FIFTH='Actual fifth material station parent translation'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
S=importlib.util.spec_from_file_location('prior_verified_silk_native_helpers',need(PRE,PREH));N=importlib.util.module_from_spec(S);S.loader.exec_module(N)
def inputs():
 J=json.loads(need(Jp,JS).read_bytes());K=json.loads(need(OLD,OLDH).read_bytes());assert J['actual_new_source_pass']and not J['actual_new_held']and J['frame']==22 and K['source_static_f22']
 for p,h in J['source_hashes'].items():need(D/p,h)
 for p,h in K['source_inputs'].items():need(R/p,h)
 Z=dict(np.load(need(P,PS),allow_pickle=False));assert set(Z)==set(J['actual_source_array_members'])
 for k,v in Z.items():assert list(v.shape)==J['actual_source_array_members'][k]['shape']and hd(v)==J['actual_source_array_members'][k]['sha256']
 H=json.loads(need(MOT,MOTH).read_bytes());assert H['held']=='Strict contact at candidate new keys and all intervening poses not executed; existing four source samples pass with direct target translation. Original old mature-like fifth morphology and full lifecycle unqualified.'and H['actual_station']==.192 and H['proposed_key_count']==59
 M=np.asarray([[x['frame'],*x['pre_growth_parent_translation_xyz_m']]for x in H['proposed_keys']],dtype='f4')
 assert len(M)==59 and np.all(np.diff(M[:,0])>0)
 f=22.;F=Z['action_frames'];loc=np.asarray([np.interp(f,F,Z['actor_0004_location'][:,n])for n in range(3)],dtype='f4');delta=M[M[:,0]==f,1:];assert len(delta)==1 and np.max(abs(loc+delta[0]-Z['fifth_fresh_carrier_location_xyz']))<1e-7
 return J,K,Z,M
def clock():
 gp=json.loads(need(D/'actual-silk-young-vertical-growth-field-v1.json','0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2').read_bytes());c=np.asarray(gp['actual_positive_monotone_growth_clock'],dtype='f4');plane=np.float32(gp['actual_fixed_initial_original_ground_plane_m']);assert hd(c)==gp['actual_growth_clock_sha256'];return c,plane
def material(root,bark,greens,J,K,Z):
 # Exact same independently stocked green cortex material, new apex inherits
 # living cortical weight. No reweathering or adult bark on young bud.
 return N.green_cortex(root,bark,greens,K,{'sample_frames':np.asarray([22.],dtype='f4'),'living_cortex_weights':Z['compact_living_cortex_mask'][None]})
def build(J,K,Z,M):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.frame_start=scene.frame_end=22;scene.render.fps=24;scene.render.resolution_x=384;scene.render.resolution_y=682;scene.render.resolution_percentage=100
 src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837');bark,sand,greens=N.original_materials(src);N.lighting();cp=N.build_camera(K)
 root=N.link(ROOT,N.mesh(ROOT,Z['compact_apex_root_world'],Z['compact_apex_root_triangles'].tolist()))
 for p in root.data.polygons:p.use_smooth=True
 material(root,bark,greens,J,K,Z)
 ground=N.link(GROUND,N.mesh(GROUND,Z['ground_basis'],N.face_rows(Z['ground_faces_flat'],Z['ground_face_offsets'])));ground.data.materials.append(sand)
 ground.shape_key_add(name='Exact original planted loam');k=ground.shape_key_add(name='Original relative pressure');k.data.foreach_set('co',Z['ground_pressure'].reshape(-1));k.value=float(Z['ground_pressure_samples'])
 c,plane=clock();group=N.link(AFF,None);a=N.action(group,'Original positive young growth clock');N.points(a.fcurves.new('scale',index=2),c);N.points(a.fcurves.new('location',index=2),np.column_stack((c[:,0],plane*(1-c[:,1]))))
 fifth=N.link(FIFTH,None);fifth.parent=group;fifth.matrix_parent_inverse=Matrix.Identity(4);a=N.action(fifth,'Actual separate fifth station 59 source keys')
 for j in range(3):N.points(a.fcurves.new('location',index=j),M[:,[0,j+1]])
 for i,(row,key) in enumerate(zip(K['actual_root0_actors'],('first','second','third','fourth','fifth'))):
  name=row['actor']['name'];tag=f'actor_{i:04d}';m=N.mesh('Actual juvenile '+key+' donor f22',Z[key+'_local_positions'],Z[key+'_triangles'].tolist());o=N.link(name,m)
  if i<2:m.materials.append(greens[2]) # independently witnessed prior material role
  else:
   for ma in greens:m.materials.append(ma)
   m.polygons.foreach_set('material_index',Z[key+'_material_indices'])
  o.parent=fifth if i==4 else group;o.matrix_parent_inverse=Matrix.Identity(4);o.rotation_mode='XYZ';a=N.action(o,name+' | original source action clock')
  for path,field in (('location','location'),('rotation_euler','rotation'),('scale','scale')):
   for j in range(3):N.points(a.fcurves.new(path,index=j),np.column_stack((Z['action_frames'],Z[tag+'_'+field][:,j])))
  for path in ('hide_render','hide_viewport'):N.points(a.fcurves.new(path,index=0),Z[tag+'_gate'],'CONSTANT')
  o['Actual original material station']=row['actor']['station'];o['Actual original source nominal first']=row['actor']['first']
 scene['Scope']='Distinct actual static f22 only; all original source actions and new material parent path retained, no full lifecycle.'
 bpy.data.texts.new('Actual source composition').write(json.dumps(dict(source_array_sha256=PS,source_receipt_sha256=JS,scope=J['scope']),ensure_ascii=False))
 scene.frame_set(22);bpy.context.view_layer.update();return cp
def world(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh()
 try:
  x=N.coords(m.vertices).astype('f8');A=np.asarray(e.matrix_world,dtype='f8');return x@A[:3,:3].T+A[:3,3]
 finally:e.to_mesh_clear()
def verify(J,K,Z,M):
 S=bpy.context.scene;assert (S.frame_start,S.frame_end,S.render.fps)==(22,22,24);S.frame_set(22);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 root=bpy.data.objects[ROOT];ground=bpy.data.objects[GROUND];group=bpy.data.objects[AFF];fifth=bpy.data.objects[FIFTH]
 assert S.camera.name==K['original_camera_name']and S.camera.data.type=='ORTHO'
 assert root.data.shape_keys is None and np.array_equal(N.coords(root.data.vertices),Z['compact_apex_root_world'])and [list(p.vertices)for p in root.data.polygons]==Z['compact_apex_root_triangles'].tolist()
 re=float(np.max(abs(world(root,dg)-Z['compact_apex_root_world'])));assert re<5e-7
 green=N.verify_green(root,K,{'sample_frames':np.asarray([22.],dtype='f4'),'living_cortex_weights':Z['compact_living_cortex_mask'][None]})
 G=ground.data.shape_keys;assert np.array_equal(N.coords(G.key_blocks[0].data),Z['ground_basis'])and np.array_equal(N.coords(G.key_blocks[1].data),Z['ground_pressure'])and [list(p.vertices)for p in ground.data.polygons]==N.face_rows(Z['ground_faces_flat'],Z['ground_face_offsets'])
 gp=float(G.key_blocks[1].value);assert abs(gp-float(Z['ground_pressure_samples']))<2e-7;want=Z['ground_basis'].astype('f8')+gp*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'));ge=float(np.max(abs(world(ground,dg)-want)));assert ge<5e-7
 c,plane=clock();a=group.animation_data.action;assert len(a.fcurves)==2 and np.array_equal(N.fcread(a.fcurves.find('scale',index=2)),c)and np.array_equal(N.fcread(a.fcurves.find('location',index=2)),np.column_stack((c[:,0],plane*(1-c[:,1]))))
 assert abs(float(group.scale.z)-J['actual_original_growth'])<2e-7 and fifth.parent==group and np.array_equal(np.asarray(fifth.matrix_parent_inverse),np.eye(4));a=fifth.animation_data.action;assert len(a.fcurves)==3
 for j in range(3):assert np.array_equal(N.fcread(a.fcurves.find('location',index=j)),M[:,[0,j+1]])
 rows=[]
 for i,(row,key) in enumerate(zip(K['actual_root0_actors'],('first','second','third','fourth','fifth'))):
  name=row['actor']['name'];tag=f'actor_{i:04d}';o=bpy.data.objects[name];assert o.parent==(fifth if i==4 else group)and np.array_equal(np.asarray(o.matrix_parent_inverse),np.eye(4))and not o.hide_render and not o.hide_viewport
  assert np.array_equal(N.coords(o.data.vertices),Z[key+'_local_positions'])and [list(p.vertices)for p in o.data.polygons]==Z[key+'_triangles'].tolist()
  if i>=2:
   mi=np.empty(len(o.data.polygons),dtype='i4');o.data.polygons.foreach_get('material_index',mi);assert np.array_equal(mi,Z[key+'_material_indices'])
  a=o.animation_data.action;assert len(a.fcurves)==11
  for path,field in (('location','location'),('rotation_euler','rotation'),('scale','scale')):
   for j in range(3):assert np.array_equal(N.fcread(a.fcurves.find(path,index=j)),np.column_stack((Z['action_frames'],Z[tag+'_'+field][:,j])))
  for path in ('hide_render','hide_viewport'):assert np.array_equal(N.fcread(a.fcurves.find(path,index=0),'CONSTANT'),Z[tag+'_gate'])
  xyz=world(o,dg);err=float(np.max(abs(xyz-Z[key+'_world_positions'])));assert err<(5e-7 if i==0 else 3e-6),(i,err)
  rows.append(dict(actor=name,actual_world_error_m=err,actual_world_bounds_m=[xyz.min(0).tolist(),xyz.max(0).tolist()],source_clock_sha256=hd(Z[tag+'_location'])))
 # Source city portrait retained exactly from prior independently stock.
 prior=json.loads(need(D/'dec28-silk-early-green-one-pair-native-v1/early-source-specimen-stock-receipt.json','30c0cd3d04f7910b82a8a49c76605c3a64a7c9aa697edfe9798d4c8ea18e178d').read_bytes());p=next(x for x in prior['actual_sampled_native_world_rows']if x['frame']==22.)
 assert [list(x)for x in S.camera.matrix_world]==p['camera_matrix_world']and float(S.camera.data.ortho_scale)==p['camera_ortho_scale'] and len([o for o in S.objects if o.type=='MESH'])==7
 return dict(actual_root_source_world_error_m=re,actual_ground_source_world_error_m=ge,actual_green_source=green,actual_fifth_parent_motion_sha256=hd(M),actual_five_leaf_world_witnesses=rows,actual_portrait_matrix=[list(x)for x in S.camera.matrix_world],actual_portrait_ortho_scale=float(S.camera.data.ortho_scale),actual_portrait_signature=N.camera_signature(S.camera))
def main(mode,out,ms,ars,permit):
 assert mode in ('author','stock')and permit=='ROOT_COORDINATED_DEC28_SILK_F22_APEX_FIVE_JUVENILE_V1_'+mode.upper()+'_ONLY'
 assert out==D/'dec28-silk-f22-apex-five-juvenile-native-v1'and out.is_dir()and bpy.app.version[:3]==(4,3,2)
 J,K,Z,M=inputs();master=out/'Persian-Silk-f22-Apex-Five-Juvenile-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir());cp=build(J,K,Z,M);proof=verify(J,K,Z,M);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False)
  ar.write_text(json.dumps(dict(scope='Fresh actual static f22 apex and five juvenile; no historical or full lifecycle/visual claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,actual_original_source_camera_witness=cp,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);assert Path(bpy.data.filepath).resolve()==master and not sr.exists();A=json.loads(ar.read_bytes());assert A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms and A['actual_source_input_sha256']==PS and A['actual_source_receipt_sha256']==JS;proof=verify(J,K,Z,M);assert proof==A['actual_stock_observations'];need(master,ms)
  sr.write_text(json.dumps(dict(scope='Independent existing-file stock of actual fresh Silk f22 static, no save/render.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
