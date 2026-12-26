"""Independent replay from exact narrow actual old native source extraction.
Original native actor/Fcurve/owner bytes pinned to earlier fully verified
source and current exact staged input receipt; all changed half dates and
unchanged linear/constant intervals, not a reduced proof. Source only.
"""
from pathlib import Path
import json,hashlib,sys,numpy as np
assert len(sys.argv)==5
folder=Path(sys.argv[1]);loidx,hiidx=map(int,sys.argv[2:4]);expected_stage_sha=sys.argv[4];assert len(expected_stage_sha)==64 and all(c in '0123456789abcdef'for c in expected_stage_sha);assert loidx%512==0 and hiidx==min(loidx+511,6127)
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
p=folder/'actual-jac-late-leaf-cohort-plan-v2-attempt1/jac.json';old=folder/'actual-jac-late-leaf-cohort-plan-attempt1/jac.json';stage=folder/'actual-old-jac-native-leaf-input-rows-attempt1';sp=stage/'actual-native-old-leaf-source-input-extraction-receipt.json';kpath=folder/'jac_late_season_leaf_motion_kernel_v2.py'
assert sha(p)=='69e8330d80eaf09560d6de37366fb25e6c5b7883dbe1984dc7a47981bac3bc2b'and sha(kpath)=='2eb38f88b36bcf3d8c6272869f729be7c887e605a5f5c1e311436ff5a2704088'
assert sha(sp)==expected_stage_sha
q=read(p);q0=read(old);s=read(sp);assert s['actual_all_6128_leaf_actor_input_rows_sealed']and s['actual_all_actor_inputs_match_old_native_fingerprints']and s['exact_actual_previous_source_plan_sha256']==sha(old)==q['exact_previous_held_actual_cohort_plan_sha256']
assert q['source_master_sha256']==q0['source_master_sha256']==s['source_master_sha256'] and q['source_author_sha256']==q0['source_author_sha256']==s['source_author_sha256']
owner=stage/'actual-old-owner-source-curves.json';assert sha(owner)==s['actual_owner_source_curve_sha256'];own=read(owner);assert own['source_master_sha256']==q['source_master_sha256']
entry=next(x for x in s['actual_exact_chunk_members']if x['range']==[loidx,hiidx]);cp=stage/entry['path'];assert sha(cp)==entry['sha256'] and cp.stat().st_size==entry['bytes'];R=read(cp);assert R['actual_existing_leaf_actor_ordinals']==[loidx,hiidx]and R['exact_previous_actual_source_plan_sha256']==sha(old)and R['exact_actual_old_owner_source_curve_sha256']==sha(owner)
K={};exec(compile(kpath.read_bytes(),kpath.name,'exec'),K)
F=np.r_[np.arange(702.,774.01,.5),np.arange(798.,840.01,.5)];I=F%1==0;J=F[I];T=np.arange(1.,841.);owners=own['actual_owner_native_curve_rows'];cache={}
A=np.zeros(len(J));B=A.copy();C=np.zeros(len(J),dtype='i4');D=C.copy();out=[];oldmax=0.;newmax=0.;op=0;npop=0;newkeys=0;count=0;ix=np.diff(J)==1.
def owner_growth(i):
 if i not in cache:
  z=owners[i];assert z['axis']==i
  ks=[np.asarray(k,dtype='f4')for k in z['actual_scale_xyz_keys']];g0=[K['lerp'](k,T)for k in ks];assert np.array_equal(g0[0],g0[1])and np.array_equal(g0[0],g0[2])
  gate=np.asarray(z['actual_hidden_gate_constant_keys'],dtype='f4');v=K['step'](gate,T)<.5
  assert all(np.all(K['lerp'](k,F)==1.)for k in ks)and np.all(K['step'](gate,F)<.5)
  cache[i]=(g0[0],v)
 return cache[i]
for j,w in enumerate(R['actual_existing_leaf_source_rows'],loidx):
 a=q['actual_each_existing_leaf_site_plan'][j];b=q0['actual_each_existing_leaf_site_plan'][j]
 assert (w['actor_ordinal'],w['actor'],w['axis'],w['station'])==(j,a['actor'],a['axis'],a['station'])
 assert w['actual_native_original_actor_action_sha256']==a['exact_old_native_actor_action_sha256']==b['exact_old_native_actor_action_sha256']
 assert all(a[k]==v for k,v in b.items()if k!='actual_two_existing_site_plan')
 assert a['actual_two_existing_site_plan'][1]==b['actual_two_existing_site_plan'][1] # exact unchanged previously proven return
 assert all(a['actual_two_existing_site_plan'][0][k]==v for k,v in b['actual_two_existing_site_plan'][0].items()if k not in ('new_begin','new_end'))
 old=[np.asarray(x,dtype='f4')for x in w['actual_old_scale_xyz_keys']];og=np.asarray(w['actual_old_hidden_gate_constant_keys'],dtype='f4')
 assert [hd(x)for x in old]==a['exact_old_scale_xyz_keys_sha256']and hd(og)==a['exact_old_visibility_constant_key_sha256']
 new,ng=K['trajectory'](old,og,a['actual_two_existing_site_plan'])
 for x,y in zip(old,new):
  o0=~(((x[:,0]>702)&(x[:,0]<774))|((x[:,0]>798)&(x[:,0]<840)))
  o1=~(((y[:,0]>702)&(y[:,0]<774))|((y[:,0]>798)&(y[:,0]<840)))
  assert np.array_equal(x[o0],y[o1])
 oldg=K['step'](og,T)<.5;newg=K['step'](ng,T)<.5;u=~(((T>=702)&(T<774))|((T>=798)&(T<840)));assert np.array_equal(oldg[u],newg[u])
 x0=np.column_stack([K['lerp'](x,F)for x in old]);y0=np.column_stack([K['lerp'](x,F)for x in new]);ov=K['step'](og,F)<.5;nv=K['step'](ng,F)<.5
 bd=(F==702)|(F==774)|(F==798)|(F==840);assert np.array_equal(x0[bd],y0[bd])and not np.any(~nv&(y0.max(1)>0.))
 x=np.where(ov,x0.max(1),0.);y=np.where(nv,y0.max(1),0.);xx=x[I];yy=y[I];A+=xx**2;B+=yy**2;C+=xx>.06;D+=yy>.06
 gs,vg=owner_growth(w['axis']);peak=max(float(np.max(np.where(oldg&vg,np.column_stack([K['lerp'](z,T)for z in old]).max(1)*gs,0.))),1.e-10)
 oldmax=max(oldmax,float(np.max(np.abs(np.diff(xx)[ix]))/peak));newmax=max(newmax,float(np.max(np.abs(np.diff(yy)[ix]))/peak))
 a0=ov[I];b0=nv[I];op+=int(np.sum(a0[:-1]&~a0[1:]&(xx[:-1]>.06)&ix));npop+=int(np.sum(b0[:-1]&~b0[1:]&(yy[:-1]>.06)&ix));count+=len(F);newkeys+=sum(len(z)for z in new)-sum(len(z)for z in old)
 out.append(dict(actor_index=j,actor=w['actor'],actual_existing_original_native_actor_action_sha256=w['actual_native_original_actor_action_sha256'],actual_exact_original_outside_source_date_key_payloads=True,actual_all_changed_half_dates_hidden_positive_leaf_count=0,exact_new_native_scale_xyz_key_sha256=[hd(z)for z in new],exact_new_native_constant_gate_sha256=hd(ng),exact_new_native_scale_key_count=sum(len(z)for z in new)))
assert npop==0 and len(out)==hiidx-loidx+1
result=dict(scope='Actual complete changed half-date and untouched exact linear/constant source proof using narrow old native existing input source extraction matched to actual original old actor/source fingerprints. No native or optics; new leaf timing only. Candidate original return plan exact from previous independent proof.',actual_source_plan_sha256=sha(p),actual_kernel_sha256=sha(kpath),original_native_master_sha256=q['source_master_sha256'],original_native_author_sha256=q['source_author_sha256'],actual_exact_old_native_source_cache_receipt_sha256=sha(sp),actual_exact_old_native_source_cache_chunk_sha256=sha(cp),actual_actor_ordinal_range_inclusive=[loidx,hiidx],actual_existing_leaf_actor_count=len(out),actual_changed_half_pose_count=count,actual_source_outside_intervals_unchanged_continuous_curve_identity=True,actual_old_new_nontrivial_gate_disappears=[op,npop],actual_old_new_max_individual_scale_jump=[oldmax,newmax],actual_new_scale_keys_added=newkeys,actual_source_changed_integer_dates=J.astype('i4').tolist(),actual_old_crown_squared_scale_proxy=A.tolist(),actual_new_crown_squared_scale_proxy=B.tolist(),actual_old_nontrivial_leaf_counts=C.tolist(),actual_new_nontrivial_leaf_counts=D.tolist(),actual_source_new_exact_native_key_receipts=out,actual_chunk_checks_pass=True)
print(json.dumps(result,ensure_ascii=False,separators=(',',':')))
