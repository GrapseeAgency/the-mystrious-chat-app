"""Root-only actual source-qualified V5 inter-root asymmetric basal anatomy
and physically geometry-bearing irregular cortical relief. Exact current
V2 native rooted habitat and 5304 canopy stock retained, old contact holds
explicit. No render or production art acceptance."""
from pathlib import Path
import hashlib,json,sys,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-jac-mature-moving-ray-root-directional-bark-litter-native-v2';BM=BASE/'Provisional-Jac-Mature-Moving-Ray-Root-Directional-Bark-Litter-v2.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='2b1f7b0a57c3fa2a1ab15b26bdd1ceb7456275462bb7ddd131095f5f0df6cce3';BAS='366779d6e821b3ce69716e55fb86bf9908f4cde3fe4fe13258e76e5043e1e004';BSS='ed203c69b4e67e932a3443b03fc3a770052df78a530ae4a3c31c3912d67f61e8'
H=D/'dec29-jac-interroot-physical-cortex-relief-v4';P=H/'jac-interroot-physical-cortex-relief.npz';PR=H/'jac-interroot-physical-cortex-relief-receipt.json';PS='b8244da96edb7de05af4e3973e7a7f31156f9444676640bae40312b5ea6f33c9';PRS='9830378eefefca6fa6ef858119ada1b8f7d7484a4d5ac914d4bbac12d53ba84f';C=D/'dec29-jac-physical-cortex-relief-v4-complete-scope-v1/jac-physical-cortex-relief-v4-complete-scope-receipt.json';CS='5eb48884ec860504372c7c86ebc6d34dd26f959b740f1cb024ee7c61ce403d44'
helper=need(D/'native_dec29_jac_mature_moving_ray_root_directional_bark_litter_author_stock_v2.py','12be72bc0f645bf1970671f40cbcd925f71faaff91fd671245d56dd19f655ac5');spec=importlib.util.spec_from_file_location('actual_stocked_jac_v2_moving_ray_habitat',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
COL='Actual inter-root connected four collars and physical cortical geometry';ROOT='Actual Jac physical cortex relief root and four living collars';MAT='Jac source geometry-bearing cortex material';DISP='Actual signed cortical microgeometry metres';

def inputs():
 for p,h in((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 j=json.loads(need(PR,PRS).read_bytes());z=dict(np.load(need(P,PS),allow_pickle=False));c=json.loads(need(C,CS).read_bytes());assert j['actual_closed_oriented_positive_volume']and j['actual_old_external_axis7_pairs_exact_across_relief_and_baseline']and c['actual_complete_modified_cortex_scope_pass']and c['actual_old_axis7_contact_points_retained']==18 and c['actual_grass_and_old_litter_broad_overlap_count']==0 and c['actual_min_modified_surface_height_above_grade_m']>.005 and j['actual_final_vertices']==74748 and j['actual_final_triangles']==149492 and len(z['vertices'])==74748 and len(z['triangles'])==149492
 for q in(j,c):
  for p,h in q['source_hashes'].items():need(R/p,h)
 for k,v in z.items():assert hd(v)==j['actual_array_hashes'][k]
 assert np.array_equal(z['vertices'][z['actual_retained_original_axis7_contact_points']],z['actual_unrelieved_subdivision_vertices'][z['actual_retained_original_axis7_contact_points']]);return a,b,z,N.inputs()
def material():
 m=bpy.data.materials.new(MAT);m.use_nodes=True;t=m.node_tree;bs=t.nodes.get('Principled BSDF');attrs=[]
 for name in N.N.ATTR:
  a=t.nodes.new('ShaderNodeAttribute');a.name=a.attribute_name=name;attrs.append(a)
 # Actual physical displacement lies in mesh, not a fake second shader
 # displacement. Actual source pigment/roughness carries coarse grain.
 t.links.new(attrs[0].outputs['Color'],bs.inputs['Base Color']);t.links.new(attrs[1].outputs['Fac'],bs.inputs['Roughness']);return m
def add(z):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col);mesh=bpy.data.meshes.new(ROOT);mesh.from_pydata(z['vertices'].tolist(),[],z['triangles'].tolist());mesh.materials.append(material());mesh.update();o=bpy.data.objects.new(ROOT,mesh);col.objects.link(o)
 for i,(k,name)in enumerate(zip(('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight'),N.N.ATTR)):
  v=z[k]
  if i==0:v=np.column_stack((v,np.ones(len(v),'f4'))).astype('f4');a=mesh.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1))
  else:a=mesh.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',v)
 a=mesh.attributes.new(DISP,'FLOAT','POINT');a.data.foreach_set('value',z['actual_physical_signed_relief_m']);a=mesh.attributes.new(N.VEC,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',z['actual_bark_longitudinal_tangent'].reshape(-1));
 for p in mesh.polygons:p.use_smooth=True
 mesh.normals_split_custom_set_from_vertices(z['actual_continuous_vertex_normals'].tolist());mesh.update();old=bpy.data.objects[N.ROOT];assert not old.hide_render and not old.hide_viewport;old.hide_render=True;old.hide_viewport=True;bpy.context.view_layer.update()
def verify(a,b,z,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];assert len(col.objects)==1;prior=bpy.data.objects[N.ROOT];assert prior.hide_render and prior.hide_viewport;S.collection.children.unlink(col);prior.hide_render=False;prior.hide_viewport=False;bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:prior.hide_render=True;prior.hide_viewport=True;S.collection.children.link(col);bpy.context.view_layer.update()
 o=bpy.data.objects[ROOT];m=o.data;co=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',co);assert np.array_equal(co.reshape(-1,3),z['vertices'])and len(m.polygons)==len(z['triangles']);loop=np.empty(len(m.loops),'i4');m.loops.foreach_get('vertex_index',loop);assert np.array_equal(loop.reshape(-1,3),z['triangles'])and all(p.use_smooth for p in m.polygons);assert m.has_custom_normals;mats=m.materials[0];assert mats.name==MAT and len([n for n in mats.node_tree.nodes if n.type=='BUMP'])==0
 for i,(k,name)in enumerate(zip(('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight'),N.N.ATTR)):
  v=z[k]
  if i==0:v=np.column_stack((v,np.ones(len(v),'f4'))).astype('f4');w=np.empty_like(v);m.color_attributes[name].data.foreach_get('color',w.reshape(-1))
  else:w=np.empty_like(v);m.attributes[name].data.foreach_get('value',w)
  assert np.array_equal(v,w)
 for name,k,field in((DISP,'actual_physical_signed_relief_m','value'),(N.VEC,'actual_bark_longitudinal_tangent','vector')):
  v=z[k];w=np.empty_like(v);m.attributes[name].data.foreach_get(field,w.reshape(-1));assert np.array_equal(v,w)
 cn=np.empty(len(m.loops)*3,'f4');m.corner_normals.foreach_get('vector',cn);dp=np.einsum('ij,ij->i',cn.reshape(-1,3),z['actual_continuous_vertex_normals'][loop]);assert np.min(dp)>.9990,(float(np.min(dp)),)
 return dict(actual_previous_complete_stock_exact=proof,actual_new_exact_subdivided_geometry=True,actual_physical_relief_vertex_count=len(z['actual_changed_relief_points']),actual_new_vertices=len(m.vertices),actual_new_triangles=len(m.polygons),actual_original_old_root_held_preserved_hidden=True,actual_real_geometry_bearing_bark_no_shader_displacement=True,actual_exact_source_material_fields=True,actual_custom_normal_min_dot=float(np.min(dp)),actual_original_old_axis7_contact_hold_preserved=True,actual_native_artist_and_continuous_lifecycle_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_JAC_MATURE_INTERROOT_PHYSICAL_CORTEX_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-jac-mature-interroot-physical-cortex-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,z,old=inputs();master=out/'Provisional-Jac-Mature-Interroot-Physical-Cortex-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(z);proof=verify(a,b,z,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual native Jac inter-root concavity and source-qualified physical cortex irregular relief geometry. Previous entire stock retained, old external branch hold not called repaired. No render or artistic acceptance.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_physical_cortex_sha256=PS,actual_source_contact_scope_sha256=CS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,z,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent actual physical cortex native stock, no save/render/art acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_physical_cortex_sha256=PS,actual_source_contact_scope_sha256=CS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
