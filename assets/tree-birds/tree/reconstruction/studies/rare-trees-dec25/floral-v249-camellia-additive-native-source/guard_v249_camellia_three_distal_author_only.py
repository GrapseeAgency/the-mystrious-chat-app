#!/usr/bin/env python3
"""Future root-only distinct three genuine Cam branch leaf native source.
Actual accepted V248 native source/stock and prior actual stored body
physics required. Same original reviewed native 240s/2CPU/resource guard.
No native retry, stock, render, prior edits or opaque transfer.
"""
import argparse,json,sys,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;PREP=ROOT/'floral-v248-additive-native-derivative-prep';sys.path.insert(0,str(PREP))
from v249_actual_prior_camellia import current_accepted,SPECIES,NEW_NAME,NEW_STEM,CLEAN,STOCK,SG,sha,need
AUTHOR=PREP/'guard_v248_additive_author_only.py';AUTHOR_SHA='de7c9db6267621f762d8c94f747d69542d1b6bfcaee97c12557b2c22c04099dc';need(sha(AUTHOR)==AUTHOR_SHA,'exact previously reviewed native supervisor binding differs')
from guard_v248_additive_author_only import supervisor
SOURCE_PINS={'derive_v249_three_distal_leaves.py': '3f071ff0878ead759a8895bde46fbe9182c22a2808176b1c3dcb8c489b5e7b25', 'native_distal_leaf_actors_v249.py': '8c05c2f6f18c4548aec28c01d7cfed479c5d7f3cccd4872dbf7b7f2770dfae06', 'v249_actual_prior_camellia.py': '183d459c3187412618ab9d15dd3f5aa02e7ebfddaf54ccbe1c93632859eb8acf', '../floral-v249-targeted-young-distal-leaf-source/targeted_distal_live_nodes.py': 'dc33d1fad072861f9ff3480f65f5586e9a079da85b8bb8a2ede025b3f8148001', '../floral-v249-targeted-young-distal-leaf-source/targeted-distal-f180-source-node-candidate.json': '1a9ad190f47bca46af7e5caafdc1202ff696c64c625802e3d9a5ac944a134c82', '../floral-v249-targeted-young-distal-leaf-source/actual-cam-v24731-stored-body-distal-candidate-physics.json': '714ec2301ffd85c96156db216298907bf1530e5eda196130ccc3c66db6355694', '../floral-v249-targeted-young-distal-leaf-source/v249-targeted-distal-readable-source-closure.json': 'ec2aa4bc0b3102ee9832bae77d1ab5a9373bc676eeb9ddb98b3067b7f069314c'}
PERMIT='ROOT_COORDINATED_FLORAL_V249_CAMELLIA_THREE_TRUE_DISTAL_AUTHOR_ONLY'
def pins():
 for n,h in SOURCE_PINS.items():
  p=(D/n).resolve();need(p.is_relative_to(ROOT)and p.is_file()and sha(p)==h,'exact new selective actual-source geometry file changed')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',choices=['author'],required=True);p.add_argument('--permit',choices=[PERMIT],required=True);p.add_argument('--species',choices=[SPECIES],required=True);p.add_argument('--output',required=True);p.add_argument('--state',required=True)
 a=p.parse_args();root=ROOT/SPECIES;stem=NEW_STEM+'-author';out=Path(a.output).absolute();state=Path(a.state).absolute()
 need(out==root/stem and state==root/(stem+'-state')and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink()and out.parent.is_dir(),'fresh distinct local source/state only')
 pins();m=supervisor();need(m.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'same native host/output floor')
 original,rp,gp,rr,gg=current_accepted(verify_decoded=True);state.mkdir(mode=0o700)
 cmd=[str(m.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(D/'derive_v249_three_distal_leaves.py'),'--','--species',SPECIES,'--output',str(out)]
 try:receipt,proof=m.run(cmd,'author',state)
 finally:pins();m.pins(Path(m.__file__).resolve().parent)
 new=out/NEW_NAME;rec=out/'native-source-receipt.json';need(set(q.name for q in out.iterdir())=={new.name,rec.name}and new.is_file()and rec.is_file()and json.loads(rec.read_text())==receipt and receipt['sha256']==sha(new)and receipt['size_bytes']==new.stat().st_size and new.stat().st_size<m.FILE,'actual source derivative output/receipt identity differs')
 need(receipt['species']==SPECIES and receipt['actual_prior_full_native_master_sha256']==CLEAN and receipt['actual_prior_native_stock_sha256']==STOCK and receipt['actual_prior_native_stock_guard_sha256']==SG and receipt['actual_existing_original_source_bytes_unchanged']and receipt['actual_original_whole_native_inventory_unchanged']and receipt['actual_original_native_inventory']==receipt['actual_original_native_inventory_after_excluding_nine_new_actors']and receipt['local_only']is True and receipt['remote_readback_verified']is False,'actual original accepted whole scene changed')
 need(receipt['actual_new_distal_individual_leaf_count']==3 and receipt['actual_new_distal_support_sample_count']==546 and len(set(receipt['actual_new_distal_actor_names']))==9 and all(n.startswith('V249 ')for n in receipt['actual_new_distal_actor_names']) and len(receipt['actual_new_distal_finite_donor_vertex_counts'])==3 and all(n>100 for n in receipt['actual_new_distal_finite_donor_vertex_counts']) and receipt['actual_new_distal_source_node_sha256']=='1a9ad190f47bca46af7e5caafdc1202ff696c64c625802e3d9a5ac944a134c82'and receipt['actual_new_distal_source_physical_candidate_sha256']=='714ec2301ffd85c96156db216298907bf1530e5eda196130ccc3c66db6355694','actual selective additional source node identities/physical track proof differs')
 need(sha(original)==CLEAN and sha(rp)==STOCK and sha(gp)==SG,'prior actual native source/stock custody changed')
 g=dict(species=SPECIES,mode='author',guard_proof=proof,native_binary_sha256=m.NATIVE_SHA,prior_full_accepted_native_source_sha256=CLEAN,prior_full_native_stock_sha256=STOCK,prior_full_native_stock_guard_sha256=SG,actual_original_native_whole_scene_inventory_unchanged=True,actual_new_true_branch_leaf_count=3,actual_new_distal_support_sample_count=546,source_pins=SOURCE_PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.iterdir()if f.is_file()},local_only=True,remote_readback_verified=False,author_only_not_independent_stock_or_optical=True)
 (out/'guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_NEW_SOURCE '+json.dumps(g),flush=True)
if __name__=='__main__':main()
