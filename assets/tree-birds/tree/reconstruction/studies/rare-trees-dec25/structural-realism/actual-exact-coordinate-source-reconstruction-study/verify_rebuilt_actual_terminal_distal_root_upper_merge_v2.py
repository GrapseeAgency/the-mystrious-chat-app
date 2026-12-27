"""Independent actual all-age changed-region separation for the V2
distal wood proposal and existing root-foot/crest plus V5 upper keys.
Use exact current readable source plans, native original ring archive,
actual owner transforms and exact native topology. A positive union
AABB separation of every touched-incident triangle pair is sufficient
to rule out interaction between independently altered regions. This is
not any individual full contact acceptance or native author.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';here=root/'actual-mature-organ-wood-seat-study';up=root/'native-upper-cambium-source-study';low=root/'native-root-safe-trunk-cap-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
p=Path(__file__).resolve().parent/('actual-rebuilt-'+slug+'-distal-old-plan-v2.json')
q=read(p);assert sha(p)=={'jac':'748e0523cec456fd44ae3fba0f02a07d21e0239f6c9f90af61c8ddc0313ebf0b','silk':'b9ff3483d254fea0ce0b39bfccb9327494fb90922d06d16aec3c19cc2376e464'}[slug]
pre='jacaranda-v33'if slug=='jac'else'persian-v42';upl=up/'stagger-v5-source-plan-and-focal-attempt1'/(slug+'-readable-source-plan.json');foot=low/(pre+'-root-safe-trunk-cap-readable-patch.json');crest=low/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json');top=up/(pre+'-actual-all-wood-topology.json')
pins={'jac':('e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938','4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12'),'silk':('299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666','24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc')}
assert tuple(map(sha,(upl,foot,crest)))==pins[slug]and sha(top)==q['source_exact_native_topology_sha256']
U=read(upl);F=read(foot);C=read(crest);T=read(top)
assert U['source_master_sha256']==F['source_master_sha256']==C['source_master_sha256']==q['source_master_sha256']
a=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
o=root/('jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz'if slug=='jac'else'persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz')
assert sha(a)==q['source_exact_original_ring_archive_sha256']and sha(o)==U['source_exact_owner_transform_archive_sha256']
kernel=up/'native_changed_triangle_collision_kernel.py';assert sha(kernel)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kernel.read_bytes(),kernel.name,'exec'),K)
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/float(d[j]-d[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
with np.load(a,allow_pickle=False)as z,np.load(o,allow_pickle=False)as t:
 ids={x['axis']for x in q['actual_local_source_candidate_axis_rows']}|{x['axis']for x in U['actual_patch_axes']}|set(range(7))
 arrays={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in ids}
 own={i:(t['axis_%04d_dates'%i],t['axis_%04d_uniform_scale'%i],t['axis_%04d_location'%i])for i in ids if i>=7}
target={'distal':{},'upper':{},'lower':{}}
for x in q['actual_local_source_candidate_axis_rows']:
 i=x['axis'];d,v=arrays[i];y=v.copy();assert hd(v)==x['actual_original_full_key_payload_sha256']
 for r in x['actual_native_patch_rows']:
  j=r['source_stored_native_key_index'];assert hd(v[j])==r['actual_original_full_key_sha256'];y[j,-2:]=np.asarray(r['actual_target_last_two_rings_float32_xyz_m'],dtype='f4');assert hd(y[j])==r['actual_candidate_full_key_sha256']
 assert hd(y)==x['actual_candidate_full_key_payload_sha256'];target['distal'][i]=y
for x in U['actual_patch_axes']:
 i=x['axis'];d,v=arrays[i];y=v.copy();assert hd(v)==x['original_full_stored_key_payload_sha256']
 for r in x['exact_readable_source_patch_rows']:
  j=r['source_key_index'];assert hd(v[j])==r['actual_old_full_key_sha256']
  for k,a0 in zip(r['changed_ring_ids'],r['exact_target_float32_xyz_m']):y[j,k]=np.asarray(a0,dtype='f4')
  assert hd(y[j])==r['actual_target_full_key_sha256']
 assert hd(y)==x['candidate_full_stored_key_payload_sha256'];target['upper'][i]=y
d,v=arrays[0];y=v.copy()
for r in F['actual_source_patch_rows']:
 j=r['source_stored_native_key_index'];assert hd(v[j,0])==r['exact_original_native_first_ring_float32_sha256'];y[j,0,:,2]=np.asarray(r['actual_target_new_Z_m'],dtype='f4');assert hd(y[j,0])==r['exact_target_native_first_ring_float32_sha256']
target['lower'][0]=y
for x in C['actual_root_source_patch_axes']:
 i=x['axis'];d,v=arrays[i];y=v.copy();assert hd(v)==x['actual_original_root_stored_payload_sha256']
 for r in x['actual_changed_root_keys']:
  j=r['source_stored_native_key_index'];assert hd(v[j])==r['old_native_full_key_sha256']
  for k,a0 in zip(r['actual_changed_ring_ids'],r['exact_target_Z_m']):y[j,k,:,2]=np.asarray(a0,dtype='f4')
  assert hd(y[j])==r['target_native_full_key_sha256']
 assert hd(y)==x['actual_target_root_stored_payload_sha256'];target['lower'][i]=y
assert not set(target['distal'])&set(target['upper'])and not set(target['distal'])&set(target['lower'])
topidx={}
for d,v in arrays.values():
 n,k=v.shape[1:3]
 if (n,k)in topidx:continue
 fs=K['faces'](n,k);l=np.asarray([j for f in fs for j in f],dtype='i4');off=np.r_[np.int32(0),np.cumsum([len(f)for f in fs],dtype='i4')].astype('i4')
 r=T['actual_native_topology_shape_groups'][f'{n}x{k}'];assert hd(l)==r['actual_corner_sha256']and hd(off)==r['actual_offsets_sha256'];topidx[n,k]=[K['indices'](n,k,m)for m in (0,1)]
# Only touched native triangle union bounds, exact source geometry from
# all original/candidate positions, with actor world scale/translation.
def frame_region(variant,f):
 out=[{},{}]
 for i,v in target[variant].items():
  d,o0=arrays[i]
  if i in own:
   k,g,l=own[i];s=float(np.interp(f,k,g));t=np.array([np.interp(f,k,l[:,j])for j in range(3)])
  else:s=1.;t=np.zeros(3)
  if s==0.:continue
  a=sample(d,o0,f)*s+t;b=sample(d,v,f)*s+t;m=np.any(a!=b,axis=2).reshape(-1)
  if not m.any():continue
  for fan in (0,1):
   idx=topidx[a.shape[:2]][fan];ds=idx[np.any(m[idx],axis=1)]
   aa=a.reshape(-1,3)[ds];bb=b.reshape(-1,3)[ds]
   lo=np.minimum(aa.min(1),bb.min(1));hi=np.maximum(aa.max(1),bb.max(1))
   out[fan][i]=(lo,hi,lo.min(0),hi.max(0))
 return out
def gap(a,b):
 lo,hi,aa,bb=a;ll,hh,cc,dd=b
 g=np.maximum(0.,np.maximum(aa-dd,cc-bb));m=float(np.linalg.norm(g))
 if m>2.e-7:return m,0
 cond=np.maximum(0.,np.maximum(lo[:,None,:]-hh[None,:,:],ll[None,:,:]-hi[:,None,:]));dis=np.linalg.norm(cond,axis=2);return float(dis.min()),int(np.count_nonzero(dis<=2.e-7))
minsep={'lower':None,'upper':None};over=[];rows=[];pairs={'lower':0,'upper':0};first=None
# Exactly unchanged source key intervals before the earliest actual
# changed key bracket. The geometric source is a proved linear interpolation,
# so every integer before earliest is byte-identical by construction.
first_possible=840
for i,y in target['distal'].items():
 d,v=arrays[i];j=int(np.flatnonzero(np.any(v!=y,axis=(1,2,3)))[0]);assert j>0 and np.array_equal(v[:j],y[:j])
 first_possible=min(first_possible,int(d[j-1])+1)
assert first_possible>338
for f in range(first_possible,841):
 regions=frame_region('distal',f)
 if not any(regions):continue
 if first is None:first=f
 others={v:frame_region(v,f)for v in ('lower','upper')}
 count=max(map(len,regions));n={'lower':0,'upper':0};mins={'lower':None,'upper':None}
 for fan,d in enumerate(regions):
  if not d:continue
  di=list(d);dl=np.array([d[i][2]for i in di]);dh=np.array([d[i][3]for i in di])
  for v in ('lower','upper'):
   u=others[v][fan]
   if not u:continue
   ui=list(u);ul=np.array([u[i][2]for i in ui]);uh=np.array([u[i][3]for i in ui])
   # Same complete Cartesian actor pair set, evaluate bound distances
   # together. Only pairs whose union bounds truly overlap (within
   # existing tolerance) need exact per-triangle union AABB narrowing.
   g=np.linalg.norm(np.maximum(0.,np.maximum(dl[:,None,:]-uh[None,:,:],ul[None,:,:]-dh[:,None,:])),axis=2)
   n[v]+=g.size
   for ii,jj in zip(*np.nonzero(g<=2.e-7)):
    i,j=di[ii],ui[jj];sep,no=gap(d[i],u[j]);g[ii,jj]=sep
    if sep<=2.e-7:over.append(dict(frame=f,fan=fan,distal_axis=i,other_region=v,other_axis=j,actual_unseparated_touched_triangle_union_AABBs=no))
   sep=float(g.min());mins[v]=sep if mins[v]is None else min(mins[v],sep)
 for v in ('lower','upper'):
  pairs[v]+=n[v]
  if mins[v]is not None:minsep[v]=mins[v]if minsep[v]is None else min(minsep[v],mins[v])
 rows.append(dict(frame=f,actual_changed_distal_axes=count,actual_pair_counts=n,actual_minimum_union_separation_m=mins))
assert first==first_possible
res=dict(scope='Actual exact all 840 native source dates, separate distal terminal, upper cambium and lower root+foot source variant touched native triangle union AABB separation. Positive separation independently rules out cross-region contact interaction only. No claim individual all-age physical acceptance or native author. Any unresolved union overlap must be independently narrowed before combining.',source_master_sha256=q['source_master_sha256'],exact_distal_plan_sha256=sha(p),exact_upper_plan_sha256=sha(upl),exact_lower_foot_plan_sha256=sha(foot),exact_lower_crest_plan_sha256=sha(crest),exact_native_topology_sha256=sha(top),actual_source_integer_dates=840,actual_exact_unchanged_original_source_integer_prefix=[1,first_possible-1],actual_first_distal_changed_integer_pose=first,actual_distal_source_changed_integer_pose_count=len(rows),actual_actor_regions_disjoint=True,actual_two_fan_region_pair_counts=pairs,actual_minimum_touched_geometry_union_separation_m=minsep,actual_unresolved_union_overlap_rows=over,actual_no_unresolved_touched_region_union_overlap=not over,actual_changed_source_frame_rows=rows,actual_distinct_rebuilt_source_not_original_plan_recovery=True)
print(json.dumps(res,ensure_ascii=False,sort_keys=True,separators=(',',':')))
