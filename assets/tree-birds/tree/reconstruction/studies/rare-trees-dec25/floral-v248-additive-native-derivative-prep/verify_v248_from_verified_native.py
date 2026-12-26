"""Future root-only strict stock native verification of the V248 additive
local habitat source. Execute UNCHANGED full V24731 stock verification on
the exact new V248 local source; require every prior actual physical proof
to stay identical except input SHA/earlier neutral wrapper custody. Add
actual native full new grass surface/clock/physical ground verification.
No scene save, render or transfer; no authentic native verification result
until the separately reviewed root guard runs.
"""
import contextlib,hashlib,io,json,runpy,sys,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;GROUND=ROOT/'floral-v248-actual-shade-understory-source';ENGINE=ROOT/'floral-pair-engine-v2.3-root-ribs'
sys.path.insert(0,str(ENGINE));sys.path.insert(0,str(GROUND));sys.path.insert(0,str(HERE))
from v248_prior_exact_binding import actual_prior,NEW,NEW_NAME,VERIFY,VERIFY_PIN,sha,need,exact_json
from v248_actual_native_inventory import actual_old_inventory
from native_shade_understory_v248 import verify_native_understory,OBJECT,source_contract
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=NEW_NAME);p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);p.add_argument('--prior-master-sha256',required=True);p.add_argument('--prior-stock-sha256',required=True);p.add_argument('--prior-guard-sha256',required=True);p.add_argument('--author-receipt-sha256',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);slug=a.species;src=Path(a.input).absolute();sp=ROOT/slug
need(src==sp/(NEW+'-clean')/NEW_NAME[slug]and src.is_file()and not src.is_symlink()and sha(src)==a.sha256,'exact distinct V248 neutral local derivative file required')
prior,rp,gp,rr,gg=actual_prior(slug,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256)
authorp=sp/(NEW+'-author')/'native-source-receipt.json';auth=exact_json(authorp,a.author_receipt_sha256);original=authorp.with_name(NEW_NAME[slug]);doc=source_contract(slug)
need(original.is_file()and not original.is_symlink()and sha(original)==auth['sha256'] and original.stat().st_size==auth['size_bytes'] and auth['actual_existing_original_source_bytes_unchanged']and auth['actual_exact_original_native_inventory_unchanged']and auth['actual_original_native_scene_inventory']==auth['actual_original_native_inventory_after_excluding_new_object'],'actual distinct authored V248 source and original inventory proof required')
need(auth['species']==slug and auth['actual_v248_prior_verified_clean_source_sha256']==a.prior_master_sha256 and auth['actual_v248_prior_stock_receipt_sha256']==a.prior_stock_sha256 and auth['actual_v248_prior_stock_guard_receipt_sha256']==a.prior_guard_sha256 and auth['local_only']is True and auth['remote_readback_verified']is False,'actual distinct V248 author custody not bound to prior accepted local master')
native=auth['actual_v248_new_rooted_grass_source']
need(native['actual_native_source_shape_float32_byte_hashes']==doc['source_native_full_float32_stage_key_hashes']and native['actual_native_new_true_blades']==doc['source_actual_seeded_new_blade_count'],'actual new author shape coordinate proof absent')
# Execute exact former complete stock source without altering one retained
# assertion. The only different input is the actual distinct V248 source.
prefix='NATIVE_REOPEN_VERIFIED ';args=list(sys.argv);sys.argv=[str(VERIFY),'--','--input',str(src),'--sha256',a.sha256];capture=io.StringIO()
try:
 with contextlib.redirect_stdout(capture):old=runpy.run_path(str(VERIFY),run_name='__main__')
except BaseException:
 print(capture.getvalue(),end='',flush=True);raise
finally:sys.argv=args
lines=capture.getvalue().splitlines();markers=[x[len(prefix):]for x in lines if x.startswith(prefix)]
need(len(markers)==1,'original exact full independent native verification did not finish')
previous=json.loads(markers[0]);old_artifact_only={'sha256','actual_local_original_vs_neutral_independent_decoded_byte_identity'}
pinned={k:v for k,v in rr.items()if k not in old_artifact_only};observed={k:v for k,v in previous.items()if k not in old_artifact_only}
different=sorted(k for k in set(pinned)|set(observed)if k not in pinned or k not in observed or pinned[k]!=observed[k])
need(not different,('one or more actual retained original whole tree physical source witnesses differ on distinct V248 habitat source',different))
for line in lines:
 if not line.startswith(prefix):print(line,flush=True)
bpy=old['bpy'];s=old['scene'];cfg=old['ns']['cfg'];axes=old['ns']['axes']
need(s['v248_actual_additive_groundcover_source']and s['v248_actual_prior_verified_clean_source_sha256']==a.prior_master_sha256 and s['v248_actual_prior_stock_receipt_sha256']==a.prior_stock_sha256 and s['v248_actual_prior_stock_guard_receipt_sha256']==a.prior_guard_sha256 and s['v248_actual_original_root_soil_grass_camera_preserved']and s['v248_actual_new_rooted_grass_blade_count']==native['actual_native_new_true_blades'] and s['v248_actual_new_rooted_grass_source_contract_sha256']==native['actual_source_contract_sha256'],'actual additive distinct habitat source metadata not attached to correct original tree')
oldinventory=auth['actual_original_native_scene_inventory'];s.frame_set(oldinventory['original_frame_current'],subframe=oldinventory['original_frame_subframe'])
observed_inventory=actual_old_inventory(s,OBJECT)
need(observed_inventory==oldinventory and observed_inventory['actual_object_roster_sha256']==s['v248_exact_original_native_object_roster_sha256'],'actual prior original saved native object geometry/owner/camera inventory altered')
new=verify_native_understory(bpy,s,cfg,axes,slug)
need(new['actual_native_source_shape_key_float32_hashes']==native['actual_native_source_shape_float32_byte_hashes']and new['actual_native_new_true_blades']==native['actual_native_new_true_blades'],'actual new additive native readback full shape proof differs')
need(sha(src)==a.sha256 and sha(original)==auth['sha256'] and sha(prior)==a.prior_master_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_guard_sha256 and sha(authorp)==a.author_receipt_sha256,'actual input/master preserved while stock readback')
previous['v248_actual_prior_all_original_full_native_verification_witnesses_match_exactly']=True
previous['v248_actual_prior_original_native_scene_inventory_match']=True
previous['v248_actual_prior_native_source_sha256']=a.prior_master_sha256
previous['v248_actual_prior_native_stock_receipt_sha256']=a.prior_stock_sha256
previous['v248_actual_prior_native_stock_guard_receipt_sha256']=a.prior_guard_sha256
previous['v248_actual_new_native_groundcover_stock_proof']=new
previous['v248_actual_native_derivative_stock_scope']='Native independent local source readback only; not a render, photo-quality, application, or remote-storage claim.'
print(prefix+json.dumps(previous,separators=(',',':')),flush=True)
