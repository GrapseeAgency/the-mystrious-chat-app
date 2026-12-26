#!/usr/bin/env python3
"""Future root-only exact native independent V249 local stock. All old
V24731 complete original body/owner/leaf support proof and V248 real same
rooted grass physical witnesses replay unchanged; new three real distal
leaf actor physics/ground handoff independently verified. Actual guarded
author and neutral UI-only file inputs required, exact original 150s/2CPU/
6GiB/2800MiB RSS/96MiB file/network supervisor, no native run by worker.
"""
import argparse,json,sys,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PREP=ROOT/'floral-v249-camellia-additive-native-source';V248=ROOT/'floral-v248-additive-native-derivative-prep';sys.path.insert(0,str(V248))
from v249_actual_local_custody import SPECIES,NEW_STEM,NEW_NAME,CLEAN,STOCK,SG,AUTHOR_GUARD_SHA,AUTHOR_GUARD,sha,need,rows,actual_neutral,independent_stream_compare
from guard_v248_additive_author_only import supervisor
VERIFY=PREP/'verify_v249_complete_current_local.py';VERIFY_SHA='19de52c3a543d4d8e5a2ec8f911610e6e2bf1d43239d9542ee1c72a80fd20560'
PREVIOUS_SUPERVISOR_SHA='de7c9db6267621f762d8c94f747d69542d1b6bfcaee97c12557b2c22c04099dc'
LOCAL_PINS={'v249_actual_local_custody.py':'27d4778fda3ce84d446122cb3d2cf48091f0129b196c73cba07d223c75739e5f','neutralize_actual_v249_local.py':'a9b28fcd926b05ddd007474d59d68f7a6c0bd3b223a1a0b8e32be2f979e0be6c','../floral-v249-camellia-additive-native-source/verify_new_distal_native_v249.py':'bb9ada162d19196bdc6084a411642c5e2bc0c7a5ad4ee83348e3cededa2f963d'}
PERMIT='ROOT_COORDINATED_FLORAL_V249_CAMELLIA_DISTAL_LOCAL_REOPEN_ONLY'
def pins():
 need(sha(VERIFY)==VERIFY_SHA and sha(AUTHOR_GUARD)==AUTHOR_GUARD_SHA and sha(V248/'guard_v248_additive_author_only.py')==PREVIOUS_SUPERVISOR_SHA,'exact actual previously reviewed author/supervisor/stock source changed')
 for n,h in LOCAL_PINS.items():
  q=(HERE/n).resolve();need(q.is_relative_to(ROOT) and q.is_file()and sha(q)==h,'exact actual separate local source verifier/custody pin changed')
 rows()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--species',choices=[SPECIES],required=True);p.add_argument('--permit',choices=[PERMIT],required=True);p.add_argument('--mode',choices=['reopen'],required=True)
 for n in ('input','sha256','original-sha256','author-receipt-sha256','author-guard-sha256','metadata-sha256','output','state'):p.add_argument('--'+n,required=True)
 a=p.parse_args();root=ROOT/SPECIES;stem=NEW_STEM+'-clean-reopen';out=Path(a.output).absolute();state=Path(a.state).absolute();src=Path(a.input).absolute();need(out==root/stem and state==root/(stem+'-state')and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink()and out.parent.is_dir(),'exact separate one native independent stock and state')
 pins();m=supervisor();need(m.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'unchanged exact original native host/output threshold')
 orig,meta=actual_neutral(a.original_sha256,a.author_receipt_sha256,a.author_guard_sha256,src,a.sha256,a.metadata_sha256);before=independent_stream_compare(SPECIES,orig,src,meta);state.mkdir(mode=0o700)
 cmd=[str(m.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(VERIFY),'--','--species',SPECIES,'--input',str(src),'--sha256',a.sha256,'--author-receipt-sha256',a.author_receipt_sha256]
 try:rec,proof=m.run(cmd,'reopen',state)
 finally:pins();m.pins(Path(m.__file__).resolve().parent)
 orig1,meta1=actual_neutral(a.original_sha256,a.author_receipt_sha256,a.author_guard_sha256,src,a.sha256,a.metadata_sha256);after=independent_stream_compare(SPECIES,orig1,src,meta1);need(before==after and meta==meta1 and orig==orig1,'actual local exact original and neutral source changed during independent stock')
 need(rec['sha256']==a.sha256 and rec['editor_native']and rec['v249_actual_prior_all_original_tree_native_physical_witnesses_identical']and rec['v249_actual_prior_all_rooted_ground_native_physical_witnesses_identical']and rec['v249_actual_prior_whole_native_scene_inventory_identical']and rec['v249_actual_prior_source_native_master_sha256']==CLEAN and rec['v249_actual_prior_source_native_stock_sha256']==STOCK and rec['v249_actual_prior_source_native_stock_guard_sha256']==SG and rec['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified']['actual_native_all_shape_coord_bytes_equal_exact_source'],'actual full original native body/root/leaf/contact and previous V248 rooted grass source proofs changed')
 g=rec['v249_actual_previous_native_roots_ground_readback'];need(g['actual_native_all_six_shape_coordinate_bytes_match'] and g['actual_native_new_true_blades']==8200 and g['actual_native_independent_batched_vertices']==90200 and g['actual_native_independent_real_faces']==41000 and g['actual_native_selected_evaluated_physical_witnesses']['actual_native_intermediate_frame']==132,'actual full rooted understory native physical proof missing')
 n=rec['v249_actual_new_three_distal_leaf_native_stock'];need(n['exact_actual_branch_source_ledger_sha256']==meta['actual_new_distal_ledger_sha256']and n['actual_branch_individual_count']==3 and n['actual_branch_support_location_rows_per_channel_total']==546 and n['actual_branch_all_visible_integer_support_rows']==449 and n['actual_native_young_branch_leaf_counts']['180']['actual_visible_branch_leaves']==3 and n['actual_native_young_branch_leaf_counts']['205']['actual_substantial_branch_leaves']==3 and {q['node_id']for q in n['actual_native_branch_full_evaluated_handoffs']}=={20000,20001,20002} and {q['node_id']for q in n['actual_native_branch_landed_ground_contacts']}=={20000,20001,20002},'actual new real three attached source distal leaves, true clock and handoff/contact proof missing')
 need(len(n['actual_native_physical_branch_leaf_witnesses'])>=3 and n['actual_source_track_max_error_m']<3e-6 and n['actual_source_leaf_vertex_max_error_m']<3e-6,'independent actual finite supported leaf shape/seat error exceeds source limit')
 rec['actual_v249_local_original_vs_neutral_independent_decoded_byte_identity']=after;out.mkdir(mode=0o700);p=out/'native-reopen-receipt.json';p.write_text(json.dumps(rec,indent=2)+'\n')
 result=dict(species=SPECIES,mode='reopen',guard_proof=proof,native_binary_sha256=m.NATIVE_SHA,unchanged_reviewed_supervisor_sha256='65262eb19bcff8ff65d1217921bf1260f4ce62b8c40bc174e9771c4982009023',actual_all_original_native_physical_witnesses_identical=True,actual_original_native_scene_inventory_identical=True,actual_all_original_rooted_ground_native_physical_witnesses_identical=True,actual_new_real_branch_leaf_count=3,actual_new_real_support_rows=546,actual_new_all_visible_source_rows=449,actual_original_master_sha256=a.original_sha256,actual_neutral_master_sha256=a.sha256,actual_author_receipt_sha256=a.author_receipt_sha256,actual_author_guard_receipt_sha256=a.author_guard_sha256,actual_metadata_receipt_sha256=a.metadata_sha256,actual_prior_full_native_source_sha256=CLEAN,actual_prior_full_native_stock_sha256=STOCK,actual_prior_full_native_stock_guard_sha256=SG,source_pins=LOCAL_PINS,output_files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))},local_only=True,remote_readback_verified=False,scope='Actual native source complete local stock independent readback only; no new art, transfer, app integration or photoreal claim.')
 (out/'guard-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print('SEALED_GUARDED_REOPEN '+json.dumps(result),flush=True)
if __name__=='__main__':main()
