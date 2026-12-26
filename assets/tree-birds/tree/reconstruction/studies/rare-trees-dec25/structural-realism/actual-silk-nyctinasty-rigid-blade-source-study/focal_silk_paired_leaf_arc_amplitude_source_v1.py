"""Distinct source-only partial arc recovery for exact previously held
opposed leaflet pairs. Existing six safe full-arc groups stay exact.
Only reduced amplitude in previously held pairs; all surrounding donor
triangles and both fans at every same source sample. No whole-donor or
actual native contact/visual claim. Reuses exact cached recipe source.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,folder):
 p=folder/'actual-focal-paired-blade-full-surrounding-source-v2-attempt1/proof.json';cache=folder/'actual-focal-paired-blade-full-surrounding-source-attempt1/actual-original-recipe-donor03-readable-source-forecast.json';s=folder/'replay_existing_silk_leaf_source_fold_correction_v2.py';k=folder/'actual_source_nyctinasty_rotational_correction_kernel_v2.py';ct=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py'
 assert [sha(z)for z in (p,cache,s,k,ct)]==['5bfbd9e6f38784798ee1267a73fc20df86367a8bdaad0f5d2742c2ee1b104f27','931610188ef5d5e5a1847b847527a5ed2dff9c4107adb94749c52843ee820061','5543c98968e22ec81e03fd5c4d8b1c39d88026a0bc9f3acfada62bdc3fb948e6','a3f2c4fe78e6829c2902273471588fea25002accd0a404e27ef18c56ba957023','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8']
 P=json.loads(p.read_text());R=json.loads(cache.read_text());F={'__name__':'source_focal'};K={};Z={};exec(compile(s.read_bytes(),s.name,'exec'),F);exec(compile(k.read_bytes(),k.name,'exec'),K);exec(compile(ct.read_bytes(),ct.name,'exec'),Z)
 b=np.asarray(R['original_recipe_basis_xyz_m'],dtype='f8');q=np.asarray(R['original_recipe_fold_xyz_m'],dtype='f8');f=[tuple(x)for x in R['original_faces']];scale=np.asarray(R['source_native_scale_xyz']);G,C,rows,endpoint=K['field'](b,q,R['source_P'],R['source_N'],scale);n=len(b)
 t=np.asarray(P['candidate_source_sample_values']);assert np.array_equal(t,np.array(sorted(set(np.linspace(0.,1.,17).tolist()+[.82]))))
 old=np.array([b*(1.-z)+q*z for z in t]);new=np.array([K['value'](b,q,C,z)for z in t]);tf=[F['face_triangles'](f,G,n,j)for j in (0,1)];grp=tf[0][2];assert np.array_equal(grp,tf[1][2])
 initial=P['source_focal_initial_blade_group_ids'];full=set(P['source_focal_accepted_blade_group_ids']);held=set(P['source_focal_held_blade_group_ids']);assert set(initial)==full|held and not(full&held)
 lo=np.minimum(old.min(0),new.min(0));hi=np.maximum(old.max(0),new.max(0));L=np.array([lo[a:a+m].min(0)for a,m,*_ in G]);H=np.array([hi[a:a+m].max(0)for a,m,*_ in G])
 pairs=set()
 for i in initial:
  for j in np.flatnonzero((np.arange(len(G))!=i)&np.all((L[i]<=H+2.e-7)&(L<=H[i]+2.e-7),axis=1)):pairs.add(tuple(sorted((i,int(j)))))
 pairs=sorted(pairs);assert len(pairs)==P['candidate_source_all_surrounding_group_pair_count']
 ps=[F['tri_pairs'](z[0],z[1],pairs)for z in tf]
 weight=np.zeros(len(G),dtype='f8');weight[list(full)]=1.;weight[list(held)]=.5;history=[]
 for i in range(4):
  a=weight[grp];v=old+(new-old)*a[None,:,None];active=a>0.
  bad,nc,oc,tests,details=F['contact'](v,old,active,tf,ps,Z['sat']);history.append(dict(iter=i,source_new_local_pairs=nc,source_old_kept_pairs=oc,source_full_surrounding_candidate_narrow_phase_tests=tests,source_group_contact_rows=details))
  if nc==0:break
  h=set(bad)&held;assert h
  for x in list(h):
   r=G[x];h.update(z for z in held if G[z][2]=='blade'and G[z][3]==r[3]and G[z][5]==r[5])
  for x in h:
   oldw=weight[x];assert oldw in (.25,.5)
   weight[x]=.25 if oldw==.5 else 0.
 assert history[-1]['source_new_local_pairs']==0 and np.all(weight[list(full)]==1)
 a=weight[grp];corr=(C*a[None,:,None]).astype('f4');assert not np.any(corr[:,a==0])
 met=[]
 for x in initial:
  j=G[x][0];assert not np.any(corr[:,j])
  ids=np.arange(j,j+7);p0=b[ids]/scale;bas=np.linalg.norm(p0[:,None,:]-p0[None,:,:],axis=2);sel=bas>1.e-6;err=[]
  for w in (0.,weight[x]):
   e=0.
   for j0 in range(len(t)):
    vv=(old[j0,ids]+(new[j0,ids]-old[j0,ids])*w)/scale
    e=max(e,float(np.max(abs(np.linalg.norm(vv[:,None,:]-vv[None,:,:],axis=2)[sel]/bas[sel]-1.))))
   err.append(e)
  met.append(dict(original_source_blade_group=x,source_candidate_true_arc_weight=float(weight[x]),source_old_new_max_original_metric_blade_edge_length_error=err))
 return dict(scope='Exact cached pinned original source recipe focal donor03. Partial true arc recovery for previously held opposite leaflet pairs while preserving six already-safe full-arc groups. Every exact original source sample and potentially surrounding source donor triangle both fans, no new sampled local intersections. Actual native endpoints/full donor/optical and continuous contact proof pending, no native decode/launch.',source_exact_prior_focal_proof_sha256=sha(p),source_exact_prior_recipe_cache_sha256=sha(cache),source_native_original_basis_sha256=P['actual_native_original_basis_sha256'],source_native_original_target_sha256=P['actual_native_original_fold_target_sha256'],source_focal_candidate_arc_weight_rows=met,source_focal_corrected_blade_groups_count=sum(weight[i]>0 for i in initial),source_focal_full_arc_blade_groups_count=sum(weight[i]==1 for i in initial),source_focal_half_arc_blade_groups_count=sum(weight[i]==.5 for i in initial),source_focal_quarter_arc_blade_groups_count=sum(weight[i]==.25 for i in initial),source_focal_held_original_count=sum(weight[i]==0 for i in initial),source_sample_values=t.tolist(),source_same_surrounding_group_pairs=len(pairs),source_contact_rounds=history,source_final_sampled_new_contacts=0,source_corrective_forecast_field_hashes=[hd(corr[i])for i in range(1,K['NSTEP'])],source_actual_leaflet_anchor_deltas_all_zero=True,source_actual_no_native_decode_or_launch=True)
if __name__=='__main__':
 assert len(sys.argv)==3
 r=main(Path(sys.argv[1]),Path(sys.argv[2]))
 print(json.dumps(r,ensure_ascii=False,separators=(',',':'),default=lambda z:z.item()if isinstance(z,np.generic)else str(z)))
