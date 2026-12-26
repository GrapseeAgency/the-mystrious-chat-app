"""Exact source-only independent merge compatibility witness.
Root-foot and existing crest changes affect native trunk ring0 and root
toe upper Z; V5 upper changes affect trunk rings7–11 and genuine
proximal primary shafts. This checks full source array merge, exact
per-key payloads and geometric changed-region separation at every source
integer. Individual full collision/age proof and native author remain
separate. No source master edits or opaque files.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';low=root/'native-root-safe-trunk-cap-study';up=root/'native-upper-cambium-source-study'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
P={
'jac':('jacaranda-v33','4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12','e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849','jacaranda-v3-offline-precompute-attempt1','78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369','cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f'),
'silk':('persian-v42','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666','24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc','299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a','persian-v4-offline-precompute-attempt1','032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8')}[slug]
pre,F,L,U,R,folder,M,A=P
foot=low/(pre+'-root-safe-trunk-cap-readable-patch.json');crest=low/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json');upper=up/'stagger-v5-source-plan-and-focal-attempt1'/(slug+'-readable-source-plan.json')
arr=root/'persian-jacaranda-reviewed-v4-v3'/folder/'corrected-native-ring-arrays.npz'
assert [sha(foot),sha(crest),sha(upper),sha(arr)]==[F,L,U,R]
f=read(foot);l=read(crest);u=read(upper)
assert all(q['source_master_sha256']==M and q['source_author_sha256']==A for q in (f,l,u))
assert l['source_exact_foot_cap_patch_sha256']==F and u['actual_original_source_dates1_through338_whole_geometry_byte_equal']
K={};k=up/'native_changed_triangle_collision_kernel.py';assert sha(k)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';exec(compile(k.read_bytes(),k.name,'exec'),K)
root_axes=[0]+[x['axis']for x in l['actual_root_source_patch_axes']]
upper_axes=[x['axis']for x in u['actual_patch_axes']]
assert list(range(7))==root_axes and set(root_axes)&set(upper_axes)=={0}
ids=sorted(set(root_axes)|set(upper_axes))
with np.load(arr,allow_pickle=False)as z:
 original={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in ids}
 # No other archived wood is altered.
 total=sum(len(z['axis_%04d_dates'%i])for i in range(u['actual_original_all_source_key_count'])if 'axis_%04d_dates'%i in z.files)
assert total==u['actual_original_all_source_key_count']
lo={i:original[i][1].copy()for i in root_axes};hi={i:original[i][1].copy()for i in upper_axes}
d,a=original[0];assert h(a[:,0])==f['actual_original_native_first_ring_payload_sha256']
for q in f['actual_source_patch_rows']:
 j=q['source_stored_native_key_index'];assert int(d[j])==q['source_stored_frame']and h(a[j,0])==q['exact_original_native_first_ring_float32_sha256']
 lo[0][j,0,:,2]=np.asarray(q['actual_target_new_Z_m'],dtype='f4');assert h(lo[0][j,0])==q['exact_target_native_first_ring_float32_sha256']
assert h(lo[0][:,0])==f['actual_target_native_first_ring_payload_sha256']and np.array_equal(lo[0][:,1:],a[:,1:])
for q in l['actual_root_source_patch_axes']:
 i=q['axis'];d,a=original[i];assert h(a)==q['actual_original_root_stored_payload_sha256']
 for r in q['actual_changed_root_keys']:
  j=r['source_stored_native_key_index'];assert int(d[j])==r['source_stored_frame']and h(a[j])==r['old_native_full_key_sha256']
  for k,rr in zip(r['actual_changed_ring_ids'],r['exact_target_Z_m']):lo[i][j,k,:,2]=np.asarray(rr,dtype='f4')
  assert h(lo[i][j])==r['target_native_full_key_sha256']
 assert h(lo[i])==q['actual_target_root_stored_payload_sha256']
for q in u['actual_patch_axes']:
 i=q['axis'];d,a=original[i];assert h(a)==q['original_full_stored_key_payload_sha256']
 for r in q['exact_readable_source_patch_rows']:
  j=r['source_key_index'];assert int(d[j])==r['source_stored_frame']and h(a[j])==r['actual_old_full_key_sha256']
  for k,rr in zip(r['changed_ring_ids'],r['exact_target_float32_xyz_m']):hi[i][j,k]=np.asarray(rr,dtype='f4')
  assert h(hi[i][j])==r['actual_target_full_key_sha256']
 assert h(hi[i])==q['candidate_full_stored_key_payload_sha256']
combined={};rows=[]
for i in ids:
 d,a=original[i];b=lo.get(i,a);c=hi.get(i,a)
 ml=np.any(b!=a,axis=3);mh=np.any(c!=a,axis=3);assert not np.any(ml&mh)
 v=a.copy();v[ml]=b[ml];v[mh]=c[mh]
 assert np.array_equal(v[ml],b[ml]) and np.array_equal(v[mh],c[mh]);combined[i]=v
 rows.append(dict(axis=i,source_native_stored_keys=len(d),old_full_key_payload_sha256=h(a),actual_low_source_key_payload_sha256=h(b),actual_upper_source_key_payload_sha256=h(c),combined_full_native_key_payload_sha256=h(v),actual_combined_changed_keys=int(np.count_nonzero(np.any(ml|mh,axis=(1,2)))),actual_shared_changed_vertices=0))
def sample(d,a,f):
 i=int(np.searchsorted(d,f,side='right'))
 if i<=0:return a[0].astype('f8')
 if i>=len(d):return a[-1].astype('f8')
 t=(f-d[i-1])/float(d[i]-d[i-1]);return a[i-1].astype('f8')*(1-t)+a[i].astype('f8')*t
def changed_bounds(i,a,target,fan):
 ids=tri[i][fan];x=a.reshape(-1,3);y=target.reshape(-1,3);m=np.any(x!=y,axis=1)
 p=ids[np.any(m[ids],axis=1)]
 if not len(p):return None
 arr=np.concatenate((x[p].reshape(-1,3),y[p].reshape(-1,3)),axis=0)
 return arr.min(0),arr.max(0)
tri={i:[K['indices'](*original[i][1].shape[1:3],fan)for fan in (0,1)]for i in ids}
mind=1e9;checks=both_frames=0
for day in range(1,841):
 bounds_low=[];bounds_upper=[]
 for i in ids:
  d,a=original[i];orig=sample(d,a,day);l0=sample(d,lo[i],day)if i in lo else orig;u0=sample(d,hi[i],day)if i in hi else orig;b=sample(d,combined[i],day)
  changed_l=np.any(l0!=orig,axis=2);changed_u=np.any(u0!=orig,axis=2);assert not np.any(changed_l&changed_u)
  assert np.array_equal(b[changed_l],l0[changed_l])and np.array_equal(b[changed_u],u0[changed_u])
  for fan in (0,1):
   p=changed_bounds(i,orig,l0,fan);q=changed_bounds(i,orig,u0,fan)
   if p is not None:bounds_low.append(p)
   if q is not None:bounds_upper.append(q)
 if bounds_low and bounds_upper:
  both_frames+=1
  # Any actual changed lower triangle and actual changed upper triangle,
  # or their original coordinates, is disjoint in Z. Both native fan
  # modes included. No independent patch interaction can reach the
  # other's changed surface region in the sampled integer poses.
  amax=max(p[1][2]for p in bounds_low);bmin=min(q[0][2]for q in bounds_upper)
  g=float(bmin-amax);assert g>.05,(day,g);mind=min(mind,g);checks+=len(bounds_low)*len(bounds_upper)
print(json.dumps(dict(scope='Actual source merge compatibility only: both exact root-foot/crest and upper V5 plans independently reconstructed on preserved original archive, no overlapping changed vertices or physically near changed triangle regions at any integer source date. Individual full-age source proofs and native author/optics remain pending.',source_master_sha256=M,source_author_sha256=A,source_ring_archive_sha256=R,exact_foot_plan_sha256=F,exact_root_crest_plan_sha256=L,exact_upper_plan_sha256=U,actual_all_native_integer_source_frames=840,actual_simultaneous_changed_source_frames=both_frames,actual_changed_lower_upper_region_pair_checks=checks,actual_minimum_lower_upper_changed_triangle_Z_separation_m=mind,actual_original_native_source_key_count=total,actual_combined_source_axis_rows=rows,actual_no_shared_changed_vertices_in_all_source_dates=True,actual_independent_full_source_collision_proofs_still_required=True),ensure_ascii=False,separators=(',',':')))
