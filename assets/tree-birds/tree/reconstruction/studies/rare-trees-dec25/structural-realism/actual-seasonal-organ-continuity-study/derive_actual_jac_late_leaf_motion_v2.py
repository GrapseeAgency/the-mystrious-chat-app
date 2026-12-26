"""Exact source-only real Jac V33 late leaf motion probe and correction.
Read actual existing native owner/leaf FCurve geometry and gates; verify
independent earlier V33 source decline and crop receipts via preflight.
Retain old native source and first decline; new bounded leaf scale/gates
only in f702–774 and f798–840, no native execution or visual claim.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==2
base=Path(sys.argv[1]);root=base/'structural-realism';folder=root/'actual-seasonal-organ-continuity-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def hs(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
src=folder/'audit_actual_seasonal_organ_continuity_v2.py';assert sha(src)=='14e9b9dd091cd207c50400ba3993054d4364b24373b4310988262f9928a2a622'
census=folder/'actual-seasonal-census-v2-attempt1/jac.json';assert sha(census)=='30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890'
ce=json.loads(census.read_text())
kpath=folder/'jac_late_season_leaf_motion_kernel_v2.py';assert sha(kpath)=='2eb38f88b36bcf3d8c6272869f729be7c887e605a5f5c1e311436ff5a2704088'
K={};exec(compile(kpath.read_bytes(),kpath.name,'exec'),K)
t=src.read_text();mark='\nowner={}';assert t.count(mark)==1
N={'__name__':'exact_original_native_leaf_source_input'};sys.argv=[str(src),str(base),'jac'];exec(compile(t.split(mark)[0],src.name,'exec'),N)
assert ce['source_master_sha256']==N['N']['M'] and ce['source_author_sha256']==N['N']['A']
F=np.arange(1.,840.01,.5);I=(F%1==0);W=N['W'];au=N['au'];objs=N['objs'];val=N['val'];O=N['O'];action=N['action'];vis=N['vis']
rows=[];owner={}
for w in W:
 c,k,h=action(objs[w['native_object']],('scale','hide_render','hide_viewport'))
 g=[K['lerp'](k['scale',j][0],F)if ('scale',j)in k else np.ones(len(F))for j in range(3)];assert np.array_equal(g[0],g[1])and np.array_equal(g[0],g[2])
 v=K['step'](k['hide_render',0][0],F)<.5;assert np.array_equal(v,K['step'](k['hide_viewport',0][0],F)<.5)
 owner[w['id']]=(g[0],v)
for w in au['leaf_anchor_witnesses']:
 o=objs[w['name']];assert val(o,O,'*parent')==objs[W[w['axis']]['native_object']]['addr']
 c,k,h=action(o,('scale','hide_render','hide_viewport'))
 sc=[k['scale',j][0].astype('f4')for j in range(3)]
 assert all(np.all(k['scale',j][1]==1)for j in range(3))and np.array_equal(k['hide_render',0][0],k['hide_viewport',0][0])and np.all(k['hide_render',0][1]==0)
 rows.append(dict(name=w['name'],axis=w['axis'],station=w['station'],first=w['first'],scale=sc,gate=k['hide_render',0][0].astype('f4'),native_action_sha256=h))
assert len(rows)==6128
print('Actual 6128 native actor inputs',flush=True,file=sys.stderr)
P=K['plan'](rows);print('Same exact bounded source cohort plan complete',flush=True,file=sys.stderr);marks=[702,714,726,738,750,762,774,786,798,804,810,816,822,828,834,840]
A=np.zeros(len(F));B=np.zeros(len(F));C=np.zeros(len(F),dtype='i4');D=C.copy();allrows=[];maximum_old=0.;maximum_new=0.;old_pop=0;new_pop=0;new_keys=0;scope=(F>=702)&(F<=774)|(F>=798)&(F<=840)
def curves(ks):return np.column_stack([K['lerp'](k,F)for k in ks])
for ordinal,r in enumerate(rows):
 if ordinal%1024==0:print('Replayed',ordinal,'existing leaf sources',file=sys.stderr,flush=True)
 p=P[r['name']];g,v=owner[r['axis']];old=curves(r['scale']);oldgate=K['step'](r['gate'],F)<.5;now,ng=K['trajectory'](r['scale'],r['gate'],p);new=curves(now);newgate=K['step'](ng,F)<.5
 mask=(F>=702)&(F<774)|(F>=798)&(F<840)
 other=~scope
 assert np.array_equal(old[other],new[other])and np.array_equal(oldgate[other],newgate[other])
 assert np.array_equal(old[F==774],new[F==774])and np.array_equal(old[F==840],new[F==840])
 assert not np.any(mask&~newgate&(new.max(1)>0.)&(g>0.)&v)
 assert np.all(g[scope]==1.)and np.all(v[scope])
 x=np.where(oldgate&v,old.max(1)*g,0.);y=np.where(newgate&v,new.max(1)*g,0.);A+=x*x;B+=y*y;C+=x>.06;D+=y>.06
 xx=x[I];yy=y[I];sf=F[I];ix=(sf[:-1]>=702)&(sf[1:]<=774)|(sf[:-1]>=798)&(sf[1:]<=840);peak=max(float(xx.max()),1e-10)
 maximum_old=max(maximum_old,float(np.max(np.abs(np.diff(xx)[ix]))/peak));maximum_new=max(maximum_new,float(np.max(np.abs(np.diff(yy)[ix]))/peak))
 a=oldgate[I];b=newgate[I];old_pop+=int(np.sum(a[:-1]&~a[1:]&(xx[:-1]>.06)&ix));new_pop+=int(np.sum(b[:-1]&~b[1:]&(yy[:-1]>.06)&ix))
 nk=sum(len(k)for k in now);new_keys+=nk-sum(len(k)for k in r['scale'])
 allrows.append(dict(name=r['name'],axis=r['axis'],station=r['station'],exact_old_native_actor_action_sha256=r['native_action_sha256'],exact_old_scale_xyz_key_sha256=[hd(k)for k in r['scale']],exact_old_visibility_constant_key_sha256=hd(r['gate']),actual_candidate_two_late_windows=p,exact_new_scale_xyz_key_sha256=[hd(k)for k in now],exact_new_visibility_constant_key_sha256=hd(ng),actual_candidate_new_scale_key_count=nk))
def worst(x,lo,hi,sign):
 y=x[I];d=[(sign*float(y[f+11]-y[f-1])/float(A[I].max()),f)for f in range(lo,hi-11)];v,f=max(d);return dict(frame_start=f,frame_end=f+12,old_normalized_peak_squared_scale_mass_change=v)
assert new_pop==0 and maximum_new<maximum_old*.60
oldret=worst(A,798,840,1);newret=worst(B,798,840,1)
assert newret['old_normalized_peak_squared_scale_mass_change']<oldret['old_normalized_peak_squared_scale_mass_change']*.80
out=dict(scope='Actual current exact Jac V33 late seasonal leaf scale/visibility candidate only, preserves all previous first bloom/decline and through dry endpoints, old source leaf/root motions, parent/geometry/clock. Existing leaf withdrawal still illustrative scale-to-zero rather than simulated detached litter; return existing same site actors. No native, whole blade collision or visual acceptance.',source_master_sha256=ce['source_master_sha256'],source_author_sha256=ce['source_author_sha256'],actual_exact_earlier_current_census_sha256=sha(census),exact_late_leaf_kernel_sha256=sha(kpath),actual_leaf_actors=len(rows),actual_new_scale_keys_added_to_existing_native_FCurves=new_keys,actual_old_new_nontrivial_gate_disappear_in_changed_windows=[old_pop,new_pop],actual_old_new_worst_leaf_one_frame_relative_to_its_peak_scale_delta_in_changed_windows=[maximum_old,maximum_new],actual_old_new_largest_12_frame_return_squared_scale_proxy_change=[oldret,newret],actual_old_new_largest_12_frame_decline_squared_scale_proxy_change=[worst(A,702,774,-1),worst(B,702,774,-1)],actual_old_new_crown_mass_proxy_dates=[[f,float(A[2*(f-1)]),float(B[2*(f-1)]),int(C[2*(f-1)]),int(D[2*(f-1)])]for f in marks],actual_old_complete_first_dry_source_unchanged=True,actual_all_original_decline_and_return_endpoints_exact=True,actual_all_unchanged_half_source_dates_exact=True,actual_new_no_hidden_positive_leaf_half_source_date_in_changed_windows=True,actual_candidate_per_existing_leaf_plan_and_exact_native_curve_output_hashes=allrows)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
