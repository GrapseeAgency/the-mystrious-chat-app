"""Distinct actual mature habitat native: append qualified original
terminal leaves, new soil material field and source-bounds ground-safe
camera. All prior native and source exact; no render or global art claim."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
CP=D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1';CNP=CP/'fresh-silk-adult-canopy-original-terminal-recovery.npz';CR=CP/'fresh-silk-adult-canopy-original-terminal-recovery-receipt.json';CS='ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9';CRS='de5683211b4156cf32698885b359c1543f2f067244b3bb3d8814d073d56b2a33'
MP=D/'dec28-silk-fresh-mature-ground-material-field-v2';MNP=MP/'fresh-silk-mature-ground-material-field.npz';MR=MP/'fresh-silk-mature-ground-material-field-receipt.json';MS='eebf7987a9355749fef524dd9a3760a22411fbaa17ef5cf1779b731a8a6dd449';MRS='07dc808573e94dca25debf5715d79354c0581fd32c947a13478903652913c602'
PLAN=D/'DEC28-SILK-MATURE-GROUND-SAFE-WHOLE-CAMERA-v2.json';PS='65b24d935a5352935684b00f7e866fe5431864b46996e10286c4f66c4894b58d'
BASE=D/'dec28-silk-fresh-mature-habitat-whole-native-v1';BM=BASE/'Persian-Silk-Fresh-Mature-Habitat-Whole-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='5031570397c4e0fbbc3f9aa0225357730c2f95be3ebf9f53927695b1b3535438';BAS='575e1d9f99045e5bb54922dd2805b75deff358ef4229f59f43697478e536c608';BSS='b333bce5b52204e89110a60f2bc228fed9e7a5503d95663e2007f26d0aa45d28'
COL='Actual previously held terminal leaves | fresh material seats';CAM='Mature whole | ground-safe fresh viewpoint';MAT='Fresh actual mature soil continuous material';COLOR='Fresh mature soil linear albedo';ROUGH='Fresh mature soil roughness'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
helper=need(D/'native_dec28_silk_fresh_mature_habitat_whole_author_stock_v1.py','80fd2762cafc0d9dbb71ed9d94e117e57796761717357937b6481de63182f1f6');S=importlib.util.spec_from_file_location('old_exact_habitat_whole_stock',helper);N=importlib.util.module_from_spec(S);S.loader.exec_module(N)
def inputs():
 for p,h in((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 A=json.loads(BA.read_bytes());B=json.loads(BS.read_bytes());assert A['actual_fresh_native_author_pass']and B['actual_fresh_native_stock_pass']and A['actual_master_sha256']==BMS==B['actual_master_sha256']and B['actual_author_receipt_sha256']==BAS
 J=json.loads(need(CR,CRS).read_bytes());Y=dict(np.load(need(CNP,CS),allow_pickle=False));Q=json.loads(need(MR,MRS).read_bytes());F=dict(np.load(need(MNP,MS),allow_pickle=False));P=json.loads(need(PLAN,PS).read_bytes());assert J['actual_new_source_qualified_count']==2835 and J['actual_new_recovered_original_actor_count']==145 and Q['actual_source_pass']and P['actual_projection_no_source_geometry_change']
 for dat,j in((Y,J),(F,Q)):
  for k,v in dat.items():assert hd(v)==j['actual_array_hashes'][k]
  for path,h in j['source_hashes'].items():need(D.parent.parent/path,h)
 for path,h in P['source_hashes'].items():need(D/path,h)
 X=N.inputs();oldC=X[-1][2]
 for k,v in oldC.items():
  if k.startswith('source_actor_') and k in Y:
   axis=1 if k in('source_actor_world_locations','source_actor_world_basis','source_actor_parent_radius_and_petiole_base','source_actor_generation','source_actor_gate','source_actor_open_fraction')else 0
   assert np.array_equal(Y[k][:,:2690]if axis==1 else Y[k][:2690],v)
  elif k in Y:assert np.array_equal(Y[k],v)
 return J,Y,Q,F,P,A,B,X
def soil_material():
 mat=bpy.data.materials.new(MAT);mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');a=nt.nodes.new('ShaderNodeAttribute');a.name='Exact source ground albedo';a.attribute_name=COLOR;b=nt.nodes.new('ShaderNodeAttribute');b.name='Exact source ground roughness';b.attribute_name=ROUGH;tex=nt.nodes.new('ShaderNodeTexCoord');tex.name='Physical object-meter coordinates';noise=nt.nodes.new('ShaderNodeTexNoise');noise.name='Restrained physical 14mm soil grains';noise.inputs['Scale'].default_value=70.;noise.inputs['Detail'].default_value=2.;noise.inputs['Roughness'].default_value=.65;bu=nt.nodes.new('ShaderNodeBump');bu.name='Physical soil microrelief 1mm max';bu.inputs['Strength'].default_value=.22;bu.inputs['Distance'].default_value=.001
 for x,y in((a.outputs['Color'],bs.inputs['Base Color']),(b.outputs['Fac'],bs.inputs['Roughness']),(tex.outputs['Object'],noise.inputs['Vector']),(noise.outputs['Fac'],bu.inputs['Height']),(bu.outputs['Normal'],bs.inputs['Normal'])):nt.links.new(x,y)
 return mat
def add(J,Y,Q,F,P,A,B,X):
 S=bpy.context.scene;assert COL not in bpy.data.collections and CAM not in bpy.data.objects and MAT not in bpy.data.materials
 col=bpy.data.collections.new(COL);S.collection.children.link(col);oldC=X[-1][2];part=X[-1][3];don={}
 for k in range(2,7):
  j=int(np.flatnonzero(oldC['source_actor_donor_variants']==k)[0]);idx=int(oldC['source_actor_ids'][j]);don[k]=bpy.data.objects[f'Fresh adult compound leaf {idx:04d}'].data
 for i in range(2690,2835):
  idx=int(Y['source_actor_ids'][i]);k=int(Y['source_actor_donor_variants'][i]);M=Matrix(N.N.pose(Y,i));d=bpy.data.objects.new(f'Fresh recovered original compound leaf {idx:04d}',don[k]);col.objects.link(d);d.matrix_world=M
  tag=f'donor_{k}';gr=list(don[k].materials);o=N.N.obj(f'Fresh recovered original material pulvinus {idx:04d}',N.N.root_patch(part,Y,i),part[tag+'_root_triangles'].tolist(),gr,col);N.N.matidx(o.data,part[tag+'_root_material_indices']);o.matrix_world=M
 mat=soil_material();g=bpy.data.objects[N.N.GROUND];a=bpy.data.objects[N.APR]
 for obj,key in((g,'actual_ground'),(a,'actual_distant_apron')):
  oldmat=obj.data.materials[0];oldmat.use_fake_user=True;obj.data=obj.data.copy();obj.data.materials.clear();obj.data.materials.append(mat);col0=F[key+'_base_color_linear'][0];rgba=np.column_stack((col0,np.ones(len(col0),dtype='f4'))).astype('f4');ca=obj.data.color_attributes.new(name=COLOR,type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',rgba.reshape(-1));ra=obj.data.attributes.new(name=ROUGH,type='FLOAT',domain='POINT');ra.data.foreach_set('value',F[key+'_roughness'][0]);obj.data.update()
 cp=P['actual_selected_new_camera'];d=bpy.data.cameras.new(CAM);d.type='ORTHO';d.clip_start=.004;d.clip_end=450.;d.ortho_scale=cp['ortho_scale_m'];o=bpy.data.objects.new(CAM,d);S.collection.objects.link(o);o.matrix_world=Matrix(cp['camera_matrix_world']);S.camera=o;bpy.context.view_layer.update()
def verify(J,Y,Q,F,P,A,B,X):
 S=bpy.context.scene;col=bpy.data.collections[COL];newcam=S.camera;oldcam=bpy.data.objects[N.N.CAM];assert newcam.name==CAM and len(col.objects)==290
 # Previous stock completely reverified, with only new collection and
 # active camera temporarily removed from its old verification view.
 S.collection.children.unlink(col);S.camera=oldcam;bpy.context.view_layer.update()
 try:old=N.verify(*X);assert old==A['actual_stock_observations']==B['actual_stock_observations']
 finally:S.collection.children.link(col);S.camera=newcam;bpy.context.view_layer.update()
 oldC=X[-1][2];part=X[-1][3];don={}
 for k in range(2,7):
  j=int(np.flatnonzero(oldC['source_actor_donor_variants']==k)[0]);idx=int(oldC['source_actor_ids'][j]);don[k]=bpy.data.objects[f'Fresh adult compound leaf {idx:04d}'].data
 err=0.
 for i in range(2690,2835):
  idx=int(Y['source_actor_ids'][i]);k=int(Y['source_actor_donor_variants'][i]);tag=f'donor_{k}';M=N.N.pose(Y,i);d=bpy.data.objects[f'Fresh recovered original compound leaf {idx:04d}'];p=bpy.data.objects[f'Fresh recovered original material pulvinus {idx:04d}'];assert d.data==don[k] and np.array_equal(N.N.N.coords(p.data.vertices),N.N.root_patch(part,Y,i)) and [list(f.vertices)for f in p.data.polygons]==part[tag+'_root_triangles'].tolist() and np.array_equal(N.N.readmat(p.data),part[tag+'_root_material_indices']);err=max(err,float(np.max(abs(np.asarray(d.matrix_world)-M))),float(np.max(abs(np.asarray(p.matrix_world)-M))))
 assert err<3e-6
 g=bpy.data.objects[N.N.GROUND];a=bpy.data.objects[N.APR];mat=bpy.data.materials[MAT];assert g.data.materials[0]==mat==a.data.materials[0]
 for obj,key in((g,'actual_ground'),(a,'actual_distant_apron')):
  col0=F[key+'_base_color_linear'][0];rgba=np.column_stack((col0,np.ones(len(col0),dtype='f4'))).astype('f4');actual=np.empty_like(rgba);obj.data.color_attributes[COLOR].data.foreach_get('color',actual.reshape(-1));assert np.array_equal(actual,rgba);r0=np.empty(len(rgba),dtype='f4');obj.data.attributes[ROUGH].data.foreach_get('value',r0);assert np.array_equal(r0,F[key+'_roughness'][0])
 nt=mat.node_tree;assert nt.nodes['Exact source ground albedo'].attribute_name==COLOR and nt.nodes['Exact source ground roughness'].attribute_name==ROUGH and abs(nt.nodes['Physical soil microrelief 1mm max'].inputs['Distance'].default_value-.001)<1e-8 and len(nt.links)==6
 cp=P['actual_selected_new_camera'];assert np.max(abs(np.asarray(newcam.matrix_world,dtype='f8')-np.asarray(cp['camera_matrix_world'])))<3e-6 and abs(float(newcam.data.ortho_scale)-cp['ortho_scale_m'])<2e-6
 return dict(actual_old_habitat_stock_unchanged_source=old,actual_new_original_actor_count=145,actual_total_source_actors=2835,actual_new_pose_max_abs_error=err,actual_new_exact_ground_material_attributes=True,actual_new_source_camera_matrix=[list(x)for x in newcam.matrix_world],actual_new_source_camera_ortho=float(newcam.data.ortho_scale))
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_CROWN_SOIL_GROUNDSAFE_V1_'+mode.upper()+'_ONLY'and out==D/'dec28-silk-fresh-mature-crown-soil-groundsafe-native-v1'and bpy.app.version[:3]==(4,3,2)
 J,Y,Q,F,P,A,B,X=inputs();master=out/'Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*X)==A['actual_stock_observations'];add(J,Y,Q,F,P,A,B,X);proof=verify(J,Y,Q,F,P,A,B,X);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Distinct mature f451 crown/soil/groundsafe source diagnostic; no global contacts, growth or art claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_canopy_source_sha256=CS,actual_soil_source_sha256=MS,actual_camera_plan_sha256=PS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);R0=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and R0['actual_fresh_native_author_pass']and R0['actual_master_sha256']==ms;proof=verify(J,Y,Q,F,P,A,B,X);assert proof==R0['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual crown/soil/groundsafe native stock no save/render',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_canopy_source_sha256=CS,actual_soil_source_sha256=MS,actual_camera_plan_sha256=PS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
