"""Distinct actual mature Jac physically local-qualified basal root source
on earlier stock-backed mature whole diagnostic, raw source axes retained
hidden, all other objects intact. No native render, old merge/continuity held."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-jac-fresh-mature-whole-specimen-native-v2';BM=BASE/'Provisional-Jac-Mature-Whole-Specimen-v2.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='e93738fae54360444661bd5fcec6c34f516d26c6327c510b0d2af48831fe4c4b';BAS='5114a5233daaa630c97ce6f9e1cf62735eccbe12ecc0ebcc4ae0461220fa877f';BSS='575c6b63a7c6be2712f0dfabfe23c9ec1dacaec80ba5c99b8e1aaa5f3db13b86'
H=D/'dec29-jac-mature-measured-root-shoulder-v2';HP=H/'jac-mature-measured-root-shoulder.npz';HR=H/'jac-mature-measured-root-shoulder-receipt.json';HPS='8ddbc5109a3bc0d9a2437acc95f4d88688ee1056547bdd2feb4fa27b6609eabf';HRS='84e717ea128d95a6e1882bf7109f3fb9ef7e9538e5f379f29b1716e5dbc41f46'
CP=D/'dec29-jac-mature-measured-root-shoulder-contacts-v1/jac-mature-measured-root-shoulder-contact-receipt.json';CPS='0186254d2f2a4f1ae0fdeaeb591b8a3a76fe856b8071768f83598e6d38b33efb'
M=D/'dec29-jac-mature-measured-root-bark-v1';MP=M/'jac-mature-measured-root-bark.npz';MR=M/'jac-mature-measured-root-bark-receipt.json';MPS='fa35a9b2ea271aba868f896578feed8183cc6f33b6a62d323a8e648af10a59fb';MRS='8ca386c4007e1906d2651ad931d6251c4d0ed82bf7b6e3c9f10121440815f05a'
helper=need(D/'native_dec29_jac_fresh_mature_whole_specimen_author_stock_v2.py','fc2ba5824e154a81ffe95d1b9600a4fbf7a404406e68e53999227b24f4e2fc56');spec=importlib.util.spec_from_file_location('actual_raw_whole_base',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='New measured actual basal crown f451';ROOT='Actual measured locally cleared root shoulder'
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(HR,HRS).read_bytes());x=dict(np.load(need(HP,HPS),allow_pickle=False));c=json.loads(need(CP,CPS).read_bytes());q=json.loads(need(MR,MRS).read_bytes());m=dict(np.load(need(MP,MPS),allow_pickle=False))
 assert j['actual_upper_rings_1_through_12_exact']and c['actual_changed_basal_scope_pass']and q['actual_source_pass']and q['actual_old_upper_132_material_points_exact']
 for record in (j,c,q):
  for p,h in record['source_hashes'].items():need(R/p,h)
 for k,v in m.items():assert hd(v)==q['actual_array_hashes'][k]
 old=N.inputs();assert np.array_equal(x['vertices'][:132],old[2]['actual_wood_ring_world'][11:143])
 for k,v in m.items():assert np.array_equal(v[:132],old[1][k][11:143])
 return a,b,j,x,c,q,m,old
def raw():
 return [bpy.data.objects[f'Actual Jac wood axis {i:03d}']for i in range(7)]
def add(x,m):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col)
 mesh=N.N.mesh(ROOT,x['vertices'],N.N.faces(x['faces_flat'],x['face_offsets']));mesh.materials.append(bpy.data.materials[N.MAT]);o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o);N.fields(o,m,slice(None))
 for p in mesh.polygons:p.use_smooth=len(p.vertices)==4
 for ob in raw():ob.hide_render=True;ob.hide_viewport=True
 bpy.context.view_layer.update()
def verify(a,b,j,x,c,q,m,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];o=bpy.data.objects[ROOT];assert len(col.objects)==1 and o.name==ROOT
 # Previous stock verified on old scene, exact raw geometry and
 # materials retained and still independently readable. Hide raw
 # overlapping visible base while new joined candidate is shown.
 S.collection.children.unlink(col);bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:S.collection.children.link(col);bpy.context.view_layer.update()
 assert all(ob.hide_render and ob.hide_viewport for ob in raw()) and not any(ob.hide_render or ob.hide_viewport for ob in [bpy.data.objects[f'Actual Jac wood axis {i:03d}']for i in range(7,802)])
 assert np.array_equal(N.N.coords(o.data.vertices),x['vertices'])and [list(p.vertices)for p in o.data.polygons]==N.N.faces(x['faces_flat'],x['face_offsets']) and o.data.materials[0]==bpy.data.materials[N.MAT]
 for i,(k,name) in enumerate(zip(('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight'),N.ATTR)):
  v=m[k]
  if i==0:v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');w=np.empty_like(v);o.data.color_attributes[name].data.foreach_get('color',w.reshape(-1))
  else:w=np.empty_like(v);o.data.attributes[name].data.foreach_get('value',w)
  assert np.array_equal(v,w)
 return dict(actual_previous_raw_whole_stock_exact=proof,actual_new_local_basal_root_geometry_exact=True,actual_original_raw_hidden_axes_count=7,actual_new_root_vertex_count=len(o.data.vertices),actual_new_root_polygon_count=len(o.data.polygons),actual_exact_root_bark_material_fields=True,actual_full_old_merged_root_and_lifecycle_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_JAC_MATURE_MEASURED_ROOT_SHOULDER_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-jac-mature-measured-root-shoulder-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,c,q,m,old=inputs();master=out/'Provisional-Jac-Mature-Measured-Root-Shoulder-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x,m);proof=verify(a,b,j,x,c,q,m,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual fresh mature measured basal root local clearance source. All raw old axes preserved hidden, original root historical merged source and continuous life held. No optic acceptance.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,c,q,m,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual measured basal source stock; no save/render or lifecycle acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_root_source_sha256=HPS,actual_root_contact_receipt_sha256=CPS,actual_root_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
