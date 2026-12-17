"""Compare the exact pinned Yuragi source and reopened Nokori R2 witnesses."""
from pathlib import Path
import hashlib,json,sys
A=Path(sys.argv[1]);B=Path(sys.argv[2]);F=Path(sys.argv[3])
def read(d,k):return json.loads((d/k).read_text())
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
old='578235df88b494491572cf2d0fa0edc4444bde72325bd228df2895b60da8abbf'
lost='4afce39f7092af29f7d3f162f72fba69aa9dfe9ddc434e28407afc37a90199c9'
new=H(F);pack=read(B,'repack-check.json')
assert H(A/'Wisteria-Yuragi.blend')==old and new not in (old,lost)
assert pack['master_sha256']==new and F.stat().st_size==pack['pack_bytes']<104857600
for n,m,keys in (
 ('yuragi-release-digest.json','yuragi-release-digest.json',('digest','actors','retained_original_hirari_controls')),
 ('yuragi-identity.json','nokori-identity.json',('hashes','counts')),
 ('yuragi-fruit-lineage.json','nokori-fruit-lineage.json',('digest','count','evaluation_frame')),
 ('retained-collars.json','retained-collars.json',('retained_raceme_collars','record_hash'))):
 a=read(A,n);b=read(B,m)
 assert a['master_sha256']==old and b['master_sha256']==new
 assert all(a[k]==b[k]for k in keys),(n,m,keys)
growth=H(B/'primary-growth.csv')
assert growth==H(A/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
a=read(A,'calendar-readback.json');b=read(B,'calendar-readback.json')
assert a['master_sha256']==old and b['master_sha256']==new
keys=('original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials')
assert all(a[k]==b[k]for k in keys)
for p,q in zip(a['scene_strips'],b['scene_strips'],strict=True):
 assert {k:v for k,v in p.items()if k!='saved_source'}=={k:v for k,v in q.items()if k!='saved_source'}
r=read(B,'litter-phone-readback.json');u=read(B,'retained-yuragi-motion.json')
assert r['master_sha256']==u['master_sha256']==new
assert r['exact_render_shape_joins']==5 and r['original_visibility_observations']==21830 and r['grounded_pose_checks']==75
assert r['terminal_transparency_before_hiding'] and r['inherited_phone_and_specimen_dates']==155 and not r['phone_or_edge_incurrsions']
assert r['new_active_framing_dates']==129 and r['minimum_combined_native_inset']>0
assert u['exact_yuragi_raceme_shape_fields']==30 and u['exact_native_rooted_bloom_deflection_bindings']==1118 and u['exact_control_key_and_handles']==4740
p=read(B,'yuragi-release-digest.json');assert p['actors']=={'whole blossom':296,'banner':156}and p['retained_original_hirari_controls']==206
out=dict(master_sha256=new,published_yuragi_sha256=old,not_recovery_of_prior_nokori_sha256=lost,
  retained_exact_growth_measurements=527,original_growth_csv_sha256=growth,retained_original_fingerprints=read(B,'nokori-identity.json')['hashes'],
  original_release_tracks=p['actors'],original_hirari_controls=p['retained_original_hirari_controls'],original_yuragi_controls=u,
  genuine_rest_handoffs=r['exact_render_shape_joins'],ground_pose_checks=r['grounded_pose_checks'],original_visibility_checks=r['original_visibility_observations'],
  final_native_litter_gate=r['last_litter_gate_frame'],native_framing_dates=155,active_litter_framing_dates=129,smallest_normalized_view_clearance=r['minimum_combined_native_inset'],
  calendar=dict(native=b['original_editable_scene_frames'],linked_review=b['review_frame_range']),no_app_claim=True)
(B/'nokori-r2-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('STOCK REOPEN AND EXACT LINEAGE PASS',new,flush=True)
