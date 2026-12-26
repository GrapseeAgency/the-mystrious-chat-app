#!/usr/bin/env python3
"""Future root-only exact distinct Cam V2521 native periderm author.
Only ACTUAL fully independently stock-reopened V249 cumulative source may
be used. Same unchanged reviewed author supervisor, original 240s/2CPU/
6GiB/96MiB/2800MiB RSS/no network. No render, retry or binary transfer.
"""
import argparse,json,sys,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;P=ROOT/'floral-v248-additive-native-derivative-prep';sys.path.insert(0,str(P))
from v2521_exact_prior_camellia_v249 import SPECIES,V2521_STEM,V2521_NAME,actual_prior,sha,need
from guard_v248_additive_author_only import supervisor
PINS={'v2521_exact_prior_camellia_v249.py':'b4c3a84c9946879249b013408271b8a0c09a0538aef63cce7fcec3e844cafa70','derive_v2521_camellia_native_periderm_from_v249.py':'a4dcccd67745ceb0654ccb872e38d1e76b156ff51a53c9019f1e02ad4dc9f52f','../floral-v2521-bark-exact-prior-editor-source/native_species_periderm_v2521.py':'006106355af90d72b0d25c52f0b850474afeb2ef26644e953ffda8c2f22af6f0','../floral-v2521-bark-exact-prior-editor-source/verify_native_species_periderm_v2521.py':'0b83f7d98b9f726e2c21a0b40f8840f94c1fab29d0c412a66109f171c4fdf914','../floral-v2521-bark-exact-prior-editor-source/v2521-stronger-exact-old-material-custody-source-closure.json':'3ee9ad88f497b008a9e6ff66ed80e0acd89c89c5a54b773bd5f12c9b620d6d80','../floral-v249-camellia-local-preserve-reopen-prep/guard_v249_camellia_exact_local_reopen.py':'2fde9b97407d05dce4b084dbcb5db2877e5168897b1e90d5762e040421459493','../floral-v248-additive-native-derivative-prep/guard_v248_additive_author_only.py':'de7c9db6267621f762d8c94f747d69542d1b6bfcaee97c12557b2c22c04099dc'}
PERMIT='ROOT_COORDINATED_FLORAL_V2521_CAMELLIA_ACTUAL_V249_PERIDERM_AUTHOR_ONLY'
def pins():
 for n,h in PINS.items():
  q=(D/n).resolve();need(q.is_relative_to(ROOT)and q.is_file()and sha(q)==h,'exact reviewed actual material/prior author source changed')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--species',choices=[SPECIES],required=True);p.add_argument('--mode',choices=['author'],required=True);p.add_argument('--permit',choices=[PERMIT],required=True)
 names=('prior-original-sha256','prior-author-sha256','prior-author-guard-sha256','prior-clean-sha256','prior-metadata-sha256','prior-stock-sha256','prior-stock-guard-sha256')
 for n in (*names,'output','state'):p.add_argument('--'+n,required=True)
 a=p.parse_args();root=ROOT/SPECIES;stem=V2521_STEM+'-author';out=Path(a.output).absolute();state=Path(a.state).absolute();need(out==root/stem and state==root/(stem+'-state')and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink()and out.parent.is_dir(),'exact separate new native material author and fresh disjoint path')
 pins();m=supervisor();need(m.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'same exact reviewed native host/disk author floors')
 values=tuple(getattr(a,n.replace('-','_'))for n in names);prior,rp,gp,stock,guard=actual_prior(*values,verify_decoded=True);state.mkdir(mode=0o700)
 cmd=[str(m.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(D/'derive_v2521_camellia_native_periderm_from_v249.py'),'--','--species',SPECIES,'--output',str(out)]
 for n,v in zip(names,values):cmd.extend(('--'+n,v))
 try:r,proof=m.run(cmd,'author',state)
 finally:pins();m.pins(Path(m.__file__).resolve().parent)
 target=out/V2521_NAME;receipt=out/'native-source-receipt.json';need(set(x.name for x in out.iterdir())=={target.name,receipt.name}and target.is_file()and receipt.is_file()and json.loads(receipt.read_text())==r and r['sha256']==sha(target)and r['size_bytes']==target.stat().st_size and 1000000<target.stat().st_size<m.FILE,'actual native new material author bytes/receipt differ')
 oldmat=r['actual_old_material_native_full_snapshot'];contract=r['actual_new_native_periderm_shader_contract'];need(r['species']==SPECIES and r['actual_prior_native_clean_master_sha256']==a.prior_clean_sha256 and r['actual_prior_native_full_stock_sha256']==a.prior_stock_sha256 and r['actual_prior_native_stock_guard_sha256']==a.prior_stock_guard_sha256 and r['actual_native_all_56_old_body_keys_equal_current_accepted_prior']and r['actual_native_full_body_key_hashes']==stock['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified']['actual_native_full_float32_body_key_hashes']and len(r['actual_native_original_ground_six_shape_key_hashes'])==6 and r['actual_native_original_whole_scene_inventory_unchanged']and r['actual_native_original_source_bytes_preserved'],'actual unchanged complete prior body/ground/scene/source proof not retained')
 need(contract['species']==SPECIES and contract['actual_prior_exact_native_material_snapshot']==oldmat and len(contract['new_true_native_shader_nodes'])==22 and oldmat['source_original_native_output_socket_defaults_also_fingerprinted'] and oldmat['source_original_native_editor_layout_also_fingerprinted']and oldmat['original_native_material_animation_channel_count']>=2 and oldmat['original_native_animation_key_count']>=8 and contract['old_original_material_nodes_and_nonterminal_links_unchanged']and contract['old_scene_geometry_and_original_chronology_not_modified']and r['local_only'] is True and r['remote_readback_verified'] is False,'actual native newly added bark layer and exact prior material animation/editor data proof missing')
 need(sha(prior)==a.prior_clean_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_stock_guard_sha256,'prior actual cumulative independent native source changed')
 g=dict(species=SPECIES,mode='author',guard_proof=proof,native_binary_sha256=m.NATIVE_SHA,prior_full_accepted_native_source_sha256=a.prior_clean_sha256,prior_full_native_stock_sha256=a.prior_stock_sha256,prior_full_native_stock_guard_sha256=a.prior_stock_guard_sha256,actual_original_body_all_56_shape_keys_unchanged=True,actual_original_rooted_ground_all_6_shape_keys_unchanged=True,actual_native_original_whole_scene_inventory_unchanged=True,actual_prior_native_material_full_snapshot_unchanged=True,actual_new_native_shader_nodes=22,source_pins=PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.iterdir()if f.is_file()},local_only=True,remote_readback_verified=False,author_only_not_independent_stock_or_optical=True)
 (out/'guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_NEW_SOURCE '+json.dumps(g),flush=True)
if __name__=='__main__':main()
