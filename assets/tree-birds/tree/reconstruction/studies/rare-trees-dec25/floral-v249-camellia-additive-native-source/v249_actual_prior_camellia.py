"""Exact current accepted V248 Cam native local custody for the V249
three selective additional real distal leaves; no native/transfer.
"""
import sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;PREP=ROOT/'floral-v248-local-preserve-reopen-prep';sys.path.insert(0,str(PREP))
from v248_actual_local_custody import actual_neutral,independent_stream_compare,exact_json,sha,need
SPECIES='camellia-japonica';OLD_NAME='Camellia-Japonica-Winter-Rose-v2.4.8-Living-Shade-Understory.blend';NEW_NAME='Camellia-Japonica-Winter-Rose-v2.4.9-Selective-True-Distal-Leaves.blend';NEW_STEM='native-v249-selective-real-distal-leaf'
ORIGINAL='a5142cfb0a2b79b387f5ef25ce6f35b6f399ea62c770fb795cb2dc8c8e1b680a';AUTHOR='748597f54562970ba3971e32c98464f3bf2644e035ef00ed6f0491d51de97a67';AG='92d7f68dc070d7b4adbcd8c05d9fb42bcadd34f0b97b156866f16b189a572b35'
CLEAN='41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128';META='b305ec9e17a82e82e262411268cf7df44b706b19c98f5057eec62fe13342e1a8';STOCK='0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981';SG='33d597af897cfe49f77c5facc2f13f48fb17db5dd96e50df6b2c9cf08b49747f'
PRIOR='39c27e4a53e2aa0879774c47078cc479b0ef89c277501bd84560a12cb663bccb';PRIOR_STOCK='d9604607b4fe861531dc47be9b57b23d380c455b67f85f471f49c0820d606f23';PRIOR_G='a4d335ea0833b5331fa7ef293fcb3c514ffe069c19ab5c754dc4e2503bc307eb'
def current_accepted(verify_decoded=False):
 src=ROOT/SPECIES/'native-v248-living-shade-understory-clean'/OLD_NAME;rp=ROOT/SPECIES/'native-v248-living-shade-understory-clean-reopen/native-reopen-receipt.json';gp=rp.with_name('guard-receipt.json')
 need(src.is_file()and not src.is_symlink()and sha(src)==CLEAN and src.stat().st_size==36505420,'actual exact V248 local source absent')
 p,m=actual_neutral(SPECIES,ORIGINAL,AUTHOR,AG,PRIOR,PRIOR_STOCK,PRIOR_G,src,CLEAN,META);r=exact_json(rp,STOCK);g=exact_json(gp,SG)
 need(r['sha256']==CLEAN and r['v248_actual_prior_all_original_full_native_verification_witnesses_match_exactly']and r['v248_actual_prior_original_native_scene_inventory_match']and r['v248_actual_prior_native_source_sha256']==PRIOR and g['actual_all_original_native_physical_witnesses_identical']and g['actual_original_native_scene_inventory_identical']and g['actual_new_real_ground_blade_count']==8200 and g['actual_new_native_shape_key_count']==6 and g['actual_neutral_master_sha256']==CLEAN and g['output_files']=={rp.name:dict(bytes=rp.stat().st_size,sha256=STOCK)}and g['guard_proof']['rc']==0 and g['local_only']is True and g['remote_readback_verified']is False,'actual current combined original tree/native ground accepted proof not exact')
 if verify_decoded:need(independent_stream_compare(SPECIES,p,src,m)==r['actual_v248_local_original_vs_neutral_independent_decoded_byte_identity'],'actual same original/neutral native source bytes differ')
 return src,rp,gp,r,g
