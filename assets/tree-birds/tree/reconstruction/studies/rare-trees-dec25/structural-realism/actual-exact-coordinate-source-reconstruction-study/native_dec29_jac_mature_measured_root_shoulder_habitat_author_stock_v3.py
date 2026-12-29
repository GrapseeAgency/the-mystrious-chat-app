"""Distinct actual provisional Jac natural C1 measured basal geometry with
continuous source normals over exact stock-backed graded habitat. Prior
raw and measured roots retained, no native render or acceptance claim."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-jac-mature-graded-herbaceous-habitat-native-v1';BM=BASE/'Provisional-Jac-Mature-Graded-Herbaceous-Habitat-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='1ce805d09cd67ba02907285a3bbd450c2d774ed2ec32c39376e48536b2e00a52';BAS='d49da5b641194bbfbcb37d3ac8ed4d8b2a9951f71fa57aa30587a14777f0ffcb';BSS='64ba0a07a0c3e750710105db5b3273ff94a84de993b42015c6e3f3f809a63330'
H=D/'dec29-jac-mature-measured-root-shoulder-v3';HP=H/'jac-mature-measured-root-shoulder.npz';HR=H/'jac-mature-measured-root-shoulder-receipt.json';HPS='9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533';HRS='294561799249c7fb2a28b612ee2993558c93fbe2f3e79213c434bd17261b2d9e'
CP=D/'dec29-jac-mature-measured-root-shoulder-contacts-v3-unique-v1/jac-mature-measured-root-shoulder-contact-receipt.json';CPS='3756f02360117d9a317a2af34d5e0b453577012d1b80b0f6a40542c1fd18adee'
M=D/'dec29-jac-mature-measured-root-bark-v3';MP=M/'jac-mature-measured-root-bark.npz';MR=M/'jac-mature-measured-root-bark-receipt.json';MPS='e5135c02e4091f1a696f4cce8458da9b0bec015c2740cba734461b0783a198cc';MRS='7255900844e49b0fa2993e982cb93f8f7491f2a981cf9d517ef2660d4e7ee11f'
helper=need(D/'native_dec29_jac_mature_graded_herbaceous_habitat_author_stock_v1.py','6bc0afd2501506cec1e71ff914d576c438c39ceb91d9f3b344f51c2191279918');spec=importlib.util.spec_from_file_location('actual_stocked_jac_measured_habitat',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='Distinct measured C1 Jac collar on habitat';ROOT='Actual C1 mature Jac basal taper';OLD='Actual measured locally cleared root shoulder'
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(HR,HRS).read_bytes());x=dict(np.load(need(HP,HPS),allow_pickle=False));c=json.loads(need(CP,CPS).read_bytes());q=json.loads(need(MR,MRS).read_bytes());m=dict(np.load(need(MP,MPS),allow_pickle=False))
 assert j['actual_upper_rings_1_through_12_exact']and j['actual_monotonic_radius_profile']and c['actual_changed_basal_scope_pass']and q['actual_source_pass']and q['actual_f451_grass_root_broad_overlap_count']==0
 for record in (j,c,q):
  for p,h in record['source_hashes'].items():need(R/p,h)
 for k,v in m.items():assert hd(v)==q['actual_array_hashes'][k]
 old=N.inputs();raw=old[-1][-1];assert np.array_equal(x['vertices'][:132],raw[2]['actual_wood_ring_world'][11:143])
 for k,v in m.items():
  if k!='actual_continuous_vertex_normals':assert np.array_equal(v[:132],raw[1][k][11:143])
 return a,b,j,x,c,q,m,old
def faces(x):return [x['faces_flat'][a:b].tolist()for a,b in zip(x['face_offsets'][:-1],x['face_offsets'][1:])]
def add(x,m):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col)
 mesh=bpy.data.meshes.new(ROOT);mesh.from_pydata(x['vertices'].tolist(),[],faces(x));mesh.update();mesh.materials.append(bpy.data.materials[N.N.N.MAT]);o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o);N.N.N.fields(o,m,slice(None))
 for p in mesh.polygons:p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices(m['actual_continuous_vertex_normals'].tolist());mesh.update();prior=bpy.data.objects[OLD];prior.hide_render=True;prior.hide_viewport=True;bpy.context.view_layer.update()
def verify(a,b,j,x,c,q,m,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];o=bpy.data.objects[ROOT];prior=bpy.data.objects[OLD];assert len(col.objects)==1 and prior.hide_render and prior.hide_viewport
 # Verify complete previous stock in its exact pre-add visibility
 # state, then restore intentional hidden previous candidate.
 S.collection.children.unlink(col);prior.hide_render=False;prior.hide_viewport=False;bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:prior.hide_render=True;prior.hide_viewport=True;S.collection.children.link(col);bpy.context.view_layer.update()
 mesh=o.data;coords=np.empty(len(mesh.vertices)*3,dtype='f4');mesh.vertices.foreach_get('co',coords);assert np.array_equal(coords.reshape(-1,3),x['vertices'])and [list(p.vertices)for p in mesh.polygons]==faces(x)and mesh.materials[0]==bpy.data.materials[N.N.N.MAT] and prior.hide_render and prior.hide_viewport
 for i,(k,name) in enumerate(zip(('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight'),N.N.N.ATTR)):
  v=m[k]
  if i==0:v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');w=np.empty_like(v);mesh.color_attributes[name].data.foreach_get('color',w.reshape(-1))
  else:w=np.empty_like(v);mesh.attributes[name].data.foreach_get('value',w)
  assert np.array_equal(v,w)
 assert mesh.has_custom_normals and all(p.use_smooth for p in mesh.polygons);ids=np.empty(len(mesh.loops),dtype='i4');mesh.loops.foreach_get('vertex_index',ids);cn=np.empty(len(mesh.loops)*3,dtype='f4');mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);dp=np.einsum('ij,ij->i',cn,m['actual_continuous_vertex_normals'][ids]);assert np.min(dp)>.9990,(float(np.min(dp)),)
 return dict(actual_previous_habitat_stock_exact=proof,actual_new_C1_basal_geometry_exact=True,actual_previous_basal_candidate_hidden=True,actual_original_root_material_and_normal_fields_exact=True,actual_continuous_corner_normals_min_dot=float(np.min(dp)),actual_f451_grass_root_broad_overlap_count=0,actual_continuous_and_artist_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_JAC_MATURE_MEASURED_ROOT_SHOULDER_HABITAT_V3_'+mode.upper()+'_ONLY'and out==D/'dec29-jac-mature-measured-root-shoulder-habitat-native-v3'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,c,q,m,old=inputs();master=out/'Provisional-Jac-Mature-Measured-Root-Shoulder-Habitat-v3.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x,m);proof=verify(a,b,j,x,c,q,m,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual C1 mature provisional Jac basal source on exact habitat; normals continuity, previous stock retained hidden. No render or full production claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,c,q,m,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual C1 measured basal stock on habitat; no save/render or full acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
