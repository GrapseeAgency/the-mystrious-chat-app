"""Distinct native diagnostic actual provisional Jac measured root with
new physically rooted generic Cerrado tussocks and actual mineral
field. Original exact grade/tree source retained. f451 only, no render."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-jac-mature-measured-root-shoulder-native-v1';BM=BASE/'Provisional-Jac-Mature-Measured-Root-Shoulder-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='afe4c102d7330bb7dafc615040aabbca078fde45fde5466c6a1288cf0cd835fe';BAS='704e7c7e48d54cb9aefa0fad03b9efa9bc5137ebac37a0cbb99964a0b6037a17';BSS='b955847a4cff8aa5204f0e328105a266de418b48ce86b4e93127fa71dd58bc4a'
H=D/'dec29-jac-mature-graded-patchy-herbaceous-habitat-v1';HP=H/'fresh-jac-mature-graded-patchy-habitat.npz';HR=H/'fresh-jac-mature-graded-patchy-habitat-receipt.json';HPS='fd96930383de1987bca2768d699f359559914d6de6e6144757fd9bc1a7ee37db';HRS='d0a30eeaa7ac81dd46a8b681902535daf58aabdb45d3f08a32656b1423ce154a'
M=D/'dec29-jac-mature-actual-habitat-mineral-field-v2';MP=M/'fresh-jac-mature-mineral-habitat-field.npz';MR=M/'fresh-jac-mature-mineral-habitat-field-receipt.json';MPS='2cdc74bc8330a6e894500764613cc6300d6f24e69d305b9b531ff6b426718c86';MRS='a15848ee6c700ba001ad475a36623f2f729478c051c776849a84e54c293b1cea'
helper=need(D/'native_dec29_jac_mature_measured_root_shoulder_author_stock_v1.py','9b3cd7bf1ef12f9461133ea68d405e67c083a8fbc9b84d7d19214e128bb3be14');spec=importlib.util.spec_from_file_location('actual_measured_jac_root_base',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='Actual patchy generic Cerrado rooted groundcover';GRASS='Actual 8432 physically rooted source grass blades';GM='Actual seasonal herbaceous source material';SM='Actual mineral organic source soil';COLOR='Actual ground linear pigment';ROUGH='Actual ground roughness';GREEN='Actual grass source green factor'
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(HR,HRS).read_bytes());x=dict(np.load(need(HP,HPS),allow_pickle=False));q=json.loads(need(MR,MRS).read_bytes());m=dict(np.load(need(MP,MPS),allow_pickle=False));assert j['actual_source_pass']and j['actual_blade_count']==8432 and j['actual_tuft_count']==1400 and q['actual_source_pass']
 for record in (j,q):
  for p,h in record['source_hashes'].items():need(R/p,h)
 for dat,rec in ((x,j),(m,q)):
  for k,v in dat.items():assert hd(v)==rec['actual_array_hashes'][k]
 assert x['source_frames'][0]==m['source_frames'][0]==451
 return a,b,j,x,q,m,N.inputs()
def grassmat():
 m=bpy.data.materials.new(GM);m.use_nodes=True;t=m.node_tree;n=t.nodes;l=t.links;bs=n.get('Principled BSDF');a=n.new('ShaderNodeAttribute');a.name=a.attribute_name=GREEN;mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.27,.18,.07,1);mix.inputs[2].default_value=(.055,.21,.031,1);l.new(a.outputs['Fac'],mix.inputs[0]);l.new(mix.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.65;return m
def soilmat():
 m=bpy.data.materials.new(SM);m.use_nodes=True;t=m.node_tree;n=t.nodes;l=t.links;bs=n.get('Principled BSDF');a=n.new('ShaderNodeAttribute');a.name=a.attribute_name=COLOR;r=n.new('ShaderNodeAttribute');r.name=r.attribute_name=ROUGH;geom=n.new('ShaderNodeNewGeometry');tex=n.new('ShaderNodeTexNoise');tex.name='Metric soil clod fine texture';tex.inputs['Scale'].default_value=105.;tex.inputs['Detail'].default_value=2.;b=n.new('ShaderNodeBump');b.name='Submillimetre actual source ground texture';b.inputs['Strength'].default_value=.4;b.inputs['Distance'].default_value=.00085
 l.new(a.outputs['Color'],bs.inputs['Base Color']);l.new(r.outputs['Fac'],bs.inputs['Roughness']);l.new(geom.outputs['Position'],tex.inputs['Vector']);l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal']);return m
def add(x,m):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col)
 mesh=bpy.data.meshes.new(GRASS);mesh.from_pydata(x['actual_grass_vertices'][0].tolist(),[],x['actual_grass_triangles'].tolist());mesh.update();mesh.materials.append(grassmat());o=bpy.data.objects.new(GRASS,mesh);col.objects.link(o);a=mesh.attributes.new(GREEN,'FLOAT','POINT');val=np.repeat(x['actual_grass_green_factor'][0],28).astype('f4');assert len(val)==len(mesh.vertices);a.data.foreach_set('value',val)
 sm=soilmat()
 for obj,key in ((bpy.data.objects[N.N.GROUND],'actual_ground'),(bpy.data.objects[N.N.APR],'actual_apron')):
  old=obj.data.materials[0];old.use_fake_user=True;obj.data.materials.clear();obj.data.materials.append(sm);c=m[key+'_base_color_linear'][0];v=np.column_stack((c,np.ones(len(c),dtype='f4'))).astype('f4');a=obj.data.color_attributes.new(name=COLOR,type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1));r=obj.data.attributes.new(ROUGH,'FLOAT','POINT');r.data.foreach_set('value',m[key+'_roughness'][0]);obj.data.update()
 bpy.context.view_layer.update()
def verify(a,b,j,x,q,m,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];o=bpy.data.objects[GRASS];assert len(col.objects)==1
 S.collection.children.unlink(col);bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:S.collection.children.link(col);bpy.context.view_layer.update()
 mesh=o.data;coords=np.empty(len(mesh.vertices)*3,dtype='f4');mesh.vertices.foreach_get('co',coords);assert np.array_equal(coords.reshape(-1,3),x['actual_grass_vertices'][0]);tri=np.empty(len(mesh.polygons)*3,dtype='i4');mesh.polygons.foreach_get('vertices',tri);assert np.array_equal(tri.reshape(-1,3),x['actual_grass_triangles']);g=np.empty(len(mesh.vertices),dtype='f4');mesh.attributes[GREEN].data.foreach_get('value',g);assert np.array_equal(g,np.repeat(x['actual_grass_green_factor'][0],28))
 for obj,key in ((bpy.data.objects[N.N.GROUND],'actual_ground'),(bpy.data.objects[N.N.APR],'actual_apron')):
  assert obj.data.materials[0]==bpy.data.materials[SM];v=m[key+'_base_color_linear'][0];v=np.column_stack((v,np.ones(len(v),dtype='f4'))).astype('f4');a0=np.empty_like(v);obj.data.color_attributes[COLOR].data.foreach_get('color',a0.reshape(-1));assert np.array_equal(v,a0);r0=np.empty(len(v),dtype='f4');obj.data.attributes[ROUGH].data.foreach_get('value',r0);assert np.array_equal(r0,m[key+'_roughness'][0])
 return dict(actual_previous_measured_root_stock_exact=proof,actual_physical_grass_blades=8432,actual_grass_tuft_count=1400,actual_grass_vertices=len(mesh.vertices),actual_grass_triangles=len(mesh.polygons),actual_exact_source_material_and_grade=True,actual_full_seasonal_native_and_artist_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_JAC_MATURE_GRADED_HERBACEOUS_HABITAT_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-jac-mature-graded-herbaceous-habitat-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,j,x,q,m,old=inputs();master=out/'Provisional-Jac-Mature-Graded-Herbaceous-Habitat-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(x,m);proof=verify(a,b,j,x,q,m,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual physically rooted f451 specimen habitat author; source identity and original measured root retained. Full continuous, global and artistic acceptance not claimed.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_habitat_source_sha256=HPS,actual_soil_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,x,q,m,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual measured root habitat stock; no save/render/art claim.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_habitat_source_sha256=HPS,actual_soil_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
