"""Root-only native distinct actual provisional Jac measured natural V3 root
with four locally qualified original branch collars on exact V3 habitat.
Old stock preserved by re-verifying complete original visibility state."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-jac-mature-measured-root-shoulder-habitat-native-v3';BM=BASE/'Provisional-Jac-Mature-Measured-Root-Shoulder-Habitat-v3.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='72bc042bc52a5d7d0e7a13a8789726a49a87d82785676a8794f069aaae5faee7';BAS='19a7182e35d3a07f369002fe491df891b950d2f7bfaa39b4e35ba910d1b84d9c';BSS='6aede7be7edf4d47f1f3755b60c89270e17e986997f16b7aa441be3157e78f7d'
H=D/'dec29-jac-actual-three-lower-living-collars-v1';HP=H/'actual-jac-three-lower-living-collars.npz';HR=H/'actual-jac-three-lower-living-collars-receipt.json';HPS='5727f0bf01cde0393203afe713a2f6833fcbc7fb280e048f339914d1da9f66d1';HRS='ef04a72f30110c76558d5f489096fd74178427eea72033c956a7902894e13485'
CP=D/'dec29-jac-actual-three-lower-living-collars-contacts-v1/actual-jac-three-lower-living-collars-contact-receipt.json';CPS='35c35354464f1a184b82a3135b385ade9bad4acdffd96c49ed1aedff498f8ea4'
M=D/'dec29-jac-actual-four-lower-living-collars-material-v1';MP=M/'actual-jac-four-lower-living-collars-material.npz';MR=M/'actual-jac-four-lower-living-collars-material-receipt.json';MPS='1504f3a06f8d9c8bcf9e80919ab316be9b1e8b9f959f6fe745b715ea91dcabee';MRS='a19b586570cd9e6ef4ff157ae28033a1eebd2a7b06675b51c47a8f83b27008f0'
helper=need(D/'native_dec29_jac_mature_measured_root_shoulder_habitat_author_stock_v3.py','a4b14769a42f727f2c2497fedf2448280a4ca8cba1f2c716a96d728c15cbbf75');spec=importlib.util.spec_from_file_location('actual_stocked_jac_v3_habitat',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='Distinct actual root with four original lower collars';ROOT='Actual Jac root living collars 583 585 587 589';RAW=(583,585,587,589);BASEMAT=N.N.N.N.MAT;ATTR=N.N.N.N.ATTR

def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(HR,HRS).read_bytes());x=dict(np.load(need(HP,HPS),allow_pickle=False));c=json.loads(need(CP,CPS).read_bytes());q=json.loads(need(MR,MRS).read_bytes());m=dict(np.load(need(MP,MPS),allow_pickle=False));assert j['actual_source_closed_collar_candidate']and c['actual_local_collar_contacts_pass']and q['actual_source_material_pass']and q['actual_exact_old_material_points']==4789
 for record in (j,c,q):
  for p,h in record['source_hashes'].items():need(R/p,h)
 for k,v in m.items():assert hd(v)==q['actual_array_hashes'][k]
 # Reconfirm whole existing actual grass broad separation from new root
 # and all four integrated collars. No hidden duplicate grass collision.
 gp=need(D/'dec29-jac-mature-graded-patchy-herbaceous-habitat-v1/fresh-jac-mature-graded-patchy-habitat.npz','fd96930383de1987bca2768d699f359559914d6de6e6144757fd9bc1a7ee37db');g=np.load(gp,allow_pickle=False)['actual_grass_vertices'][0].reshape(-1,28,3);v=x['vertices'];low=v[v[:,2]<=g[:,:,2].max()];assert not np.any(np.all((g.max(1)>=low.min(0))&(g.min(1)<=low.max(0)),axis=1))
 return a,b,j,x,c,q,m,N.inputs()
def originals():return [bpy.data.objects[N.ROOT]]+[bpy.data.objects[f'Actual Jac wood axis {i:03d}']for i in RAW]
def add(x,m):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col);mesh=bpy.data.meshes.new(ROOT);mesh.from_pydata(x['vertices'].tolist(),[],x['triangles'].tolist());mesh.update();mesh.materials.append(bpy.data.materials[BASEMAT]);o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o);N.N.N.N.fields(o,m,slice(None))
 for p in mesh.polygons:p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices(m['actual_continuous_vertex_normals'].tolist());mesh.update()
 for prior in originals():assert not prior.hide_render and not prior.hide_viewport;prior.hide_render=True;prior.hide_viewport=True
 bpy.context.view_layer.update()
def verify(a,b,j,x,c,q,m,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];o=bpy.data.objects[ROOT];assert len(col.objects)==1 and all(ob.hide_render and ob.hide_viewport for ob in originals());S.collection.children.unlink(col)
 for ob in originals():ob.hide_render=False;ob.hide_viewport=False
 bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:
  for ob in originals():ob.hide_render=True;ob.hide_viewport=True
  S.collection.children.link(col);bpy.context.view_layer.update()
 assert all(ob.hide_render and ob.hide_viewport for ob in originals())and all(bpy.data.objects[f'Actual Jac wood axis {i:03d}'].hide_render and bpy.data.objects[f'Actual Jac wood axis {i:03d}'].hide_viewport for i in range(7));mesh=o.data;coords=np.empty(len(mesh.vertices)*3,dtype='f4');mesh.vertices.foreach_get('co',coords);assert np.array_equal(coords.reshape(-1,3),x['vertices'])and [list(p.vertices)for p in mesh.polygons]==x['triangles'].tolist()and mesh.materials[0]==bpy.data.materials[BASEMAT]
 for i,(k,name) in enumerate(zip(('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight'),ATTR)):
  v=m[k]
  if i==0:v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');w=np.empty_like(v);mesh.color_attributes[name].data.foreach_get('color',w.reshape(-1))
  else:w=np.empty_like(v);mesh.attributes[name].data.foreach_get('value',w)
  assert np.array_equal(v,w)
 assert mesh.has_custom_normals and all(p.use_smooth for p in mesh.polygons);ids=np.empty(len(mesh.loops),dtype='i4');mesh.loops.foreach_get('vertex_index',ids);cn=np.empty(len(mesh.loops)*3,dtype='f4');mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);dp=np.einsum('ij,ij->i',cn,m['actual_continuous_vertex_normals'][ids]);assert np.min(dp)>.9990,(float(np.min(dp)),)
 return dict(actual_previous_root_habitat_stock_exact=proof,actual_new_four_joint_root_geometry_exact=True,actual_four_integrated_original_axes=list(RAW),actual_prior_root_and_four_raw_axes_hidden=True,actual_exact_source_material_and_continuous_normals=True,actual_continuous_corner_normals_min_dot=float(np.min(dp)),actual_full_existing_grass_broad_overlap_count=0,actual_continuous_and_artist_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_JAC_MATURE_FOUR_LOWER_LIVING_COLLARS_HABITAT_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-jac-mature-four-lower-living-collars-habitat-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,c,q,m,old=inputs();master=out/'Provisional-Jac-Mature-Four-Lower-Living-Collars-Habitat-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x,m);proof=verify(a,b,j,x,c,q,m,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual provisional Jac V3 natural root and four visible connected old branch collars over exact habitat, prior source preserved. No render or production claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_root_collar_source_sha256=HPS,actual_root_collar_contact_receipt_sha256=CPS,actual_root_collar_material_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,c,q,m,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual four lower collars and root habitat source stock; no save/render or art acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_root_collar_source_sha256=HPS,actual_root_collar_contact_receipt_sha256=CPS,actual_root_collar_material_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
