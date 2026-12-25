"""Pure offline exact post-author V3.3 native trajectory verification.
Compare two actual pinned Blender masters in sequence, never launch Blender.
Recompute every native 6,128 actual V3.2 leaf cohort from its exact original
knots/owner context with the existing kernel; compare V3.3 stored output.
No opaque transfer, no source write. Requires actual new native result hashes.
"""
from pathlib import Path
import hashlib,json,sys,resource,gc
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
base=Path(sys.argv[1]);M=sys.argv[2];A=sys.argv[3]
assert len(sys.argv)==4 and len(M)==len(A)==64 and all(x in '0123456789abcdef'for x in M+A)
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
root=base/'structural-realism';prior=root/'jacaranda-v32-first-real-crop'
source=prior/'actual-v31-v32-native-source-crop-leaf-equality.py'
pure=prior/'actual-v31-v32-native-source-crop-leaf-equality.json'
folder=root/'jacaranda-v33-gradual-leaf-decline'
kernel=folder/'jac_staggered_abscission_kernel.py';forecast=folder/'actual-supported-v33-leaf-forecast-witness.json'
assert sha(source)=='73d0ec06b9c1b2e42d84a9d550fd33934bb8239c49d1db902c75644d4af22a45'
assert sha(pure)=='3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e'
assert sha(kernel)=='2a981be16d3152f10e66856811af42697660e37772faec622b1137923c5fbe4b'
assert sha(forecast)=='f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d'
LH='cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6'
CH='4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e'
st=base/'cerrado-jacaranda-study'
v32=st/'v32-first-life-capsule-clean-native-source'
leaf=v32/'independent-stock-v32-leaf-wood-attempt1/native-v32-leaf-wood-reopen.json'
crop=v32/'independent-stock-v32-crop-attempt1/native-v32-crop-reopen.json'
assert sha(leaf)==LH and sha(crop)==CH
rel='v33-supported-gradual-decline-efficient-author-attempt2/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend'
master_path=st/rel;author_path=master_path.with_suffix('.author.json')
assert sha(master_path)==M and sha(author_path)==A
auth=read(author_path);r=auth['gradual_dry_leaf_decline_revision']
assert auth['sha256']==M and auth['nbytes']==master_path.stat().st_size
assert r['exact_supported_first_life_predecessor_master_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert r['exact_actual_v32_leaf_wood_stock_sha256']==LH and r['exact_actual_v32_crop_stock_sha256']==CH
assert r['exact_actual_v31_v32_source_comparison_sha256']==sha(pure) and r['exact_actual_parent_aware_forecast_sha256']==sha(forecast)
assert r['actual_owner_aware_forecast_counts_and_dates_reproduced_from_native_written_knots']
q=r['native_curve_write_efficiency_proof'];assert q['fcurves_retained_and_updated_in_place']==6128*6+5033*2 and q['all_updated_original_native_fcurve_identity_and_settings_preserved']
assert q['source_exact_compressed_attempt1_failed_wall_log_sha256']=='ef0873c297f1da43b6d34529faabef0c3d7e2fbe04c7afeb64b958086ea3a8ef' and q['separate_fresh_native_compressed_save_under_original_512MiB_file_cap']
# Reuse the already reviewed pure reader, with exactly three local source
# insertions to retain actual leaf inputs and original owner source arrays.
s=source.read_text();mark='\nold=scan(PINS[0]);gc.collect()'
assert s.count(mark)==1
s=s.split(mark)[0]
p0="records={k:{}for k in groups};donors={k:{}for k in ('leaf','flower','fruit')};owners={};fruit={};flower_first={};wood_a=a['stable_axis_history']"
p1="records[grp][r[0]]=r\n   if r[1]not in donors[grp]:"
p2="return dict(meta=a,records=records,donors=donors,wood_keys_sha256=keys_h.hexdigest(),wood_key_count=key_count,fruit=fruit,flower_first=flower_first)"
assert all(s.count(x)==1 for x in (p0,p1,p2))
s=s.replace(p0,p0+";leaf_data={}")
s=s.replace(p1,"records[grp][r[0]]=r\n   if grp=='leaf':leaf_data[w['name']]=dict(witness=w,channels=cur)\n   if r[1]not in donors[grp]:")
s=s.replace(p2,p2[:-1]+",leaf_data=leaf_data,owner_curves=owners)")
ns={'__name__':'exact_priors_same_sdna_scan'}
exec(compile(s,'pinned-native-source-reader-with-leaf-inputs','exec'),ns)
L={'__name__':'pinned_leaf_kernel'};exec(compile(kernel.read_text(),kernel.name,'exec'),L)
old=ns['scan'](ns['PINS'][1]);gc.collect()
new=ns['scan']((rel,M,A));gc.collect()
orig=old['meta'];cur=new['meta'];assert [k for k in orig if orig[k]!=cur[k]]==['status','master','sha256','nbytes']
assert set(cur)-set(orig)=={'gradual_dry_leaf_decline_revision'}
assert old['wood_key_count']==new['wood_key_count']==31427 and old['wood_keys_sha256']==new['wood_keys_sha256']
assert old['records']['wood']==new['records']['wood'] and old['records']['flower']==new['records']['flower'] and old['records']['fruit']==new['records']['fruit']
assert old['donors']==new['donors']and old['fruit']==new['fruit']and old['flower_first']==new['flower_first']
assert len(old['leaf_data'])==len(new['leaf_data'])==6128 and set(old['leaf_data'])==set(new['leaf_data'])
assert all(np.array_equal(old['owner_curves'][i][0],new['owner_curves'][i][0])and np.array_equal(old['owner_curves'][i][1],new['owner_curves'][i][1])for i in old['owner_curves'])
F=np.asarray(orig['physical_pose_frames'],dtype='i4');dates=np.arange(1,841,dtype='f8')
rows=[]
for w in orig['leaf_anchor_witnesses']:
 n=w['name'];q=old['leaf_data'][n];assert q['witness']==new['leaf_data'][n]['witness']==w
 c=q['channels']
 for path in ('scale','rotation_euler'):
  assert all(np.array_equal(c[path,j][0][:,0],F)and np.all(c[path,j][1]==1)for j in range(3))
 assert np.array_equal(c['hide_render',0][0],c['hide_viewport',0][0])and np.all(c['hide_render',0][1]==0)and np.all(c['hide_viewport',0][1]==0)
 rows.append(dict(name=n,axis=w['axis'],station=w['station'],first=w['first'],dates=F,scale=np.column_stack([c['scale',j][0][:,1]for j in range(3)]),rotation=np.column_stack([c['rotation_euler',j][0][:,1]for j in range(3)])))
plan=L['windows_plan'](rows);assert len(plan)==6128
def step(g):return g[np.clip(np.searchsorted(g[:,0],dates,side='right')-1,0,len(g)-1),1]<.5
oldtotal=np.zeros(840);newtotal=np.zeros(840);oldvis=np.zeros(840,dtype='i4');newvis=np.zeros(840,dtype='i4')
extra=changed=retained=0
for row in rows:
 n=row['name'];i=row['axis'];o=old['leaf_data'][n]['channels'];x=new['leaf_data'][n]['channels']
 assert set(o)==set(x) and old['records']['leaf'][n][:3]==new['records']['leaf'][n][:3]
 d,sc,rot=L['leaf_trajectory'](row,plan[n]);og=o['hide_render',0][0];ng=np.asarray(L['visibility_points'](d,sc,orig['stable_axis_history'][i]['born'],og),dtype='f4')
 extra+=len(d)-len(F);changed+=int(not np.array_equal(og,ng))
 for path in ('scale','rotation_euler'):
  v=sc if path=='scale'else rot
  for j in range(3):
   actual,ipo=x[path,j];expected=np.column_stack((d,v[:,j])).astype('f4')
   assert np.array_equal(actual,expected) and np.all(ipo==1)
 for path in ('hide_render','hide_viewport'):
  assert np.array_equal(x[path,0][0],ng)and np.all(x[path,0][1]==0)
 for k in set(o)-{(p,j)for p in ('scale','rotation_euler')for j in range(3)}-{('hide_render',0),('hide_viewport',0)}:
  assert np.array_equal(o[k][0],x[k][0])and np.array_equal(o[k][1],x[k][1])
 for j,f in enumerate(F):
  if not any(lo<f<hi for lo,hi in L['WINDOWS']):
   k=int(np.flatnonzero(d==f)[0]);assert np.array_equal(row['scale'][j],sc[k])and np.array_equal(row['rotation'][j],rot[k]);retained+=1
 g,v=old['owner_curves'][i]
 a=np.where(v&step(og),np.max(L['interp_dates'](F,row['scale'],dates),axis=1)*g,0.)
 b=np.where(v&step(ng),np.max(L['interp_dates'](d,sc,dates),axis=1)*g,0.)
 oldtotal+=a;newtotal+=b;oldvis+=a>.06;newvis+=b>.06
fr=read(forecast)
assert retained==fr['actual_unchanged_outside_scale_rotation_source_knots']==281888 and extra==fr['additional_sparse_dates']==179297 and changed==fr['actual_proposed_changed_gate_curves']==5033
outside=np.ones(len(dates),dtype=bool)
for lo,hi in L['WINDOWS']:outside&=~((dates>lo)&(dates<hi))
assert np.array_equal(oldtotal[outside],newtotal[outside])and np.array_equal(oldvis[outside],newvis[outside])
for f,old_expected,new_expected,on,nn in fr['selected_source_dates']:
 assert abs(float(oldtotal[f-1])-old_expected)<5.e-6 and abs(float(newtotal[f-1])-new_expected)<5.e-6 and int(oldvis[f-1])==on and int(newvis[f-1])==nn
metrics=[]
for w in fr['decline_windows']:
 lo,hi=w['window'];a=oldtotal[lo-1:hi];b=newtotal[lo-1:hi]
 got=dict(window=[lo,hi],same_initial_aggregate=float(b[0]),same_dry_endpoint=float(b[-1]),old_peak_single_frame_decline=float(np.max(-np.diff(a))),new_peak_single_frame_decline=float(np.max(-np.diff(b))),new_retained_fraction_23_dates=float(b[23]/b[0]))
 for k in got:
  if k!='window':assert abs(got[k]-w[k])<5.e-6
 metrics.append(got)
def group(d):return hashlib.sha256(b'\n'.join(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()for _,v in sorted(d.items()))+b'\n').hexdigest()
res=dict(scope='Actual pure direct native V3.2→V3.3 semantic scene comparison of stored leaf trajectory and support. Current exact original owner/material geometry unchanged. Source proxy, not image or detached leaf physics proof.',actual_native_v32_master_sha256=orig['sha256'],actual_native_v33_master_sha256=M,actual_native_v33_author_sha256=A,actual_stock_v32_leaf_wood_sha256=LH,actual_stock_v32_crop_sha256=CH,actual_original_pure_crop_leaf_equality_sha256=sha(pure),actual_existing_forecast_sha256=sha(forecast),actual_kernel_sha256=sha(kernel),actual_exact_all_6128_written_leaf_scale_rotation_and_gate_arrays=6128,actual_unchanged_outside_original_scale_rotation_knots=retained,actual_new_sparse_source_dates=extra,actual_changed_visibility_actor_pairs=changed,actual_native_wood_key_payload_group_sha256=new['wood_keys_sha256'],actual_original_wood_key_count=31427,actual_original_owner_wood_flower_and_fruit_records_unchanged=True,actual_all_original_organ_mesh_donors_unchanged=True,actual_all_leaf_other_actions_and_owner_bindings_unchanged=True,actual_outside_window_source_owner_aggregate_and_counts_unchanged=True,actual_parent_aware_forecast_all_selected_source_dates_exact=True,actual_parent_aware_decline_windows=metrics,actual_native_v33_actor_group_sha256={k:group(new['records'][k])for k in ('wood','leaf','flower','fruit')},actual_native_v33_shared_organ_geometry_sha256={k:group(v)for k,v in new['donors'].items()})
print('All actual native stored trajectory, source owner and forecast comparisons passed; final independent file rehash follows.',file=sys.stderr,flush=True)
assert sha(master_path)==M and sha(author_path)==A
print(json.dumps(res,ensure_ascii=False,indent=2))
