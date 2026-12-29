"""Root-coordinated actual Silk physical cortical mesh, direct from exact
stocked 99f mature habitat/2850 old compound actors. Existing old root
hidden not deleted, old optical materials on unaffected remote wood kept.
No shader displacement added on actual physical cortex, no art acceptance."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-silk-mature-ground-litter-differentiated-canopy-native-v1';BM=BASE/'Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='99f24cbcb6a12a3a1cde3f8e7b6a3f89b184c456bffdc61a82e34b65f12ff762';BAS='f370c1e3436390bdccf7d590bfef6552b9351a3412b33a4b7c095397150ba738';BSS='d8993f8921abcdbb73d8e9551dda743dd69c42ff36ee52c9005c757dc2c9cdbd'
H=D/'dec29-silk-moving-ray-root-physical-cortex-relief-v1';P=H/'silk-moving-ray-root-physical-cortex-relief.npz';PR=H/'silk-moving-ray-root-physical-cortex-relief-receipt.json';PS='afd52150f656200e16941e88573892f151b94eb7bf348a0d24a90dcac75f25ef';PRS='9823246f1ad2d5d672f4b47169d40986124d7180f238bf7400e4e74c224b6acb';C=D/'dec29-silk-physical-cortex-relief-complete-scope-v1/silk-physical-cortex-relief-complete-scope-receipt.json';CS='928247e15f3504cc91e85622824c7e621fc0dbe32e8ab7f190992322d2e4458e'
helper=need(D/'native_dec29_silk_mature_ground_litter_differentiated_canopy_author_stock_v1.py','0d8f206b0ec0972ac2c7008f8f0e929a1fea7ef889252a81b53b091ae51b2321');spec=importlib.util.spec_from_file_location('stocked_exact_mature_silk_habitat_canopy',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='Actual physical Albizia cortex and two connected shoulders';ROOT='Actual 67821 point physical Albizia root-bole-collars';MAT='Albizia actual geometry-bearing physical cortex pigment';VEC='Actual bark longitudinal tangent';DISP='Actual signed cortical displacement metres'
def inputs():
 for p,h in((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(PR,PRS).read_bytes());z=dict(np.load(need(P,PS),allow_pickle=False));c=json.loads(need(C,CS).read_bytes());assert j['actual_closed_oriented_positive_volume']and c['actual_complete_modified_cortex_scope_pass']and c['actual_old_two_collar_points_exact']==2286 and c['actual_grass_broad_overlap_count']==0 and c['actual_old_litter_broad_overlap_count']==0 and c['actual_min_modified_surface_height_above_grade_m']>.005 and j['actual_final_vertices']==67821 and j['actual_final_triangles']==135638 and len(z['vertices'])==67821 and len(z['triangles'])==135638
 for q in(j,c):
  for p,h in q['source_hashes'].items():need(R/p,h)
 for k,v in z.items():assert hd(v)==j['actual_array_hashes'][k]
 return a,b,z,N.inputs()
def material():
 m=bpy.data.materials.new(MAT);m.use_nodes=True;t=m.node_tree;bs=t.nodes.get('Principled BSDF');AA=[]
 for name in N.N.N.ATTR.values():
  n=t.nodes.new('ShaderNodeAttribute');n.name=n.attribute_name=name;AA.append(n)
 t.links.new(AA[0].outputs['Color'],bs.inputs['Base Color']);t.links.new(AA[1].outputs['Fac'],bs.inputs['Roughness']);return m
def add(z):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col);mesh=bpy.data.meshes.new(ROOT);mesh.from_pydata(z['vertices'].tolist(),[],z['triangles'].tolist());mesh.materials.append(material());mesh.update();o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o)
 for k,name in N.N.N.ATTR.items():
  v=z[k]
  if k=='color_linear':v=np.column_stack((v,np.ones(len(v),'f4'))).astype('f4');aa=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');aa.data.foreach_set('color',v.reshape(-1))
  else:aa=mesh.attributes.new(name,'FLOAT','POINT');aa.data.foreach_set('value',v.astype('f4'))
 aa=mesh.attributes.new(DISP,'FLOAT','POINT');aa.data.foreach_set('value',z['actual_physical_signed_relief_m']);aa=mesh.attributes.new(VEC,'FLOAT_VECTOR','POINT');aa.data.foreach_set('vector',z['actual_bark_longitudinal_tangent'].reshape(-1))
 for p in mesh.polygons:p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices(z['actual_continuous_vertex_normals'].tolist());mesh.update();prior=bpy.data.objects[N.N.ROOT];assert not prior.hide_render and not prior.hide_viewport;prior.hide_render=True;prior.hide_viewport=True;bpy.context.view_layer.update()
def verify(a,b,z,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];assert len(col.objects)==1;prior=bpy.data.objects[N.N.ROOT];assert prior.hide_render and prior.hide_viewport;S.collection.children.unlink(col);prior.hide_render=False;prior.hide_viewport=False;bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:prior.hide_render=True;prior.hide_viewport=True;S.collection.children.link(col);bpy.context.view_layer.update()
 o=bpy.data.objects[ROOT];mesh=o.data;v=np.empty(z['vertices'].size,'f4');mesh.vertices.foreach_get('co',v);assert np.array_equal(v.reshape(z['vertices'].shape),z['vertices'])and [list(p.vertices)for p in mesh.polygons]==z['triangles'].tolist()and mesh.materials[0].name==MAT and mesh.has_custom_normals and all(p.use_smooth for p in mesh.polygons)
 for k,n in N.N.N.ATTR.items():
  X=z[k]
  if k=='color_linear':X=np.column_stack((X,np.ones(len(X),'f4'))).astype('f4');y=np.empty_like(X);mesh.color_attributes[n].data.foreach_get('color',y.reshape(-1))
  else:y=np.empty_like(X);mesh.attributes[n].data.foreach_get('value',y)
  assert np.array_equal(X,y)
 for k,n,typ in(('actual_physical_signed_relief_m',DISP,'value'),('actual_bark_longitudinal_tangent',VEC,'vector')):
  w=np.empty_like(z[k]);mesh.attributes[n].data.foreach_get(typ,w.reshape(-1));assert np.array_equal(w,z[k])
 ids=np.empty(len(mesh.loops),'i4');mesh.loops.foreach_get('vertex_index',ids);cn=np.empty(len(mesh.loops)*3,'f4');mesh.corner_normals.foreach_get('vector',cn);dp=np.einsum('ij,ij->i',cn.reshape(-1,3),z['actual_continuous_vertex_normals'][ids]);assert np.min(dp)>.9990;assert not any(n.type=='BUMP'for n in mesh.materials[0].node_tree.nodes)
 return dict(actual_previous_stock_exact=proof,actual_physical_source_vertex_count=len(z['vertices']),actual_physical_source_triangle_count=len(z['triangles']),actual_same_old_two_living_collars=True,actual_physical_cortex_fields_exact=True,actual_new_custom_normals_min_dot=float(np.min(dp)),actual_old_root_preserved_hidden=True,actual_no_added_shader_displacement=True,actual_source_and_native_art_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_MOVING_RAY_PHYSICAL_CORTEX_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-moving-ray-physical-cortex-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,z,old=inputs();master=out/'Persian-Silk-Mature-Moving-Ray-Physical-Cortex-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(z);proof=verify(a,b,z,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual physical root/bole cortex and two original connected collars, old 2850 mature canopy and physical habitat preserved, no optical/lifecycle acceptance.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_physical_cortex_sha256=PS,actual_source_contact_scope_sha256=CS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,z,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent exact child stock; no save/render/art acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_physical_cortex_sha256=PS,actual_source_contact_scope_sha256=CS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
