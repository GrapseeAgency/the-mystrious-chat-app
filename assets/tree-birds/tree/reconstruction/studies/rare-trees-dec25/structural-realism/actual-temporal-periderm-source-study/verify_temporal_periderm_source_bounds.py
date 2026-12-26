"""Independent compact actual-source verifier. Uses the exact previous
V2 successful RNA/age rows and V4 proposed extension, not a retry of the
full V4 source computation. Compute every integer ring radius by the
quadratic squared-radius identity instead of allocating the 840 complete
native vertex poses. Recheck both kinds of source material field and
original owner source curves, all stored native absolute C0 pose keys.
No source save, Blender or shader rendering.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==3
B=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
folder=B/'structural-realism/actual-temporal-periderm-source-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
p=folder/'audit_actual_wood_periderm_temporal_source_v4.py';assert sha(p)=='aadc1cb612b2c63a357df1a9761de0841f6475b4441fb16bf8ba11caa2e1d937'
v2=folder/'actual-periderm-v2-attempt2'/(slug+'.json');v4=folder/'actual-periderm-v4-attempt1'/(slug+'.json')
V2={'jac':'a4aa863a0a8da0ebdc136f8f63105ea6b1673707bbd462e9c87695c9157c66de','silk':'a8f5cbe1fde0c546ac030cfcc00fa2a73d619d2608b0c10914a6f1630ffe1860'};V4={'jac':'025d585e7857682752028ca0a730b8b802e84786ab8eb002454e8aa31f83b908','silk':'7d252fc1b27784178a864e5c25340056551421e6f1d215bc6deaad15a92a5e8d'}
assert sha(v2)==V2[slug] and sha(v4)==V4[slug];old=json.loads(v2.read_text());q=json.loads(v4.read_text())
text=p.read_text();marker='\nrows=[];assign=collections.Counter()';assert text.count(marker)==1
N={'__name__':'actual_exact_native_rna_input_only'};sys.argv=[str(p),str(B),slug];exec(compile(text.split(marker)[0],p.name,'exec'),N)
assert q['source_master_sha256']==old['source_master_sha256']==N['M'] and q['source_author_sha256']==old['source_author_sha256']==N['A'] and q['source_exact_original_ring_archive_sha256']==old['source_exact_original_ring_archive_sha256']==sha(N['archive'])
F=N['F'];W=N['W'];oo=N['objs'];O=N['O'];keys=0;tests=0;maxratio=0.;minm=1.;countzero=0;maxsteps=0.;ages=[]
def smooth(x):t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def evalkeys(ks):
 k=np.asarray(ks,dtype='f4').astype('f8');assert len(k)>1 and k[0,0]==1 and k[-1,0]==840 and np.all(np.diff(k[:,0])>0)and np.min(np.diff(k[:,1]))>=0
 return np.interp(F,k[:,0],k[:,1])
with np.load(N['archive'],allow_pickle=False)as z:
 for i,w in enumerate(W):
  r0=old['candidate_source_fcurve_rows'][i];r=q['candidate_source_fcurve_rows'][i]
  assert i==r['axis']==r0['axis'] and r['native_actor']==w['native_object']and all(r[k]==v for k,v in r0.items())
  d=z['axis_%04d_dates'%i];vv=z['axis_%04d_rings'%i];keys+=len(d)
  assert hd(vv)==r['source_geometry_full_key_payload_sha256']and hd(d)==r['source_geometry_dates_sha256'] and hd(vv[-1])==r['candidate_rest_xyz_material_field_sha256']
  _,c,paths=N['raw_action'](oo[w['native_object']]);assert hashlib.sha256(N['cj'](paths)).hexdigest()==r['source_native_owner_channel_fingerprint_sha256']
  exist=c['hide_render',0]<.5;assert np.array_equal(exist,c['hide_viewport',0]<.5)
  if ('scale',0)in c:
   scale=c['scale',0];assert np.array_equal(scale,c['scale',1])and np.array_equal(scale,c['scale',2])
  else:
   assert N['fl'](oo[w['native_object']],O,'size[3]')==[1.]*3
   scale=np.ones(len(F))
  live=exist&(scale>0.);assert live.any()and int(F[np.flatnonzero(live)[0]])==r['source_first_positive_visible_frame']
  # Norm of interpolated centered native ring: quadratic identity,
  # independent of original dense integer vertex-space interpolation.
  x=vv.astype('f8');xx=x-x.mean(2)[:,:,None,:]
  u=np.mean(np.sum(xx**2,axis=3),axis=2);cross=np.mean(np.sum(xx[:-1]*xx[1:],axis=3),axis=2)
  j=np.clip(np.searchsorted(d,F,side='right'),1,len(d)-1)
  t=np.clip((F-d[j-1])/(d[j]-d[j-1]),0.,1.)[:,None]
  sq=(1-t)**2*u[j-1]+2*(1-t)*t*cross[j-1]+t*t*u[j]
  assert np.min(sq)>-1.e-20
  rad=np.sqrt(np.maximum(sq,0.))*scale[:,None]
  p0=np.where(live[:,None],rad,0.)
  main=np.median(p0[:,:max(3,p0.shape[1]//2)],axis=1);mature=np.maximum.accumulate(main)
  a0=.65*smooth((mature/mature[-1]-.07)/.70)+.35*smooth((F-r['source_first_positive_visible_frame'])/72.)
  a0=np.maximum.accumulate(np.where(live,a0*smooth((F-r['source_first_positive_visible_frame'])/72.),0.))
  b0=np.maximum.accumulate(np.where(live,smooth((mature-.002)/(.050-.002)),0.))
  aa=evalkeys(r['candidate_living_tissue_age_keys']);bb=evalkeys(r['candidate_body_physical_radius_response_keys'])
  err=max(float(np.max(abs(aa-a0))),float(np.max(abs(bb-b0))))
  assert err<.0025002 and np.all(np.isfinite(aa))and np.all(np.isfinite(bb))
  g=aa*bb*q['candidate_nominal_stack_total_budget_m']
  z0=np.asarray(r['candidate_static_local_per_ring_normal_budget_weight'],dtype='f4');assert len(z0)==vv.shape[1]and min(z0)>=0 and max(z0)<=1
  assert hd(np.broadcast_to(z0[:,None],vv.shape[1:3]).astype('f4'))==r['candidate_static_local_normal_budget_sha256']
  g2=g[:,None]*z0[None,:];assert np.all(g2[live]<=.08*rad[live]+1.e-14)
  ratio=float(np.max(np.divide(g2[live],rad[live],out=np.zeros_like(rad[live]),where=rad[live]>0.)))
  # Original dense and independently derived quadratic witness may
  # differ below numerical roundoff; no relaxation of actual 8% ceiling.
  assert abs(ratio-r['actual_maximum_new_nominal_virtual_to_current_ring_radius_ratio'])<1.e-7
  maxratio=max(maxratio,ratio);tests+=int(live.sum())*len(z0)
  countzero+=int(not np.any(g2));maxsteps=max(maxsteps,err)
  end=x[-1];cent=end.mean(1);rs=np.sqrt(np.mean(np.sum((end-cent[:,None,:])**2,axis=2),axis=1));s0=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))]
  theta=2*np.pi*np.arange(end.shape[1])/end.shape[1]
  station=np.stack([rs[:,None]*np.cos(theta)[None,:],rs[:,None]*np.sin(theta)[None,:],np.broadcast_to(s0[:,None],end.shape[:2])],axis=2).astype('f4')
  assert hd(station)==r['candidate_curved_station_field_sha256']
  assert np.array_equal(rs,np.asarray(r['candidate_curved_station_reference_ring_radius_m']))and np.array_equal(s0,np.asarray(r['candidate_curved_station_reference_ring_arclength_m']))
  ages.append((float(aa[-1]),float(bb[-1])))
assert keys==(31427 if slug=='jac'else 22731)and len(W)==len(q['candidate_source_fcurve_rows'])
out=dict(scope='Actual independent quadratic native source ring-radius replay, all source integer dates. Native SDNA old actor FCurves, exact old native shape-key archive, exact candidate V4 readable payload and verified actual all prior V2 fields. Strict relative nominal Bump amplitude bound, no Blender or optical claim. Jac V4 full generator exited124 after writing complete JSON; this separate algorithm verifies all candidate rows instead of treating its timeout as a pass.',species_slug=slug,source_master_sha256=N['M'],source_author_sha256=N['A'],actual_v2_successful_source_sha256=sha(v2),actual_v4_candidate_payload_sha256=sha(v4),actual_v4_generator_exit_code=124 if slug=='jac'else 0,actual_all_original_v2_source_fields_exact=True,actual_all_old_native_axis_count=len(W),actual_old_native_keys=keys,actual_native_integer_ring_radius_bound_tests=tests,actual_maximum_candidate_nominal_normal_to_native_current_radius_ratio=maxratio,actual_all_nominal_normal_budgets_within_eight_percent=True,actual_max_scalar_source_sampling_error=maxsteps,actual_no_candidate_normal_response_axis_count=countzero,actual_native_fixed_mature_and_curved_station_fields_verified=True,actual_all_existing_native_geometry_actions_untouched=True,actual_all_true_source_integer_checks_pass=True)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
