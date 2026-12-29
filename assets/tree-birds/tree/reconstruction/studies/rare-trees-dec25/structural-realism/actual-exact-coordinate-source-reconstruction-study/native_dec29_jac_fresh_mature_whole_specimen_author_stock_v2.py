"""Root-coordinated first actual provisional Jac mature whole f451 diagnostic.
Shared physical compound organs, actual per-actor adaptive root patch
assembled at exact world poses, raw wood/root unchanged. No render."""
from pathlib import Path
import sys,json,hashlib,importlib.util,ast
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
H=D/'dec29-jac-fresh-mature-whole-specimen-source-v1';AP=H/'fresh-jac-mature-whole-specimen-source.npz';AR=H/'fresh-jac-mature-whole-specimen-source-receipt.json';APS='3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9';ARS='81814bce7866db251bb1cc20b0aaea7be93045339fca4a20190a5e7b1fc2805b'
helper=need(D/'native_dec28_jac_f15_fresh_rooted_juvenile_apex_author_stock_v2.py','a3b7b5469b656aec41b8d61f8742b8769c345a3be59d6164e849c40126a6277e');spec=importlib.util.spec_from_file_location('old_native_jac_source_helpers',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
CAM='Jac mature whole f451 ground-safe view';ROOT='Actual adaptive petiole base - 5304 exact source actors';GROUND='Actual original f451 ground pressure';APR='Source-bound distant ground continuation';MAT='Fresh provisional Jac mature metric bark'
ATTR=('Actual linear bark pigment','Actual bark roughness','Actual relief cap metres','Actual older bark tissue')
def inputs():
 J=json.loads(need(AR,ARS).read_bytes());A=dict(np.load(need(AP,APS),allow_pickle=False));assert J['actual_source_pass']and J['actual_exact_raw_wood_axes']==802 and J['actual_source_canopy_actor_count']==5304 and J['actual_original_merged_root_missing']
 for k,v in A.items():assert hd(v)==J['actual_array_hashes'][k]
 for p,h in J['source_hashes'].items():need(R/p,h)
 def load(dir,name):return dict(np.load(D/dir/name,allow_pickle=False))
 Z=load('dec28-jac-fresh-mature-static-canopy-seasonal-v3','fresh-jac-mature-static-canopy-seasonal-source.npz');G=load('dec28-jac-fresh-mature-actual-grade-root-v1','fresh-jac-mature-actual-grade-root.npz');P=load('dec28-jac-fresh-mature-leaf-instancing-partition-v1','fresh-jac-mature-leaf-instancing-partition.npz')
 assert len(Z['source_actor_ids'])==5304 and int(Z['source_frames'][0])==451 and np.all(Z['source_actor_gate'][0]) and np.all(Z['source_actor_open_fraction'][0]==1)
 return J,A,Z,G,P
def tube(n,m):
 F=[]
 for i in range(n-1):
  for j in range(m):
   k=(j+1)%m;F.append([i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j])
 return F+[list(range(m-1,-1,-1)),list(range((n-1)*m,n*m))]
def meshobj(name,v,f,materials):
 m=N.mesh(name,v,f)
 for x in materials:m.materials.append(x)
 return N.link(name,m)
def material_indices(m,x):m.polygons.foreach_set('material_index',x)
def readmat(m):
 x=np.empty(len(m.polygons),dtype='i4');m.polygons.foreach_get('material_index',x);return x
def pose(Z,i):
 M=np.eye(4);M[:3,:3]=Z['source_actor_world_basis'][i];M[:3,3]=Z['source_actor_world_locations'][i];return M
def root_data(Z,P):
 vs=[];fs=[];mat=[];ids=[];at=0
 for i,k in enumerate(Z['source_actor_donor_variants']):
  tag=f'donor_{k}';v=P[tag+'_root_vertices'].copy();ix=P[tag+'_root_adaptive_vertex_indices'];c=v[int(P[tag+'_root_center_vertex_index'])];r=float(Z['source_actor_parent_radius_and_petiole_base'][i,2]);v[ix]=c+(v[ix]-c)*r
  M=pose(Z,i);v=(v.astype('f8')@M[:3,:3].T+M[:3,3]).astype('f4');f=P[tag+'_root_triangles'];vs.append(v);fs.append(f+at);mat.append(P[tag+'_root_material_indices']);ids.append(np.full(len(v),Z['source_actor_ids'][i],dtype='i4'));at+=len(v)
 return np.concatenate(vs),np.concatenate(fs),np.concatenate(mat),np.concatenate(ids)
def materials():
 src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837');T=ast.parse(src.read_bytes());ns={'D':bpy.data,'A':False}
 f=[x for x in T.body if isinstance(x,ast.FunctionDef)and x.name in ('scalar_mat','substrate')];assert len(f)==2;exec(compile(ast.Module(body=f,type_ignores=[]),str(src),'exec'),ns)
 n=[x for x in T.body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id in ('greens','sand')for y in x.targets)];assert len(n)==2;exec(compile(ast.Module(body=n,type_ignores=[]),str(src),'exec'),ns)
 soil=ns['sand'];soil.name='Provisional Cerrado actual soil physical aggregate';sn=soil.node_tree.nodes;sl=soil.node_tree.links
 bumps=[x for x in sn if x.type=='BUMP'];assert len(bumps)==1;bumps[0].inputs['Distance'].default_value=.0009
 mat=bpy.data.materials.new(MAT);mat.use_nodes=True;nt=mat.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
 a=[]
 for name in ATTR:
  x=n.new('ShaderNodeAttribute');x.attribute_name=x.name=name;a.append(x)
 geom=n.new('ShaderNodeNewGeometry')
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=185.;tex.inputs['Detail'].default_value=2.;l.new(geom.outputs['Position'],tex.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.name='Radius-relative exact physical cortex cap';b.inputs['Strength'].default_value=.35;l.new(a[2].outputs['Fac'],b.inputs['Distance']);l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal']);l.new(a[0].outputs['Color'],bs.inputs['Base Color']);l.new(a[1].outputs['Fac'],bs.inputs['Roughness'])
 return mat,ns['greens'],soil
def fields(o,A,s):
 input_keys=('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight')
 for i,(k,n) in enumerate(zip(input_keys,ATTR)):
  val=A[k][s]
  if i==0:
   val=np.column_stack((val,np.ones(len(val),dtype='f4'))).astype('f4');x=o.data.color_attributes.new(name=n,type='FLOAT_COLOR',domain='POINT');x.data.foreach_set('color',val.reshape(-1))
  else:x=o.data.attributes.new(n,'FLOAT','POINT');x.data.foreach_set('value',val)
 o.data.update()
def build(J,A,Z,G,P):
 bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.name='Provisional J cuspidifolia mature raw wood and 5304 exact actor source — diagnostic';S.frame_end=451;S.frame_start=451;S.render.fps=24;S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S['Scope']='Provisional taxon, static original pre-affine source, raw separate root axes, global contact and optical acceptance held.'
 bark,greens,soil=materials();N.lighting();c=bpy.data.cameras.new(CAM);c.type='ORTHO';c.clip_start=.004;c.clip_end=450.;c.ortho_scale=float(A['actual_camera_ortho']);o=N.link(CAM,c);o.matrix_world=Matrix(A['actual_camera_world']);S.camera=o
 O=Z['actual_wood_ring_offsets'];W=Z['actual_wood_ring_world']
 for i,(n,m) in enumerate(Z['actual_wood_ring_shapes']):
  s=slice(int(O[i]),int(O[i+1]));o=meshobj(f'Actual Jac wood axis {i:03d}',W[s],tube(int(n),int(m)),[bark]);fields(o,A,s)
  for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 meshobj(GROUND,G['actual_ground_f451'],N.faces(G['actual_ground_corners'],G['actual_ground_offsets']),[soil]);meshobj(APR,A['actual_apron_vertices'],A['actual_apron_triangles'].tolist(),[soil])
 donors={}
 for k in range(2,7):
  tag=f'donor_{k}';m=N.mesh(tag+' actual entire sessile-winged compound organ',P[tag+'_distal_vertices'],P[tag+'_distal_triangles'].tolist())
  for mat in greens:m.materials.append(mat)
  material_indices(m,P[tag+'_distal_material_indices']);donors[k]=m
 for i,actor in enumerate(Z['source_actor_ids']):
  k=int(Z['source_actor_donor_variants'][i]);o=N.link(f'Actual Jac compound leaf {int(actor):04d}',donors[k]);o.matrix_world=Matrix(pose(Z,i))
 v,f,ma,ids=root_data(Z,P);o=meshobj(ROOT,v,f.tolist(),greens);material_indices(o.data,ma);attr=o.data.attributes.new('Actual source actor identifier','INT','POINT');attr.data.foreach_set('value',ids)
 S.frame_set(451);bpy.context.view_layer.update()
def verify(J,A,Z,G,P):
 S=bpy.context.scene;assert S.frame_start==S.frame_end==451 and S.camera.name==CAM,(S.frame_start,S.frame_end,S.camera.name,CAM);S.frame_set(451);bpy.context.view_layer.update()
 def exact(o,v,f):assert np.array_equal(N.coords(o.data.vertices),v)and [list(p.vertices)for p in o.data.polygons]==f
 O=Z['actual_wood_ring_offsets'];W=Z['actual_wood_ring_world'];bark=bpy.data.materials[MAT];err=0.
 for i,(n,m) in enumerate(Z['actual_wood_ring_shapes']):
  s=slice(int(O[i]),int(O[i+1]));o=bpy.data.objects[f'Actual Jac wood axis {i:03d}'];exact(o,W[s],tube(int(n),int(m)));assert o.data.materials[0]==bark
  for j,(k,name) in enumerate(zip(('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight'),ATTR)):
   v=A[k][s]
   if j==0:v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');x=np.empty_like(v);o.data.color_attributes[name].data.foreach_get('color',x.reshape(-1))
   else:x=np.empty_like(v);o.data.attributes[name].data.foreach_get('value',x)
   assert np.array_equal(x,v)
 exact(bpy.data.objects[GROUND],G['actual_ground_f451'],N.faces(G['actual_ground_corners'],G['actual_ground_offsets']));exact(bpy.data.objects[APR],A['actual_apron_vertices'],A['actual_apron_triangles'].tolist())
 donors={}
 for i,actor in enumerate(Z['source_actor_ids']):
  k=int(Z['source_actor_donor_variants'][i]);tag=f'donor_{k}';o=bpy.data.objects[f'Actual Jac compound leaf {int(actor):04d}']
  if k not in donors:exact(o,P[tag+'_distal_vertices'],P[tag+'_distal_triangles'].tolist());assert np.array_equal(readmat(o.data),P[tag+'_distal_material_indices']);donors[k]=o.data
  assert o.data==donors[k];err=max(err,float(np.max(abs(np.asarray(o.matrix_world)-pose(Z,i)))))
 v,f,ma,ids=root_data(Z,P);o=bpy.data.objects[ROOT];exact(o,v,f.tolist());assert np.array_equal(readmat(o.data),ma);actual=np.empty_like(ids);o.data.attributes['Actual source actor identifier'].data.foreach_get('value',actual);assert np.array_equal(ids,actual)
 assert len(donors)==5 and err<3e-6 and len([o for o in S.objects if o.type=='MESH'])==802+5304+3 and np.max(abs(np.asarray(S.camera.matrix_world)-A['actual_camera_world']))<3e-6 and abs(S.camera.data.ortho_scale-float(A['actual_camera_ortho']))<3e-6
 return dict(actual_raw_exact_wood_axes=802,actual_source_merged_root_held=True,actual_whole_compound_leaf_actors=5304,actual_shared_full_distal_meshes=5,actual_per_actor_adaptive_root_vertex_count=len(v),actual_root_identifier_hash=hd(ids),actual_actor_pose_max_abs_error=err,actual_exact_original_grade=True,actual_source_material_fields=True,actual_camera_matrix=[list(x)for x in S.camera.matrix_world],actual_camera_ortho=float(S.camera.data.ortho_scale))
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_JAC_FRESH_MATURE_WHOLE_SPECIMEN_V2_'+mode.upper()+'_ONLY'and out==D/'dec29-jac-fresh-mature-whole-specimen-native-v2'and bpy.app.version[:3]==(4,3,2)
 J,A,Z,G,P=inputs();master=out/'Provisional-Jac-Mature-Whole-Specimen-v2.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir());build(J,A,Z,G,P);proof=verify(J,A,Z,G,P);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);ar.write_text(json.dumps(dict(scope='Actual fresh static mature raw-root diagnostic; original pre-affine, merged root/continuous/art held.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_whole_source_sha256=APS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);J0=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and J0['actual_fresh_native_author_pass']and J0['actual_master_sha256']==ms;proof=verify(J,A,Z,G,P);assert proof==J0['actual_stock_observations'];need(master,ms);sr.write_text(json.dumps(dict(scope='Independent native stock no save/render; original root/realism held.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_whole_source_sha256=APS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
