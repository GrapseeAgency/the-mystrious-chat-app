"""Distinct actual local-qualified Silk measured root shoulder author/stock
on exact stocked mature bark scene; prior visible root candidate retained
hidden, original raw roots untouched. No render/whole lifecycle claim."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-silk-mature-actual-bole-bark-native-v1';BM=BASE/'Persian-Silk-Mature-Actual-Bole-Bark-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='cb052d10a5215fb89ee272c7138df8c9285bd262697951a3eaa00c6b63fca09f';BAS='05e12d969ffc25e1cb0c48e93494ec59f3583f2b87ae14f87735a52061edafe0';BSS='447b6a72ce7c7aa2bdd2a43e6f099490f7d651d8277fa64d81e795600e9ac6c7'
H=D/'dec29-silk-mature-measured-root-shoulder-v3';HP=H/'silk-mature-measured-root-shoulder.npz';HR=H/'silk-mature-measured-root-shoulder-receipt.json';HPS='9b93a6db25ec4c7f6fa1b40cc4e8f490c0f337f16fd7ffee1d548db878b3a95a';HRS='1e2c679bf70d856f4738b1aa2440f5d8bfaad48768093722c70e6ce59887c39d'
CP=D/'dec29-silk-mature-measured-root-shoulder-contacts-v3/silk-mature-measured-root-shoulder-contact-receipt.json';CPS='dd2cc3f3c8f11e506d47aabde1bceb93648972a63607651ac5f93924147dce18'
M=D/'dec29-silk-mature-measured-root-bark-v3';MP=M/'silk-mature-measured-root-bark.npz';MR=M/'silk-mature-measured-root-bark-receipt.json';MPS='a54d82cbc85713560eea303f2518071d85adff94f955b7ad1b05c2c0c05a021a';MRS='45a896140bb0eb0a4a105ebc4196a56fc1a8aa25276a92549d1989ac135777d9'
helper=need(D/'native_dec29_silk_mature_actual_bole_bark_author_stock_v1.py','692ede259468d7983f4fd176cea6962922a1d3285ac7de7fd55bf4493d2b65bf');spec=importlib.util.spec_from_file_location('actual_stocked_silk_bark_base',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='New measured local clear Silk basal crown';ROOT='Silk actual measured root shoulder';OLD='Candidate basal crown | independent prior root diagnostic, held'
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(HR,HRS).read_bytes());x=dict(np.load(need(HP,HPS),allow_pickle=False));c=json.loads(need(CP,CPS).read_bytes());q=json.loads(need(MR,MRS).read_bytes());m=dict(np.load(need(MP,MPS),allow_pickle=False));assert j['actual_upper_rings_1_through_12_exact']and c['actual_changed_basal_scope_pass']and q['actual_source_pass']and q['actual_old_upper_132_material_points_exact']
 for record in (j,c,q):
  for p,h in record['source_hashes'].items():need(R/p,h)
 for k,v in m.items():assert hd(v)==q['actual_array_hashes'][k]
 old=N.inputs()
 # old bark data numeric field exact original trunk's ring1–12.
 for k,v in m.items():
  if k!='actual_continuous_vertex_normals':assert np.array_equal(v[:132],old[3]['wood_'+k][0,11:143])
 return a,b,j,x,c,q,m,old
def faces(x):return [x['faces_flat'][a:b].tolist()for a,b in zip(x['face_offsets'][:-1],x['face_offsets'][1:])]
def add(x,m):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col)
 mesh=bpy.data.meshes.new(ROOT);mesh.from_pydata(x['vertices'].tolist(),[],faces(x));mesh.update();mesh.materials.append(bpy.data.materials[N.MAT]);o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o)
 for k,name in N.ATTR.items():
  val=m[k]
  if k=='color_linear':
   v=np.column_stack((val,np.ones(len(val),dtype='f4'))).astype('f4');a=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1))
  else:a=mesh.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',val)
 for p in mesh.polygons:p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices(m['actual_continuous_vertex_normals'].tolist());mesh.update();prior=bpy.data.objects[OLD];prior.hide_render=True;prior.hide_viewport=True;bpy.context.view_layer.update()
def verify(a,b,j,x,c,q,m,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];o=bpy.data.objects[ROOT];assert len(col.objects)==1
 # Temporarily unlink only the additive new candidate to retain exact
 # original stock count. Old candidate remains independently readable.
 S.collection.children.unlink(col);bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:S.collection.children.link(col);bpy.context.view_layer.update()
 oldobj=bpy.data.objects[OLD];assert oldobj.hide_render and oldobj.hide_viewport and all(bpy.data.objects[f'Actual wood axis {i:03d}'].hide_render and bpy.data.objects[f'Actual wood axis {i:03d}'].hide_viewport for i in range(7))
 coords=np.empty(len(o.data.vertices)*3,dtype='f4');o.data.vertices.foreach_get('co',coords);assert np.array_equal(coords.reshape(-1,3),x['vertices'])and [list(p.vertices)for p in o.data.polygons]==faces(x) and o.data.materials[0]==bpy.data.materials[N.MAT]
 for k,name in N.ATTR.items():
  v=m[k]
  if k=='color_linear':v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');w=np.empty_like(v);o.data.color_attributes[name].data.foreach_get('color',w.reshape(-1))
  else:w=np.empty_like(v);o.data.attributes[name].data.foreach_get('value',w)
  assert np.array_equal(v,w)
 # Actual native custom corner normal continuity on every connected
 # cambial fan corner, measured numerical angular agreement. Blender
 # custom-normal quantization permits sub-degree error; no geometry
 # tolerance changed.
 mesh=o.data;assert mesh.has_custom_normals and all(p.use_smooth for p in mesh.polygons)
 ids=np.empty(len(mesh.loops),dtype='i4');mesh.loops.foreach_get('vertex_index',ids);cn=np.empty(len(mesh.loops)*3,dtype='f4');mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);target=m['actual_continuous_vertex_normals'][ids];dp=np.einsum('ij,ij->i',cn,target);assert np.min(dp)>.9990,(float(np.min(dp)),)
 return dict(actual_previous_bark_native_stock_exact=proof,actual_new_local_basal_geometry_exact=True,actual_previous_basal_candidate_hidden=True,actual_original_raw_hidden_axes=7,actual_new_root_vertices=len(o.data.vertices),actual_new_root_faces=len(o.data.polygons),actual_exact_new_material_fields=True,actual_continuous_corner_normals_min_dot=float(np.min(dp)),actual_full_lifecycle_and_art_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_MEASURED_ROOT_SHOULDER_V3_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-measured-root-shoulder-native-v3'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,c,q,m,old=inputs();master=out/'Persian-Silk-Mature-Measured-Root-Shoulder-v3.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x,m);proof=verify(a,b,j,x,c,q,m,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual measured mature local qualified basal source, previous source retained hidden. No native optic, continuity or art claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,c,q,m,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual measured mature basal stock; no render/save/full acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
