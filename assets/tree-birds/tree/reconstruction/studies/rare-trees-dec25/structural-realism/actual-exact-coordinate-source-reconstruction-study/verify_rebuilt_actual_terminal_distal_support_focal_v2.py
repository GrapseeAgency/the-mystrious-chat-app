"""Independent source-only V2 nested terminal wood focal contact check.
Reconstruct all existing selected native shape-key patch rows, all
other actual source wood axes, both native closed-shell polygon fan
choices and actual prior other-organ material stations. No native
source edit, full-age approval or whole organ surface claim. The
candidate terminal woody rings must not introduce a new self, parent,
sibling or unrelated wood possible triangle contact.
"""
from pathlib import Path
import json,hashlib,sys,collections,ast,math
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';here=root/'actual-mature-organ-wood-seat-study';up=root/'native-upper-cambium-source-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
plan=Path(__file__).resolve().parent/('actual-rebuilt-'+slug+'-distal-old-plan-v2.json')
assert sha(plan)=={'jac':'748e0523cec456fd44ae3fba0f02a07d21e0239f6c9f90af61c8ddc0313ebf0b','silk':'b9ff3483d254fea0ce0b39bfccb9327494fb90922d06d16aec3c19cc2376e464'}[slug]
q=read(plan);author=base/('cerrado-jacaranda-study/v3-structural-native-author-attempt1/cerrado-jacaranda-native-v3-living-junctions.author.json'if slug=='jac'else'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json')
archive=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
top=up/('jacaranda-v33-actual-all-wood-topology.json'if slug=='jac'else'persian-v42-actual-all-wood-topology.json')
assert sha(author)==('965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'if slug=='jac'else'0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')and sha(archive)==q['source_exact_original_ring_archive_sha256']and sha(top)==q['source_exact_native_topology_sha256']
au=read(author);W=au['stable_axis_history'];T=read(top);assert q['source_master_sha256']==T['source_master_sha256']
ker=up/'native_changed_triangle_collision_kernel.py';assert sha(ker)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(ker.read_bytes(),ker.name,'exec'),K)
# Broad phase only is the exact archived differential + actual full
# original receipt byte-equivalent accelerator; old SAT/contact logic.
acc=root/'actual-source-proof-exact-acceleration/exact_source_proof_acceleration_v1.py';assert sha(acc)=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77';E={};exec(compile(acc.read_bytes(),acc.name,'exec'),E);E['install'](K)
audit=root/'persian-v42-bare-union-source-audit/actual_bare_primary_union_shell_audit.py';sh=root/'persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py'
assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'and sha(sh)=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
ns={'np':np,'math':math}
for path,names in [(audit,{'sample'}),(sh,{'closed_triangles','signed_shell_robust'})]:
 fn=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in fn}==names;exec(compile(ast.Module(body=fn,type_ignores=[]),path.name,'exec'),ns)
sample=ns['sample'];dist=ns['signed_shell_robust']
def shell(x,r):
 ns['rfaces']=K['faces'](*r.shape[:2]);a=dist(x,r,0);b=dist(x,r,1);return np.minimum(a,b),np.maximum(a,b)
owner=root/('jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz'if slug=='jac'else'persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz')
assert sha(owner)==('92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'if slug=='jac'else'8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486')
with np.load(archive,allow_pickle=False)as z,np.load(owner,allow_pickle=False)as t:
 arrays={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in range(len(W))}
 own={i:(t['axis_%04d_dates'%i],t['axis_%04d_uniform_scale'%i],t['axis_%04d_location'%i])for i in range(7,len(W))}
targets={};ch=collections.Counter(w['parent']for w in W)
for row in q['actual_local_source_candidate_axis_rows']:
 i=row['axis'];assert i>=7 and not ch[i];d,a=arrays[i];b=a.copy();assert hd(a)==row['actual_original_full_key_payload_sha256']
 for p in row['actual_native_patch_rows']:
  j=p['source_stored_native_key_index'];assert d[j]==p['source_frame']and hd(a[j])==p['actual_original_full_key_sha256']
  b[j,-2:]=np.asarray(p['actual_target_last_two_rings_float32_xyz_m'],dtype='f4');assert hd(b[j])==p['actual_candidate_full_key_sha256']
 assert hd(b)==row['actual_candidate_full_key_payload_sha256']and np.array_equal(a[:,:-2],b[:,:-2])
 targets[i]=b
topidx={}
for d,a in arrays.values():
 n,k=a.shape[1:3]
 if (n,k)in topidx:continue
 f=K['faces'](n,k);l=np.asarray([j for row in f for j in row],dtype='i4');o=np.r_[np.int32(0),np.cumsum([len(row)for row in f],dtype='i4')].astype('i4')
 t=T['actual_native_topology_shape_groups'][f'{n}x{k}'];assert hd(l)==t['actual_corner_sha256']and hd(o)==t['actual_offsets_sha256']
 topidx[(n,k)]=[K['indices'](n,k,m)for m in(0,1)]
def at(c,u):
 n=u*(len(c)-1);j=min(len(c)-2,int(n));return c[j]*(1-n+j)+c[j+1]*(n-j)
sta=collections.defaultdict(list)
for kind in('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
 for w in au[kind]:sta[w['axis']].append(float(w['station']))
# All 3 actual later representative dates? The common f738 dry/rest
# and species bloom date f474/f534 are enough for this FOCAL check,
# never claimed equivalent to complete all-age proof.
dates=[474,738]if slug=='jac'else[534,738]
reports=[];fail=[]
for f in dates:
 old={};new={};changed={}
 for i,(d,v)in arrays.items():
  if i in own:
   a,b,c=own[i];g=float(np.interp(f,a,b));off=np.array([np.interp(f,a,c[:,j])for j in range(3)]);assert g==1. and np.array_equal(off,np.zeros(3))
  a=sample(d,v,f);b=sample(d,targets[i],f)if i in targets else a;old[i]=a;new[i]=b
  if i in targets:
   m=np.any(a!=b,axis=2);assert np.array_equal(a[:-2],b[:-2])and np.max(np.abs(a.mean(1)-b.mean(1)))<3.e-7
   if m.any():changed[i]=m
 ids=list(new);lo=np.asarray([new[i].reshape(-1,3).min(0)for i in ids]);hi=np.asarray([new[i].reshape(-1,3).max(0)for i in ids])
 centres={i:new[i].mean(1)for i in sta};allorg={i:np.asarray([at(centres[i],u)for u in ss])for i,ss in sta.items()};orgchecks=0;pairchecks=0;npossible=0
 for i in changed:
  b=old[i];n=new[i];m=changed[i];bound=n.reshape(-1,3)
  # Actual unrelated organ centerline stations, even inactive, checked
  # near the changed mesh; direct organs retain own exact material
  # centerline station within float32 error, not counted as unrelated.
  near=[]
  for j,x in allorg.items():
   if j==i:continue
   k=x[np.all((x>=bound.min(0)-2.e-7)&(x<=bound.max(0)+2.e-7),axis=1)]
   if len(k):near.extend(k)
  if near:
   a0,a1=shell(np.asarray(near),b);c0,c1=shell(np.asarray(near),n);orgchecks+=len(near)
   if np.any((a0>.0001)&(c1<-.0001)):fail.append(dict(frame=f,axis=i,reason='new unrelated existing source organ station swallowed',count=int(np.sum((a0>.0001)&(c1<-.0001)))))
 for fan in(0,1):
  cache={}
  def mesh(i):
   if i not in cache:
    x=old[i];y=new[i];cache[i]=K['Mesh'](x,y,topidx[y.shape[:2]][fan],changed.get(i,np.zeros(y.shape[:2],dtype=bool)))
   return cache[i]
  pairs=set()
  for i in changed:
   b=mesh(i).changed_bound
   if b is not None:
    for j in np.flatnonzero(np.all((lo<=b[1]+2.e-7)&(hi>=b[0]-2.e-7),axis=1)):pairs.add(tuple(sorted((i,ids[int(j)]))))
  for i,j in sorted(pairs):
   A=mesh(i);B=mesh(j);r,n=K['new_pairs'](A,B,same=i==j);pairchecks+=1;npossible+=n
   for pair in r:fail.append(dict(frame=f,fan=fan,axis_pair=[i,j],actual_native_triangle_pair=pair.tolist(),reason='new possible terminal self or other existing wood contact'))
 reports.append(dict(frame=f,actual_source_old_new_wood_axis_count=len(old),actual_changed_terminal_axes=len(changed),actual_dual_fan_changed_region_axis_pair_checks=pairchecks,actual_touched_possible_existing_or_new_triangle_pairs=npossible,actual_other_source_organ_station_checks=orgchecks))
out=dict(scope='Actual exact source distal wood candidate focal mature flowering/late-rest pose contacts from all stock-verified native woody arrays and actual organ material stations. No source write, native author, full all-age contact or complete donor-blade proof. Any new possible triangle contact is held, not treated as solved.',source_master_sha256=q['source_master_sha256'],source_author_sha256=q['source_author_sha256'],actual_source_candidate_plan_sha256=sha(plan),exact_native_topology_sha256=sha(top),actual_focal_source_pose_rows=reports,actual_failure_rows=fail,actual_failure_count=len(fail),actual_focal_contacts_passed=not fail,actual_reconstructed_prior_actor_identity_sha256=sha(author),actual_original_historical_candidate_plan_exact_recovery_not_claimed=True)
print(json.dumps(out,ensure_ascii=False,indent=2))
