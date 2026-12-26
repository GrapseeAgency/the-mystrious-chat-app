"""One bounded read-only independent actual Jac source late leaf chunk.
All changed half dates checked; outside intervals exact original knot
payload and interval boundary prove identical continuous interpolation,
not a reduced-date smoke check. No Blender, native save or actual image.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==5
B=Path(sys.argv[1]);planpath=Path(sys.argv[2]);loidx,hiidx=map(int,sys.argv[3:]);assert 0<=loidx<=hiidx<6128 and hiidx-loidx<=1023
root=B/'structural-realism';folder=root/'actual-seasonal-organ-continuity-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
src=folder/'audit_actual_seasonal_organ_continuity_v2.py';assert sha(src)=='14e9b9dd091cd207c50400ba3993054d4364b24373b4310988262f9928a2a622'
kpath=folder/'jac_late_season_leaf_motion_kernel_v2.py';assert sha(kpath)=='2eb38f88b36bcf3d8c6272869f729be7c887e605a5f5c1e311436ff5a2704088'
assert sha(planpath)=='1375fa75146f85eb120f7a5f95bda2d945101e964678df1860786b64699a948c';q=json.loads(planpath.read_text());assert q['actual_leaf_actors']==6128 and q['exact_late_leaf_kernel_sha256']==sha(kpath)
K={};exec(compile(kpath.read_bytes(),kpath.name,'exec'),K)
t=src.read_text();mark='\nowner={}';assert t.count(mark)==1
N={'__name__':'exact_native_input_read_only'};sys.argv=[str(src),str(B),'jac'];exec(compile(t.split(mark)[0],src.name,'exec'),N)
assert q['source_master_sha256']==N['N']['M']and q['source_author_sha256']==N['N']['A']
W=N['W'];au=N['au'];objs=N['objs'];O=N['O'];val=N['val'];action=N['action'];F=np.r_[np.arange(702.,774.01,.5),np.arange(798.,840.01,.5)];I=F%1==0;J=F[I];T=np.arange(1.,841.);owner={}
A=np.zeros(len(J));B0=A.copy();C=np.zeros(len(J),dtype='i4');D=C.copy();out=[];oldmax=0.;newmax=0.;op=0;npop=0;newkeys=0;count=0;ix=np.diff(J)==1.
def old_owner(i):
 if i not in owner:
  o=objs[W[i]['native_object']];c,k,h=action(o,('scale','hide_render','hide_viewport'))
  gs=[K['lerp'](k['scale',j][0],T)if ('scale',j)in k else np.ones(len(T))for j in range(3)];assert np.array_equal(gs[0],gs[1])and np.array_equal(gs[0],gs[2])
  vg=K['step'](k['hide_render',0][0],T)<.5;assert np.array_equal(vg,K['step'](k['hide_viewport',0][0],T)<.5)
  # Source prior independently actual mature owner is identity. Check
  # actual half-date old source scale/gates in both complete windows.
  for j in range(3):
   if ('scale',j)in k:assert np.all(K['lerp'](k['scale',j][0],F)==1.)
  assert np.all(K['step'](k['hide_render',0][0],F)<.5)and np.all(K['step'](k['hide_viewport',0][0],F)<.5)
  owner[i]=(gs[0],vg)
 return owner[i]
for j in range(loidx,hiidx+1):
 r=q['actual_each_existing_leaf_site_plan'][j];w=au['leaf_anchor_witnesses'][j]
 assert (w['name'],w['axis'],w['station'])==(r['actor'],r['axis'],r['station'])
 o=objs[w['name']];assert val(o,O,'*parent')==objs[W[w['axis']]['native_object']]['addr']
 c,k,h=action(o,('scale','hide_render','hide_viewport'));assert h==r['exact_old_native_actor_action_sha256']
 sc=[k['scale',j][0].astype('f4')for j in range(3)];gate=k['hide_render',0][0].astype('f4');assert np.array_equal(gate,k['hide_viewport',0][0])and [hd(v)for v in sc]==r['exact_old_scale_xyz_keys_sha256']and hd(gate)==r['exact_old_visibility_constant_key_sha256']
 p=r['actual_two_existing_site_plan'];new,ng=K['trajectory'](sc,gate,p)
 # Mathematical complete unchanged interpolation proof: identical old/new
 # original key sequence outside open intervals, exact unchanged boundaries,
 # same LINEAR or CONSTANT source interpolation; no new outside knots.
 for x,y in zip(sc,new):
  o0=~(((x[:,0]>702)&(x[:,0]<774))|((x[:,0]>798)&(x[:,0]<840)))
  o1=~(((y[:,0]>702)&(y[:,0]<774))|((y[:,0]>798)&(y[:,0]<840)))
  assert np.array_equal(x[o0],y[o1])
 oldg=K['step'](gate,T)<.5;newg=K['step'](ng,T)<.5;u=~(((T>=702)&(T<774))|((T>=798)&(T<840)));assert np.array_equal(oldg[u],newg[u])
 old=np.column_stack([K['lerp'](x,F)for x in sc]);now=np.column_stack([K['lerp'](x,F)for x in new]);ov=K['step'](gate,F)<.5;nv=K['step'](ng,F)<.5
 assert np.array_equal(old[(F==702)|(F==774)|(F==798)|(F==840)],now[(F==702)|(F==774)|(F==798)|(F==840)])
 assert not np.any(~nv&(now.max(1)>0.))
 x=np.where(ov,old.max(1),0.);y=np.where(nv,now.max(1),0.);xx=x[I];yy=y[I];A+=xx**2;B0+=yy**2;C+=xx>.06;D+=yy>.06
 gs,vg=old_owner(w['axis'])
 peak=max(float(np.max(np.where(oldg&vg,np.column_stack([K['lerp'](z,T)for z in sc]).max(1)*gs,0.))),1.e-10)
 oldmax=max(oldmax,float(np.max(np.abs(np.diff(xx)[ix]))/peak));newmax=max(newmax,float(np.max(np.abs(np.diff(yy)[ix]))/peak))
 a=ov[I];b=nv[I];op+=int(np.sum(a[:-1]&~a[1:]&(xx[:-1]>.06)&ix));npop+=int(np.sum(b[:-1]&~b[1:]&(yy[:-1]>.06)&ix));count+=len(F)
 newkeys+=sum(len(z)for z in new)-sum(len(z)for z in sc)
 out.append(dict(actor_index=j,actor=r['actor'],actual_existing_original_native_actor_action_sha256=h,actual_exact_original_outside_source_date_key_payloads=True,actual_all_changed_half_dates_hidden_positive_leaf_count=0,exact_new_native_scale_xyz_key_sha256=[hd(z)for z in new],exact_new_native_constant_gate_sha256=hd(ng),exact_new_native_scale_key_count=sum(len(z)for z in new)))
assert len(out)==hiidx-loidx+1 and npop==0
result=dict(scope='Actual complete bounded Jac late leaf motion source chunk; all changed half dates, identical original outside linear knot source and constant gate, exact original native actor/parent identity. No native, leaf fall physics, blade collision or visual approval.',actual_source_plan_sha256=sha(planpath),actual_kernel_sha256=sha(kpath),original_native_master_sha256=q['source_master_sha256'],original_native_author_sha256=q['source_author_sha256'],actual_actor_ordinal_range_inclusive=[loidx,hiidx],actual_existing_leaf_actor_count=len(out),actual_changed_half_pose_count=count,actual_source_outside_intervals_unchanged_continuous_curve_identity=True,actual_old_new_nontrivial_gate_disappears=[op,npop],actual_old_new_max_individual_scale_jump=[oldmax,newmax],actual_new_scale_keys_added=newkeys,actual_source_changed_integer_dates=J.astype('i4').tolist(),actual_old_crown_squared_scale_proxy=A.tolist(),actual_new_crown_squared_scale_proxy=B0.tolist(),actual_old_nontrivial_leaf_counts=C.tolist(),actual_new_nontrivial_leaf_counts=D.tolist(),actual_source_new_exact_native_key_receipts=out,actual_chunk_checks_pass=True)
print(json.dumps(result,ensure_ascii=False,separators=(',',':')))
