"""Exact read-only actual wood-material/RNA/source-ring audit and temporal
periderm plan from current complete source. A separate optical candidate;
all old physical meshes, owners, motion, clocks, and source are retained.
Biological tissue stage is an illustrative stage response, NOT calibrated
clone age, reflectance, weather or photoreal rendering.
"""
from pathlib import Path
import hashlib,json,sys,struct,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';gdir=root/'jacaranda-v33-opaque-continued-bed-study'
src=gdir/'audit_actual_bed_and_camera_rays.py';kernel=gdir/'opaque_continued_bed_kernel.py'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def cj(a):return json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
assert sha(src)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'
s=src.read_text();split="\nauth=json.loads(ap.read_text());g=objs[ground]";assert s.count(split)==1
sys.argv=[str(src),str(base),slug,str(kernel)];G={};exec(compile(s.split(split)[0],src.name,'exec'),G)
raw=G['raw'];by=G['by'];val=G['val'];iv=G['ints'];seq=G['seq'];txt=G['txt'];objs=G['objs'];fl=G['floats'];T=G['T']
ID,O,ME,AD,AC,FC,MA,NT,ND,SO,NL=[T[k]for k in ('ID','Object','Mesh','AnimData','bAction','FCurve','Material','bNodeTree','bNode','bNodeSocket','bNodeLink')]
a=json.loads(G['ap'].read_text());W=a['stable_axis_history'];assert len(W)==(802 if slug=='jac'else 576)
archive=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
assert sha(archive)==('1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'if slug=='jac'else'2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
F=np.arange(1,841,dtype='f8');M=G['M'];A=G['A']
def smooth(x):
 t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def raw_action(o):
 ac=by[val(by[val(o,O,'*adt')],AD,'*action')];out={};allpaths=[]
 for fc in seq(val(ac,AC,'curves'),FC):
  b=by[val(fc,FC,'*rna_path')];p=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode();idx=iv(fc,FC,'array_index');n=iv(fc,FC,'totvert');r=by[val(fc,FC,'*bezt')];assert r['length']==n*72
  xy=np.ndarray((n,2),dtype='<f4',buffer=raw,offset=r['off']+12,strides=(72,4)).astype('f8');ipo=np.ndarray((n,),dtype='u1',buffer=raw,offset=r['off']+48,strides=(72,)).copy()
  assert np.all(np.diff(xy[:,0])>0)and np.isfinite(xy).all()
  allpaths.append([p,idx,n,hd(xy.astype('f4')),hd(ipo)])
  if p not in ('hide_render','hide_viewport','scale','color'):continue
  if np.all(ipo==0):v=xy[np.clip(np.searchsorted(xy[:,0],F,side='right')-1,0,n-1),1]
  elif np.all(ipo==1):v=np.interp(F,xy[:,0],xy[:,1])
  else:raise AssertionError((p,idx,ipo.tolist()))
  out[p,idx]=v
 return ac['addr'],out,sorted(allpaths)
def mat(o):
 m=by[val(o,O,'*data')];assert iv(m,ME,'totcol')==1
 b=by[val(m,ME,'**mat')];mp=struct.unpack_from('<Q',raw,b['off'])[0];bits=val(o,O,'*matbits')
 assert not bits or not raw[by[bits]['off']]
 return by[mp]
def graph(m):
 tree=by[val(m,MA,'*nodetree')];ns={txt(n,ND,'name[64]'):n for n in seq(val(tree,NT,'nodes'),ND)}
 b=ns['Bump'];r={}
 def value(node,sn):
  q=[s for s in seq(val(ns[node],ND,'inputs'),SO)if txt(s,SO,'name[64]')==sn];assert len(q)==1
  return val(by[val(q[0],SO,'*default_value')],T['bNodeSocketValueFloat'],'value','<f')
 r['nominal_bump_strength']=value('Bump','Strength');r['nominal_bump_distance_m']=value('Bump','Distance')
 assert abs(r['nominal_bump_strength']-.27)<2.e-7 and abs(r['nominal_bump_distance_m']-.018)<2.e-7
 cb=by[val(ns['Color Ramp'],ND,'*storage')];C=T['ColorBand'];E=T['CBData'];n=iv(cb,C,'tot');assert 2<=n<=32
 r['actual_color_ramp_entries']=[dict(position=val(cb,E,'pos','<f',C['fields']['data[32]']['offset']+j*E['sdna_size']),rgba=[val(cb,E,k,'<f',C['fields']['data[32]']['offset']+j*E['sdna_size'])for k in ('r','g','b','a')])for j in range(n)]
 return r
def sample_all(d,r):
 j=np.clip(np.searchsorted(d,F,side='right'),1,len(d)-1);t=np.clip((F-d[j-1])/(d[j]-d[j-1]),0.,1.)
 return r[j-1].astype('f8')*(1.-t[:,None,None,None])+r[j].astype('f8')*t[:,None,None,None]
def knots(x,tol):
 # Adaptive exact source integer approximation with bounded continuous
 # linear interpolation error; preserve first and last, monotonicity.
 # Every output value is sampled at an actual original native date.
 ix={0,len(x)-1};todo=[(0,len(x)-1)]
 while todo:
  a,b=todo.pop()
  if b-a<2:continue
  u=np.arange(b-a+1,dtype='f8')/(b-a)
  q=x[a]+u*(x[b]-x[a]);err=np.abs(q-x[a:b+1]);k=int(np.argmax(err))
  if err[k]>tol:
   j=a+k;assert a<j<b;ix.add(j);todo.extend(((a,j),(j,b)))
 ix=np.asarray(sorted(ix));v=np.interp(F,F[ix],x[ix]);err=float(np.max(np.abs(v-x)))
 assert err<=tol+1.e-12 and np.min(np.diff(v))>=-1.e-12
 return [[int(F[k]),float(x[k])]for k in ix],err
rows=[];assign=collections.Counter();graphs={};acts=set();stats=collections.defaultdict(list)
dates=[1,30,90,150,221,283,339,402,451,474,510,534,590,666,738,840]
with np.load(archive,allow_pickle=False)as z:
 for i,w in enumerate(W):
  assert w['id']==i;o=objs[w['native_object']];m=mat(o);mn=txt(m,ID,'name[66]')[2:];assign[mn]+=1
  if mn not in graphs:graphs[mn]=graph(m)
  action,c,channels=raw_action(o);assert action not in acts;acts.add(action)
  if ('scale',0) in c:
   v=c['scale',0];assert np.array_equal(v,c['scale',1])and np.array_equal(v,c['scale',2])
  else:
   assert all(('scale',j)not in c for j in range(3))and fl(o,O,'size[3]')==[1.]*3
   v=np.ones(len(F))
  assert fl(o,O,'dscale[3]')==[1.]*3
  vis=c['hide_render',0]<.5;assert np.array_equal(vis,c['hide_viewport',0]<.5)
  assert np.all(v>=0.);live=vis&(v>0.)
  assert live.any()
  d=z['axis_%04d_dates'%i];r=z['axis_%04d_rings'%i];R=sample_all(d,r);cent=R.mean(2);rad=np.sqrt(np.mean(np.sum((R-cent[:,:,None,:])**2,axis=3),axis=2))*v[:,None]
  active_rad=np.where(live[:,None],rad,0.);arc=np.linalg.norm(np.diff(cent,axis=1),axis=2).sum(1)*v
  assert np.min(active_rad)>=0.
  first=int(F[np.flatnonzero(live)[0]]);last=840;assert live[-1]
  # The living basal body as opposed to increasingly needle-thin tips.
  # Radius response uses the measured physical existing visible tissue,
  # not the eventual adult diameter while the axis is a seedling.
  main=np.median(active_rad[:,:max(3,active_rad.shape[1]//2)],axis=1)
  mature=np.maximum.accumulate(main);q=mature[-1];assert q>0
  ratio=mature/q
  rel=smooth((F-first)/72.) # source illustrative elapsed emergence, not calendar age
  born_phase=(.65*smooth((ratio-.07)/.70)+.35*rel)*rel
  # Even when the current physical ring shrinks due a stored source quirk,
  # don't reverse actual acquired woody maturity in a dry season. Only
  # increasing, measured tissue enlargement may create more bark texture.
  # On slender live twigs broad relief is physically restrained.
  base=smooth((mature-.002)/(.050-.002))
  born_phase=np.maximum.accumulate(np.where(live,born_phase,0.))
  base=np.maximum.accumulate(np.where(live,base,0.))
  assert born_phase[-1]>.98 and np.min(np.diff(born_phase))>=-1.e-12
  # Continuous source frame sampling error <0.003 (dimensionless scalar).
  # These are new optical scalars only, not source owner/geometry actions.
  agekeys,ae=knots(born_phase,.0025);radkeys,re=knots(base,.0025)
  # Add independent conservative actual tissue bounds for the candidate
  # stacked optical normal responses. Blender Bump strength-distance
  # product is nominal, not physical surface displacement. The field
  # ensures even its sum stays below eight percent of every existing
  # local ring radius at all positive visible source integer dates.
  # Candidate actual authored f32 float FCurve keys used for the bound.
  def evaluate(ks):
   k=np.asarray(ks,dtype='f4').astype('f8');return np.interp(F,k[:,0],k[:,1])
  aa=evaluate(agekeys);bb=evaluate(radkeys);amp=.00020 if slug=='silk'else .00065
  response=amp*aa*bb
  cond=(response>0.)&live
  divis=np.maximum(response[cond,None],1.e-30)
  bound=np.min(active_rad[cond]/divis,axis=0)*.079 if cond.any()else np.zeros(active_rad.shape[1],dtype='f8')
  weight=np.minimum(1.,bound).astype('f4')
  virtual_product=response[:,None]*weight[None,:]
  assert np.all(virtual_product[live]<=.080*active_rad[live]+1.e-14)
  # Exact, stable mature native XYZ and curved ring station coordinates
  # stored directly from the existing final shape. Coarse shading at
  # physical unions samples one common rest-space rather than an
  # independent repeated generated cube.
  exact=r[-1].astype('f8');ec=exact.mean(1);rr0=np.sqrt(np.mean(np.sum((exact-ec[:,None,:])**2,axis=2),axis=1))
  s0=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ec,axis=0),axis=1))]
  theta=2*np.pi*np.arange(exact.shape[1])/exact.shape[1]
  axial=np.stack([np.broadcast_to(np.cos(theta)[None,:]*rr0[:,None],exact.shape[:2]),np.broadcast_to(np.sin(theta)[None,:]*rr0[:,None],exact.shape[:2]),np.broadcast_to(s0[:,None],exact.shape[:2])],axis=2).astype('f4')
  assert np.isfinite(axial).all()
  maximum_local_ratio=float(np.max(np.divide(virtual_product[live],active_rad[live],out=np.zeros_like(active_rad[live]),where=active_rad[live]>0)))
  cs=[c.get(('color',j))for j in range(4)];has=cs[0] is not None
  assert all((t is not None)==has for t in cs)
  col=np.stack(cs,axis=1) if has else None
  kind='root'if 1<=i<=6 else('trunk'if i==0 else('major'if has else'twig'))
  rr=np.asarray(active_rad[[f-1 for f in dates]])
  # Actual material has no age curve for every twig; actual virtual normal
  # envelope is the old nominal strength*distance, NOT literal geometry.
  old_amp=graphs[mn]['nominal_bump_strength']*graphs[mn]['nominal_bump_distance_m']
  small=(active_rad>0)&(active_rad<old_amp)
  crit=np.any(small,axis=1)&live
  stats[kind].append(dict(axis=i,old_no_color_action=not has,old_radius_lt_nominal_strength_distance_count=int(crit.sum()),first_positive=first,maximum_body_radius_m=q,source_first_live_basal_radius_m=float(rad[first-1,0]),source_max_one_frame_candidate_age_delta=float(np.max(np.diff(born_phase))),source_max_one_frame_candidate_radius_delta=float(np.max(np.diff(base))),native_color_red_range=None if col is None else[float(col[:,0].min()),float(col[:,0].max())]))
  rows.append(dict(axis=i,native_actor=w['native_object'],kind=kind,source_native_material=mn,source_geometry_full_key_payload_sha256=hd(r),source_geometry_dates_sha256=hd(d),candidate_mature_station_geometry_sha256=hd(r[-1]),candidate_rest_xyz_material_field_sha256=hd(r[-1]),candidate_curved_station_field_sha256=hd(axial),candidate_curved_station_reference_ring_radius_m=rr0.tolist(),candidate_curved_station_reference_ring_arclength_m=s0.tolist(),candidate_static_local_per_ring_normal_budget_weight=weight.tolist(),candidate_static_local_normal_budget_sha256=hd(np.broadcast_to(weight[:,None],exact.shape[:2]).astype('f4')),actual_maximum_new_nominal_virtual_to_current_ring_radius_ratio=maximum_local_ratio,source_native_owner_channel_fingerprint_sha256=hashlib.sha256(cj(channels)).hexdigest(),source_native_existing_color_keyframe_present=has,source_first_positive_visible_frame=first,source_max_observed_body_radius_m=q,source_native_root_basal_body_radius_mm_at_dates=(rr[:,0]*1000).tolist() if i<=6 else None,source_native_body_radius_mm_at_dates=(main[[f-1 for f in dates]]*1000).tolist(),source_old_color_RGBA_at_dates=None if col is None else col[[f-1 for f in dates]].tolist(),candidate_living_tissue_age_keys=agekeys,candidate_body_physical_radius_response_keys=radkeys,actual_candidate_integer_max_approx_error=[ae,re],actual_candidate_max_original_exact_integer_scalar_jump=[float(np.max(np.diff(born_phase))),float(np.max(np.diff(base)))],actual_old_positive_visible_dates_with_any_local_radius_less_than_nominal_old_strength_distance=int(crit.sum()),candidate_age_at_dates=born_phase[[f-1 for f in dates]].tolist(),candidate_radius_at_dates=base[[f-1 for f in dates]].tolist()))
expect={'jac':{'Jacaranda V2 • green-grey live shoot to pale mature bark':62,'Native green-gray current twig':740},'silk':{'Silk V3 • sappy cambium to mature bark':54,'Native green-gray current twig':522}}[slug]
assert dict(assign)==expect
def quant(x):return np.quantile(x,[0,.1,.5,.9,1]).tolist()
summary={k:dict(axes=len(r),old_no_color_action_count=sum(x['old_no_color_action']for x in r),old_axis_dates_with_local_radius_less_than_nominal_virtual_bump=sum(x['old_radius_lt_nominal_strength_distance_count']for x in r),actual_first_visible_basal_radius_mm_quantile=[v*1000 for v in quant([x['source_first_live_basal_radius_m']for x in r])],actual_max_body_radius_mm_quantile=[v*1000 for v in quant([x['maximum_body_radius_m']for x in r])],actual_largest_one_frame_candidate_age_jump=max(x['source_max_one_frame_candidate_age_delta']for x in r),actual_largest_one_frame_candidate_radius_jump=max(x['source_max_one_frame_candidate_radius_delta']for x in r))for k,r in stats.items()}
out=dict(scope='Actual source native active material and strict local physical normal-response bound, original owner color/scale/visibility FCurves and previously independent stock-proven all-date woody native key payloads. Correct optical age/material response candidate only. Nominal strength*distance is a scale comparison, not actual rendered bump displacement. The model uses source-relative illustrative tissue maturation, not real elapsed botanical age. No native execution, source mutation or optical acceptance.',species=a['species'],species_slug=slug,source_master_sha256=M,source_author_sha256=A,source_stock_receipt_sha256=G['stock'],source_exact_original_ring_archive_sha256=sha(archive),source_dates=dates,actual_wood_axis_count=len(rows),actual_all_native_owner_actions_distinct=len(acts)==len(rows),actual_mat_assignments=dict(assign),actual_old_native_material_graph_numeric_census=graphs,actual_class_summary=summary,candidate_source_fcurve_rows=rows,actual_new_candidate_age_and_support_scalar_monotonic_across_all840_integer_dates=True,actual_candidate_uses_original_visible_source_tissue_only=True,candidate_nominal_stack_total_budget_m=.00020 if slug=='silk'else .00065,actual_every_candidate_positive_visible_integer_nominal_normal_budget_at_most_8percent_local_ring_radius=True,actual_candidate_max_aggregate_nominal_normal_budget_to_source_ring_ratio=max(q['actual_maximum_new_nominal_virtual_to_current_ring_radius_ratio']for q in rows),actual_all_old_wood_owner_and_season_source_unmodified=True)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
