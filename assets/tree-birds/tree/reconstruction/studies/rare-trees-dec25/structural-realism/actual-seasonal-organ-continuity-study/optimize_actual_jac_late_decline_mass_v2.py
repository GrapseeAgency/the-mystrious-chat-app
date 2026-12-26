"""Source-only actual endpoint-weighted cohort flux optimization.
A longer per-leaf withdrawal initially worsened collective 12-frame
loss; reject that candidate. Optimize only monotonic chronology map from
real observed old site mass rank, fixed bounded gentle transition spans.
Forecast only; true exact native input trajectory replay of all six
chunks is still required, no renderer or source geometry change.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.optimize import linprog
assert len(sys.argv)==2
folder=Path(sys.argv[1]);p=folder/'actual-jac-late-leaf-cohort-plan-attempt1/jac.json';cfile=folder/'actual-seasonal-census-v2-attempt1/jac.json';proof=folder/'actual-jac-late-leaf-complete-source-attempt1/receipt.json'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
assert sha(proof)=='e6a9ee0f1828c525e8e7012d765531164c8b9d941fb5c61a88b821ee2b1d25e8'
q=read(p);c=read(cfile);pr=read(proof);assert pr['exact_actual_source_cohort_plan_sha256']==sha(p)
rows=q['actual_each_existing_leaf_site_plan'];r=[x['actual_two_existing_site_plan'][0]for x in rows]
a=np.array([x['actual_original_endpoint_start']for x in r]);b=np.array([x['actual_original_endpoint_end']for x in r]);rank=np.array([x['old_source_weighted_cohort_rank']for x in r]);active=np.array([not x['unchanged']for x in r])
aa=a.max(1);bb=b.max(1);bad=(a.argmax(1)!=b.argmax(1))&(aa>0)&(bb>0)
T=np.arange(702.,775.)[:,None];den=c['actual_organ_class_witness']['leaf']['actual_visible_squared_proxy_peak']
span=np.array([x['new_end']-x['new_begin']for x in r]);j=np.clip((span-22)/6.,0,1)
m0=2*np.sum(aa[active]*(aa[active]-bb[active]));m1=np.sum((aa[active]-bb[active])**2);m2=m0-m1;assert m2>0.
target=pr['actual_old_new_max_12_native_frame_decline_proxy'][0]['relative_to_original_global_peak_squared_scale_mass']
old_curve=np.asarray(pr['actual_old_and_new_crown_squared_scale_proxy'][:len(pr['actual_all_changed_integer_source_dates'])]);target1=float(np.max(old_curve[:72]-old_curve[1:73])/den)
def smooth(x):
 u=np.clip(x,0.,1.);return u*u*(3-2*u)
def evaluate(st,d):
 u=smooth((T-st[None,:])/d[None,:]);z=aa*(1-u)+bb*u
 if bad.any():
  x=a[bad][None,:,:]*(1-u[:,bad,None])+b[bad][None,:,:]*u[:,bad,None];z[:,bad]=x.max(2)
 y=np.sum(z*z,axis=1);return float(np.max(y[:-12]-y[12:])/den),float(np.max(y[:-1]-y[1:])/den),y
allc=[];best=None
for dur0 in (18.,18.5,19.,20.):
 for var in (0.,.5,1.):
  d=dur0+var*j;d[~active]=72.
  for maxmass in (.06,.10,.16,.22):
   x=np.arange(0.,72-dur0-var+.01,1.)
   U=smooth((np.arange(73)[:,None]-x[None,:])/(dur0+.5*var))
   # Weighted real endpoint-based aggregate response, not fabricated
   # generic canopy area. Exact actor vector forecast follows.
   L=(m0*U-m1*U**2)/den;D=np.vstack([(L[12:]-L[:-12])/target,(L[1:]-L[:-1])/target1]);n=len(x)
   fit=linprog(np.r_[np.zeros(n),1.],A_ub=np.c_[D,-np.ones(len(D))],b_ub=np.zeros(len(D)),A_eq=np.r_[np.ones(n),0.][None,:],b_eq=[1.],bounds=[(0,maxmass)]*n+[(0.,2.)],method='highs')
   if not fit.success:continue
   w=fit.x[:-1];cum=np.cumsum(w);idx=np.clip(np.searchsorted(cum,rank,side='right'),0,n-1);left=np.r_[0.,cum[:-1]]
   spread=np.clip((rank-left[idx])/np.maximum(w[idx],1.e-10),0.,1.)-.5
   # Continuous monotonic within occupied source start bins. Individual
   # starts remain not before 702 and finishes not after 774.
   st=702+np.clip(x[idx]+.5*spread,0.,None);st=np.minimum(st,774-d);st[~active]=702.
   score,one,yy=evaluate(st,d)
   v=dict(source_min_duration=dur0,source_duration_variation=var,maximum_source_start_rank_bin_mass=maxmass,forecast_max_12_frame_decline=score,forecast_max_one_frame_decline=one,lp_approximate_optimum=fit.fun)
   allc.append(v)
   # Require at least 18 measured source frames individual easing,
   # minimize exact per-site-vector forecast collective loss.
   if best is None or (max(score/target,one/target1),score,one)<(max(best[0]/target,best[1]/target1),best[0],best[1]):best=(score,one,v,st.copy(),d.copy(),yy.copy())
assert best is not None
score,one,v,st,d,yy=best
assert np.all(st>=702)and np.all(st+d<=774+1.e-9)
out=dict(scope='Actual native source endpoint-weighted collective decline forecast using previous exact source plan and previous all-half-date held candidate receipt. No native or true new candidate full replay. Monotone source rank mapped into existing time window; actual prior first/late dry endpoints preserved, no geometry edits. Select only if exact full replay passes no collective regression.',source_master_sha256=q['source_master_sha256'],source_author_sha256=q['source_author_sha256'],exact_original_late_plan_sha256=sha(p),exact_previous_held_full_source_proof_sha256=sha(proof),actual_original_collective_12_frame_decline=target,actual_original_collective_single_frame_decline=target1,previous_held_candidate_collective_decline=pr['actual_old_new_max_12_native_frame_decline_proxy'][1]['relative_to_original_global_peak_squared_scale_mass'],forecast_best_collective_decline=score,forecast_best_collective_one_frame_decline=one,forecast_objective_result=v,forecast_all_parameter_results=allc,forecast_exact_source_endpoint_vector_aggregate_curve=yy.tolist(),actual_candidate_actor_start_end_rows=[dict(actor=x['actor'],begin=float(st[i]),end=float(st[i]+d[i]))for i,x in enumerate(rows)],forecast_may_become_candidate=bool(score<target-.001 and one<=target1+.0001))
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
