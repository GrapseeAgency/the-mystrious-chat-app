#!/usr/bin/env python3
"""Future root only V248 exact local clean independent stock readback of
new true rooted plant and all former exact original tree physical proof.
Same unchanged reviewed native supervisor, explicit actual author+prior
custody, fresh output and state, original 150s/2CPU/memory/file/net caps.
No render, retry, save, transfer or production claim.
"""
import argparse,json,sys,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PREP=ROOT/'floral-v248-additive-native-derivative-prep';sys.path.insert(0,str(PREP))
from v248_actual_local_custody import NEW,NEW_NAME,AUTHOR_GUARD_SHA,AUTHOR_GUARD,sha,need,rows,actual_neutral,independent_stream_compare
need(sha(AUTHOR_GUARD)==AUTHOR_GUARD_SHA,'prior exact reviewed additive author source changed')
from guard_v248_additive_author_only import supervisor
VERIFY=PREP/'verify_v248_from_verified_native.py';VERIFY_SHA='db838eb677dc5bde9d765006c86d687bb5497fc66f0d24dfca48b06a4e974475'
LOCAL_PINS={'v248_actual_local_custody.py': '13a2365b5c8accf27284995640b3f206b7d95bedf7f20cb43209cab49e473bbd', 'neutralize_actual_v248_local.py': '6ff52d0ab31444d87db1a9be857df02554a9747d697593345916ba7efc3e9f43'}
PERMITS={'camellia-japonica':'ROOT_COORDINATED_FLORAL_V248_CAMELLIA_LOCAL_REOPEN_ONLY','rhododendron-arboreum':'ROOT_COORDINATED_FLORAL_V248_RHODODENDRON_LOCAL_REOPEN_ONLY'}
def pins():
 need(sha(VERIFY)==VERIFY_SHA and sha(AUTHOR_GUARD)==AUTHOR_GUARD_SHA,'exact prior native source/independent verifier changed')
 for n,h in LOCAL_PINS.items():need(sha(HERE/n)==h,'exact current local custody helper changed')
 rows()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=sorted(PERMITS.values()),required=True);p.add_argument('--species',choices=sorted(PERMITS),required=True);p.add_argument('--mode',choices=['reopen'],required=True)
 for n in ('input','sha256','original-sha256','author-receipt-sha256','author-guard-sha256','metadata-sha256','prior-master-sha256','prior-stock-sha256','prior-guard-sha256','output','state'):p.add_argument('--'+n,required=True)
 a=p.parse_args();slug=a.species;root=ROOT/slug;stem=NEW+'-clean-reopen';out=Path(a.output).absolute();state=Path(a.state).absolute();src=Path(a.input).absolute()
 need(a.permit==PERMITS[slug]and out==root/stem and state==root/(stem+'-state')and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink()and out.parent.is_dir(),'exact one native stock scope and fresh disjoint paths')
 pins();m=supervisor();need(m.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'unchanged original native host/output floor')
 orig,meta=actual_neutral(slug,a.original_sha256,a.author_receipt_sha256,a.author_guard_sha256,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256,src,a.sha256,a.metadata_sha256)
 before=independent_stream_compare(slug,orig,src,meta);state.mkdir(mode=0o700)
 cmd=[str(m.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(VERIFY),'--','--species',slug,'--input',str(src),'--sha256',a.sha256,'--prior-master-sha256',a.prior_master_sha256,'--prior-stock-sha256',a.prior_stock_sha256,'--prior-guard-sha256',a.prior_guard_sha256,'--author-receipt-sha256',a.author_receipt_sha256]
 try:rec,proof=m.run(cmd,'reopen',state)
 finally:pins();m.pins(Path(m.__file__).resolve().parent)
 orig1,meta1=actual_neutral(slug,a.original_sha256,a.author_receipt_sha256,a.author_guard_sha256,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256,src,a.sha256,a.metadata_sha256)
 after=independent_stream_compare(slug,orig1,src,meta1);need(before==after and meta==meta1 and orig==orig1,'actual local original/neutral custody changed during independent readback')
 need(rec['sha256']==a.sha256 and rec['v248_actual_prior_all_original_full_native_verification_witnesses_match_exactly']and rec['v248_actual_prior_original_native_scene_inventory_match']and rec['v248_actual_prior_native_source_sha256']==a.prior_master_sha256 and rec['v248_actual_prior_native_stock_receipt_sha256']==a.prior_stock_sha256 and rec['v248_actual_prior_native_stock_guard_receipt_sha256']==a.prior_guard_sha256 and rec['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified']['actual_native_all_shape_coord_bytes_equal_exact_source'],'actual all retained original native physical witnesses/scene inventory missing')
 n=rec['v248_actual_new_native_groundcover_stock_proof'];w=n['actual_native_selected_evaluated_physical_witnesses'];rho=slug.startswith('rho')
 need(n['actual_native_all_six_shape_coordinate_bytes_match']and n['actual_native_source_shape_key_float32_hashes']==meta['actual_new_rooted_grass_shape_key_hashes']and len(n['actual_native_source_shape_key_float32_hashes'])==6 and n['actual_native_new_true_blades']==(9400 if rho else 8200)and n['actual_native_independent_batched_vertices']==(103400 if rho else 90200)and n['actual_native_independent_real_faces']==(47000 if rho else 41000)and n['actual_original_rooted_soil_grass_objects_present']and n['actual_native_exact_growth_senescence_shape_key_times']and n['actual_native_finite_blade_shape_materials_verified'],'actual native entire new real grass physical shape/topology/material/clock evidence missing')
 h=w['actual_native_sample_average_real_heights_m'];need(w['actual_native_stationary_plant_sheath_count_checked']>=24 and w['actual_native_root_ground_cell_count_checked']>=12 and w['actual_native_root_ground_cell_max_error_m']<2e-6 and w['actual_native_full_stage_sample_sheath_max_error_m']<2e-6 and w['actual_native_sample_max_visible_leaf_depth_below_grade_m']<=2e-6 and w['actual_native_intermediate_frame']==132 and w['actual_native_evaluated_intermediate_point_max_error_m']<3e-6 and h['1']<h['85']<h['180']<h['365'] and h['648']<h['365'] and h['648']<h['720']<=h['365'],'actual native real stationary rooted sheath or gradual seasonal interpolated blade evidence absent')
 rec['actual_v248_local_original_vs_neutral_independent_decoded_byte_identity']=after;out.mkdir(mode=0o700);p=out/'native-reopen-receipt.json';p.write_text(json.dumps(rec,indent=2)+'\n')
 result=dict(species=slug,mode='reopen',guard_proof=proof,native_binary_sha256=m.NATIVE_SHA,unchanged_reviewed_supervisor_sha256='65262eb19bcff8ff65d1217921bf1260f4ce62b8c40bc174e9771c4982009023',actual_all_original_native_physical_witnesses_identical=True,actual_original_native_scene_inventory_identical=True,actual_new_native_shape_key_count=6,actual_new_real_ground_blade_count=n['actual_native_new_true_blades'],actual_new_native_intermediate_frame=132,actual_original_master_sha256=a.original_sha256,actual_neutral_master_sha256=a.sha256,actual_author_receipt_sha256=a.author_receipt_sha256,actual_author_guard_receipt_sha256=a.author_guard_sha256,actual_metadata_receipt_sha256=a.metadata_sha256,actual_prior_stock_master_sha256=a.prior_master_sha256,actual_prior_stock_receipt_sha256=a.prior_stock_sha256,actual_prior_stock_guard_sha256=a.prior_guard_sha256,source_pins=LOCAL_PINS,output_files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))},local_only=True,remote_readback_verified=False,scope='Native local source readback only, no new art/remote/app claim.')
 (out/'guard-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print('SEALED_GUARDED_REOPEN '+json.dumps(result),flush=True)
if __name__=='__main__':main()
