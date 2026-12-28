"""Actual fresh reference-driven biological Jac stage, editable static
cotyledons and opposite true protophylls, true grounded roots and soil
aggregates. Original source actor clocks preserved as exact metadata in
new project and as separate prior native scene; no invented historical
clock, no full lifecycle/visual acceptance or rendering."""
from pathlib import Path
import hashlib,json,importlib.util,sys,base64
import numpy as np
import bpy
D=Path(__file__).resolve().parent
I=D/'dec28-jac-fresh-tapered-collar-membrane-native-source-input-v1';P=I/'fresh-jac-tapered-collar-membrane-native-source-input.npz';Jp=I/'fresh-jac-tapered-collar-membrane-native-source-input-receipt.json'
PS='df8b4cb9511d5fd0ac5c7601dc119234b0ad26c59e75ae0c5061050d30aebe8b';JS='975181ece8190aacbdc2f067faa3afdd8778e312f6b9ab55465f49d689fa28b9'
PR=D/'native_dec28_jac_f15_fresh_rooted_juvenile_apex_author_stock_v2.py';PRS='a3b7b5469b656aec41b8d61f8742b8769c345a3be59d6164e849c40126a6277e'
CLK=D/'DEC28-JAC-FIRST-LEAF-ORIGINAL-CLOCK-SOURCE-v1.json';CH='d87681f05baf55533872eb4321985108312e93db2b51d1e0437c93fab680700c'
ROOT='Fresh biological Jac | living slender hypocotyl and epicotyl';GROUND='Exact Cerrado f15 original terrain';SOIL='Actual physically grounded soil aggregates | 180 specimen clods';ATTR='Actual per-aggregate mineral earth variation';CUSTODY='Exact prior source actor clocks | custody only (base64)'
ORGANS=('Fresh opposed true protophyll 1','Fresh opposed true protophyll 2','Fresh bilobed cotyledon 1','Fresh bilobed cotyledon 2')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
S=importlib.util.spec_from_file_location('actual_prior_jac_native_helpers',need(PR,PRS));N=importlib.util.module_from_spec(S);S.loader.exec_module(N)
def inputs():
 J=json.loads(need(Jp,JS).read_bytes());Z=dict(np.load(need(P,PS),allow_pickle=False));assert J['actual_original_actor_count_preserved_in_prior_source']==4 and J['actual_true_protophyll_count']==2 and J['actual_new_cotyledon_count']==2 and J['actual_fresh_plant_habitat_contacts']==0 and J['source_frame']==15 and J['source_original_clock_witness_sha256']==CH
 for p,h in J['source_hashes'].items():need(D/p,h)
 assert set(Z)==set(J['source_array_members'])
 for k,v in Z.items():assert list(v.shape)==J['source_array_members'][k]['shape']and hd(v)==J['source_array_members'][k]['sha256']
 source_clock=need(CLK,CH).read_bytes();A=json.loads(source_clock);assert A['actual_original_v1_scale_rotation_hash_pass']and len(A['rows'])==4
 prior=D/'dec28-jac-f15-fresh-rooted-juvenile-apex-native-v2'
 for p,h in ((prior/'Jacaranda-Fresh-Rooted-Juvenile-Apex-f15-v1.blend','1215c7be3425fbb2135e7542d586bfa1b77b5bb63558bc35f16f971bf03c0c0d'),(prior/'fresh-native-author-receipt.json','d1703a085c83ddbcfcbb7854e33a365489519f04b42683ef87989276f2595d92'),(prior/'fresh-native-stock-receipt.json','876a36d25d49a74625ae98b8009bb4f2f8e1723e1ac9a1ac79d83856be8f3cf0')):need(p,h)
 prior2=D/'dec28-jac-fresh-cotyledon-protophyll-habitat-native-v1'
 for p,h in ((prior2/'Jacaranda-Fresh-Cotyledon-Protophyll-Habitat-v1.blend','5536e67993dd94b181506a1de7bbeb681a53ed17c8d9b7df96a17a6726e3319a'),(prior2/'fresh-native-author-receipt.json','028a51588426c118619fbfd0eb6c76737b3a3b552214133cc63b1f534ec078d9'),(prior2/'fresh-native-stock-receipt.json','b3dd6ff49a23206c26c2bd1f2151b40d3406a88e363f967e000e10687590fbe4')):need(p,h)
 return J,Z,source_clock
def mesh(name,v,f):return N.link(name,N.mesh(name,v,f))
VEIN='Actual fresh cotyledon vascular relief';THICK='Actual fresh cotyledon membrane thickness ratio'
def membrane(m):
 a=m.copy();a.name='Fresh Jac thin cotyledon membrane | vascular source attributes';t=a.node_tree;n=t.nodes;l=t.links;bs=n['Principled BSDF'];out=next(q for q in n if q.type=='OUTPUT_MATERIAL')
 v=n.new('ShaderNodeAttribute');v.name=VEIN;v.attribute_name=VEIN
 th=n.new('ShaderNodeAttribute');th.name=THICK;th.attribute_name=THICK
 # Only subtle physical optical contrast around the extra measured tissue.
 # Keep prior diffuse green; a thinner region transmits more incident light.
 mul=n.new('ShaderNodeMath');mul.name='Restrained midrib tonal variation';mul.operation='MULTIPLY';mul.inputs[1].default_value=.12;l.new(v.outputs['Fac'],mul.inputs[0])
 c=tuple(bs.inputs['Base Color'].default_value);mix=n.new('ShaderNodeMixRGB');mix.name='Membrane vascular diffuse';mix.inputs[1].default_value=c;mix.inputs[2].default_value=tuple(q*.74 for q in c[:3])+(1.,);l.new(mul.outputs[0],mix.inputs[0]);l.new(mix.outputs[0],bs.inputs['Base Color'])
 tr=n.new('ShaderNodeBsdfTranslucent');tr.name='Thin living membrane transmission';l.new(mix.outputs[0],tr.inputs['Color'])
 f=n.new('ShaderNodeMapRange');f.name='Measured membrane attenuation';f.clamp=True;f.inputs['From Min'].default_value=.05;f.inputs['From Max'].default_value=1.3;f.inputs['To Min'].default_value=.27;f.inputs['To Max'].default_value=.11;l.new(th.outputs['Fac'],f.inputs['Value'])
 blend=n.new('ShaderNodeMixShader');blend.name='Thin tissue light response';l.new(f.outputs['Result'],blend.inputs[0]);l.new(bs.outputs['BSDF'],blend.inputs[1]);l.new(tr.outputs['BSDF'],blend.inputs[2]);l.new(blend.outputs[0],out.inputs['Surface']);return a
def build(J,Z,C):
 bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.name='Fresh provisional Jac biological Fig4G stage';S.frame_start=S.frame_end=15;S.render.fps=24;S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100
 young,rootb,soil,greens=N.materials(J);cotymat=membrane(greens[2]);N.lighting();cam=N.cameras(J)
 h=mesh(ROOT,Z['fresh_rooted_stem_world'],Z['fresh_rooted_stem_triangles'].tolist());h.data.materials.append(young);m=h.data.attributes.new('Exact living cortex source mask','FLOAT','POINT');m.data.foreach_set('value',Z['fresh_young_cortex_mask'])
 for f in h.data.polygons:f.use_smooth=True
 for i,v in enumerate(Z['six_actual_roots_world'],1):
  o=mesh(f'{i:03d} | actual preserved grounded lateral root',v,N.tube_faces());o.data.materials.append(rootb)
  for f in o.data.polygons:f.use_smooth=len(f.vertices)<8
 o=mesh(GROUND,Z['original_ground_basis'],N.faces(Z['original_ground_corners'],Z['original_ground_offsets']));o.data.materials.append(soil);o.shape_key_add(name='Original ground basis');k=o.shape_key_add(name='Exact original relative pressure');k.data.foreach_set('co',Z['original_ground_pressure'].reshape(-1));k.value=J['source_true_ground_pressure']
 for i,name in enumerate(ORGANS):
  o=mesh(name,Z[f'fresh_organ_{i}_world'],Z[f'fresh_organ_{i}_triangles'].tolist())
  for k,m in enumerate(greens):o.data.materials.append(cotymat if i>=2 and k==2 else m)
  if i>=2:
   for n,key in ((VEIN,'vein_mask'),(THICK,'membrane_thickness_weight')):
    a=o.data.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',Z[f'fresh_organ_{i}_{key}'])
  o.data.polygons.foreach_set('material_index',Z[f'fresh_organ_{i}_material_indices'])
  o['Biological source role']='Fresh figure-guided static role; no historic actor clock on this mesh'
  if i<2:o['Prior source donor index']=i
  for f in o.data.polygons:f.use_smooth=True
 o=mesh(SOIL,Z['soil_aggregate_source_world'],Z['soil_aggregate_triangles'].tolist());m=o.data
 m0=soil.copy();m0.name='Living stage actual soil aggregate | source mineral tonal field';m.materials.append(m0);a=m.attributes.new(ATTR,'FLOAT','POINT');a.data.foreach_set('value',Z['soil_aggregate_source_color_weights'])
 t=m0.node_tree;n=t.nodes;l=t.links;bs=n['Principled BSDF'];old=bs.inputs['Base Color'].links[0].from_socket;a=n.new('ShaderNodeAttribute');a.name=ATTR;a.attribute_name=ATTR
 mul=n.new('ShaderNodeMixRGB');mul.name='Source restrained soil aggregate diffuse variation';mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;l.new(old,mul.inputs[1]);l.new(a.outputs['Fac'],mul.inputs[2]);l.new(mul.outputs[0],bs.inputs['Base Color'])
 for f in m.polygons:f.use_smooth=False
 bpy.data.texts.new(CUSTODY).write(base64.b64encode(C).decode('ascii'))
 S['Biological stage']='Fresh reference-guided static seedling, display slot f15 only—not historical f15 biological chronology.'
 S['Prior actor clock custody SHA256']=CH;S['Prior actor source roles preserved']=4;S['Fresh cotyledon actor count']=2;S['Fresh protophyll actor count']=2
 S.frame_set(15);bpy.context.view_layer.update();return cam
def verify(J,Z,C):
 scene=bpy.context.scene;assert (scene.frame_start,scene.frame_end,scene.render.fps)==(15,15,24);scene.frame_set(15);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 assert scene['Prior actor clock custody SHA256']==CH and scene['Prior actor source roles preserved']==4 and scene['Fresh cotyledon actor count']==2 and scene['Fresh protophyll actor count']==2
 text=bpy.data.texts[CUSTODY].as_string();assert base64.b64decode(text)==C and hashlib.sha256(base64.b64decode(text)).hexdigest()==CH
 def exact(o,v,t):
  assert np.array_equal(N.coords(o.data.vertices),v)and [list(f.vertices)for f in o.data.polygons]==t
  err=float(np.max(abs(N.world(o,dg)-v)));assert err<3e-7;return err
 root=bpy.data.objects[ROOT];re=exact(root,Z['fresh_rooted_stem_world'],Z['fresh_rooted_stem_triangles'].tolist());a=root.data.attributes['Exact living cortex source mask'];w=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',w);assert np.array_equal(w,Z['fresh_young_cortex_mask'])
 rr=[]
 for i,v in enumerate(Z['six_actual_roots_world'],1):rr.append(exact(bpy.data.objects[f'{i:03d} | actual preserved grounded lateral root'],v,N.tube_faces()))
 o=bpy.data.objects[GROUND];G=o.data.shape_keys;assert np.array_equal(N.coords(G.key_blocks[0].data),Z['original_ground_basis'])and np.array_equal(N.coords(G.key_blocks[1].data),Z['original_ground_pressure'])and [list(f.vertices)for f in o.data.polygons]==N.faces(Z['original_ground_corners'],Z['original_ground_offsets'])
 ge=float(np.max(abs(N.world(o,dg)-Z['ground_f15_world'])));assert ge<3e-7
 leaf=[]
 for i,name in enumerate(ORGANS):
  o=bpy.data.objects[name];err=exact(o,Z[f'fresh_organ_{i}_world'],Z[f'fresh_organ_{i}_triangles'].tolist());mi=np.empty(len(o.data.polygons),dtype='i4');o.data.polygons.foreach_get('material_index',mi);assert np.array_equal(mi,Z[f'fresh_organ_{i}_material_indices'])and not o.animation_data and not o.hide_render and not o.hide_viewport
  if i>=2:
   for n,key in ((VEIN,'vein_mask'),(THICK,'membrane_thickness_weight')):
    a=o.data.attributes[n];q=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',q);assert np.array_equal(q,Z[f'fresh_organ_{i}_{key}'])
   M=o.data.materials[2];assert M.node_tree.nodes[VEIN].attribute_name==VEIN and M.node_tree.nodes[THICK].attribute_name==THICK and M.node_tree.nodes['Thin tissue light response'].type=='MIX_SHADER'
  leaf.append(dict(actor=name,actual_world_source_error_m=err,actual_world_bounds_m=[Z[f'fresh_organ_{i}_world'].min(0).tolist(),Z[f'fresh_organ_{i}_world'].max(0).tolist()],actual_vertices=len(o.data.vertices),actual_triangles=len(o.data.polygons)))
 o=bpy.data.objects[SOIL];se=exact(o,Z['soil_aggregate_source_world'],Z['soil_aggregate_triangles'].tolist());a=o.data.attributes[ATTR];w=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',w);assert np.array_equal(w,Z['soil_aggregate_source_color_weights'])and all(not f.use_smooth for f in o.data.polygons)
 diag=bpy.data.objects[N.CAM];plan=J['source_diagnostic_camera'];assert np.max(abs(np.asarray(diag.matrix_world,dtype='f8')-np.asarray(plan['camera_matrix_world'])))<2e-6 and abs(diag.data.ortho_scale-plan['orthographic_scale_m'])<2e-7 and scene.camera.name=='01 | Portrait from seedling through standing seasons'
 assert len([o for o in scene.objects if o.type=='MESH'])==13
 return dict(actual_original_clock_custody_sha256=CH,actual_root_source_world_error_m=re,actual_six_root_world_errors_m=rr,actual_ground_source_world_error_m=ge,actual_fresh_four_organ_witnesses=leaf,actual_habitat_source_world_error_m=se,actual_habitat_color_sha256=hd(w),actual_original_camera_matrix=[list(x)for x in scene.camera.matrix_world],actual_original_camera_ortho_m=float(scene.camera.data.ortho_scale),actual_diagnostic_camera_matrix=[list(x)for x in diag.matrix_world],actual_diagnostic_camera_ortho_m=float(diag.data.ortho_scale))
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC28_JAC_FRESH_TAPERED_COLLAR_MEMBRANE_HABITAT_V2_'+mode.upper()+'_ONLY'
 assert out==D/'dec28-jac-fresh-tapered-collar-membrane-habitat-native-v2'and out.is_dir()and bpy.app.version[:3]==(4,3,2)
 J,Z,C=inputs();master=out/'Jacaranda-Fresh-Tapered-Collar-Membrane-Habitat-v2.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir());cam=build(J,Z,C);proof=verify(J,Z,C);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False)
  ar.write_text(json.dumps(dict(scope='Fresh actual reference-guided biological Jac static stage; original source clock exact custody only, no historical/full lifecycle/visual claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,actual_original_camera_witness=cam,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);assert Path(bpy.data.filepath).resolve()==master and not sr.exists();A=json.loads(ar.read_bytes());assert A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms and A['actual_source_input_sha256']==PS and A['actual_source_receipt_sha256']==JS
  proof=verify(J,Z,C);assert proof==A['actual_stock_observations'];need(master,ms)
  sr.write_text(json.dumps(dict(scope='Independent fresh Jac biological static native stock, no save/render.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
