"""Pure local exact binding of a future actual independent V24731 stock
pass to the distinct V248 physical habitat derivative. No bpy, execution,
remote transfer, or predicted future custody hash.
"""
import ast,hashlib,json,re
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
PREV='floral-v24731-local-preserve-reopen-prep'
V24731='floral-v24731-coupled-collar-age-source'
SCENE_STEM='native-v24731-living-cambium-owner'
NEW='native-v248-living-shade-understory'
NAME={
 'camellia-japonica':'Camellia-Japonica-Winter-Rose-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend',
 'rhododendron-arboreum':'Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend',
}
NEW_NAME={
 'camellia-japonica':'Camellia-Japonica-Winter-Rose-v2.4.8-Living-Shade-Understory.blend',
 'rhododendron-arboreum':'Rhododendron-Arboreum-Crimson-Corymb-v2.4.8-Living-Shade-Understory.blend',
}
GUARD_PIN='fe02d4ae73bdf7fd5f0d8a082554e8a873598f3b369780112c570b12a1b52ad5'
VERIFY_PIN='262589fdf135104aa31fd132c388d103326dd59df424f658067653421a23bb01'
CONTRACT_PIN='92c5fb835d791cf5135f9aa591276b4feae7f293b59fe5bc1eabe65c4e76b85a'
GUARD=ROOT/PREV/'guard_v24731_exact_local_reopen.py'
VERIFY=ROOT/PREV/'verify_actual_v24731_complete_readback.py'
CONTRACT=ROOT/V24731/'v24731-exact-bundled-body-owner-contract.json'
NATIVE_SHA='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact_json(path,pin):
 need(re.fullmatch('[a-f0-9]{64}',pin)and path.is_file()and not path.is_symlink()and sha(path)==pin,'exact local readable receipt/source identity mismatch')
 return json.loads(path.read_text())
def actual_prior(slug,master_sha,stock_sha,guard_sha):
 need(slug in NAME and re.fullmatch('[a-f0-9]{64}',master_sha),'actual species and observed native master SHA required')
 if not all(p.is_file()and not p.is_symlink()and sha(p)==h for p,h in ((GUARD,GUARD_PIN),(VERIFY,VERIFY_PIN),(CONTRACT,CONTRACT_PIN))):raise RuntimeError('actual complete prior independent stock source pins changed')
 species=ROOT/slug;previous=species/(SCENE_STEM+'-clean')/NAME[slug]
 rp=species/(SCENE_STEM+'-clean-reopen')/'native-reopen-receipt.json';gp=rp.with_name('guard-receipt.json')
 need(previous.is_file()and not previous.is_symlink()and sha(previous)==master_sha,'exact observed full independently opened clean prior source changed')
 rr=exact_json(rp,stock_sha);gg=exact_json(gp,guard_sha);out=gg['output_files'][rp.name]
 # The old root guard's exact readable full source pin table, not arbitrary
 # file instructions from a receipt. Verify that it still matches all old
 # actual readback source files and that every resolved path remains in root.
 astroot=ast.parse(GUARD.read_text());tables=[ast.literal_eval(x.value)for x in astroot.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='PINS'for t in x.targets)]
 need(len(tables)==1 and tables[0]==gg['source_pins'],'prior actual root stock full immutable source pin table differs')
 for name,pin in tables[0].items():
  q=(GUARD.parent/name).resolve()
  need(q.is_relative_to(ROOT)and q.is_file()and sha(q)==pin,'exact prior full actual native readback source dependency changed: '+q.name)
 need(gg['species']==slug and gg['mode']=='reopen'and gg['local_only']is True and gg['remote_readback_verified']is False and gg['native_binary_sha256']==NATIVE_SHA and gg['actual_neutral_master_sha256']==rr['sha256']==master_sha and gg['guard_proof']['rc']==0 and out['sha256']==stock_sha and out['bytes']==rp.stat().st_size,'actual earlier guarded native readback not exact accepted local stock')
 need(gg['actual_v24731_independent_full_native_float32_body_key_count']==56 and gg['actual_v24731_native_owner_group_count']==(64 if slug.startswith('rho')else 60)and rr['v24731_actual_native_source_mature_root_identity']and rr['v244_actual_limit_surface_support_verification']and rr['v246_independent_actual_native_full_control_mesh_topology']and rr['exact_original_full_stock_verifier_sha256']=='65dad98c61943d0b906f60e5c37a08f3bf13e95439e0de97fd1aaea3a09fdfc9'and 'actual_local_original_vs_neutral_independent_decoded_byte_identity'in rr,'actual previous all original complete native stock gates not satisfied')
 body=rr['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified'];expected=json.loads(CONTRACT.read_text())['species'][slug]
 need(body['actual_native_all_shape_coord_bytes_equal_exact_source']and body['actual_native_full_body_shape_frame_count']==56 and body['actual_native_full_float32_body_key_hashes']==expected['source_full_actual_expected_float32_body_key_sha256'],'actual prior full body shape coordinates differ')
 return previous,rp,gp,rr,gg
