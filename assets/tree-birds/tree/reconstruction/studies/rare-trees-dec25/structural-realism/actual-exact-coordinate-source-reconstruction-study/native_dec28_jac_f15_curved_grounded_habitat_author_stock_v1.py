"""Fresh actual curved Jac f15 living seedling and physical rooted soil
aggregates, original source portrait and exact prior diagnostic camera.
Independent author/stock only, no historical native, no new cotyledon,
no visual approval or full lifecycle.
"""
from pathlib import Path
import hashlib,json,importlib.util,sys
import numpy as np
import bpy
D=Path(__file__).resolve().parent
I=D/'dec28-jac-f15-curved-native-source-input-v1';P=I/'fresh-jac-f15-native-source-input.npz';Jp=I/'fresh-jac-f15-native-source-input-receipt.json'
PS='52971a23a891ed9821493811986b95a8bcf427acc51e5b6c3fce213b81ba4127';JS='8322e373d37ebe2cc1e0b930964cf4ef3a97b926517cd761d0eeb7e5c5eab42b'
H=D/'dec28-jac-f15-grounded-soil-aggregate-source-v3';HP=H/'fresh-jac-f15-grounded-soil-aggregates-source.npz';HR=H/'fresh-jac-f15-grounded-soil-aggregates-source-receipt.json'
HS='b9c2a2a2c50e4fcbe73e95a16a310a5542e67620ce0b0889eeaf467c6d0085e8';HRS='abff7d8d1177942a52502213f632c40039d065156af18668193d8524f69b7675'
PR=D/'native_dec28_jac_f15_fresh_rooted_juvenile_apex_author_stock_v2.py';PRS='a3b7b5469b656aec41b8d61f8742b8769c345a3be59d6164e849c40126a6277e'
NAME='Actual physically grounded soil aggregates | 180 specimen clods';ATTR='Actual per-aggregate mineral earth variation'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
s=importlib.util.spec_from_file_location('original_jac_static_native_verified_helpers_v2',need(PR,PRS));N=importlib.util.module_from_spec(s);s.loader.exec_module(N)
N.I=I;N.P=P;N.Jp=Jp;N.PS=PS;N.JS=JS
def inputs():
 J,Z,C=N.inputs();A=json.loads(need(HR,HRS).read_bytes());assert A['actual_source_aggregate_count']==180 and A['actual_source_all_tree_root_organ_no_new_contacts']and A['actual_source_all_terrain_contacts_qualified']and A['actual_source_no_overlap_AABB']
 for p,h in A['source_hashes'].items():need(D/p,h)
 H0=dict(np.load(need(HP,HS),allow_pickle=False));assert set(H0)==set(A['actual_source_array_hashes'])
 for k,v in H0.items():assert hd(v)==A['actual_source_array_hashes'][k]
 prior=D/'dec28-jac-f15-fresh-rooted-juvenile-apex-native-v2'
 for p,h in ((prior/'Jacaranda-Fresh-Rooted-Juvenile-Apex-f15-v1.blend','1215c7be3425fbb2135e7542d586bfa1b77b5bb63558bc35f16f971bf03c0c0d'),(prior/'fresh-native-author-receipt.json','d1703a085c83ddbcfcbb7854e33a365489519f04b42683ef87989276f2595d92'),(prior/'fresh-native-stock-receipt.json','876a36d25d49a74625ae98b8009bb4f2f8e1723e1ac9a1ac79d83856be8f3cf0')):need(p,h)
 return J,Z,C,H0
def build(J,Z,C,A):
 cam=N.build(J,Z,C)
 o=N.link(NAME,N.mesh(NAME,A['soil_aggregate_source_world'],A['soil_aggregate_triangles'].tolist()));m=o.data
 # Physical morphology source is actual buried soil aggregate surfaces.
 # Use same exact original earth palette and diagnostic procedural grain;
 # separate source weights change only brightness of that earth material.
 soil=bpy.data.objects[N.GROUND].data.materials[0].copy();soil.name='Actual grounded clod | old warm earth palette with source tonal field';m.materials.append(soil)
 attr=m.attributes.new(ATTR,'FLOAT','POINT');attr.data.foreach_set('value',A['soil_aggregate_source_color_weights'])
 t=soil.node_tree;n=t.nodes;l=t.links;bs=n['Principled BSDF'];old=bs.inputs['Base Color'].links[0].from_socket;a=n.new('ShaderNodeAttribute');a.name=ATTR;a.attribute_name=ATTR
 mul=n.new('ShaderNodeMixRGB');mul.name='Source restrained soil aggregate diffuse variation';mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;l.new(old,mul.inputs[1]);l.new(a.outputs['Fac'],mul.inputs[2]);l.new(mul.outputs[0],bs.inputs['Base Color'])
 # Faceted small surface geometry is physically measured source; no
 # smooth repeated stone-sphere effect. Existing terrain/trees unchanged.
 for f in m.polygons:f.use_smooth=False
 scene=bpy.context.scene;scene['Scope']='Actual fresh curved static f15 plus original rooted mineral clod habitat. Original source clocks/camera retained, no historical/native/full lifecycle claim.';scene.frame_set(15);bpy.context.view_layer.update();return cam
def verify(J,Z,C,A):
 proof=N.verify(J,Z,C);o=bpy.data.objects[NAME];assert o.data.shape_keys is None and not o.modifiers and np.array_equal(N.coords(o.data.vertices),A['soil_aggregate_source_world'])and [list(p.vertices)for p in o.data.polygons]==A['soil_aggregate_triangles'].tolist()
 attr=o.data.attributes[ATTR];v=np.empty(len(attr.data),dtype='f4');attr.data.foreach_get('value',v);assert np.array_equal(v,A['soil_aggregate_source_color_weights'])and attr.domain=='POINT'and attr.data_type=='FLOAT'
 assert all(not f.use_smooth for f in o.data.polygons);nodes=o.data.materials[0].node_tree.nodes;assert nodes[ATTR].attribute_name==ATTR and nodes['Source restrained soil aggregate diffuse variation'].blend_type=='MULTIPLY'
 dg=bpy.context.evaluated_depsgraph_get();err=float(np.max(abs(N.world(o,dg)-A['soil_aggregate_source_world'])));assert err<3e-7
 assert len([x for x in bpy.context.scene.objects if x.type=='MESH'])==13 # rooted host+six roots+ground+four leaves+soil
 proof.update(actual_soil_aggregate_source_world_error_m=err,actual_soil_aggregate_weight_sha256=hd(v),actual_soil_aggregate_vertices=len(v),actual_soil_aggregate_triangles=len(o.data.polygons),actual_soil_aggregate_count=len(A['soil_aggregate_vertex_offsets'])-1)
 return proof
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC28_JAC_F15_CURVED_GROUNDED_HABITAT_V1_'+mode.upper()+'_ONLY'
 assert out==D/'dec28-jac-f15-curved-grounded-habitat-native-v1'and out.is_dir()and bpy.app.version[:3]==(4,3,2)
 J,Z,C,A=inputs();master=out/'Jacaranda-Fresh-Curved-Grounded-Habitat-f15-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir());cam=build(J,Z,C,A);proof=verify(J,Z,C,A);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False)
  ar.write_text(json.dumps(dict(scope='Fresh actual curved rooted Jac and physical soil aggregates, static f15 only; no historical/native/full lifecycle/visual acceptance.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,actual_habitat_source_sha256=HS,actual_habitat_receipt_sha256=HRS,actual_original_camera_witness=cam,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);assert Path(bpy.data.filepath).resolve()==master and not sr.exists();aa=json.loads(ar.read_bytes());assert aa['actual_fresh_native_author_pass']and aa['actual_master_sha256']==ms and aa['actual_source_input_sha256']==PS and aa['actual_source_receipt_sha256']==JS and aa['actual_habitat_source_sha256']==HS and aa['actual_habitat_receipt_sha256']==HRS
  proof=verify(J,Z,C,A);assert proof==aa['actual_stock_observations'];need(master,ms)
  sr.write_text(json.dumps(dict(scope='Independent actual static curved/rooted/habitat Jac f15 stock, no save/render.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,actual_habitat_source_sha256=HS,actual_habitat_receipt_sha256=HRS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
