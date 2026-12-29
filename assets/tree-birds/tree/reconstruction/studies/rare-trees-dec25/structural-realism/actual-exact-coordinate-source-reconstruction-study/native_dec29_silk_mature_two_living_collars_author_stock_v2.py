"""Distinct actual local-qualified Silk two living branch collars author/stock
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
BASE=D/'dec29-silk-mature-measured-root-shoulder-native-v1';BM=BASE/'Persian-Silk-Mature-Measured-Root-Shoulder-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='ef5ec74e970a82508a919cbe970bef7f0c93a9c33f2d9732f9b06fe4988842c8';BAS='0c08bf81441d4ae6934e12b00d7faadb48a1b5073586dc37c67a4db0f3225bf0';BSS='505aee91cb59f4e47499529947fde0c7c67e2287539c1c91c14febb915f5ae1f'
H=D/'dec29-silk-actual-low-branch459-local-collar-v1';HP=H/'actual-silk-low-branch459-local-collar.npz';HR=H/'actual-silk-low-branch459-local-collar-receipt.json';HPS='40d9a102a803f57d29252afcf41db418a3b5a1a27db7d65f36f97f6ce9c8b2bc';HRS='7ab1cacec471f8b17ff5e5ee0cfcde783a12b7f3be15f7efe837ad4c2baf21c5'
CP=D/'dec29-silk-actual-low-branch459-local-collar-contacts-v1/actual-silk-low-branch459-local-collar-contact-receipt.json';CPS='274b4a48f600db2d4b5063691b5603f3e521a72829e116eae998c6d563aed51d'
M=D/'dec29-silk-measured-root-two-living-collars-material-v1';MP=M/'silk-two-living-collars-material.npz';MR=M/'silk-two-living-collars-material-receipt.json';MPS='1da0058a9dfe2847213a6a11f87e1a6259c142655271cefa1eabd7e6fd1d3f14';MRS='087eefe07f7b4225af450b409cee8f0565f2639096fa94069a28c80a3ded8d0e'
helper=need(D/'native_dec29_silk_mature_measured_root_shoulder_author_stock_v1.py','a3a88b1cd135c3d19699b4a5c49a49dd8dee322f260392365e5adfb85954c5a7');spec=importlib.util.spec_from_file_location('actual_stocked_silk_bark_base',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='Actual qualified two living Silk lower collars';ROOT='Actual Silk joined root and laterals 451 459';OLD='Silk actual measured root shoulder'
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(HR,HRS).read_bytes());x=dict(np.load(need(HP,HPS),allow_pickle=False));c=json.loads(need(CP,CPS).read_bytes());q=json.loads(need(MR,MRS).read_bytes());m=dict(np.load(need(MP,MPS),allow_pickle=False));assert j['actual_source_closed_collar_candidate'] and c['actual_local_collar_contacts_pass'] and q['actual_source_material_pass']
 for record in (j,c,q):
  for p,h in record['source_hashes'].items():need(R/p,h)
 for k,v in m.items():assert hd(v)==q['actual_array_hashes'][k]
 old=N.inputs()
 # All surviving original source material points proven in receipt.
 assert q['actual_exact_old_material_points']>4300
 return a,b,j,x,c,q,m,old
def faces(x):return x['triangles'].tolist()
def add(x,m):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col)
 mesh=bpy.data.meshes.new(ROOT);mesh.from_pydata(x['vertices'].tolist(),[],faces(x));mesh.update();mesh.materials.append(bpy.data.materials[N.N.MAT]);o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o)
 for k,name in N.N.ATTR.items():
  val=m[k]
  if k=='color_linear':
   v=np.column_stack((val,np.ones(len(val),dtype='f4'))).astype('f4');a=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1))
  else:a=mesh.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',val)
 for p in mesh.polygons:p.use_smooth=len(p.vertices)<8
 mesh.update();prior=bpy.data.objects[OLD];prior.hide_render=True;prior.hide_viewport=True
 for i in (451,459):
  ob=bpy.data.objects[f'Actual wood axis {i:03d}'];ob.hide_render=True;ob.hide_viewport=True
 bpy.context.view_layer.update()
def verify(a,b,j,x,c,q,m,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];o=bpy.data.objects[ROOT];assert len(col.objects)==1
 # Temporarily unlink only the additive new candidate to retain exact
 # original stock count. Old candidate remains independently readable.
 # Verify unchanged full original stock in its *original* visibility
 # state while the additive new union is unlinked. Restore intentional
 # child-only hidden duplicates immediately afterwards, then explicitly
 # verify those visibility flags. No old geometry or stock predicate
 # modified.
 originals=[bpy.data.objects[OLD]]+[bpy.data.objects[f'Actual wood axis {i:03d}']for i in (451,459)]
 assert all(v.hide_render and v.hide_viewport for v in originals)
 S.collection.children.unlink(col)
 for v in originals:v.hide_render=False;v.hide_viewport=False
 bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:
  for v in originals:v.hide_render=True;v.hide_viewport=True
  S.collection.children.link(col);bpy.context.view_layer.update()
 oldobj=bpy.data.objects[OLD];assert all(bpy.data.objects[f'Actual wood axis {i:03d}'].hide_render and bpy.data.objects[f'Actual wood axis {i:03d}'].hide_viewport for i in (451,459));assert oldobj.hide_render and oldobj.hide_viewport and all(bpy.data.objects[f'Actual wood axis {i:03d}'].hide_render and bpy.data.objects[f'Actual wood axis {i:03d}'].hide_viewport for i in range(7))
 coords=np.empty(len(o.data.vertices)*3,dtype='f4');o.data.vertices.foreach_get('co',coords);assert np.array_equal(coords.reshape(-1,3),x['vertices'])and [list(p.vertices)for p in o.data.polygons]==faces(x) and o.data.materials[0]==bpy.data.materials[N.N.MAT]
 for k,name in N.N.ATTR.items():
  v=m[k]
  if k=='color_linear':v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');w=np.empty_like(v);o.data.color_attributes[name].data.foreach_get('color',w.reshape(-1))
  else:w=np.empty_like(v);o.data.attributes[name].data.foreach_get('value',w)
  assert np.array_equal(v,w)
 return dict(actual_previous_bark_native_stock_exact=proof,actual_new_local_basal_geometry_exact=True,actual_previous_basal_candidate_hidden=True,actual_original_separate_laterals_hidden=[451,459],actual_original_raw_hidden_axes=7,actual_new_root_vertices=len(o.data.vertices),actual_new_root_faces=len(o.data.polygons),actual_exact_new_material_fields=True,actual_full_lifecycle_and_art_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_TWO_LIVING_COLLARS_V2_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-two-living-collars-native-v2'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,c,q,m,old=inputs();master=out/'Persian-Silk-Mature-Two-Living-Collars-v2.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x,m);proof=verify(a,b,j,x,c,q,m,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual measured mature local qualified basal source, previous source retained hidden. No native optic, continuity or art claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,c,q,m,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual measured mature basal stock; no render/save/full acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
