"""Static, exact historical rooted seedling source recovery prerequisites.
No execution of old geometry generators, Blender, owner reconstruction, or
new binding here. Commands are only documentation for the root coordinator.
Do not recreate missing historical contacts or substitute guessed geometry.
"""
from pathlib import Path
import hashlib,json,sys,ast
D=Path(__file__).resolve().parent
R=D.parent
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
PINS={
'derive_actual_silk_integrated_root_crown_v3.py':'594b0726dfd2f229fa0cf629d09b2e3512a44f10210977b15a7e142ed2a61332',
'derive_actual_silk_integrated_root_crown_all_age_v5.py':'9b5b5faf213e84a03f17831ec6a687fb6866411a232b0df47743cc276bbb364b',
'actual_silk_integrated_root_crown_age_geometry_v5.py':'8a373c5da1f0504e84ac3034beafb7e264b5be421e33399bd39ec8b64be7ea3c',
'derive_actual_silk_early_apical_bud_source_v1.py':'cd344d5bfae413f29f95183802de37696ff3ef5dfd341c35f869bb49978157fc',
'derive_actual_silk_early_apical_bud_seat_safe_source_v2.py':'25c9cbecc5036e8b53eaed05cdfd96e208bbc6e2d9bad33ca8b825b4b718055b',
'verify_recovered_root_upper_continuous_world_merge_v1.py':'d869eb9beb4044fc7486c439700a582b2257f7e1d8cfce081a47983791975508',
'../native-root-safe-trunk-cap-study/actual_root_and_upper_cambium_source_merge_witness.py':'3395d9c4f561dec0f98a9952cc18ba9fdea0ae3dcef9ddc70332e7a330645628',
'../native-root-safe-trunk-cap-study/persian-v42-root-safe-trunk-cap-readable-patch.json':'36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666',
'../native-root-safe-trunk-cap-study/root-crest-readable-plan-and-focal-attempt1/silk-readable-root-crest-plan.json':'24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc',
'../native-upper-cambium-source-study/stagger-v5-source-plan-and-focal-attempt1/silk-readable-source-plan.json':'299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144',
'../native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py':'17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8',
'../actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json':'20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa',
'../jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py':'1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798',
'actual-silk-physical-diagnostic-baseline-rootmacro-v1/actual-native-optic-receipt.json':'28607e05f14d1b585e96d311588eb3320fd1001d30f0b430ac80ba56113c8b8d',
'actual-silk-physical-diagnostic-candidate-rootmacro-v2/actual-native-optic-receipt.json':'0ce7fef927463379b7833d7eb8077c04f1b9621827b805ba5256c8280e346146',
'actual-silk-integrated-root-crown-mature-f738-v3/actual-silk-integrated-root-crown-mature-f738-source-v3.json':'57ed35ac179fdced32557725971eba8980819cdf0497768c5f087bb521a50d47',
'actual-silk-integrated-root-crown-early-old-transition-contact-diagnostic-v2.json':'8e04382b8767b1eb7e7b7369477552ec4837a72c4d905e728af9db43ecc75702',
'actual-silk-early-apical-bud-source-v1/actual-silk-early-apical-bud-source-receipt.json':'3ad10825e72b14d48b8dae2d6f4da242f5aedf33830156122226aa7abfea2660',
'actual-silk-early-apical-bud-all-halfdate-contacts-v1.json':'f9b8a77113bb8a5a83b384e86250ed6ed79fafeef97a577e0cbed44c55f473e2',
'actual-silk-early-apical-bud-seat-safe-source-v2/actual-silk-early-apical-bud-seat-safe-source-receipt-v2.json':'f02427fb28b8457ce3ea0e127cf3b28f1ad4b2c2cb8c20c5d14832fa848c003e',
'actual-silk-young-vertical-growth-field-v1.json':'0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2',
'actual-silk-early-apical-bud-seat-safe-halfdate-contacts-v2.json':'dfd04ee6a4b76d952a30d59aab9e300ff21f4a863e2f4c6df8f4c02200fa380a',
'actual-silk-early-apical-bud-local-delta-v2/actual-silk-early-apical-bud-local-delta-v2-receipt.json':'a7a6b8cd334cd40bbe49b2703f94f5a9661a1526d1b80388f9b62982941a6810',
}
stages=[
('derive_actual_silk_integrated_root_crown_v3.py','actual-silk-integrated-root-crown-mature-f738-v3','actual-silk-integrated-root-crown-mature-f738-v3.npz','3ba1f7f78404bf52449e28254f73d4f65c143bfcdd1b36dfd84e001f6cdf5621','actual-silk-integrated-root-crown-mature-f738-source-v3.json','57ed35ac179fdced32557725971eba8980819cdf0497768c5f087bb521a50d47'),
('derive_actual_silk_integrated_root_crown_all_age_v5.py','actual-silk-integrated-root-crown-all-age-source-v5','actual-silk-integrated-root-crown-all-age-arrays-v5.npz','9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a','actual-silk-integrated-root-crown-all-age-source-v5.json','d35ffec0f47c0c803891813e83abcd9fbd14dbdc898f2f4976471bfc55edb79a'),
('derive_actual_silk_early_apical_bud_source_v1.py','actual-silk-early-apical-bud-source-v1','actual-silk-early-apical-bud-arrays-v1.npz','1b85c9380e4d9cc53d3ad313f84198f090a4c215b34b6c8a46bdec7a66283b53','actual-silk-early-apical-bud-source-receipt.json','3ad10825e72b14d48b8dae2d6f4da242f5aedf33830156122226aa7abfea2660'),
('derive_actual_silk_early_apical_bud_seat_safe_source_v2.py','actual-silk-early-apical-bud-seat-safe-source-v2','actual-silk-early-apical-bud-seat-safe-arrays-v2.npz','c09686963d964dc45d2adfc61a5eb43cfa4724cf3089db1b60cdde769facce01','actual-silk-early-apical-bud-seat-safe-source-receipt-v2.json','f02427fb28b8457ce3ea0e127cf3b28f1ad4b2c2cb8c20c5d14832fa848c003e')]
if __name__=='__main__':
    assert len(sys.argv)==2
    source=[]
    for name,pin in PINS.items():
        p=D/name; assert p.is_file() and digest(p)==pin,(name,pin)
        if p.suffix=='.py':ast.parse(p.read_bytes(),filename=name)
        source.append(dict(path=name,bytes=p.stat().st_size,sha256=pin))
    v1=json.loads((D/'actual-silk-early-apical-bud-source-v1/actual-silk-early-apical-bud-source-receipt.json').read_bytes())
    held=json.loads((D/'actual-silk-early-apical-bud-all-halfdate-contacts-v1.json').read_bytes())
    assert min(x['frame'] for x in held['actual_held_rows'])==23.
    assert v1['rows'][0]['actual_first_latent_original_ring']==2
    out=Path(sys.argv[1]);assert not out.exists()
    rec=dict(status='EXACT_ORDINARY_INPUT_PREREQUISITES_PASS_NUMERIC_RUNTIME_HELD',source=source,
      required_prior_actual_corrected_ring_sha256='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',
      required_prior_actual_owner_sha256='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486',
      required_prior_compatibility='Root must verify distinct current 18-axis probe, full raw archive, corrected and owner archive. Current session has not executed those jobs.',
      stages=[dict(unchanged_script=x,canonical_destination=d,archive=f,archive_sha256=h,receipt=j,receipt_sha256=k,command_arguments=['RARE_TREES_BASE','NEW_EMPTY_STAGE_DIRECTORY'])for x,d,f,h,j,k in stages],
      guarded_execution_policy='Root coordinated only; original bounded no-network and resource guards stay intact. Do not execute any stage until suitable independent guard is approved/available. Generate to distinct fresh output, exact historical archive and receipt hashes must both match before copying absent archive to canonical path. Never overwrite a differing original receipt. If exact hash fails, hold.',
      historical_v5_json='GitHub immutable path absent (404); expected exact JSON is generated by V5 and must match before use.',
      known_native_hold='Historical self source receipt 0-199.json not located; no native/art claim. All numeric archives are absent and must be reproduced; V2 original safe apex does not prove new V3 donor contact.',
      host_binding='Only after exact safe V2 archive, sample actual root-crown vertex ring1 (0:11) and ring2 (11:22), and the exact original positive affine height field above grade. V1 shows ring2 first latent changed at frame1; uncorrected ring2 cannot support the actual socket. A ring is geometric evidence only, not proof of biological cotyledon node. Locate known historic material hypocotyl seat and old leaf actor clocks before selecting donor azimuth or clock. Do not invent station identity.')
    out.write_text(json.dumps(rec,indent=2)+'\n')
    print(digest(out),out.stat().st_size)
