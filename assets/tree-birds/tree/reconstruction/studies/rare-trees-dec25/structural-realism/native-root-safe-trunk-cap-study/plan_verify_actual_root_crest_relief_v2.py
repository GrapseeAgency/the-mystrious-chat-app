"""Additive exact pure root crest + already verified root-foot source plan.
Only true existing root upper Z rings3–8. Preserve first three rings,
lower arc, XY, distal rings, actual terrain, old organ owners and roots.
Actual full-age surface checks separate bounded chunks, no native run.
"""
from pathlib import Path
import ast,hashlib,json,math,sys,collections,resource
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
assert len(sys.argv)>=4
base=Path(sys.argv[1]);slug=sys.argv[2];mode=sys.argv[3]
assert slug in ('jac','silk')and mode in ('plan','witness','chunk','focal','landmarks')
if mode in ('plan','witness','focal','landmarks'):assert len(sys.argv)==4
else:
 assert len(sys.argv)==8
 plan_path=Path(sys.argv[4]);plan_pin=sys.argv[5];start,end=map(int,sys.argv[6:8])
 assert (start,end)in ((221,283),(284,346),(347,409),(410,472),(473,535),(536,598),(599,661),(662,724),(725,787),(788,840))
src=base/'structural-realism/persian-v42-trunk-foot-cap-source-study/conservative_trunk_foot_cap_source_bulk_candidate.py'
folder=base/'structural-realism/native-root-safe-trunk-cap-study'
focal_src=folder/'actual_root_crest_relief_focal_candidate.py'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def canonical(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
assert sha(src)=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
assert sha(focal_src)=='b43028c0bd87759626a0ea87ff7823e6dac46e0c18eb40a1b49d51cd18b7f897'
txt=src.read_text();sep='\nwith np.load(npz,allow_pickle=False)as z:';assert txt.count(sep)==1
# Prior exact actual source parser supplies soil weights and physical
# root geometry and independently verified original native body arrays.
argv=sys.argv[:];sys.argv=[str(src),str(base),slug]
P={};exec(compile(txt.split(sep)[0],src.name,'exec'),P);sys.argv=argv
M,A,W,npz=P['M'],P['A'],P['W'],P['npz'];auth=P['G']['auth'];roots=P['roots'];weights=P['weights']
assert roots==list(range(1,7))and len(weights)==840
sample=P['sample'];soil_at=P['soil_at_points'];shell=P['signed_shell_robust'];F=P['rfaces']
N={'np':np,'math':math}
parts=[q for q in ast.parse(focal_src.read_text()).body if isinstance(q,ast.FunctionDef)and q.name in ('smooth','candidate_root_crest','area_floor')]
assert len(parts)==3;exec(compile(ast.Module(body=parts,type_ignores=[]),focal_src.name,'exec'),N)
candidate=N['candidate_root_crest'];smooth=N['smooth'];area=N['area_floor']
pre='jacaranda-v33'if slug=='jac'else'persian-v42';date=474 if slug=='jac'else 738
foot=folder/(pre+'-root-safe-trunk-cap-readable-patch.json')
focal=folder/'actual-root-crest-relief-focal-attempt1'/(slug+'-root-crest-relief-focal.json')
pins={'jac':('4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','24788899bf6a483c476ac22b75d58f5acbc40b8848f390545a421c033c155ab0'),'silk':('36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666','c8d4ff9e0cfcf6cbd388c88487594f7694de3a422cc207ff881a2bf7219c9853')}
assert [sha(foot),sha(focal)]==list(pins[slug])
pt=json.loads(foot.read_text());ff=json.loads(focal.read_text());assert pt['source_master_sha256']==ff['source_master_sha256']==M and pt['source_author_sha256']==ff['source_author_sha256']==A
selected=[q['root_axis']for q in ff['actual_reference_root_candidate_rows']if q['actual_changed_ring_ids']];assert selected==([1,2,4,5,6]if slug=='jac'else[1,3])
assert ff['actual_source_frame']==date and ff['all_focal_root_caps_lower_and_distal_preserved']
study=base/'structural-realism/native-upper-cambium-source-study'
kp=study/'native_changed_triangle_collision_kernel.py';top=study/(pre+'-actual-all-wood-topology.json')
assert sha(kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'
assert sha(top)==('7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7'if slug=='jac'else'9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b')
K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K);t=json.loads(top.read_text());assert t['source_master_sha256']==M and t['source_author_sha256']==A
with np.load(npz,allow_pickle=False)as z:
 arrays={i:(z['axis_%04d_dates'%i],z['axis_%04d_rings'%i])for i in range(len(W))}
ds,oldtr=arrays[0];tr=oldtr.copy()
assert h(oldtr[:,0])==pt['actual_original_native_first_ring_payload_sha256']
for row in pt['actual_source_patch_rows']:
 j=row['source_stored_native_key_index'];assert int(ds[j])==row['source_stored_frame']and h(tr[j,0])==row['exact_original_native_first_ring_float32_sha256'];tr[j,0,:,2]=np.array(row['actual_target_new_Z_m'],dtype='f4');assert h(tr[j,0])==row['exact_target_native_first_ring_float32_sha256']
assert h(tr[:,0])==pt['actual_target_native_first_ring_payload_sha256']and np.array_equal(tr[:,1:],oldtr[:,1:])
targets={i:arrays[i][1].copy()for i in roots};source_masks={};rows=[]
for i in roots:
 d,a=arrays[i];assert np.array_equal(d,ds)and a.shape[1:]==(13,11,3)
 z=a[d>=220,:,:,2].astype('f8');rel=z-z.mean(2)[:,:,None]
 mask=np.all(rel>0.,axis=0);assert np.array_equal(mask[3:9],np.any(rel>0.,axis=0)[3:9])
 source_masks[i]=mask;out=targets[i];changed=[]
 for j,f in enumerate(d):
  f=int(f)
  if i not in selected or f<=220:continue
  x=a[j];w=smooth((f-220.)/(451.-220.));_,upper=soil_at(x.reshape(-1,3).astype('f8'),weights[f-1])
  b,delta=candidate(x,upper,w);assert np.array_equal(b[:,:,2][~mask],x[:,:,2][~mask])
  out[j]=b
  if not np.array_equal(b,x):
   ids=[r for r in range(3,9)if not np.array_equal(b[r],x[r])]
   changed.append(dict(source_stored_native_key_index=j,source_stored_frame=f,old_native_full_key_sha256=h(x),target_native_full_key_sha256=h(b),actual_changed_ring_ids=ids,exact_target_Z_m=[b[r,:,2].tolist()for r in ids]))
 j=int(np.flatnonzero(d==date)[0]);q=next(x for x in ff['actual_reference_root_candidate_rows']if x['root_axis']==i)
 assert h(a[j])==q['actual_old_root_key_sha256']and h(out[j])==q['actual_candidate_root_key_sha256'],(i,h(out[j]),q['actual_candidate_root_key_sha256'])
 assert np.array_equal(out[d<=220],a[d<=220])and np.array_equal(out[:,:3],a[:,:3])and np.array_equal(out[:,9:],a[:,9:])and np.array_equal(out[:,:,:,:2],a[:,:,:,:2])and np.array_equal(out[:,:, :,2][:,~mask],a[:,:,:,2][:,~mask])
 rows.append(dict(axis=i,exact_existing_native_actor=W[i]['native_object'],actual_original_root_stored_payload_sha256=h(a),actual_target_root_stored_payload_sha256=h(out),actual_all_original_pre220_root_keys_and_unchanged_ring_ids_exact=True,exact_stable_original_upper_sector_mask=mask.tolist(),actual_root_source_key_count=len(d),actual_changed_root_keys=changed))
plan=dict(scope='Exact source root crest candidate with separately validated trunk-foot cap patch. Existing root caps and lower arc, XY and distal root key geometry kept. Gradual root crest from220 to451, original pre220 keys intact. No new arms, ground edits, native save or visual claim.',source_master_sha256=M,source_author_sha256=A,source_exact_original_ring_archive_sha256=sha(npz),source_exact_foot_cap_patch_sha256=sha(foot),source_exact_focal_crest_proof_sha256=sha(focal),source_exact_root_crest_kernel_sha256=sha(focal_src),source_actual_native_wood_topology_sha256=sha(top),source_collision_kernel_sha256=sha(kp),species=auth['species'],actual_root_axes=roots,actual_selected_root_axes=selected,actual_source_reference_frame=date,actual_gradient_start_and_mature_frames=[220,451],actual_original_foot_cap_payload_sha256=h(oldtr[:,0]),actual_separate_corrected_foot_cap_payload_sha256=h(tr[:,0]),actual_root_source_patch_axes=rows)
pb=canonical(plan);plan_hash=hashlib.sha256(pb).hexdigest()
if mode=='plan':sys.stdout.buffer.write(pb);raise SystemExit(0)
if mode=='witness':
 print(json.dumps(dict(source_plan_sha256=plan_hash,source_plan_bytes=len(pb),actual_selected_root_axes=selected,actual_root_changed_keys=[[x['axis'],len(x['actual_changed_root_keys'])]for x in rows],actual_focal_candidate_payloads_exact=True,all_native_source_lower_arc_and_pre220_bytes_exact=True),separators=(',',':')));raise SystemExit(0)
if mode=='focal':start=end=date
elif mode=='landmarks':start,end=221,840
else:assert sha(plan_path)==plan_pin==plan_hash and plan_path.read_bytes()==pb
# Exact original owner transforms for unrelated nearby old wood and organ
# anchors. Root and trunk remain identity at every source date.
root=base/'structural-realism'
tp=root/('jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz'if slug=='jac'else'persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz')
T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'if slug=='jac'else'8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'
assert sha(tp)==T and auth['supported_juvenile_emergence_revision']['exact_transform_archive_sha256']==T
with np.load(tp,allow_pickle=False)as z:
 transforms={i:(z['axis_%04d_dates'%i],z['axis_%04d_uniform_scale'%i],z['axis_%04d_location'%i])for i in range(len(W))if 'axis_%04d_dates'%i in z.files}
assert len(transforms)==len(W)-7 and not set(range(7))&set(transforms)
topidx={};ct=collections.Counter();toprows=[]
for i,(d,a)in arrays.items():
 n,k=a.shape[1:3];key=f'{n}x{k}';fs=K['faces'](n,k);lo=np.asarray([j for f in fs for j in f],dtype='i4');off=np.r_[np.int32(0),np.cumsum([len(f)for f in fs],dtype='i4')].astype('i4')
 q=t['actual_native_topology_shape_groups'][key];assert h(lo)==q['actual_corner_sha256']and h(off)==q['actual_offsets_sha256']and len(fs)==q['face_count'];ct[key]+=1
 toprows.append([i,n,k,h(lo),h(off)])
 if (n,k)not in topidx:topidx[(n,k)]=[K['indices'](n,k,m)for m in (0,1)]
assert hashlib.sha256(json.dumps(toprows,separators=(',',':')).encode()).hexdigest()==t['actual_all_axis_ordered_native_topology_rows_sha256']
def owner(i,f):
 if i not in transforms:return 1.,np.zeros(3)
 d,s,l=transforms[i];return float(np.interp(f,d,s)),np.array([np.interp(f,d,l[:,k])for k in range(3)])
def at(c,u):
 v=u*(len(c)-1);j=min(len(c)-2,int(v));return c[j]*(1-v+j)+c[j+1]*(v-j)
def shellminmax(x,parent):
 a=shell(x,parent,0);b=shell(x,parent,1);return np.minimum(a,b),np.maximum(a,b)
organ_stations=collections.defaultdict(list)
for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'):
 for w in auth[key]:assert w['axis']not in roots;organ_stations[w['axis']].append(float(w['station']))
fails=[];proof=[];minar=1.;maxshift=maxdaily=0.;totalpairs=anchorschecked=concealed=parentcontact=0
source_frames=[221,245,338,401,451,840]if mode=='landmarks'else list(range(start,end+1))
for f in source_frames:
 w=weights[f-1];base_tr=sample(ds,tr,f)
 before={};after={}
 for i,(d,a) in arrays.items():
  s,l=owner(i,f);assert s>=0.
  if s==0:continue
  p=sample(d,a,f)*s+l
  if i==0:p=base_tr
  before[i]=p
  after[i]=sample(d,targets[i],f)*s+l if i in roots else p
 assert set(range(7))<=set(before)and np.array_equal(before[0],after[0])
 oldvis=newvis=0;actual_root_rings={};changed={}
 for i in roots:
  b=before[i];n=after[i];mask=source_masks[i]
  assert np.array_equal(b[:3],n[:3])and np.array_equal(b[9:],n[9:])and np.array_equal(b[:,:,:2],n[:,:,:2])and np.array_equal(b[:,:,2][~mask],n[:,:,2][~mask])
  assert np.all(n[:,:,2]>=b[:,:,2]-1.e-10)
  x=b.reshape(-1,3);y=n.reshape(-1,3);lower,upper=soil_at(x,w)
  p0,p1=shellminmax(x,base_tr);q0,q1=shellminmax(y,base_tr)
  oldext=(p0>.0001)&(x[:,2]-upper>.0001);newext=(q0>.0001)&(y[:,2]-upper>.0001)
  assert not np.any(newext[:33]&~oldext[:33])and not np.any(newext[99:]&~oldext[99:])
  if np.any((q1[:11]>.0001)&(y[:11,2]>upper[:11]+.0001)&~((p1[:11]>.0001)&(x[:11,2]>upper[:11]+.0001))):fails.append(dict(frame=f,axis=i,reason='new above-soil cap exposure'))
  # True original lower underside remains beneath actual soil for each
  # changed source ring. No whole floating root or disjoint toe lift.
  m=np.any(b!=n,axis=2);changed[i]=m
  below=(y[:,2]<lower-.0002).reshape(13,11)
  if not np.all(below[m.any(1)].any(1)):fails.append(dict(frame=f,axis=i,reason='candidate root ring lost real buried underside'))
  ar=area(b,n,F);minar=min(minar,ar)
  if ar<.75:fails.append(dict(frame=f,axis=i,reason='source root affected native triangle area floor',ratio=ar))
  shift=float(np.max(n[:,:,2]-b[:,:,2]));maxshift=max(maxshift,shift)
  if shift>.025001:fails.append(dict(frame=f,axis=i,reason='root crest bound',m=shift))
  d,a=arrays[i];prev=sample(d,targets[i],f-1)-sample(d,a,f-1);now=n-b;maxdaily=max(maxdaily,float(np.max(np.abs(now-prev))))
  oldvis+=int(oldext.sum());newvis+=int(newext.sum())
  inside=p0.reshape(13,11)<=.0001;bound=np.flatnonzero(inside.any(1));last=int(bound.max())if len(bound)else 0
  actual_root_rings[i]=(last,float(x[:,2].max()))
 # All unchanged original organ stations, including direct juvenile trunk
 # leaves, are tested against actual changed root shells if nearby.
 active=[i for i in roots if changed[i].any()]
 if active:
  centres={i:after[i].mean(1)for i in organ_stations if i in after}
  anchor=np.asarray([at(centres[i],s)for i,ss in organ_stations.items()if i in centres for s in ss],dtype='f8')
  for i in active:
   b=before[i];n=after[i];v=n.reshape(-1,3);q=anchor[np.all((anchor>=v.min(0)-1.e-7)&(anchor<=v.max(0)+1.e-7),axis=1)]
   if len(q):
    a0,a1=shellminmax(q,b);c0,c1=shellminmax(q,n);anchorschecked+=len(q)
    count=int(np.sum((a0>1.e-4)&(c1< -1.e-4)))
    if count:fails.append(dict(frame=f,axis=i,reason='existing other native organ station swallowed',count=count))
 ids=list(after);lo=np.asarray([after[i].reshape(-1,3).min(0)for i in ids]);hi=np.asarray([after[i].reshape(-1,3).max(0)for i in ids])
 ncheck=0;nconceal=0;nparent=0
 for fan in (0,1):
  cache={}
  def mesh(i):
   if i not in cache:
    b=before[i];n=after[i];cache[i]=K['Mesh'](b,n,topidx[n.shape[:2]][fan],changed.get(i,np.zeros(n.shape[:2],dtype=bool)))
   return cache[i]
  pairs=set()
  for i in active:
   bd=mesh(i).changed_bound
   if bd is None:continue
   js=np.flatnonzero(np.all((lo<=bd[1]+2.e-7)&(hi>=bd[0]-2.e-7),axis=1))
   for j in js:pairs.add(tuple(sorted((i,ids[int(j)]))))
  for i,j in sorted(pairs):
   A0=mesh(i);B0=mesh(j);rp,n=K['new_pairs'](A0,B0,same=i==j);ncheck+=1
   if not len(rp):continue
   points=[K['contact_points'](A0.tri[ii],B0.tri[jj])for ii,jj in rp]
   pts=[p for p in points if len(p)];allp=np.concatenate(pts)if pts else np.empty((0,3));off=0
   if len(allp):
    sl,su=soil_at(allp,w);_,sk=shellminmax(allp,base_tr)
   else:sl=su=sk=np.empty(0)
   for (ii,jj),q in zip(rp,points):
    z=len(q);inside=z>0 and bool(np.all(sk[off:off+z]<-.0002));buried=z>0 and bool(np.all(q[:,2]<sl[off:off+z]-.0002));off+=z
    # Actual intended root-from-bole collar. No new distal or unrelated
    # penetration: only the original root contact interval + one real
    # immediately adjacent ring, and its true local above-soil shoulder.
    if i==0 and j in roots and z:
     last,oldtop=actual_root_rings[j]
     if int(np.min(B0.top[jj]//11))<=last+1 and np.max(q[:,2])<=oldtop+.025001:nparent+=1;continue
    if buried or inside:nconceal+=1;continue
    fails.append(dict(frame=f,axis_pair=[i,j],fan=fan,triangle_pair=[int(ii),int(jj)],reason='new possible exposed unrelated wood contact'))
 proof.append(dict(frame=f,actual_old_root_exterior_above_soil_vertices=oldvis,actual_candidate_root_exterior_above_soil_vertices=newvis,actual_changed_root_axes=len(active),actual_changed_region_pair_fan_checks=ncheck,actual_concealed_contact_pairs=nconceal,actual_intended_attached_parent_collar_pairs=nparent))
 totalpairs+=ncheck;concealed+=nconceal;parentcontact+=nparent
out=dict(scope='Actual pure root crest and physical parent/soil support proof on exact source integer chunk. Root foot cap and lower/distal toes preserved. Old root joints remain connected; intentional attached local parent contact counted, unrelated new exterior triangle contacts are failures. All source organ stations audited, not whole organ-blade surfaces or subframes. Native optical acceptance separate.',source_master_sha256=M,source_author_sha256=A,source_root_plan_sha256=plan_hash,actual_source_integer_range=None if mode=='landmarks'else[start,end],actual_reference_landmark_source_dates=source_frames if mode=='landmarks'else[],actual_source_integer_frames=len(proof),actual_original_first_three_lower_XY_distal_root_and_source_terrain_unchanged=True,actual_maximum_root_vertex_z_relief_m=maxshift,actual_maximum_per_integer_relief_change_m=maxdaily,actual_minimum_changed_root_triangle_area_ratio=minar,actual_other_native_owner_station_checks=anchorschecked,actual_changed_region_pair_fan_checks=totalpairs,actual_concealed_contact_pairs=concealed,actual_intended_local_parent_collar_contact_pairs=parentcontact,actual_failure_count=len(fails),actual_failure_rows=fails,actual_source_integer_witnesses=proof,actual_all_integer_root_crest_source_checks_passed=not fails)
if mode=='chunk':assert sha(plan_path)==plan_pin
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
