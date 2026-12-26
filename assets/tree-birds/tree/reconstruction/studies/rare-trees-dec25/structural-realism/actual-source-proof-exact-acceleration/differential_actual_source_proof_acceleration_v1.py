"""Short independent actual archived-geometry differential for exact
proof acceleration. Check original vs accelerated AABB/SAT ordered
pair arrays, every actual source station vector and root signed-shell
point values at representative actual source poses. Not the full
guarded all-age byte-replay; root must approve that separately.
"""
from pathlib import Path
import hashlib,json,sys,math,ast,time,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';up=root/'native-upper-cambium-source-study';low=root/'native-root-safe-trunk-cap-study';here=root/'actual-source-proof-exact-acceleration'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def timed(f,*a,**k):
 t=time.process_time();x=f(*a,**k);return x,time.process_time()-t
pin={'jac':dict(A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b',pre='jacaranda-v33',Apath='cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.author.json',archive='jacaranda-v3-offline-precompute-attempt1',owner='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz',up='e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938',foot='4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c',crest='e02234e087a05964a55f2719177df4ed0cb17fac7f226b376dcdcd6a349ebe12',top='7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7',date=474),
'silk':dict(A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',T='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486',pre='persian-v42',Apath='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json',archive='persian-v4-offline-precompute-attempt1',owner='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz',up='299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144',foot='36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666',crest='24eeae0c229847292e5eef43884bf573738c32e304f685b6efb76641df5cd1fc',top='9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b',date=738)}[slug]
a=base/pin['Apath'];r=root/'persian-jacaranda-reviewed-v4-v3'/pin['archive']/'corrected-native-ring-arrays.npz';o=root/pin['owner'];upl=up/'stagger-v5-source-plan-and-focal-attempt1'/(slug+'-readable-source-plan.json');foot=low/(pin['pre']+'-root-safe-trunk-cap-readable-patch.json');crest=low/'root-crest-readable-plan-and-focal-attempt1'/(slug+'-readable-root-crest-plan.json');top=up/(pin['pre']+'-actual-all-wood-topology.json')
assert [sha(p)for p in(a,r,o,upl,foot,crest,top)]==[pin[k]for k in('A','R','T','up','foot','crest','top')]
au=read(a);W=au['stable_axis_history'];U=read(upl);F=read(foot);C=read(crest);T=read(top)
kernel=up/'native_changed_triangle_collision_kernel.py';acc=here/'exact_source_proof_acceleration_v1.py';assert sha(kernel)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'and sha(acc)=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77'
K={};exec(compile(kernel.read_bytes(),kernel.name,'exec'),K);oldfn=K['new_pairs'];Z={};exec(compile(acc.read_bytes(),acc.name,'exec'),Z);Z['install'](K);newfn=K['new_pairs']
audit=root/'persian-v42-bare-union-source-audit/actual_bare_primary_union_shell_audit.py';sh=root/'persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py';assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'and sha(sh)=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
ns={'np':np,'math':math,'rfaces':K['faces'](13,11)}
for path,names in [(audit,{'sample'}),(sh,{'signed_shell_robust','closed_triangles'})]:
 z=[x for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in names];assert {x.name for x in z}==names;exec(compile(ast.Module(body=z,type_ignores=[]),path.name,'exec'),ns)
sample=ns['sample'];signed=ns['signed_shell_robust']
def at(c,u):
 v=u*(len(c)-1);j=min(len(c)-2,int(v));return c[j]*(1-v+j)+c[j+1]*(v-j)
def both(x,p):
 a=signed(x,p,0);b=signed(x,p,1);return np.minimum(a,b),np.maximum(a,b)
with np.load(r,allow_pickle=False)as z,np.load(o,allow_pickle=False)as t:
 arrays={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in range(len(W))}
 transforms={i:(t['axis_%04d_dates'%i],t['axis_%04d_uniform_scale'%i],t['axis_%04d_location'%i])for i in range(7,len(W))}
uget={};rt={};topidx={}
for x in U['actual_patch_axes']:
 i=x['axis'];d,a0=arrays[i];y=a0.copy();assert h(a0)==x['original_full_stored_key_payload_sha256']
 for q in x['exact_readable_source_patch_rows']:
  j=q['source_key_index'];assert h(a0[j])==q['actual_old_full_key_sha256']
  for k,v in zip(q['changed_ring_ids'],q['exact_target_float32_xyz_m']):y[j,k]=np.float32(v)
  assert h(y[j])==q['actual_target_full_key_sha256']
 assert h(y)==x['candidate_full_stored_key_payload_sha256'];uget[i]=y
d,tr0=arrays[0];tr=tr0.copy()
for q in F['actual_source_patch_rows']:
 j=q['source_stored_native_key_index'];assert h(tr0[j,0])==q['exact_original_native_first_ring_float32_sha256'];tr[j,0,:,2]=np.float32(q['actual_target_new_Z_m']);assert h(tr[j,0])==q['exact_target_native_first_ring_float32_sha256']
for x in C['actual_root_source_patch_axes']:
 i=x['axis'];d,v=arrays[i];y=v.copy();assert h(v)==x['actual_original_root_stored_payload_sha256']
 for q in x['actual_changed_root_keys']:
  j=q['source_stored_native_key_index'];assert h(v[j])==q['old_native_full_key_sha256']
  for k,b in zip(q['actual_changed_ring_ids'],q['exact_target_Z_m']):y[j,k,:,2]=np.float32(b)
  assert h(y[j])==q['target_native_full_key_sha256']
 assert h(y)==x['actual_target_root_stored_payload_sha256'];rt[i]=y
for d,a0 in arrays.values():
 n,k=a0.shape[1:3]
 if (n,k)in topidx:continue
 fs=K['faces'](n,k);a=np.asarray([j for f in fs for j in f],dtype='i4');b=np.r_[np.int32(0),np.cumsum([len(f)for f in fs],dtype='i4')].astype('i4')
 q=T['actual_native_topology_shape_groups'][f'{n}x{k}'];assert h(a)==q['actual_corner_sha256']and h(b)==q['actual_offsets_sha256']
 topidx[n,k]=[K['indices'](n,k,i)for i in(0,1)]
res=[]
for mode,f in [('upper',401),('upper',pin['date']),('root',pin['date'])]:
 targets=uget if mode=='upper'else rt;before={};after={};changed={}
 for i,(d,v)in arrays.items():
  if i in transforms:
   td,s,l=transforms[i];g=float(np.interp(f,td,s));l0=np.array([np.interp(f,td,l[:,k])for k in range(3)])
  else:g=1.;l0=np.zeros(3)
  if g==0:continue
  a0=sample(d,tr if mode=='root'and i==0 else v,f)*g+l0
  b=sample(d,targets[i],f)*g+l0 if i in targets else a0
  before[i]=a0;after[i]=b;m=np.any(a0!=b,axis=2)
  if m.any():changed[i]=m
 ids=list(after);lo=np.array([after[i].reshape(-1,3).min(0)for i in ids]);hi=np.array([after[i].reshape(-1,3).max(0)for i in ids]);checked=0;nold=nnew=0;old_time=new_time=0.;pairdigest=hashlib.sha256()
 for fan in(0,1):
  cache={}
  def mesh(i):
   if i not in cache:
    a=before[i];b=after[i];cache[i]=K['Mesh'](a,b,topidx[b.shape[:2]][fan],changed.get(i,np.zeros(b.shape[:2],dtype=bool)))
   return cache[i]
  pairs=set()
  for i in changed:
   B=mesh(i).changed_bound
   if B is None:continue
   for j in np.flatnonzero(np.all((lo<=B[1]+2.e-7)&(hi>=B[0]-2.e-7),axis=1)):pairs.add(tuple(sorted((i,ids[int(j)]))))
  for i,j in sorted(pairs):
   A=mesh(i);B=mesh(j);kw=dict(same=i==j,exclude_proximal_below=after[j].shape[1]if mode=='upper'and i==0 and j in uget else None)
   (x,n),dt0=timed(oldfn,A,B,**kw);(y,m),dt1=timed(newfn,A,B,**kw)
   assert n==m and x.dtype==y.dtype and x.shape==y.shape and x.tobytes()==y.tobytes(),(slug,mode,f,fan,i,j)
   pairdigest.update(np.asarray([fan,i,j,n,len(x)],dtype='i4').tobytes());pairdigest.update(x.tobytes());old_time+=dt0;new_time+=dt1;checked+=1;nold+=n;nnew+=len(x)
 sta=collections.defaultdict(list)
 for kind in('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
  for x in au[kind]:
   if mode=='upper'and x['axis']in uget:continue
   sta[x['axis']].append(float(x['station']))
 centres={i:after[i].mean(1)for i in sta if i in after}
 def old_anchors():return np.asarray([at(centres[i],s)for i,ss in sta.items()if i in centres for s in ss],dtype='f8')
 v,ta0=timed(old_anchors);z,ta1=timed(Z['anchors_exact'],centres,sta)
 assert v.shape==z.shape and v.tobytes()==z.tobytes()
 shell_rows=[];to=tn=0.
 if mode=='root':
  for i in range(1,7):
   x=before[i].reshape(-1,3);y=after[i].reshape(-1,3);par=before[0]
   def original():
    p0,p1=both(x,par);q0,q1=both(y,par);return p0,p1,q0,q1
   v0,t0=timed(original);v1,t1=timed(Z['shell_subset_exact'],both,x,y,par)
   assert all(a.dtype==b.dtype and a.tobytes()==b.tobytes()for a,b in zip(v0,v1))
   to+=t0;tn+=t1;shell_rows.append(dict(axis=i,old_and_candidate_root_points=len(x),actual_changed_candidate_points=int(np.sum(np.any(x!=y,axis=1))),four_actual_signed_distance_payloads_sha256=[h(a)for a in v0]))
 res.append(dict(source_frame=f,actual_geometry_scope=mode,actual_both_fan_changed_pair_checks=checked,actual_ordered_pair_and_count_payload_sha256=pairdigest.hexdigest(),actual_possible_candidate_contacts=nold,actual_new_possible_contacts=nnew,actual_shape_and_order_and_count_equal=True,actual_original_and_accelerated_pair_cpu_s=[old_time,new_time],actual_station_count=len(v),actual_station_float64_payload_sha256=h(v),actual_station_exact=True,actual_original_and_accelerated_station_cpu_s=[ta0,ta1],actual_root_shell_subset_rows=shell_rows,actual_original_and_accelerated_root_shell_cpu_s=[to,tn]))
print(json.dumps(dict(scope='Actual source archived geometry differential only, both existing topology fan pair ordering, counts and contact candidates byte-exact; source station order/payload exact; unchanged-root-point signed-distance payload exact. Short CPU times for sampled actual component work are not promised full-slot speedups. Full exact original receipt replay still required.',source_author_sha256=pin['A'],source_ring_archive_sha256=pin['R'],source_owner_archive_sha256=pin['T'],source_original_collision_kernel_sha256=sha(kernel),source_accelerator_sha256=sha(acc),species_slug=slug,actual_component_equivalence_rows=res,actual_all_tested_component_outputs_exact=True),ensure_ascii=False,indent=2))
