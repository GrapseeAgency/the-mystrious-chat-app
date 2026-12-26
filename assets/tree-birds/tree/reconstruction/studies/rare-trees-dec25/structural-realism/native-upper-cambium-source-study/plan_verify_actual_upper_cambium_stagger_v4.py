"""Exact upper cambial support/proximal fork source candidate plan and
independent all-integer verification. Source-only: no Blender, no scene
save. Three prior focal constraints are preserved: lower wood and root
clearance; no organ-bearing bracket changes; pair opening instead of
unsafe symmetric neck expansion. Full native visual acceptance remains
separate even if every integer pure gate passes.
"""
from pathlib import Path
import ast,hashlib,json,math,sys,collections,resource
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def canon(q):return (json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def read(p):return json.loads(Path(p).read_text())
assert len(sys.argv)>=4
base=Path(sys.argv[1]);slug=sys.argv[2];mode=sys.argv[3];assert slug in ('jac','silk')and mode in ('plan','witness','chunk','focal','sample')
if mode in ('plan','witness','focal'):assert len(sys.argv)==4
elif mode=='sample':
 assert len(sys.argv)==5;start=end=int(sys.argv[4]);assert start in (339,362,401,425,450,451,840)
else:
 assert len(sys.argv)==8
 plan_path=Path(sys.argv[4]);plan_sha=sys.argv[5];start,end=map(int,sys.argv[6:8]);assert (start,end)in ((339,401),(402,464),(465,527),(528,590),(591,653),(654,716),(717,779),(780,840))
folder=base/'structural-realism/native-upper-cambium-source-study'
root=base/'structural-realism';common=root/'persian-jacaranda-reviewed-v4-v3';prior=root/'persian-v42-bare-union-source-audit'
audit=prior/'actual_bare_primary_union_shell_audit.py';inter=prior/'verify_primary_cap_seating_all_integer_interstage.py'
assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'and sha(inter)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8'
setting={
 'jac':dict(M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b',gate='jacaranda-v33-actual-trunk-organ-gate-census.json',G='c4793862a452ecdad252c52944fb05b4e42fcc30a76c26adfe5a578c34b5f318',top='jacaranda-v33-actual-all-wood-topology.json',Q='7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7',path='cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient',archive='jacaranda-v3-offline-precompute-attempt1',transform='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz',date=474,prim=[7,75,137,219,307,393,439,510],axes=802),
 'silk':dict(M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',T='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486',gate='persian-v42-actual-trunk-organ-gate-census.json',G='91088187fb2b2afb6ba9851d1de790dc753c78eca9681314d530711d035c2187',top='persian-v42-actual-all-wood-topology.json',Q='9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b',path='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence',archive='persian-v4-offline-precompute-attempt1',transform='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz',date=738,prim=[7,71,122,190,246,311,376],axes=576)}
p=setting[slug];M,A,R,T=[p[k]for k in ('M','A','R','T')]
master=base/(p['path']+'.blend');ap=base/(p['path']+'.author.json');npz=common/p['archive']/'corrected-native-ring-arrays.npz';tp=root/p['transform']
assert sha(master)==M and sha(ap)==A and sha(npz)==R and sha(tp)==T
au=read(ap);W=au['stable_axis_history'];prim=p['prim'];target_axes=[0]+prim
assert au['sha256']==M and len(W)==p['axes']and au['supported_juvenile_emergence_revision']['exact_transform_archive_sha256']==T
assert all(W[i]['parent']==0 for i in prim)
# All files are exact reviewed readable sources. An optional stdin JSON
# envelope is solely for read-only worker witness when root has not yet
# materialized the same exact files (no opaque transport).
pins={'upper_cambial_staggered_growth_kernel_v4.py':'211a8121cbb51ee6435fbf3bdc1dc6365c96089f5cdcf6b2d674eb9e67c58471','native_changed_triangle_collision_kernel.py':'17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8',p['gate']:p['G'],p['top']:p['Q']}
envelope={}
if any(not (folder/n).is_file()for n in pins):envelope=json.load(sys.stdin)
def filebytes(n):
 q=folder/n;b=q.read_bytes()if q.is_file()else envelope[n].encode()
 assert hashlib.sha256(b).hexdigest()==pins[n],n;return b
G={};exec(compile(filebytes('upper_cambial_staggered_growth_kernel_v4.py'),'reviewed_geometry_kernel.py','exec'),G)
K={};exec(compile(filebytes('native_changed_triangle_collision_kernel.py'),'reviewed_collision_kernel.py','exec'),K)
gate=json.loads(filebytes(p['gate']));top=json.loads(filebytes(p['top']))
assert gate['source_master_sha256']==top['source_master_sha256']==M and gate['source_author_sha256']==top['source_author_sha256']==A
assert gate['actual_11_direct_leaf_active_after_425']==0 and gate['actual_no_direct_trunk_flowers_or_fruits'] and len(gate['actual_direct_trunk_leaf_rows'])==11
assert max(max(r['active_dates'])for r in gate['actual_direct_trunk_leaf_rows'])==337
assert top['actual_all_native_wood_topology_axes']==len(W)and top['all_native_ordered_source_face_loops_and_closed_edges_verified']
ns={'np':np,'math':math}
for h,names in [(audit,{'sample'}),(inter,{'batch_distance'})]:
 rows=[n for n in ast.parse(h.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
 assert {n.name for n in rows}==names;exec(compile(ast.Module(body=rows,type_ignores=[]),h.name,'exec'),ns)
sample=ns['sample'];dist=ns['batch_distance']
# Read every actual axis once. All original source coordinates retained.
with np.load(npz,allow_pickle=False)as z:
 arrays={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in range(len(W))}
with np.load(tp,allow_pickle=False)as z:
 transforms={}
 for i in range(len(W)):
  k='axis_%04d_dates'%i
  if k in z.files:transforms[i]=(z[k],z['axis_%04d_uniform_scale'%i],z['axis_%04d_location'%i])
assert len(transforms)==len(W)-7 and not set(range(7))&set(transforms)
# Reproduce the actual ordered native topology proof using real closed
# face corner/offset payload group hashes, rather than trusting shape labels.
rows=[];counts=collections.Counter();topidx={}
for i,(d,v)in arrays.items():
 n,k=v.shape[1:3];key=f'{n}x{k}';fs=K['faces'](n,k);lo=np.asarray([j for f in fs for j in f],dtype='i4');off=np.r_[np.int32(0),np.cumsum([len(f)for f in fs],dtype='i4')].astype('i4')
 t=top['actual_native_topology_shape_groups'][key];assert hd(lo)==t['actual_corner_sha256']and hd(off)==t['actual_offsets_sha256']and len(fs)==t['face_count'];counts[key]+=1
 rows.append([i,n,k,hd(lo),hd(off)])
 if (n,k)not in topidx:topidx[(n,k)]=[K['indices'](n,k,m)for m in(0,1)]
assert collections.Counter({k:x['native_axes']for k,x in top['actual_native_topology_shape_groups'].items()})==counts
assert hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()==top['actual_all_axis_ordered_native_topology_rows_sha256']
def owner(i,f):
 if i not in transforms:return 1.,np.zeros(3)
 d,s,l=transforms[i];return float(np.interp(f,d,s)),np.array([np.interp(f,d,l[:,j])for j in range(3)])
def get(i,f):
 d,v=arrays[i];return sample(d,v,f)
def scope_shape(data,i):
 if i==0:return [j for j in range(7,12)]
 L=int(min(w['parent_station']for w in W if w['parent']==i)*12)
 assert 4<=L<=5;return list(range(1,L))
date=p['date'];ref={i:get(i,date).astype('f4')for i in target_axes}
if mode=='focal':start=end=date
# Actual primary owner transforms are already exact adult identity after
# all direct trunk leaves disappear at f338. Verify every eligible frame.
for i in prim:
 for f in range(338,841):
  s,l=owner(i,f);assert s==1. and np.array_equal(l,[0.,0.,0.]),(i,f,s,l)
# Generate exact targets once from actual source date stored keys, then
# preserve all earlier source keys and every unaffected ring byte.
targets={i:arrays[i][1].copy()for i in target_axes}
ds=arrays[0][0];common_dates=[int(f)for f in ds if f>338]
for i in prim:assert [int(f)for f in arrays[i][0]if f>338]==common_dates
for f in common_dates:
 old={i:get(i,f).astype('f4')for i in target_axes}
 candidate,weight=G['candidate'](old,ref,au,prim,slug,f)
 for i in target_axes:
  j=int(np.flatnonzero(arrays[i][0]==f)[0]);targets[i][j]=candidate[i]
patch=[]
for i in target_axes:
 d,a=arrays[i];p0=targets[i];elig=scope_shape(p0,i);other=[j for j in range(p0.shape[1])if j not in elig]
 assert np.array_equal(p0[d<=338],a[d<=338])and np.array_equal(p0[:,other],a[:,other])
 rows=[]
 for j,f in enumerate(d):
  ids=[k for k in elig if not np.array_equal(a[j,k],p0[j,k])]
  if ids:
   rows.append(dict(source_key_index=j,source_stored_frame=int(f),actual_old_full_key_sha256=hd(a[j]),actual_target_full_key_sha256=hd(p0[j]),changed_ring_ids=ids,exact_target_float32_xyz_m=[p0[j,k].tolist()for k in ids]))
 patch.append(dict(axis=i,exact_existing_native_actor=W[i]['native_object'],original_full_stored_key_payload_sha256=hd(a),candidate_full_stored_key_payload_sha256=hd(p0),actual_preserved_original_young_key_count=int(np.sum(d<=338)),actual_source_stored_key_count=len(d),eligible_ring_ids=elig,exact_readable_source_patch_rows=rows))
plan=dict(scope='Exact source-derived upper cambial support and unoccupied proximal fork candidate. Actual source patch only, all current native owner paths/young growth/roots and direct child attachment brackets retained. Actual organ-free parent support ramps from338 to425; crowded unoccupied Jac proximal path opens401–425 and paired necks mature425–451; other shaft neck diameter ramps380–451; Silk crowded already moderately tapered axis376 retained; all integer source/collision/optical gates must pass before native author. No scene save or physical allometry certification.',source_master_sha256=M,source_author_sha256=A,source_exact_ring_archive_sha256=R,source_exact_owner_transform_archive_sha256=T,source_exact_gate_census_sha256=p['G'],source_exact_native_topology_sha256=p['Q'],source_geometry_kernel_sha256=pins['upper_cambial_staggered_growth_kernel_v4.py'],source_collision_kernel_sha256=pins['native_changed_triangle_collision_kernel.py'],species=au['species'],actual_reference_source_frame=date,actual_candidate_changed_axis_count=sum(bool(q['exact_readable_source_patch_rows'])for q in patch),actual_original_all_source_key_count=sum(len(x[0])for x in arrays.values()),actual_enforced_ramp_start_frame=338,actual_parent_support_ramp_full_frame=425,actual_jac_unoccupied_path_opening_ramp_frames=[401,425],actual_jac_paired_radius_ramp_frames=[425,451],actual_shaft_radius_ramp_frames=[380,451],actual_silk_axis376_preserved_exact=True,actual_first_eligible_changed_stored_source_date=common_dates[0],actual_mature_ramp_full_frame=451,actual_original_source_dates1_through338_whole_geometry_byte_equal=True,actual_patch_axes=patch)
pb=canon(plan);plan_hash=hashlib.sha256(pb).hexdigest()
if mode=='plan':
 sys.stdout.buffer.write(pb);raise SystemExit(0)
if mode=='witness':
 print(json.dumps(dict(scope='Actual pure candidate patch generation summary only. All-age geometry and collision gates pending.',species=au['species'],candidate_patch_sha256=plan_hash,candidate_patch_bytes=len(pb),source_master_sha256=M,source_author_sha256=A,source_exact_gate_census_sha256=p['G'],source_exact_native_topology_sha256=p['Q'],actual_eligible_source_dates=common_dates,actual_candidate_changed_axis_count=plan['actual_candidate_changed_axis_count'],actual_original_all_source_key_count=plan['actual_original_all_source_key_count'],actual_patch_axis_rows=[dict(axis=q['axis'],changed_stored_keys=len(q['exact_readable_source_patch_rows']),candidate_full_stored_key_payload_sha256=q['candidate_full_stored_key_payload_sha256'],reference_source_key_sha256=hd(targets[q['axis']][int(np.flatnonzero(arrays[q['axis']][0]==date)[0])]))for q in patch]),ensure_ascii=False,separators=(',',':')));raise SystemExit(0)
if mode=='chunk':assert sha(plan_path)==plan_sha==plan_hash and plan_path.read_bytes()==pb
# Full integer verification chunk. Independent plan recomputation ensures
# no changed key or altered source slips into a later collision check.
def shell(pts,parent):
 x=parent.reshape(-1,3);n,k=parent.shape[:2];return np.maximum(*[dist(pts,x[idx])for idx in topidx[(n,k)]])
def area_ratio(old,new):
 shape=old.shape[:2];x=old.reshape(-1,3);y=new.reshape(-1,3);changed=np.any(x!=y,axis=1);v=1.
 for idx in topidx[shape]:
  ids=idx[np.any(changed[idx],axis=1)]
  if not len(ids):continue
  a=x[ids];b=y[ids];A=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);B=np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)
  assert np.min(A)>1.e-18 and np.isfinite(B).all();v=min(v,float(np.min(B/A)))
 return v
organ_stations=collections.defaultdict(list)
for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
 for w in au[key]:
  # Every direct trunk organ is hidden from f338. No original direct
  # upper-primary visible organs exist. All other true source seats
  # are checked as anchors even when their organs are inactive.
  if w['axis'] in target_axes:continue
  organ_stations[w['axis']].append(float(w['station']))
proof=[];fail=[];max_move=max_centre=0.;min_area=1.;allcontacts=concealed=axischecks=anchorchecks=0
for f in range(start,end+1):
 before={};after={};own={}
 for i,(d,v) in arrays.items():
  s,l=owner(i,f);own[i]=(s,l)
  assert s>=0.
  if s==0:continue
  aa=sample(d,v,f)*s+l;before[i]=aa
  bb=sample(d,targets[i],f)*s+l if i in targets else aa
  after[i]=bb
 assert set(target_axes)<=set(before)
 oc,orr=G['metrics'](before[0]);nc,nrr=G['metrics'](after[0]);assert np.array_equal(before[0][:7],after[0][:7])and np.array_equal(before[0][-1],after[0][-1])
 ce=float(np.max(np.linalg.norm(nc-oc,axis=1)));max_centre=max(max_centre,ce);assert ce<3.e-7
 ar=area_ratio(before[0],after[0]);min_area=min(min_area,ar)
 if ar<.75:fail.append(dict(frame=f,axis=0,reason='touched parent trunk triangle area floor',ratio=ar))
 mv=float(np.max(np.linalg.norm(after[0]-before[0],axis=2)));max_move=max(max_move,mv)
 for i in prim:
  b=before[i];n=after[i];L=min(scope_shape(n,i))+len(scope_shape(n,i))
  assert np.array_equal(b[0],n[0])and np.array_equal(b[L:],n[L:])
  p1=float(np.linalg.norm(G['at'](oc,W[i]['parent_station'])-G['at'](nc,W[i]['parent_station'])));assert p1<3.e-7
  # Every true child bracket on the changed primary is exactly the
  # same shape, not merely a radius margin.
  for w in W:
   if w['parent']==i:
    q=int(w['parent_station']*(len(b)-1));assert np.array_equal(b[q:q+2],n[q:q+2])
  first0=shell(b[0],before[0]);first1=shell(n[0],after[0]);v0=shell(b[1],before[0]);v1=shell(n[1],after[0]);v2=shell(n[2],after[0]);old2=shell(b[2],before[0])
  if f<451:
   ok=float(first1.max()-first0.max())<=1.e-4 and np.sum(v1>0.)>=max(0,np.sum(v0>0.)-4) and not np.any((old2>1.e-4)&(v2<=-1.e-4))
  else:ok=float(first1.max())<=.00015 and np.sum(v1>0.)>=7 and np.all(v2>0.)
  if not ok:fail.append(dict(frame=f,axis=i,reason='actual native parent-shell cap or first emerging shaft',old_cap_clearance_m=float(first0.max()),new_cap_clearance_m=float(first1.max()),old_first_ring_outside=int(np.sum(v0>0.)),new_first_ring_outside=int(np.sum(v1>0.)),new_second_ring_outside=int(np.sum(v2>0.))))
  ar=area_ratio(b,n);min_area=min(min_area,ar)
  if ar<.75:fail.append(dict(frame=f,axis=i,reason='touched source primary triangle area floor',ratio=ar))
  mv=float(np.max(np.linalg.norm(n-b,axis=2)));max_move=max(max_move,mv)
 # Existing organic root support remains exact because both original
 # root-parent ring bracket zero and one and all real root toes exact.
 for i in range(1,7):assert W[i]['parent_station']<1/12 and np.array_equal(before[i],after[i])
 changed={i:np.any(before[i]!=after[i],axis=2)for i in target_axes};active=[i for i,m in changed.items()if m.any()]
 # All true source organ anchors from all other axes. AABB prefilter,
 # then actual closed-shell source vs candidate tests for any anchor
 # swallowed by new upper wood. Not entire leaf blade collision proof.
 centres={i:after[i].mean(1)for i in organ_stations if i in after}
 anchor=np.asarray([G['at'](centres[i],s)for i,ss in organ_stations.items()if i in centres for s in ss],dtype='f8')
 for i in active:
  n=after[i];b=before[i];q=anchor[np.all((anchor>=n.reshape(-1,3).min(0)-1.e-7)&(anchor<=n.reshape(-1,3).max(0)+1.e-7),axis=1)]
  if len(q):
   z0=shell(q,b);z1=shell(q,n);newinside=int(np.sum((z0>1.e-4)&(z1< -1.e-4)));anchorchecks+=len(q)
   if newinside:fail.append(dict(frame=f,axis=i,reason='existing other-authored source organ station swallowed',new_anchor_count=newinside))
 # Compare actual changed triangle pairs on all current existing native
 # wood using both proven polygon fan triangulations.
 ids=list(after);lo=np.asarray([after[i].reshape(-1,3).min(0)for i in ids]);hi=np.asarray([after[i].reshape(-1,3).max(0)for i in ids]);seen=0;newcontacts=zero=0
 for fan in (0,1):
  cache={}
  def mesh(i):
   if i not in cache:
    b=before[i];n=after[i];cache[i]=K['Mesh'](b,n,topidx[n.shape[:2]][fan],changed.get(i,np.zeros(n.shape[:2],dtype=bool)))
   return cache[i]
  pairs=set()
  for i in active:
   a0=mesh(i);bd=a0.changed_bound
   if bd is None:continue
   js=np.flatnonzero(np.all((lo<=bd[1]+2.e-7)&(hi>=bd[0]-2.e-7),axis=1))
   for j in js:pairs.add(tuple(sorted([i,ids[int(j)]])))
  for i,j in sorted(pairs):
   X=mesh(i);Y=mesh(j);r,n=K['new_pairs'](X,Y,same=i==j,exclude_proximal_below=after[j].shape[1]if i==0 and j in prim else None)
   seen+=1;newcontacts+=n
   if not len(r):continue
   if i in prim and j in prim:
    pp=[K['contact_points'](X.tri[ii],Y.tri[jj])for ii,jj in r]
    nz=[v for v in pp if len(v)];s0=shell(np.concatenate(nz),after[0])if nz else np.empty(0);k0=0
    for it,q in zip(r,pp):
     n0=len(q);inside=n0>0 and np.max(s0[k0:k0+n0])<-.0002;k0+=n0
     if inside:zero+=1
     else:fail.append(dict(frame=f,axis_pair=[i,j],fan=fan,triangle_pair=it.tolist(),reason='new uncovered possible sibling wood triangle contact'))
   else:
    for it in r:fail.append(dict(frame=f,axis_pair=[i,j],fan=fan,triangle_pair=it.tolist(),reason='new uncovered possible other or self wood triangle contact'))
 proof.append(dict(frame=f,actual_existing_nonzero_owner_wood_axes=len(after),changed_axes=len(active),two_fan_changed_region_pairs=seen,new_touched_possible_triangle_pairs=newcontacts,new_concealed_parent_union_pairs=zero))
 axischecks+=seen;allcontacts+=newcontacts;concealed+=zero
# Keep a compact positive/negative exact receipt with source date/failure
# detail. Never release a native patch merely from focal appearance.
out=dict(scope='Actual exact-source pure integer chunk: candidate recomputed from preserved native archive and actual owner trajectories, old/target topology, root and attachment source, cap/area and entire existing nonzero wood collision changes under both native face fans. Conservative contact tolerance, original pre-existing intersections not claimed resolved. All original leaf/blade surface intersections and subframes not certified. No native source or optics.',source_master_sha256=M,source_author_sha256=A,source_plan_sha256=plan_hash,source_topology_sha256=p['Q'],source_gate_sha256=p['G'],actual_source_integer_range=[start,end],actual_source_integer_frames=len(proof),actual_parent_and_root_and_real_owner_brackets_verified=True,actual_changed_region_axis_pair_fan_checks=axischecks,actual_new_touched_possible_native_triangle_pairs=allcontacts,actual_new_concealed_intentional_parent_union_triangle_pairs=concealed,actual_old_other_organ_anchor_checks=anchorchecks,actual_maximum_trunk_centerline_residual_m=max_centre,actual_maximum_source_vertex_move_m=max_move,actual_minimum_affected_native_triangle_area_ratio=min_area,actual_failure_count=len(fail),actual_failure_rows=fail,actual_source_integer_witnesses=proof,actual_all_integer_source_checks_passed=not fail)
assert sha(master)==M and sha(ap)==A and sha(npz)==R and sha(tp)==T
if mode=='chunk':assert sha(plan_path)==plan_sha
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
