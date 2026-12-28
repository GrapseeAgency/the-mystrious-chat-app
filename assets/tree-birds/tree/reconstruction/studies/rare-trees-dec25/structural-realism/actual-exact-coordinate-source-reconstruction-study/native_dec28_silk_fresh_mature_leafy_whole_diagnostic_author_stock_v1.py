"""Root-coordinated native diagnostic mature leafy source f451 only.
Shared exact true compound distal donors, small physical adaptive root
patches, original corrected/owned canopy scaffold, separate held root
candidate and exact old grade. No native full-lifecycle or art claim."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
P=D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3';Jp=P/'fresh-silk-complete-adult-seasonal-source-assembly-receipt.json';Ap=P/'fresh-silk-complete-adult-seasonal-source-assembly.npz'
JS='22c016ec120306390117e76bb739c3ce5348d08abe303ca8d5d92561cb238992';AS='2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32'
H=D/'native_dec28_silk_joint_static_f22_author_stock_v1.py';S=importlib.util.spec_from_file_location('actual_old_silk_helpers',need(H,'e18c0085ae4f1b699167d3aa4a3d61e2754d8c0f88ab0be13751d5d19b885a88'));N=importlib.util.module_from_spec(S);S.loader.exec_module(N)
CAM='Whole adult diagnostic | consistent seasonal framing';ROOT='Candidate basal crown | independent prior root diagnostic, held';GROUND='Exact original mature soil pressure'
def inputs():
 J=json.loads(need(Jp,JS).read_bytes());A=dict(np.load(need(Ap,AS),allow_pickle=False))
 assert J['actual_native_and_complete_lifecycle_held']and J['actual_leaf_internal_material_parent_supports_qualified']and J['actual_fresh_leaf_distal_shared_instance_partition']
 for k,v in A.items():assert hd(v)==J['actual_array_hashes'][k]
 for p,h in J['source_hashes'].items():need(R/p,h)
 cw=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4/fresh-silk-mature-whole-canopy-common-subset-source.npz';cp=D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz';C=dict(np.load(need(cw,'f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a'),allow_pickle=False));P=dict(np.load(need(cp,'0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a'),allow_pickle=False))
 assert A['source_frames'][0]==C['source_frames'][0]==451 and len(C['source_actor_ids'])==2690 and np.all(C['source_actor_gate'][0])and np.all(C['source_actor_open_fraction'][0]==1) and not np.any(C['source_actor_generation'][0])
 K=json.loads(need(D/'dec28-silk-joint-static-f22-native-input-v1/joint-static-f22-native-source-receipt.json','c8d67829a797c86174ce01bd9222e8e9678776fcb7e8d024d6a0b8dcb68e23b0').read_bytes())
 return J,A,C,P,K
def tube(N0,M):
 F=[]
 for i in range(N0-1):
  for j in range(M):
   k=(j+1)%M;F.append([i*M+j,i*M+k,(i+1)*M+k,(i+1)*M+j])
 F.extend([list(range(M-1,-1,-1)),list(range((N0-1)*M,N0*M))]);return F
def obj(n,v,f,mat,collection=None):
 m=N.mesh(n,v,f)
 for x in mat:m.materials.append(x)
 o=bpy.data.objects.new(n,m);(collection or bpy.context.scene.collection).objects.link(o);return o
def matidx(m,a):m.polygons.foreach_set('material_index',a)
def readmat(m):
 x=np.empty(len(m.polygons),dtype='i4');m.polygons.foreach_get('material_index',x);return x
def pose(C,i):
 M=np.eye(4);M[:3,:3]=C['source_actor_world_basis'][0,i];M[:3,3]=C['source_actor_world_locations'][0,i];return M
def root_patch(P,C,i):
 k=int(C['source_actor_donor_variants'][i]);tag=f'donor_{k}';v=P[tag+'_root_vertices'].copy();ids=P[tag+'_root_adaptive_vertex_indices'];c=v[int(P[tag+'_root_center_vertex_index'])];q=float(C['source_actor_parent_radius_and_petiole_base'][0,i,2]);v[ids]=c+(v[ids]-c)*q;return v
def build(J,A,C,P,K):
 bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.name='Fresh mature Albizia whole leafy f451 DIAGNOSTIC';S.frame_start=S.frame_end=451;S.render.fps=24;S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S['Scope']='Source-backed mature leafy diagnostic only; basal root and global source collision/art held';S['Historical source untouched']=True
 bark,sand,greens=N.original_materials(need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837'));N.lighting();oldcam=N.build_camera(K);cam=bpy.data.cameras.new(CAM);cam.type='ORTHO';cam.clip_start=.004;cam.clip_end=450.;cam.ortho_scale=J['fresh_whole_adult_diagnostic_camera']['ortho_scale_m'];o=N.link(CAM,cam);o.matrix_world=Matrix(A['fresh_whole_adult_compare_camera_world']);S.camera=o
 hidden=bpy.data.collections.new('Original mature basal wood source | hidden custody');S.collection.children.link(hidden)
 # Original corrected/owned full adult wood geometry every axis retained.
 # Show candidate integrated basal crown INSTEAD of the seven original
 # basal meshes to avoid stacked visible duplicates; original source
 # objects remain exact hidden. This candidate is NOT a qualified root.
 for i,(nr,ns)in enumerate(C['actual_wood_ring_shapes']):
  lo,hi=C['actual_wood_ring_offsets'][i:i+2];n=f'Actual wood axis {i:03d}';v=C['actual_wood_ring_world'][0,lo:hi];o=obj(n,v,tube(int(nr),int(ns)),[bark],hidden if i<7 else None)
  if i<7:o.hide_render=True;o.hide_viewport=True
  for p in o.data.polygons:p.use_smooth=len(p.vertices)<8
 o=obj(ROOT,A['separate_old_integrated_root_candidate_world'][0],N.face_rows(A['separate_old_integrated_root_candidate_faces'],A['separate_old_integrated_root_candidate_offsets']),[bark]);o['Source scope']='Prior integrated basal root candidate; full contact and visual hold'
 for p in o.data.polygons:p.use_smooth=len(p.vertices)<8
 o=obj(GROUND,A['exact_original_ground_selected_world'][0],N.face_rows(A['exact_original_ground_face_corners'],A['exact_original_ground_face_offsets']),[sand]);o['Exact original pressure']=float(A['exact_original_ground_selected_weights'][0])
 donors={}
 for k in range(2,7):
  tag=f'donor_{k}';m=N.mesh(tag+' | shared entire physical compound organ',P[tag+'_distal_vertices'],P[tag+'_distal_triangles'].tolist())
  for x in greens:m.materials.append(x)
  matidx(m,P[tag+'_distal_material_indices']);donors[k]=m
 for i,actor in enumerate(C['source_actor_ids']):
  k=int(C['source_actor_donor_variants'][i]);tag=f'donor_{k}';name=f'Fresh adult compound leaf {int(actor):04d}';m=donors[k];o=N.link(name,m);M=Matrix(pose(C,i));o.matrix_world=M
  p=obj(f'Fresh true material pulvinus root {int(actor):04d}',root_patch(P,C,i),P[tag+'_root_triangles'].tolist(),greens);matidx(p.data,P[tag+'_root_material_indices']);p.matrix_world=M
 S.frame_set(451);bpy.context.view_layer.update();return oldcam
def verify(J,A,C,P,K):
 S=bpy.context.scene;assert S.frame_start==S.frame_end==451 and S.camera.name==CAM;S.frame_set(451);bpy.context.view_layer.update()
 def exact(o,V,F):assert np.array_equal(N.coords(o.data.vertices),V)and [list(p.vertices)for p in o.data.polygons]==F
 for i,(nr,ns)in enumerate(C['actual_wood_ring_shapes']):
  a,b=C['actual_wood_ring_offsets'][i:i+2];o=bpy.data.objects[f'Actual wood axis {i:03d}'];exact(o,C['actual_wood_ring_world'][0,a:b],tube(int(nr),int(ns)));assert o.hide_render==(i<7) and o.hide_viewport==(i<7)
 exact(bpy.data.objects[ROOT],A['separate_old_integrated_root_candidate_world'][0],N.face_rows(A['separate_old_integrated_root_candidate_faces'],A['separate_old_integrated_root_candidate_offsets']))
 exact(bpy.data.objects[GROUND],A['exact_original_ground_selected_world'][0],N.face_rows(A['exact_original_ground_face_corners'],A['exact_original_ground_face_offsets']))
 donors={};err=0.
 for i,n in enumerate(C['source_actor_ids']):
  k=int(C['source_actor_donor_variants'][i]);tag=f'donor_{k}';o=bpy.data.objects[f'Fresh adult compound leaf {int(n):04d}'];p=bpy.data.objects[f'Fresh true material pulvinus root {int(n):04d}']
  if k not in donors:
   exact(o,P[tag+'_distal_vertices'],P[tag+'_distal_triangles'].tolist());assert np.array_equal(readmat(o.data),P[tag+'_distal_material_indices']);donors[k]=o.data
  assert o.data==donors[k];exact(p,root_patch(P,C,i),P[tag+'_root_triangles'].tolist());assert np.array_equal(readmat(p.data),P[tag+'_root_material_indices'])
  target=pose(C,i);err=max(err,float(np.max(abs(np.asarray(o.matrix_world,dtype='f8')-target))),float(np.max(abs(np.asarray(p.matrix_world,dtype='f8')-target))))
 assert err<3e-6 and len(donors)==5 and len([o for o in S.objects if o.type=='MESH'])==576+2+2*2690
 M=np.asarray(S.camera.matrix_world,dtype='f8');assert np.max(abs(M-A['fresh_whole_adult_compare_camera_world']))<3e-6
 old=bpy.data.objects[K['original_camera_name']]
 return dict(actual_exact_wood_source_axes=576,actual_hidden_original_basal_axis_count=7,actual_diagnostic_prior_root_candidate=True,actual_exact_original_grade=True,actual_true_compound_leaf_instances=2690,actual_shared_distal_mesh_count=len(donors),actual_unique_adaptive_root_patch_count=2690,actual_pose_max_abs_error=err,actual_camera_matrix=[list(x)for x in S.camera.matrix_world],actual_camera_ortho_m=float(S.camera.data.ortho_scale),actual_original_camera_signature=N.camera_signature(old))
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_LEAFY_WHOLE_DIAGNOSTIC_V1_'+mode.upper()+'_ONLY'and out==D/'dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1'and bpy.app.version[:3]==(4,3,2)
 J,A,C,P,K=inputs();master=out/'Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir());cam=build(J,A,C,P,K);proof=verify(J,A,C,P,K);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);ar.write_text(json.dumps(dict(scope='Fresh adult leafy whole diagnostic; root/whole-collision/art hold, not whole seasonal native.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_input_sha256=AS,actual_source_receipt_sha256=JS,actual_original_camera_witness=cam,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);J0=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and J0['actual_fresh_native_author_pass']and J0['actual_master_sha256']==ms and J0['actual_source_input_sha256']==AS and J0['actual_source_receipt_sha256']==JS;proof=verify(J,A,C,P,K);assert proof==J0['actual_stock_observations'];need(master,ms);sr.write_text(json.dumps(dict(scope='Independent mature leafy diagnostic stock, no save/render; no artistic acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_input_sha256=AS,actual_source_receipt_sha256=JS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
