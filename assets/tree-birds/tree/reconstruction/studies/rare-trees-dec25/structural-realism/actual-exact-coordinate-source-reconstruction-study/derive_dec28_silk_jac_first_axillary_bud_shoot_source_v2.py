"""Actual source first lateral f31+ transition. Original owner emergence,
centerline endpoints/material parent .09, and source age keys unchanged.
Correct double-attenuated needle-like source radius with rounded genuine
axillary-bud-to-young green shoot envelope, measured host support and prior
species botanical bound. No old historical reconstruction or native claim.
Jac later physical height field absent, so its branch remains pre-affine.
"""
from pathlib import Path
import sys,json
import numpy as np
from audit_dec28_silk_jac_first_lateral_emergence_exact_owner_v1 import D,R,need,sha,hd,sample,unit,hits,K
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs
from compose_dec28_jac_f15_curved_cylindrical_hypocotyl_v3 import smooth,rotate
def active(P):
 c=P.mean(1);d=np.linalg.norm(np.diff(c,axis=0),axis=1);L=int(np.flatnonzero(d>max(d)*.01)[-1]+1);assert L>=1 and L<=12
 return c[:L+1],d[:L],L
def first_exit(C,tri):
 ds=np.linalg.norm(np.diff(C,axis=0),axis=1);base=0.
 # Material centerline inside the true parent before first physical exit.
 for j,z in enumerate(ds):
  if z<=1e-12:continue
  r=hits(tri,C[j],unit(C[j+1]-C[j]));v=r[r<=z+1e-10]
  if len(v):return base+float(v[0])
  base+=z
 return None
def interp_poly(C,d,t):
 arc=np.r_[0,np.cumsum(d)];i=min(len(d)-1,max(0,int(np.searchsorted(arc,t,'right'))-1));u=(t-arc[i])/d[i];return (1-u)*C[i]+u*C[i+1],unit(C[i+1]-C[i]),i,u
def build(P,C,d,L,exit,hostR,bound):
 # Same centerline, old source radius is lower bound, bud emerges in
 # rounded form before the support can extend into a true lateral stem.
 total=float(d.sum());exposed=max(0.,total-exit)
 oldrad=np.linalg.norm(P[:L+1]-C[:,None],axis=2).mean(1)
 amp=min(bound,.30*hostR);opening=smooth(exposed/(2*amp));base=max(float(oldrad[0]),amp*opening)
 # Preserve all original longitudinal source material centers. Shape rings
 # sampled on original line segments (never extending beyond old tip).
 # Distal last cap center is original actual active-tip center.
 # Blend the rounded bud into slender but living stem without a needle.
 ln=np.r_[0,np.cumsum(d)];ts=sorted(set(np.linspace(0,total,25)[:-1].tolist()+[x for x in ln[1:-1]if x<total]+[exit,max(exit,total-.5*base),max(exit,total-.18*base)]))
 ts=[z for i,z in enumerate(ts)if z<total-1e-10 and (i==0 or z-ts[i-1]>max(1e-8,total*1e-5))]
 V=[];T=[];N=11;prior=None;basis0=P[0,0]-C[0]
 for k,s in enumerate(ts):
  c,a,i,u=interp_poly(C,d,s)
  if k==0:
   U=unit(basis0-a*(basis0@a));old=a
  else:U=rotate(U,old,a);old=a
  W=unit(np.cross(a,U));x=s/total;orad=(1-u)*oldrad[i]+u*oldrad[i+1]
  # Rounded outer bud in the first physical exposed interval; later new
  # shoot tapers from its measured cambial shoulder, no source tip extension.
  cur=max(0.,s-exit);ratio=cur/max(exposed,1e-12)
  if exposed<=2*amp:
   bump=math_sin(min(1.,max(0.,ratio))*np.pi)**.62 if s>=exit else .45
   support=base*(.32+.68*bump)
  else:
   support=base*(.25+.75*(1-x)**.65)
  cap=max(.16,min(1.,(total-s)/max(.72*base,1e-12)))
  r=max(float(orad),support)*cap
  start=len(V);V.extend((c+r*(np.cos(np.arange(N)*2*np.pi/N)[:,None]*U+np.sin(np.arange(N)*2*np.pi/N)[:,None]*W)).tolist())
  if prior is not None:
   for j in range(N):
    h=(j+1)%N;T.extend(((prior+j,prior+h,start+h),(prior+j,start+h,start+j)))
  prior=start
 a=len(V);V.append(C[0].tolist());T.extend((a,(j+1)%N,j)for j in range(N))
 b=len(V);V.append(C[-1].tolist());T.extend((b,prior+j,prior+(j+1)%N)for j in range(N))
 P=np.asarray(V,dtype='f4');T=np.asarray(T,dtype='i4');E=np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2)
 return P,T,dict(actual_physical_or_pre_affine_source_centerline_length_m=total,actual_old_source_parent_exit_arc_m=exit,actual_exposed_source_length_m=exposed,actual_actual_old_base_radius_m=float(oldrad[0]),actual_new_young_cambial_radius_bound_m=amp,actual_new_actual_base_radius_m=base,actual_anatomical_stage='rounded emerging axillary bud'if exposed<=2*amp else 'elongating living green lateral',actual_original_source_active_tip_exact=True,actual_new_source_ring_count=len(ts),actual_source_active_ring_count=L+1)
def math_sin(x):return float(np.sin(x))
def main(out):
 a=need(D/'DEC28-SILK-JAC-FIRST-LATERAL-EMERGENCE-EXACT-OWNER-v1.json','cf93d99a21f5e7de033d0c33a22c73b657eefb69601cbe2bce92c1d6d5e9c15c');A=json.loads(a.read_bytes());g=need(D/'actual-silk-young-vertical-growth-field-v1.json','0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2');prior=need(D/'dec28-silk-jac-first-axillary-bud-shoot-source-v1/first-axillary-bud-shoot-source-receipt.json','052f1464dc2633e8bed1adc82db9fb67cac10227b511fcfa67ece26f78006236');assert json.loads(prior.read_bytes())['actual_sampled_branch_source_pass'];G=json.loads(g.read_bytes());clock=np.asarray(G['actual_positive_monotone_growth_clock'],dtype='f4');plane=G['actual_fixed_initial_original_ground_plane_m'];assert hd(clock)==G['actual_growth_clock_sha256']
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);tf=[Q['indices'](13,11,k)for k in(0,1)];allrows={};arr={};held=[]
 for sp,i,raw,ph,oh in (
 ('silk',451,'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a','8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'),
 ('jac',583,str((D/'dec28-system-corrected-ring-source-jac-v1/corrected-coordinate-reconstruction-candidate.npz').relative_to(R)),'1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849','92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b')):
  rp=need(R/raw,ph);op=need(D/f'dec28-system-owner-curve-source-{sp}-v1/owner-curve-archive-reconstruction-candidate.npz',oh);Z=np.load(rp,allow_pickle=False);O=np.load(op,allow_pickle=False)
  d=Z['axis_0000_dates'];v=Z['axis_0000_rings'];cd=Z[f'axis_{i:04d}_dates'];cv=Z[f'axis_{i:04d}_rings'];od=O[f'axis_{i:04d}_dates'];sc=O[f'axis_{i:04d}_uniform_scale'];loc=O[f'axis_{i:04d}_location'];assert list(od[:2])==[1,31]and sc[1]==0
  rows=[]
  for f in(31.,31.5,32.,33.,34.,35.,35.125,35.25,35.375,35.5,35.625,35.75,35.875,36.,38.,40.,43.5,48.,56.,70.):
   B=sample(d,v,f);q=float(sample(od,sc,f));P=q*sample(cd,cv,f)+sample(od,loc,f)
   if not q:rows.append(dict(frame=f,actual_original_source_owner_zero=True));continue
   field=float(np.interp(f,clock[:,0],clock[:,1]))if sp=='silk'else None
   if field is not None:
    for t in(B,P):t[...,2]=plane+np.minimum(t[...,2]-plane,0.)+field*np.maximum(t[...,2]-plane,0.)
   C,ds,L=active(P);tri=B.reshape(-1,3);cent=B.mean(1);hostR=float(np.mean(np.linalg.norm(B[1]-cent[1],axis=1)));ex=[first_exit(C,tri[t])for t in tf]
   if all(x is None for x in ex):
    rows.append(dict(frame=f,actual_original_owner_scale=q,actual_original_active_tip_source_m=C[-1].tolist(),actual_no_exterior_source_centerline=True,actual_original_active_source_length_m=float(ds.sum()),actual_original_interior_source_retained_no_new_geometry=True));continue
   if any(x is None for x in ex):held.append([sp,f,'inconsistent actual source fan exit']);continue
   exit=max(ex);assert exit<=ds.sum()+1e-10
   # Albizia tiny rounded adult twig bud ~1mm wide from KPU; use as
   # conservative upper bound, never a measured seedling size. Jac lacks
   # physical height field: only proportional .3 actual parent source
   # radius, not a millimetre biological measurement.
   bound=.0005 if sp=='silk'else .3*hostR
   W,T,stat=build(P,C,ds,L,exit,hostR,bound);actual=W.astype('f8')[T]
   n,h=pairs(actual,actual,Q);aa,bb=h[:,0],h[:,1];ok=(aa<bb)&~np.any(T[aa,:,None]==T[bb,None,:],axis=(1,2));bad=h[ok]
   n_self=n
   if len(bad):held.append([sp,f,'new lateral self',len(bad)])
   checks=[]
   for fan,t in enumerate(tf):
    ptri=tri[t];n,h=pairs(actual,ptri,Q);w=[];dtest=[]
    # Finite parent collar crossings only before measured centerline
    # exit plus two local support radii; later reentry always held.
    for aa,bb in h:
     cp=Q['contact_points'](actual[aa],ptri[bb]);w.extend(cp.tolist())
     if not len(cp):dtest.append([int(aa),int(bb)])
    # Nearest centerline station for actual contact points.
    if dtest:
     from derive_dec28_jac_f15_fresh_grounded_actual_root_axes_v3 import closest_triangle_pair
     for aa,bb in dtest:
      cp=closest_triangle_pair(actual[aa],ptri[bb])
      if float(np.linalg.norm(cp[0]-cp[1]))>Q['TOL']:held.append([sp,f,fan,'root SAT-only nearest gap'])
      w.extend(cp.tolist())
    w=np.asarray(w).reshape(-1,3);arc=np.r_[0,np.cumsum(ds)];stations=[]
    for cp in w:
     u=np.clip(np.einsum('ij,ij->i',cp-C[:-1],np.diff(C,axis=0))/(ds*ds),0,1);closest=C[:-1]+u[:,None]*np.diff(C,axis=0);j=int(np.argmin(np.linalg.norm(closest-cp,axis=1)));stations.append(float(arc[j]+u[j]*ds[j]))
    maxs=max(stations,default=-1.);limit=ex[fan]+2*stat['actual_new_young_cambial_radius_bound_m']
    if not len(h)or maxs>limit:held.append([sp,f,fan,'lost physical cambial collar or distal reentry',maxs,limit])
    checks.append(dict(fan=fan,actual_parent_contact_narrow_pairs=n,actual_parent_contact_count=len(h),actual_parent_contact_max_source_arc_m=maxs,actual_finite_proximal_support_limit_m=limit))
   tag=f'{sp}_f{f:g}';arr[tag+'_candidate_world']=W;arr[tag+'_candidate_triangles']=T
   stat.update(frame=f,actual_exact_original_owner_scale=q,actual_young_height_field_scale=field,actual_old_source_parent_ray_exits_m=ex,actual_new_strict_self_narrow_pairs=n_self,actual_new_strict_self_contacts=len(bad),actual_both_source_parent_contact_checks=checks,actual_candidate_world_sha256=hd(W),actual_candidate_triangles_sha256=hd(T))
   rows.append(stat)
  allrows[sp]=rows
 result=dict(scope='Actual original first branch owner onset and material station .09 preserved. Distinct source physical rounded emerging axillary bud and supported growing lateral on exact original centerline, no new branch/clock. Albizia mature twig bud small rounded ~1mm wide upper bound https://plantdatabase.kpu.ca/Plant/alju and https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=166. Jac physical affine later field missing; source pre-affine only. Existing neighbor actual juvenile leaf clock/host contact, physical root/terrain and full continuous growth held, no native visual claims. This branch source is separate from fresh earlier reference-driven cotyledon stage and original archived actor source.',source_witness_sha256=sha(a),prior_selected_source_receipt_sha256=sha(prior),silk_height_field_sha256=sha(g),actual_sampled_branch_source_pass=not held,actual_held=held,rows=allrows)
 assert not out.exists();out.mkdir()
 if not held:
  ar=out/'first-axillary-bud-shoot-source.npz';np.savez_compressed(ar,**arr);result.update(actual_source_array_sha256=sha(ar),actual_source_array_bytes=ar.stat().st_size)
 rec=out/'first-axillary-bud-shoot-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
