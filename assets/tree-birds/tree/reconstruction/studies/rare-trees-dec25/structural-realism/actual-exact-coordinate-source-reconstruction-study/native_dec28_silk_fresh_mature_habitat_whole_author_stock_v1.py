"""Exact previous independently stocked mature Silk f451 master plus
separate fresh true-grade habitat, source camera unchanged. No render,
global source collision/root artistic or full lifecycle qualification."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;P=D/'dec28-silk-fresh-mature-graded-habitat-v4';Jp=P/'fresh-silk-mature-graded-habitat-receipt.json';Ap=P/'fresh-silk-mature-graded-habitat.npz'
JS='976614db647d2b040871c18be106b06876fc06736985edcbe0eccf28fac29f82';AS='c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a'
BASE=D/'dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1';BM=BASE/'Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json'
BMS='7897b1c0008fb378da84233b3815766255df66486fd7f4f40b89e1ee374895a4';BAS='c568f62de16d8b1ba7e121346f0a897b4c7a1bb9dbd81a9d9f8182592ac0284c';BSS='ec1aa24c823151dc85154fb62e0a75c23ad401d2a3e876f841b79e5ffa294add'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(p,h):
 assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
helper=need(D/'native_dec28_silk_fresh_mature_leafy_whole_diagnostic_author_stock_v1.py','00b419be6b98eb0df12a4290c18452aaa6f8638444db9d12b790837a8dcdc25d');S=importlib.util.spec_from_file_location('exact_mature_silk_stock',helper);N=importlib.util.module_from_spec(S);S.loader.exec_module(N)
COL='New true grade habitat | diagnostic only';APR='Exact original boundary distant ground apron';GR='Fresh rooted grass closed physical blades'
PALETTE=[(.055,.030,.012),(.067,.062,.020),(.070,.091,.026),(.046,.112,.030),(.034,.132,.034),(.028,.15,.038)]
def inputs():
 for p,h in((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 A=json.loads(BA.read_bytes());B=json.loads(BS.read_bytes());assert A['actual_fresh_native_author_pass']and B['actual_fresh_native_stock_pass']and A['actual_master_sha256']==BMS==B['actual_master_sha256'] and B['actual_author_receipt_sha256']==BAS
 J=json.loads(need(Jp,JS).read_bytes());H=dict(np.load(need(Ap,AS),allow_pickle=False));assert J['actual_ground_edge_count']==96 and J['actual_outer_edge_coordinates_exact']and J['actual_grass_blade_count']==5638 and J['actual_tuft_count']==1250 and H['source_frames'][0]==451
 for k,v in H.items():assert hd(v)==J['actual_array_hashes'][k]
 for p,h in J['source_hashes'].items():need(D.parent.parent/p,h)
 X=N.inputs();return J,H,A,B,X
def face_indices(H):return np.repeat(np.clip(np.rint(H['fresh_grass_green_factor'][0]*5),0,5).astype('i4'),52)
def materials():
 out=[]
 for k,RGB in enumerate(PALETTE):
  mat=bpy.data.materials.new(f'Fresh grass physical pigment {k}');mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*RGB,1.);bs.inputs['Roughness'].default_value=.62;bs.inputs['Subsurface Weight'].default_value=.035;mat.diffuse_color=(*RGB,1.);out.append(mat)
 return out
def add(H):
 S=bpy.context.scene;assert not any(n in bpy.data.objects for n in(APR,GR))and COL not in bpy.data.collections
 C=bpy.data.collections.new(COL);S.collection.children.link(C);sand=bpy.data.objects[N.GROUND].data.materials[0]
 a=N.obj(APR,H['fresh_distant_apron_vertices'],H['fresh_distant_apron_triangles'].tolist(),[sand],C);a['Source scope']='Exact old grade boundary, separate distant continuation'
 g=N.obj(GR,H['fresh_grass_vertices'][0],H['fresh_grass_triangles'].tolist(),materials(),C);mi=face_indices(H);assert len(mi)==len(g.data.polygons);N.matidx(g.data,mi);g['Source scope']='Stable physical tiny closed grass, true grade and conservative root exclusion, not a named grass species'
 bpy.context.view_layer.update()
def verify(J,H,A,B,X):
 S=bpy.context.scene;C=bpy.data.collections[COL];assert {o.name for o in C.objects}=={APR,GR}and C in S.collection.children.values()
 # Old stock verifier retained exact, including original mesh count.
 # Temporarily unlink only the new collection in-memory, verify old
 # untouched objects, then relink exact same collection. Never save
 # the temporarily unlinked state.
 S.collection.children.unlink(C);bpy.context.view_layer.update()
 try:old=N.verify(*X);assert old==A['actual_stock_observations']==B['actual_stock_observations']
 finally:S.collection.children.link(C);bpy.context.view_layer.update()
 def exact(o,V,F):
  assert np.array_equal(N.N.coords(o.data.vertices),V)and [list(p.vertices)for p in o.data.polygons]==F.tolist() and np.max(abs(np.asarray(o.matrix_world)-np.eye(4)))<1e-8
 a=bpy.data.objects[APR];g=bpy.data.objects[GR];exact(a,H['fresh_distant_apron_vertices'],H['fresh_distant_apron_triangles']);exact(g,H['fresh_grass_vertices'][0],H['fresh_grass_triangles'])
 original_grade=N.N.coords(bpy.data.objects[N.GROUND].data.vertices);assert np.array_equal(H['fresh_distant_apron_vertices'][:96],original_grade[H['exact_ground_edge_indices']]);assert a.data.materials[0]==bpy.data.objects[N.GROUND].data.materials[0];assert np.array_equal(N.readmat(g.data),face_indices(H))
 for k,mat in enumerate(g.data.materials):
  bs=mat.node_tree.nodes.get('Principled BSDF');assert np.max(abs(np.asarray(bs.inputs['Base Color'].default_value)-np.asarray((*PALETTE[k],1.))))<1e-7 and abs(bs.inputs['Roughness'].default_value-.62)<1e-7
 assert len(g.data.materials)==len(PALETTE)and not a.hide_render and not g.hide_render
 return dict(actual_unchanged_old_whole_stock=old,actual_old_ground_edge_source_vertices=96,actual_grass_source_blades=5638,actual_grass_vertices=len(g.data.vertices),actual_grass_triangles=len(g.data.polygons),actual_apron_vertices=len(a.data.vertices),actual_apron_triangles=len(a.data.polygons),actual_new_scene_object_count=2,actual_grass_material_indices_sha256=hd(N.readmat(g.data)),actual_camera_unchanged=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_HABITAT_WHOLE_V1_'+mode.upper()+'_ONLY'and out==D/'dec28-silk-fresh-mature-habitat-whole-native-v1'and bpy.app.version[:3]==(4,3,2)
 J,H,A,B,X=inputs();master=out/'Persian-Silk-Fresh-Mature-Habitat-Whole-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM
  assert N.verify(*X)==A['actual_stock_observations'];add(H);proof=verify(J,H,A,B,X);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS)
  ar.write_text(json.dumps(dict(scope='Separate actual mature Silk f451 grade habitat diagnostic new native source, root and full lifecycle art held.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_input_sha256=AS,actual_source_receipt_sha256=JS,actual_original_stock_master_sha256=BMS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);J0=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and J0['actual_fresh_native_author_pass']and J0['actual_master_sha256']==ms and J0['actual_source_input_sha256']==AS and J0['actual_source_receipt_sha256']==JS
  proof=verify(J,H,A,B,X);assert proof==J0['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual habitat whole diagnostic verification, no save/render, no art claim.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_input_sha256=AS,actual_source_receipt_sha256=JS,actual_original_stock_master_sha256=BMS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
