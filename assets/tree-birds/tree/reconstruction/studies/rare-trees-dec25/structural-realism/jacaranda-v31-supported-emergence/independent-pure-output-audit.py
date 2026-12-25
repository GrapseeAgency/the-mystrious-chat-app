from pathlib import Path
import hashlib,json,sys,re,zipfile
import numpy as np
base=Path(sys.argv[1]);p=base/'structural-realism/jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1'
r=p/'jacaranda-v31-actual-emergence-receipt.json';n=p/'jacaranda-v31-actual-emergence-transform-curves.npz'
src=base/'cerrado-jacaranda-study/v3-structural-clean-native-source/cerrado-jacaranda-native-v3-living-junctions.blend'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
assert sha(r)=='35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b'
assert sha(n)=='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'
q=json.loads(r.read_text());a=json.loads(src.with_suffix('.author.json').read_text());W=a['stable_axis_history']
assert sha(src)==q['prior_master_sha256']=='ffccd2e16132754516d596684e26619b93ca3931b4434980eb7c567f0c10255f'
assert sha(src.with_suffix('.author.json'))==q['prior_author_sha256']=='965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'
assert q['source_script_sha256']=='44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638'
assert q['actual_transform_archive_sha256']==sha(n) and q['actual_transform_archive_bytes']==n.stat().st_size
plan={x['axis']:x for x in q['axis_curves']};assert len(plan)==len(q['axis_curves'])==795
assert set(plan)=={i for i,w in enumerate(W)if i and 'root toe'not in w['native_object']}
expected={f'axis_{i:04d}_{s}'for i in plan for s in ('dates','uniform_scale','location')}
with zipfile.ZipFile(n)as z:assert len(z.namelist())==2385 and set(z.namelist())=={x+'.npy'for x in expected}
B={i:w['born']for i,w in enumerate(W)};knots=0;delays=0
with np.load(n,allow_pickle=False)as z:
 assert set(z.files)==expected
 for i,x in plan.items():
  w=W[i];assert x['parent']==w['parent'] and x['prior_born_frame']==w['born']
  f=z[f'axis_{i:04d}_dates'];g=z[f'axis_{i:04d}_uniform_scale'];v=z[f'axis_{i:04d}_location']
  b=x['supported_zero_size_birth_frame']
  assert f.dtype==np.dtype('<i4') and g.dtype==v.dtype==np.dtype('<f4') and g.shape==(len(f),)and v.shape==(len(f),3)
  assert np.array_equal(f,x['dates'])and np.all(np.diff(f)>0)and f[0]==1 and f[1]==b and f[-2]==474 and f[-1]==840
  assert np.isfinite(v).all()and np.isfinite(g).all()and np.all(g>=0.)and np.all(g<=1.)
  assert np.array_equal(g[[0,1,-2,-1]],[0.,0.,1.,1.])and np.all(v[-2:]==0.)
  assert h(g.tobytes())==x['actual_float32_scales_sha256'] and h(v.tobytes())==x['actual_float32_locations_sha256']
  assert b>=w['born']and b>B[w['parent']]
  B[i]=b;knots+=len(f);delays+=int(b>w['born'])
assert knots==q['actual_float32_transform_knots']==84161 and delays==q['age_delay_axis_count']==40
actual={w['name']:(w['axis'],kind)for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]for w in a[key]}
org={x['name']:x for x in q['organ_parent_and_gate_plan']};assert len(org)==len(actual)==9092 and set(org)==set(actual)
changed=0
for name,x in org.items():
 assert (x['axis'],x['kind'])==actual[name] and re.fullmatch('[0-9a-f]{64}',x['old_render_visibility_key_sha256'])
 g=x['replacement_constant_hide_knots']
 if g:
  changed+=1;assert g[0][0]==1 and all(1<=x[0]<=840 and x[1]in (0.,1.)for x in g)and all(a[0]<b[0]for a,b in zip(g,g[1:]))
assert changed==q['organs_needing_premature_visibility_gate_change']==1355
assert q['integer_frame_check']['max_native_axis_seat_gap_m']==0. and not q['integer_frame_check']['unsupported_parent_axes']
assert q['midpoint_frame_check']['max_native_axis_seat_gap_m']<.004 and not q['midpoint_frame_check']['unsupported_parent_axes']
assert q['first_actual_prior_native_bloom_frame']==q['first_candidate_supported_native_bloom_frame']==426
assert q['maximum_pure_organ_world_seat_residual_m']<5.e-5 and q['all_mature_integer_transforms_identity']
print(json.dumps(dict(scope='Actual independent pure V3.1 output all-member archive and organism ownership check. Not actual V3.1 native master or image.',receipt_sha256=sha(r),receipt_bytes=r.stat().st_size,transform_npz_sha256=sha(n),transform_npz_bytes=n.stat().st_size,all_actual_array_members_exact=2385,actual_axes=795,actual_float32_transform_knots=knots,actual_delayed_axes=delays,all_actual_organ_name_axis_kind_bindings_match_native_v3_author=len(org),actual_gate_changed=changed,exact_adult_identity_handoff=474,integer_pair_witness=q['integer_frame_check'],midpoint_pair_witness=q['midpoint_frame_check'],actual_pure_organ_world_seat_residual_m=q['maximum_pure_organ_world_seat_residual_m'],actual_first_bloom_preserved=426),indent=2))
