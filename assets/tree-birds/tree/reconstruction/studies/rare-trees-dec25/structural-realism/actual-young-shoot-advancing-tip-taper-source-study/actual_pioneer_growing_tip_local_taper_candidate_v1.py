"""Exact actual old native ring / owner transform archive, focal genuine
first-life advancing shoot front. Future material stations are
intentionally collapsed; never enlarge them. Candidate modifies only
the actual physically lengthened front ring at its first source key
(f48), no old centerline/location/clock/owner/organ support or mature
source change. Checks local all actual integer/half interval source dates
and both original face fans; distinct later whole-scene/optical required.
"""
from pathlib import Path
import json,hashlib,sys,numpy as np
P={
 'jac':dict(axis=583,M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',A='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf',author='cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/cerrado-jacaranda-native-v33-opaque-continued-bed-study.author.json',ring='persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz',R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',trans='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz',T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b',stock='cerrado-jacaranda-study/v31-supported-emergence-clean-native-source/independent-stock-v31-emergence-attempt1/native-v31-emergence-reopen.json',S='a9cfa7f7f712b44c8127719d2ee353b9a4eeb562556b42db7081d03335990bde'),
 'silk':dict(axis=451,M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',author='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json',ring='persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz',R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',trans='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz',T='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486',stock='persian-silk-tree/v42-supported-emergence-clean-native-source/independent-stock-v42-emergence-attempt1/native-v42-emergence-reopen.json',S='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def rad(v):
 c=v.mean(-2);r=np.sqrt(np.mean(np.sum((v-c[...,None,:])**2,axis=-1),axis=-1));return c,r
def interp(d,v,t):
 j=int(np.clip(np.searchsorted(d,t,side='right')-1,0,len(d)-2));a=float((t-d[j])/(d[j+1]-d[j]));return v[j].astype('f8')*(1-a)+v[j+1].astype('f8')*a
def main(base,slug):
 q=P[slug];root=base/'structural-realism';a=base/q['author'];npz=root/q['ring'];tz=root/q['trans'];s=base/q['stock']
 assert tuple(sha(z)for z in (a,npz,tz,s))==(q['A'],q['R'],q['T'],q['S'])
 stock=read(s);assert stock['exact_transform_archive_sha256']==q['T']
 assert stock['exact_prior_v3_key_archive_sha256'if slug=='jac'else'exact_prior_v4_key_archive_sha256']==q['R']
 A=read(a);i=q['axis'];w=A['stable_axis_history'][i];assert w['id']==i and w['parent']==0 and w['born']==31
 ar=np.load(npz);tr=np.load(tz);prefix='axis_%04d_'%i
 d=ar[prefix+'dates'];v=ar[prefix+'rings'];td=tr[prefix+'dates'];ss=tr[prefix+'uniform_scale'];loc=tr[prefix+'location'];assert v.shape[1:]==(13,11,3)and d.dtype.kind=='i'and v.dtype==np.float32
 j=int(np.flatnonzero(d==48)[0]);assert d[j-1]==30 and d[j+1]==70
 old=v[j].astype('f8');c,r=rad(old);lengths=np.linalg.norm(np.diff(c,axis=0),axis=1);live=np.flatnonzero(lengths>.001);front=int(live[-1]+1)
 assert front==2 and np.sum(lengths[front:])<.000080 and r[front]<.23*r[front-1] and lengths[front-1]>.010
 sk=float(np.interp(48,td,ss));assert sk>.2
 # Conservative original life source organs includes future hidden
 # ones too. No unchanged source station using edited ring can have
 # first active source date during either affected interpolation leg.
 anchors=[]
 def rec(typ,z,t):
  st=float(z['station']);f=st*12;jj=min(11,int(f));seated=front in (jj,jj+1);anchors.append(dict(kind=typ,actor=z['name'],actual_source_station=st,actual_source_station_interpolation_rings=[jj,jj+1],actual_original_first_source_date=t,source_modified_front_ring_used_by_organ=seated))
  assert not(seated and t<=70)
 for z in A['leaf_anchor_witnesses']:
  if z['axis']==i:rec('leaf',z,int(z['first']))
 for typ,key in [('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
  for z in A[key]:
   if z['axis']==i:rec(typ,z,1)
 for z in A['stable_axis_history']:
  if z['parent']==i:rec('child_wood',dict(station=z['parent_station'],name=z['native_object']),int(z['born']))
 assert len(anchors)==6 and all(not r0['source_modified_front_ring_used_by_organ']for r0 in anchors)
 ker=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';ac=root/'actual-source-proof-exact-acceleration/exact_source_proof_acceleration_v1.py'
 assert sha(ker)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'and sha(ac)=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77'
 K={};X={};exec(compile(ker.read_bytes(),ker.name,'exec'),K);exec(compile(ac.read_bytes(),ac.name,'exec'),X);X['install'](K)
 topology=[K['indices'](13,11,skin)for skin in (0,1)]
 # Actual original prior station ring sets are unchanged. Check tiny
 # new local live tissue only. All old source clock values and geometry
 # keys remain, new radial field at selected f48 only.
 dates=np.arange(30.,70.01,.5);trials=[];chosen=None
 for amp in (1.,.5,.25):
  target=min(.00020/sk,r[front-1]*.46);want=r[front]+amp*(target-r[front])
  if (want-r[front])*sk<8.e-6:continue
  new=v.copy();new[j,front]=(c[front]+(old[front]-c[front])*(want/r[front])).astype('f4')
  assert np.array_equal(new[:j],v[:j])and np.array_equal(new[j+1:],v[j+1:])and np.array_equal(new[j,:front],v[j,:front])and np.array_equal(new[j,front+1:],v[j,front+1:])
  nc,nr=rad(new[j].astype('f8'));assert np.linalg.norm(nc[front]-c[front])<2.e-7 and nr[front]<r[front-1] and nr[front]>r[front]
  result=[];badcount=0;tests=0;badnormal=0;minarea=1.;minnormal=1.;maxcenter=0.
  for t in dates:
   b=interp(d,v,t);p=interp(d,new,t);u=float(np.interp(t,td,ss))
   assert np.array_equal(b[:front],p[:front])and np.array_equal(b[front+1:],p[front+1:])
   if not np.any(b!=p)or u<=1.e-10:continue
   # actual source uniform existing owner scale, translation unchanged;
   # local collision test in same physically scaled coordinates
   bb=(b*u).reshape(-1,3);pp=(p*u).reshape(-1,3)
   center0,rad0=rad(b);center1,rad1=rad(p);maxcenter=max(maxcenter,float(np.linalg.norm(center0[front]-center1[front])*u))
   assert maxcenter<2.e-7
   changed=np.any(bb!=pp,axis=1)
   for fan,T in enumerate(topology):
    O=K['Mesh'](bb,pp,T,changed);newp,n=K['new_pairs'](O,O,same=True);tests+=n;badcount+=len(newp)
    oldtri=bb[T];newtri=pp[T];oldn=np.cross(oldtri[:,1]-oldtri[:,0],oldtri[:,2]-oldtri[:,0]);newn=np.cross(newtri[:,1]-newtri[:,0],newtri[:,2]-newtri[:,0]);a0=np.linalg.norm(oldn,axis=-1);a1=np.linalg.norm(newn,axis=-1)
    hard=O.changed&(a0>1.e-16)&(a1>1.e-16)
    if np.any(hard):
     dot=(oldn[hard]*newn[hard]).sum(1)/(a0[hard]*a1[hard]);ratio=a1[hard]/a0[hard];minnormal=min(minnormal,float(dot.min()));minarea=min(minarea,float(ratio.min()));bn=int((dot<0.).sum()+(ratio<.20).sum());badnormal+=bn
    else:bn=0
    if len(newp)or bn:result.append(dict(source_frame=float(t),fan=fan,actual_new_local_source_pair_count=len(newp),actual_new_local_source_pair_ids=newp.tolist(),actual_changed_old_nontrivial_triangle_reversal_or_area_failure_count=bn))
  trial=dict(candidate_amp=amp,actual_old_geometry_same_front_local_radius_m=float(r[front]),actual_candidate_geometry_same_front_local_radius_m=float(nr[front]),actual_native_prior_uniform_owner_scale=sk,actual_maximum_original_centerline_residual_m=maxcenter,actual_local_old_and_new_source_intersections_considered=tests,actual_new_local_nonadjacent_triangle_pair_count=badcount,actual_changed_triangle_reversal_or_area_floor_violation_count=badnormal,actual_min_source_changed_triangle_area_ratio=minarea,actual_min_source_changed_triangle_normal_dot=minnormal,actual_failures=result)
  trials.append(trial)
  if badcount==0 and badnormal==0:
   chosen=(new,trial);break
 result=dict(scope='Actual previous source geometry and existing supported owner archive; focal most juvenile genuine advancing ring first physical shoot. Future material stations collapse intentionally and remain exact, neighboring source organ-support rings unchanged. Local same-axis all actual 30–70 integer+half dates both fans only; no whole neighboring scene collision/native/visual acceptance. Local candidate held if any changed contact/orientation/stability failure.',species_slug=slug,source_original_ring_archive_sha256=q['R'],exact_old_native_parent_author_sha256=q['A'],exact_original_native_owner_transform_archive_sha256=q['T'],exact_original_stock_supported_emergence_sha256=q['S'],actual_original_axis_id=i,actual_source_axis_name=w['native_object'],actual_selected_first_key_source_frame=48,actual_unchanged_future_material_collapsed_ring_indices=list(range(front+1,13)),actual_source_physically_extended_ring_idx=front,actual_old_source_ring_radius_m=r.tolist(),actual_old_source_material_span_segment_lengths_m=lengths.tolist(),actual_old_source_key_shape_sha256=hd(v[j]),actual_old_source_all_keys_sha256=hd(v),actual_unchanged_source_organs_and_child_interpolation_rows=anchors,actual_trial_rows=trials,actual_local_source_candidate_pass=chosen is not None,actual_no_native_decode_or_launch=True)
 if chosen:
  new,t=chosen;result['actual_candidate_selected_old_key_new_ring_xyz_float32_m']=new[j,front].tolist();result['actual_candidate_new_key_shape_sha256']=hd(new[j]);result['actual_candidate_all_key_geometry_sha256']=hd(new);result['actual_original_old_root_and_all_other_saved_keys_exact']=True
 return result
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in P
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
