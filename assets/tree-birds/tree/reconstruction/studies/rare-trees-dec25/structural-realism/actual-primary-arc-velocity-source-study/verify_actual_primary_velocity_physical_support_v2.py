"""Future bounded independent pure geometric gate for exact V2 early
primary owner curves. Actual archived shape and native topology, exact
literal owner transforms, every genuine active old wood axis, both
native polygon fan choices at integer and half-integer source poses.
No Blender, source edits, native write or visual acceptance. Old source
contacts are not claimed fixed. The upper V5 source is not changed
before f338; separately root crest/foot changed triangles must remain
spatially separated from this early primary proposal.
"""
from pathlib import Path
import json,hashlib,sys,ast,math,collections,resource
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
assert len(sys.argv)==5
base=Path(sys.argv[1]);slug=sys.argv[2];start,end=map(int,sys.argv[3:]);assert slug in ('jac','silk')
ranges={'jac':((437,461),(462,486),(487,511),(512,519)),'silk':((453,477),(478,502),(503,515))}
assert (start,end)in ranges[slug]
root=base/'structural-realism';folder=root/'actual-primary-arc-velocity-source-study';up=root/'native-upper-cambium-source-study';low=root/'native-root-safe-trunk-cap-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
pin={'jac':dict(plan='7d5965a93e228790a9f39576d83d7a7615d1469126a5603e027b9cccf377b1c4',source='cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.author.json',archive='jacaranda-v3-offline-precompute-attempt1',owner='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz',receipt='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-receipt.json',pre='jacaranda-v33',top='7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7',foot='4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c',crest='e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12',axes=802),
'silk':dict(plan='d0a6aecfa4eaf4adf7a0dd9ba3e71f2f8cba20c576b3c525ecc52087cbe0a127',source='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json',archive='persian-v4-offline-precompute-attempt1',owner='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz',receipt='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-receipt.json',pre='persian-v42',top='9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b',foot='36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666',crest='24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc',axes=576)}[slug]
plan=folder/'actual-source-velocity-probe-v2-attempt1'/(slug+'-actual-primary-arc-velocity-source-probe.json');assert sha(plan)==pin['plan']
p=read(plan);assert p['actual_all_original_positive_owner_onset_and_half_integer_dates_preserved_for_selected_axes'] and p['actual_no_new_native_key_dates_or_organs_or_geometry']
a=base/pin['source'];arc=root/'persian-jacaranda-reviewed-v4-v3'/pin['archive']/'corrected-native-ring-arrays.npz';owner=root/pin['owner'];rec=root/pin['receipt']
assert [sha(x)for x in(a,arc,owner,rec)]==[p[k]for k in ('source_author_sha256','source_exact_ring_archive_sha256','source_exact_old_owner_transform_archive_sha256','source_exact_old_supported_emergence_receipt_sha256')]
au=read(a);W=au['stable_axis_history'];pr=read(rec);assert au['sha256']==p['source_master_sha256']and len(W)==pin['axes']
ow={x['axis']:x for x in pr['axis_curves']};assert len(ow)==len(W)-7
org=collections.defaultdict(list)
for kind in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
 for w in au[kind]:org[w['axis']].append(w['station'])
kernel=up/'native_changed_triangle_collision_kernel.py';assert sha(kernel)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'
K={};exec(compile(kernel.read_bytes(),kernel.name,'exec'),K)
top=up/(pin['pre']+'-actual-all-wood-topology.json');assert sha(top)==pin['top'];T=read(top);assert T['source_master_sha256']==au['sha256']
audit=root/'persian-v42-bare-union-source-audit/actual_bare_primary_union_shell_audit.py';assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'
shellbase=root/'persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py';assert sha(shellbase)=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
def defs(path,names,env):
 s=[x for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in names];assert {x.name for x in s}==names
 exec(compile(ast.Module(body=s,type_ignores=[]),path.name,'exec'),env)
ns={'np':np,'math':math,'rfaces':K['faces'](13,11)}
defs(audit,{'sample'},ns);defs(shellbase,{'closed_triangles','signed_shell_robust'},ns)
sample=ns['sample'];signed=ns['signed_shell_robust']
def shell(x,r):
 assert r.shape==(13,11,3);a=signed(x,r,0);b=signed(x,r,1);return np.minimum(a,b),np.maximum(a,b)
def own_at(cur,f):
 d,s,l=cur;return float(np.interp(f,d,s)),np.array([np.interp(f,d,l[:,j])for j in range(3)])
def at(c,u):
 x=u*(len(c)-1);j=min(len(c)-2,int(x));return c[j]*(1-x+j)+c[j+1]*(x-j)
with np.load(arc,allow_pickle=False)as z,np.load(owner,allow_pickle=False)as v:
 arrays={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in range(len(W))}
 old={i:(v['axis_%04d_dates'%i],v['axis_%04d_uniform_scale'%i],v['axis_%04d_location'%i])for i in ow}
assert set(old)==set(range(7,len(W)))
new=dict(old);sel=p['actual_selected_primary_axes'];rows={x['axis']:x for x in p['actual_source_branch_velocity_rows']}
assert [x['axis']for x in p['actual_candidate_existing_native_transform_patches']]==sel
changed_keys=[];children={}
for q in p['actual_candidate_existing_native_transform_patches']:
 i=q['axis'];d,s,l=old[i];assert hd(d)==q['actual_original_transform_dates_sha256']and hd(s)==q['actual_original_scale_payload_sha256']and hd(l)==q['actual_original_location_payload_sha256']
 assert W[i]['parent']==0 and not org[i]and rows[i]['actual_no_direct_native_organ_actors']
 child=[w['id']for w in W if w['parent']==i];assert child and min(ow[j]['supported_zero_size_birth_frame']for j in child)==rows[i]['actual_original_first_child_supported_birth_frame']
 children[i]=set(child)
 ss=s.copy();ll=l.copy()
 for k in q['actual_changed_native_integer_keys']:
  j=k['source_stored_key_index'];f=int(d[j]);assert f==k['source_frame']and s[j]==k['old_scale_float32']and np.array_equal(l[j],np.asarray(k['old_location_float32_m'],dtype='f4'))
  ss[j]=np.float32(k['candidate_scale_float32']);ll[j]=np.asarray(k['candidate_location_float32_m'],dtype='f4');changed_keys.append(f)
  assert rows[i]['actual_original_birth_hinge_frame']<f<rows[i]['actual_old_and_candidate_handoff_frame']<rows[i]['actual_original_first_child_supported_birth_frame']
 assert hd(ss)==q['actual_candidate_scale_payload_sha256']and hd(ll)==q['actual_candidate_location_payload_sha256']
 assert np.all(ss<=s)and np.array_equal(ss>0.,s>0.)and np.all(ss[s>0.]>=.249999*s[s>0.])
 assert np.array_equal(ll[ss==s],l[ss==s])
 new[i]=(d,ss,ll)
actual_range=(2*min(changed_keys)-1,2*max(changed_keys)+1)
assert actual_range==(ranges[slug][0][0],ranges[slug][-1][-1])
topidx={};toprows=[]
for i,(d,v)in arrays.items():
 n,k=v.shape[1:3];shape=f'{n}x{k}';fs=K['faces'](n,k);lo=np.asarray([j for f in fs for j in f],dtype='i4');off=np.r_[np.int32(0),np.cumsum([len(f)for f in fs],dtype='i4')].astype('i4')
 t=T['actual_native_topology_shape_groups'][shape];assert hd(lo)==t['actual_corner_sha256']and hd(off)==t['actual_offsets_sha256']
 toprows.append([i,n,k,hd(lo),hd(off)])
 if (n,k)not in topidx:topidx[n,k]=[K['indices'](n,k,m)for m in (0,1)]
assert hashlib.sha256(json.dumps(toprows,separators=(',',':')).encode()).hexdigest()==T['actual_all_axis_ordered_native_topology_rows_sha256']
# Exact lower proposal region arrays only, not applied to collision context:
# prove both simultaneous changed regions vertically separated from each
# other in actual old/target polygon incident faces. Later accepted lower
# source can therefore retain this separate proof; V5 unchanged before338.
foot=low/(pin['pre']+'-root-safe-trunk-cap-readable-patch.json');crest=low/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json')
assert sha(foot)==pin['foot']and sha(crest)==pin['crest'];f0=read(foot);cl=read(crest)
d,rr=arrays[0];tr=rr.copy()
for k in f0['actual_source_patch_rows']:
 j=k['source_stored_native_key_index'];assert hd(rr[j,0])==k['exact_original_native_first_ring_float32_sha256'];tr[j,0,:,2]=np.asarray(k['actual_target_new_Z_m'],dtype='f4');assert hd(tr[j,0])==k['exact_target_native_first_ring_float32_sha256']
rt={0:tr}
for x in cl['actual_root_source_patch_axes']:
 i=x['axis'];d,v=arrays[i];q=v.copy();assert hd(v)==x['actual_original_root_stored_payload_sha256']
 for k in x['actual_changed_root_keys']:
  j=k['source_stored_native_key_index'];assert hd(v[j])==k['old_native_full_key_sha256']
  for n,z0 in zip(k['actual_changed_ring_ids'],k['exact_target_Z_m']):q[j,n,:,2]=np.float32(z0)
  assert hd(q[j])==k['target_native_full_key_sha256']
 assert hd(q)==x['actual_target_root_stored_payload_sha256'];rt[i]=q
fails=[];result=[];sepmin=None;checks=0;anchorchecks=0;sibling_contained=0;parent_count=0
for f2 in range(start,end+1):
 f=f2/2.;assert f<338.;before={};after={};changed={};owner_sc={}
 for i,(d,v)in arrays.items():
  g0,l0=own_at(old[i],f)if i in old else(1.,np.zeros(3));g1,l1=own_at(new[i],f)if i in new else(1.,np.zeros(3))
  assert (g0>0.)==(g1>0.) and g1<=g0+1.e-9
  if g0==0.:continue
  x=sample(d,v,f);a0=x*g0+l0;b=x*g1+l1
  before[i]=a0;after[i]=b;owner_sc[i]=(g0,g1)
  if i in sel:
   m=np.any(a0!=b,axis=2)
   if m.any():changed[i]=m
  else:assert np.array_equal(a0,b)
 active=list(changed);trunk=before[0];ncontacts=0;nparent=0;nsib=0;nchecks=0;norg=0;caps=[]
 if active:
  # True descendants are not alive in any affected source pose. No
  # attached direct leaves, blooms or pods are moved by this candidate.
  for i in active:
   assert not(any(j in before for j in children[i])) and not org[i]
   b=before[i];n=after[i];g0,g1=owner_sc[i]
   assert 0.<g1<=g0 and np.max(np.abs((b-b[0].mean(0))*g1/g0-(n-n[0].mean(0))))<1.e-12
   # Positive uniform homothety is a mathematical self-contact invariant.
   # No manufactured tolerance intersections at sub-mm young scale.
   err=float(np.linalg.norm(b[0].mean(0)-n[0].mean(0)))
   if err>.0005:fails.append(dict(tick2=f2,axis=i,reason='existing parent basal center moved',m=err))
   p0,p1=shell(b.reshape(-1,3),trunk);q0,q1=shell(n.reshape(-1,3),trunk)
   pk=b.shape[1];old_ext=p0>.0001;new_ext=q0>.0001
   old_support=p1[:pk]<-.0001;new_support=q1[:pk]<-.0001
   bc=shell(b[0].mean(0)[None,:],trunk)[1][0];nc=shell(n[0].mean(0)[None,:],trunk)[1][0]
   if nc>max(.0001,bc+.0001)or (nc>.0001 and not new_support.any()):
    fails.append(dict(tick2=f2,axis=i,reason='actual lower branch basal center lost parent shell seat',old_signed_m=float(bc),new_signed_m=float(nc)))
   old_exit=old_ext.reshape(b.shape[:2]);new_exit=new_ext.reshape(n.shape[:2])
   if float(q1[:pk].max()-p1[:pk].max())>.0001 or (old_support.any()and not new_support.any()):fails.append(dict(tick2=f2,axis=i,reason='actual cap support/clearance lost',old_clear_m=float(p1[:pk].max()),new_clear_m=float(q1[:pk].max())))
   if old_ext.any()and not new_ext.any():fails.append(dict(tick2=f2,axis=i,reason='previous physically exterior shoot became fully engulfed'))
   if old_exit[-1].any()and not new_exit[-1].any():fails.append(dict(tick2=f2,axis=i,reason='old actual exterior tip became wholly swallowed'))
   exall=np.flatnonzero(new_exit.all(1));last_allowed=int(exall[0])+1 if len(exall)else len(n)-1
   caps.append(dict(axis=i,actual_old_candidate_exterior_vertices=[int(old_ext.sum()),int(new_ext.sum())],actual_old_candidate_supported_cap_vertices=[int(old_support.sum()),int(new_support.sum())],actual_basal_center_change_m=err,actual_original_candidate_basal_center_parent_signed_m=[float(bc),float(nc)],actual_candidate_max_parent_local_contact_ring=last_allowed))
  # Every old organ-owned axis is unchanged; check anchor centers even
  # if invisible (conservative), not whole organ-blade surfaces.
  anchors=np.asarray([at(after[i].mean(1),s)for i,ss in org.items()if i in after for s in ss],dtype='f8')
  for i in active:
   b=before[i];n=after[i];pts=anchors[np.all((anchors>=n.reshape(-1,3).min(0)-2.e-7)&(anchors<=n.reshape(-1,3).max(0)+2.e-7),axis=1)]
   if len(pts):
    a0,a1=shell(pts,b);c0,c1=shell(pts,n);norg+=len(pts)
    z=int(np.sum((a0>.0001)&(c1<-.0001)))
    if z:fails.append(dict(tick2=f2,axis=i,reason='new old organ station swallowed',count=z))
  ids=list(after);lo=np.asarray([after[i].reshape(-1,3).min(0)for i in ids]);hi=np.asarray([after[i].reshape(-1,3).max(0)for i in ids])
  for fan in (0,1):
   cache={}
   def mesh(i):
    x=before[i];y=after[i]
    if i not in cache:cache[i]=K['Mesh'](x,y,topidx[y.shape[:2]][fan],changed.get(i,np.zeros(y.shape[:2],dtype=bool)))
    return cache[i]
   pairs=set()
   for i in active:
    bd=mesh(i).changed_bound;assert bd is not None
    for j in np.flatnonzero(np.all((lo<=bd[1]+2.e-7)&(hi>=bd[0]-2.e-7),axis=1)):
     k=ids[int(j)]
     if i!=k:pairs.add(tuple(sorted((i,k))))
   for i,j in sorted(pairs):
    A=mesh(i);B=mesh(j);r,n=K['new_pairs'](A,B);nchecks+=1;ncontacts+=n
    if not len(r):continue
    if i==0 and j in active:
     # Actual owning trunk union. Only the true proximal attached
     # interval terminating at first wholly outside ring, independently
     # checked cap+tip above, can meet the parent. No distal re-entry.
     maxring=next(q['actual_candidate_max_parent_local_contact_ring']for q in caps if q['axis']==j)
     for ii,jj in r:
      if int(np.min(B.top[jj]//after[j].shape[1]))<=maxring:nparent+=1
      else:fails.append(dict(tick2=f2,axes=[i,j],fan=fan,triangle_pair=[int(ii),int(jj)],reason='new nonproximal parent contact'))
     continue
    pp=[K['contact_points'](A.tri[ii],B.tri[jj])for ii,jj in r];qq=[x for x in pp if len(x)]
    ps=shell(np.concatenate(qq),trunk)[1]if qq else np.empty(0);k=0
    for pair,point in zip(r,pp):
     n0=len(point);inside=n0 and np.max(ps[k:k+n0])<-.0002;k+=n0
     if inside and W[i]['parent']==W[j]['parent']==0:nsib+=1
     else:fails.append(dict(tick2=f2,axes=[i,j],fan=fan,triangle_pair=pair.tolist(),reason='new uncovered sibling or unrelated wood triangle contact'))
   # Exact dual-fan incident triangle height separation against lower
   # root+foot source changes at this same actual source pose.
   lmax=None
   for i,x in rt.items():
    d,v=arrays[i];a0=sample(d,v,f);b=sample(d,x,f);m=np.any(a0!=b,axis=2).reshape(-1)
    if not m.any():continue
    idx=topidx[a0.shape[:2]][fan];q=idx[np.any(m[idx],axis=1)]
    z=max(a0.reshape(-1,3)[q,2].max(),b.reshape(-1,3)[q,2].max());lmax=z if lmax is None else max(lmax,z)
   if lmax is not None:
    hmin=min(min(before[i][:,:,2].min(),after[i][:,:,2].min())for i in active)
    sep=float(hmin-lmax);sepmin=sep if sepmin is None else min(sepmin,sep)
    if sep<=.05:fails.append(dict(tick2=f2,fan=fan,reason='actual candidate lower-root and upper-early branch changed region separation insufficient',m=sep))
 checks+=nchecks;anchorchecks+=norg;parent_count+=nparent;sibling_contained+=nsib
 result.append(dict(native_source_tick_twice=f2,actual_existing_nonzero_source_wood=len(before),actual_changed_primary_axes=active,actual_own_parent_cap_and_tip_rows=caps,actual_fan_changed_axis_pair_checks=nchecks,actual_new_parent_proximal_union_pairs=nparent,actual_new_parent_concealed_sibling_pairs=nsib,actual_other_source_organ_station_checks=norg))
assert [x['native_source_tick_twice']for x in result]==list(range(start,end+1))
out=dict(scope='Actual independent source integer/half-integer early primary motion contact proof, literal exact V2 transform candidate and actual old shapes/actors. Old source intersections not claimed removed; local intended parent union and buried parent-contained sibling contacts allowed. No unrelated new uncovered contact or swallowed old actual source anchor accepted. Whole organ blade volumes and native visuals separate.',source_master_sha256=p['source_master_sha256'],source_author_sha256=p['source_author_sha256'],exact_candidate_velocity_plan_sha256=pin['plan'],exact_native_topology_sha256=pin['top'],exact_separate_root_foot_plan_sha256=pin['foot'],exact_separate_root_crest_plan_sha256=pin['crest'],actual_source_tick_twice_range=[start,end],actual_source_half_integer_samples=len(result),actual_all_source_dates_after_branch_handoff_and_old_shape_keys_unchanged=True,actual_no_true_child_or_organ_owner_active_during_changes=True,actual_uniform_positive_homothety_self_contact_invariant=True,actual_minimum_separation_m_from_other_lower_root_changed_regions=sepmin,actual_original_v5_upper_source_not_enforced_before338=True,actual_changed_axis_pair_two_fan_checks=checks,actual_other_source_organ_station_checks=anchorchecks,actual_new_verified_own_parent_proximal_contacts=parent_count,actual_new_parent_concealed_sibling_contacts=sibling_contained,actual_failure_count=len(fails),actual_failure_rows=fails,actual_source_witness_rows=result,actual_full_slice_physical_support_passed=not fails)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
