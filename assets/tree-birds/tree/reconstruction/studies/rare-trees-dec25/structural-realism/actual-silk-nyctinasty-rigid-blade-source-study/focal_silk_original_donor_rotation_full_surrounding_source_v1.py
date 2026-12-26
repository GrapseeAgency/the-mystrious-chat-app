"""Distinct focal true-blade rotation candidate, no repeated full-crown
donor scan. Uses original source recipe donor 03 only, selected complete
opposite leaflet pairs and ALL potentially intersecting original donor
triangles, same both fans and every retained fold value. No fewer dates;
new group scope explicitly narrower than held all-adult contact attempt.
Pure source only; actual stock donor coordinate/contact/optical gate separate.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,folder,out):
 s=folder/'replay_existing_silk_leaf_source_fold_correction_v2.py';k=folder/'actual_source_nyctinasty_rotational_correction_kernel_v2.py'
 assert sha(s)=='5543c98968e22ec81e03fd5c4d8b1c39d88026a0bc9f3acfada62bdc3fb948e6'and sha(k)=='a3f2c4fe78e6829c2902273471588fea25002accd0a404e27ef18c56ba957023'
 F={'__name__':'source_forecast_focal'};K={};exec(compile(s.read_bytes(),s.name,'exec'),F);exec(compile(k.read_bytes(),k.name,'exec'),K)
 ct=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(ct)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';Z={};exec(compile(ct.read_bytes(),ct.name,'exec'),Z)
 b,q,f,sc,P,N,r,w,er,src=F['source'](base,3);G,C,rows,endpoint=K['field'](b,q,P,N,sc);n=len(b)
 # Preserve this exact source recipe forecast input separately; no old
 # native source coordinate claim. Later actual native input can be
 # independently read and the same focal proof applied without decoding
 # native source a second time.
 cache=out/'actual-original-recipe-donor03-readable-source-forecast.json'
 assert not cache.exists()
 with cache.open('x',encoding='utf-8')as h:json.dump(dict(scope='Pinned original source recipe donor03 exact generator-forecast coordinates, not actual native bytes. Actual prior native donor fingerprints/root proof matched.',original_recipe_basis_xyz_m=b.tolist(),original_recipe_fold_xyz_m=q.tolist(),original_faces=f,source_native_scale_xyz=sc.tolist(),actual_old_native_donor_basis_sha256=w['actual_original_position_float32_sha256'],actual_old_native_donor_targets=w['actual_existing_native_shape_key_target_payloads'],actual_old_native_root_ring_calibrated_m=er,source_P=P,source_N=N,source_exact_recipe_dependencies=src),h,ensure_ascii=False,separators=(',',':'))
 cut=np.array(sorted(set(np.linspace(0.,1.,17).tolist()+[.82])));old=np.array([b*(1.-t)+q*t for t in cut]);new=np.array([K['value'](b,q,C,t)for t in cut])
 tf=[F['face_triangles'](f,G,n,j)for j in (0,1)];grp=tf[0][2];assert np.array_equal(grp,tf[1][2])
 # Selected complete leaflet pairs distributed along old pinnules, on
 # central and distal pinna pairs. No all adult donor compute, selected
 # blades only but still all their possible neighboring tubes/blades.
 pin_groups=[i for i,x in enumerate(G)if x[2]=='pinna']
 choose=[]
 for i in [max(0,len(pin_groups)//3-1),len(pin_groups)//3,min(len(pin_groups)-1,2*len(pin_groups)//3-1),min(len(pin_groups)-1,2*len(pin_groups)//3)]:
  p=G[pin_groups[i]][0]
  for j in (N//3,2*N//3,N-2):
   z=[x for x,y in enumerate(G)if y[2]=='blade'and y[3]==j and y[5]==p];assert len(z)==2 and G[z[0]][4]==-G[z[1]][4];choose.extend(z)
 choose=sorted(set(choose));assert len(choose)==24
 # Exact conservative physical all-surrounding broadphase in every old
 # and new sampled shape (both choices per source point). No dropping
 # any possible selected-versus-other potential source pair.
 lo=np.minimum(old.min(0),new.min(0));hi=np.maximum(old.max(0),new.max(0));L=np.array([lo[a:a+m].min(0)for a,m,*_ in G]);H=np.array([hi[a:a+m].max(0)for a,m,*_ in G])
 pairs=set()
 for i in choose:
  for j in np.flatnonzero((np.arange(len(G))!=i)&np.all((L[i]<=H+2.e-7)&(L<=H[i]+2.e-7),axis=1)):pairs.add(tuple(sorted([i,int(j)])))
 pairs=sorted(pairs);allp=[F['tri_pairs'](z[0],z[1],pairs)for z in tf];active=np.isin(grp,choose);evidence=[]
 for i in range(5):
  bad,nc,oc,tests,det=F['contact'](new,old,active,tf,allp,Z['sat']);evidence.append(dict(iteration=i,source_new_pairs=nc,source_old_kept_pair_count=oc,source_all_possible_changed_local_triangle_pair_aabb_checks=tests,source_changed_groups_to_hold=sorted(bad),source_new_contact_rows=det))
  if not nc:break
  hold=set(bad)
  for j in bad:
   a=G[j];assert a[2]=='blade';hold.update(x for x in choose if G[x][3]==a[3]and G[x][5]==a[5]and G[x][2]=='blade')
  active&=~np.isin(grp,list(hold))
 assert evidence[-1]['source_new_pairs']==0
 kept=sorted(set(grp[active]));assert kept
 # Explicit exact original anchoring and native candidate correction
 # sparsity. Focal actual source proof no old contact claims.
 cm=(C*active[None,:,None]).astype('f4')
 for z in kept:
  i=G[z][0];assert not np.any(cm[:,i])
 assert not np.any(cm[:,~active])and not np.any(cm[0])and not np.any(cm[-1])
 return dict(scope='Exact original source recipe adult Silk donor03 focal real paired lamina arcs. All potentially intersecting actual source recipe surrounding donor triangles included, both fans and every 17 source fold sample plus old .82 pose. Original actor mesh/body unchanged on disk; actual native input/whole donor/full age/optical and continuous contact proof pending.',actual_native_original_basis_sha256=w['actual_original_position_float32_sha256'],actual_native_original_fold_target_sha256=w['actual_existing_native_shape_key_target_payloads'][1]['original_position_float32_sha256'],source_native_old_donor_name=w['donor'],source_actual_old_root_calibration_residual_m=er,source_recipe_endpoint_rotation_fit_m=endpoint,exact_source_recipe_input_forecast_cache_sha256=sha(cache),source_original_donor_blade_groups_total=len(rows),source_focal_initial_blade_group_ids=choose,source_focal_accepted_blade_group_ids=kept,source_focal_held_blade_group_ids=sorted(set(choose)-set(kept)),candidate_source_sample_values=cut.tolist(),candidate_source_all_surrounding_group_pair_count=len(pairs),candidate_source_all_triangles_pair_count_before_phase_aabbs_both_fans=[len(x[0])for x in allp],candidate_source_contact_rounds=evidence,source_focal_final_new_sampled_triangle_contact_count=0,source_focal_exact_unedited_leaflet_roots=True,source_focal_exact_seven_correction_fields_forecast_sha256=[hd(cm[i])for i in range(1,K['NSTEP'])],source_native_actual_input_and_full_donor_gate_pending=True,actual_no_native_decode_or_launch=True)
if __name__=='__main__':
 assert len(sys.argv)==4
 print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3])),ensure_ascii=False,separators=(',',':')))
