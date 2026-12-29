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
H=D/'dec29-silk-mature-measured-root-shoulder-v2';HP=H/'silk-mature-measured-root-shoulder.npz';HR=H/'silk-mature-measured-root-shoulder-receipt.json';HPS='e4f16f34a4d187c4840fd609bb0154cd6e6213ab10a75f03fbfb93202de615a8';HRS='3b08eed94b5e178cb5a1399e8b60ccd0f6efbaede7e5e4840ea29def541a03a8'
CP=D/'dec29-silk-mature-measured-root-shoulder-contacts-v1/silk-mature-measured-root-shoulder-contact-receipt.json';CPS='4b37f47a682a72f874c88726f99fc5dcf206328d68aed40a5df2027444fa0f57'
M=D/'dec29-silk-mature-measured-root-bark-v2';MP=M/'silk-mature-measured-root-bark.npz';MR=M/'silk-mature-measured-root-bark-receipt.json';MPS='60491c740b004196f92a12cbbdf9e0659f7d1ca39891026b9783a155d7c39a16';MRS='a7f4a516625f432ce7013c808f4569732ab50d41c6bd9029de596ab2430f1796'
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
 for k,v in m.items():assert np.array_equal(v[:132],old[3]['wood_'+k][0,11:143])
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
 for p in mesh.polygons:p.use_smooth=len(p.vertices)<8
 mesh.update();prior=bpy.data.objects[OLD];prior.hide_render=True;prior.hide_viewport=True;bpy.context.view_layer.update()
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
 return dict(actual_previous_bark_native_stock_exact=proof,actual_new_local_basal_geometry_exact=True,actual_previous_basal_candidate_hidden=True,actual_original_raw_hidden_axes=7,actual_new_root_vertices=len(o.data.vertices),actual_new_root_faces=len(o.data.polygons),actual_exact_new_material_fields=True,actual_full_lifecycle_and_art_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_MEASURED_ROOT_SHOULDER_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-measured-root-shoulder-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,c,q,m,old=inputs();master=out/'Persian-Silk-Mature-Measured-Root-Shoulder-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x,m);proof=verify(a,b,j,x,c,q,m,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual measured mature local qualified basal source, previous source retained hidden. No native optic, continuity or art claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,c,q,m,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual measured mature basal stock; no render/save/full acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
