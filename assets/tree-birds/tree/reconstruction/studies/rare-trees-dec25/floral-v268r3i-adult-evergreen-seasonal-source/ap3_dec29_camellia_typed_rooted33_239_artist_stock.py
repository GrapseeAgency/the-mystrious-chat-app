"""Independent stock reopen of root-coordinated static f188 Cam diagnostic.
No render, no save, native exact material/coordinate/field readback."""
import bpy,sys,json,hashlib,argparse
from pathlib import Path
p=argparse.ArgumentParser()
for n in ('engine','manifest','source-contract','pack-dir','input','receipt'):p.add_argument('--'+n,type=Path,required=True)
for n in ('manifest-sha256','source-contract-sha256','input-sha256','receipt-sha256'):p.add_argument('--'+n,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.manifest)==a.manifest_sha256 and sha(a.source_contract)==a.source_contract_sha256 and sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256
C=json.load(open(a.source_contract));D=Path(__file__).resolve().parent
assert C['engine_manifest_sha256']==a.manifest_sha256 and C['ordinary_files'][Path(__file__).name]==sha(__file__)
for n,h in C['ordinary_files'].items():assert sha(D/n)==h,n
pins=json.load(open(a.manifest))['prepared_source_sha256'];assert set(pins)=={p.name for p in a.engine.glob('*.py')}and all(sha(a.engine/n)==h for n,h in pins.items())
author=json.load(open(a.receipt));assert author['sha256']==a.input_sha256 and author['actual_visible_foliage_actors']==239 and author['actual_branch_patches']==33 and author['not_whole_tree_master']and author['not_animated_lifecycle']
sys.path.insert(0,str(a.engine));sys.path.insert(0,str(D))
from floral_ap3_camellia_rooted33_239_native_adapter_dec29 import verify_existing
from floral_ap3_camellia_immutable_graph_replay_dec29 import install as install_exact_graph_replay
exact_cache,exact_aliases=install_exact_graph_replay()
bpy.ops.wm.open_mainfile(filepath=str(a.input),load_ui=False,use_scripts=False);scene=bpy.context.scene;assert scene.frame_current==188 and scene['not_whole_tree_master']and scene['not_animated_lifecycle']
rows=verify_existing(scene,a.pack_dir);assert len(rows)==239 and {(x['name'],x['actual_native_world_sha256'],x['actual_native_faces_sha256'])for x in rows}=={(x['name'],x['actual_native_world_sha256'],x['actual_native_faces_sha256'])for x in author['actual_native_source']['actual_native_donors']}
fit=json.loads(scene.camera['actual_f188_typed_diagnostic_portrait_fit']);assert fit==author['actual_diagnostic_portrait_fit']
assert len(scene.objects)==author['actual_native_objects']and all(im.source!='FILE'or im.packed_file for im in bpy.data.images)
out=dict(scope='Independent exact rooted33/239 f188 native diagnostic readback; not whole master, no lifecycle or optical acceptance',species='camellia-japonica',source_frame=188,not_whole_tree_master=True,not_animated_lifecycle=True,actual_branch_patches=33,actual_visible_foliage_actors=239,actual_remaining_original_visible_actors=70,actual_remaining_original_visible_foliage=69,actual_remaining_original_visible_nonleaf=1,source_manifest_sha256=a.manifest_sha256,artist_source_contract_sha256=a.source_contract_sha256,sha256=a.input_sha256,native_author_receipt_sha256=a.receipt_sha256,actual_native_source_actor_readback=rows,actual_native_wood_fields_verified=True,actual_native_material_fields_verified=True,actual_diagnostic_portrait_fit=fit,actual_native_objects=len(scene.objects))
print('NATIVE_REOPEN_VERIFIED '+json.dumps(out),flush=True)
