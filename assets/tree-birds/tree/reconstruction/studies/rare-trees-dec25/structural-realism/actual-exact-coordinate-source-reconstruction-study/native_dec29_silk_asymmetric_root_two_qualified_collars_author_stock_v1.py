"""Distinct actual source composition asymmetric V3 basal geometry and
two exact local-proved living collars451/459. Root-only native child
from exact earlier bark stock, all originals retained hidden and old
stock verified in its original visibility state. No render."""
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
H=D/'dec29-silk-asymmetric-root-two-qualified-collars-v1';HP=H/'silk-asymmetric-root-two-qualified-collars.npz';HR=H/'silk-asymmetric-root-two-qualified-collars-receipt.json';HPS='c330250d7b414dfe1fc6d16d5deab538112c42a7e65fd2a26cc6e92a4e5c9a87';HRS='4c6195a36394916cba15e253734eb9407fa37ce9daa1ca7f3a2a7e0dbb21cf2d'
CP=D/'dec29-silk-asymmetric-root-two-qualified-collars-contacts-v1/silk-asymmetric-root-two-qualified-collars-contact-receipt.json';CPS='a6b00f6ec460a6ac72f801f714c89f46c9d708e9e8cae292cfd3be614c6de320'
helper=need(D/'native_dec29_silk_mature_actual_bole_bark_author_stock_v1.py','692ede259468d7983f4fd176cea6962922a1d3285ac7de7fd55bf4493d2b65bf');spec=importlib.util.spec_from_file_location('actual_bark_stock_base',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='Distinct actual asymmetric basal and two collars';ROOT='Actual Silk asym root living collars 451 459';OLD='Candidate basal crown | independent prior root diagnostic, held'
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(HR,HRS).read_bytes());x=dict(np.load(need(HP,HPS),allow_pickle=False));c=json.loads(need(CP,CPS).read_bytes());assert j['actual_source_closed_composition']and c['actual_combined_local_contacts_pass']and j['actual_prior_basal_source_vertices_exact_mapped']==4225
 for record in (j,c):
  for p,h in record['source_hashes'].items():need(R/p,h)
 for k,v in x.items():assert hd(v)==j['actual_array_sha256'][k]
 return a,b,j,x,c,N.inputs()
def originals():return [bpy.data.objects[OLD],bpy.data.objects['Actual wood axis 451'],bpy.data.objects['Actual wood axis 459']]
def add(x):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col);mesh=bpy.data.meshes.new(ROOT);mesh.from_pydata(x['vertices'].tolist(),[],x['triangles'].tolist());mesh.update();mesh.materials.append(bpy.data.materials[N.MAT]);o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o)
 for k,name in N.ATTR.items():
  val=x[k]
  if k=='color_linear':
   v=np.column_stack((val,np.ones(len(val),dtype='f4'))).astype('f4');a=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1))
  else:a=mesh.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',val)
 for p in mesh.polygons:p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices(x['actual_continuous_vertex_normals'].tolist());mesh.update()
 for ob in originals():assert not ob.hide_render and not ob.hide_viewport;ob.hide_render=True;ob.hide_viewport=True
 bpy.context.view_layer.update()
def verify(a,b,j,x,c,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];o=bpy.data.objects[ROOT];assert len(col.objects)==1 and all(ob.hide_render and ob.hide_viewport for ob in originals())
 S.collection.children.unlink(col)
 for ob in originals():ob.hide_render=False;ob.hide_viewport=False
 bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:
  for ob in originals():ob.hide_render=True;ob.hide_viewport=True
  S.collection.children.link(col);bpy.context.view_layer.update()
 assert all(ob.hide_render and ob.hide_viewport for ob in originals())and all(bpy.data.objects[f'Actual wood axis {i:03d}'].hide_render and bpy.data.objects[f'Actual wood axis {i:03d}'].hide_viewport for i in range(7))
 mesh=o.data;coords=np.empty(len(mesh.vertices)*3,dtype='f4');mesh.vertices.foreach_get('co',coords);assert np.array_equal(coords.reshape(-1,3),x['vertices'])and [list(p.vertices)for p in mesh.polygons]==x['triangles'].tolist()and mesh.materials[0]==bpy.data.materials[N.MAT]
 for k,name in N.ATTR.items():
  v=x[k]
  if k=='color_linear':v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');w=np.empty_like(v);mesh.color_attributes[name].data.foreach_get('color',w.reshape(-1))
  else:w=np.empty_like(v);mesh.attributes[name].data.foreach_get('value',w)
  assert np.array_equal(v,w)
 assert mesh.has_custom_normals and all(p.use_smooth for p in mesh.polygons);ids=np.empty(len(mesh.loops),dtype='i4');mesh.loops.foreach_get('vertex_index',ids);cn=np.empty(len(mesh.loops)*3,dtype='f4');mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);dp=np.einsum('ij,ij->i',cn,x['actual_continuous_vertex_normals'][ids]);assert np.min(dp)>.9990,(float(np.min(dp)),)
 return dict(actual_exact_previous_bark_stock=proof,actual_new_combined_asymmetric_root_two_collar_geometry_exact=True,actual_previous_old_root_and_laterals_hidden=True,actual_exact_new_material_fields=True,actual_custom_connected_normals_min_dot=float(np.min(dp)),actual_combined_vertices=len(mesh.vertices),actual_combined_triangles=len(mesh.polygons),actual_full_lifecycle_and_artist_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_ASYMMETRIC_ROOT_TWO_QUALIFIED_COLLARS_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-asymmetric-root-two-qualified-collars-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,c,old=inputs();master=out/'Persian-Silk-Asymmetric-Root-Two-Qualified-Collars-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x);proof=verify(a,b,j,x,c,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual distinct combined asymmetric root and two local qualified collars, original custody and old stock retained, no render/full claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_combined_source_sha256=HPS,actual_combined_contact_receipt_sha256=CPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,c,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual combined local source stock no save/render or full acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_combined_source_sha256=HPS,actual_combined_contact_receipt_sha256=CPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
