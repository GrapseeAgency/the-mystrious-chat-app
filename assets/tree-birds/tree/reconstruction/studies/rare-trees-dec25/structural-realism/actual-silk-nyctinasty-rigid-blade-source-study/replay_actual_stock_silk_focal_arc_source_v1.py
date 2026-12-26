"""Future exact actual stock donor03 input proof, only once actual
native preflight exists. All actual native old fold values at every
half date plus the retained source sample grid. Same exact original
whole-donor surrounding triangle gate for the 24 selected opposing
blade groups, conservative partial amplitude reduction only if needed.
Outputs actual native-float32 shape-key target fingerprints; no native
launch or source write. The source recipe forecast is NOT substituted.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
PRE='3e1dbe0309119d8e27919b1850190467d878c1d731ffe5a90435e644b476d5e4'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def main(folder,pre,pre_sha):
 rr=pre/'actual-old-silk-native-leaf-fold-inputs-receipt.json';assert sha(rr)==pre_sha
 R=read(rr);assert R['source_master_sha256']==M and R['source_author_sha256']==A and R['actual_all_five_original_adult_donor_keys_byte_equal_prior']and R['exact_actual_preflight_script_sha256']==PRE
 d0=next(x for x in R['actual_five_all_native_donor_members']if x['variant']==3);d=pre/d0['path'];assert sha(d)==d0['sha256'];r=read(d)
 assert r['actual_original_basis_sha256']==d0['actual_original_basis_sha256'] and r['actual_original_target_sha256']==d0['actual_original_target_sha256']
 fg=folder/'actual-focal-paired-blade-partial-arc-source-attempt1/proof.json';s=folder/'replay_existing_silk_leaf_source_fold_correction_v2.py';k=folder/'actual_source_nyctinasty_rotational_correction_kernel_v2.py';ct=folder.resolve().parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py'
 assert [sha(z)for z in (fg,s,k,ct)]==['c7b025ccad5db8277b71d8933f459cbac6ac1083e814b20a64cc56db7e1456e8','5543c98968e22ec81e03fd5c4d8b1c39d88026a0bc9f3acfada62bdc3fb948e6','a3f2c4fe78e6829c2902273471588fea25002accd0a404e27ef18c56ba957023','17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8']
 P=read(fg);F={'__name__':'actual_source_proof'};K={};Z={};exec(compile(s.read_bytes(),s.name,'exec'),F);exec(compile(k.read_bytes(),k.name,'exec'),K);exec(compile(ct.read_bytes(),ct.name,'exec'),Z)
 bf=np.asarray(r['actual_original_basis_xyz_float32_m'],dtype='f4');qf=np.asarray(r['actual_original_fold_xyz_float32_m'],dtype='f4');assert hd(bf)==P['source_native_original_basis_sha256']==r['actual_original_basis_sha256'] and hd(qf)==P['source_native_original_target_sha256']==r['actual_original_target_sha256']
 b=bf.astype('f8');q=qf.astype('f8');f=[tuple(x)for x in r['actual_original_face_lists']];scale=np.asarray(r['actual_native_source_recipe_broadening_scale_xyz']);G,C,_,endpoint=K['field'](b,q,r['actual_native_source_pinna_pairs'],r['actual_native_source_pinnule_pairs'],scale)
 # Original actual old source curve sample values, not recreated old
 # default Bezier or a guessed calendar. Keep actual subframe curve.
 H=np.asarray(r['actual_original_native_fold_curve_exact_half_dates']);ov=np.asarray(r['actual_original_native_fold_curve_exact_half_date_values'],dtype='f4');assert np.array_equal(H,np.arange(1.,840.01,.5))and hd(ov)==r['actual_original_native_fold_curve_values_sha256'] and np.all((ov>=0)&(ov<=1))
 t=np.unique(np.r_[np.asarray(P['source_sample_values'],dtype='f8'),ov.astype('f8')]);old=np.array([b+(q-b)*z for z in t])
 tf=[F['face_triangles'](f,G,len(b),j)for j in (0,1)];grp=tf[0][2]
 # Broadphase conservative over source amplitude alternatives 0,.25,
 # .5,1 with actual float32 authored corrective target rounding.
 def target(v):
  return np.stack([(b+C[i]*v[grp,None]).astype('f4')for i in range(K['NSTEP']+1)])
 def geometry(v):
  Q=target(v);C0=Q.astype('f8')-b
  return np.array([K['value'](b,q,C0,z)for z in t]),Q
 allf=np.zeros(len(G));initial=P['source_focal_candidate_arc_weight_rows'];ids=[x['original_source_blade_group']for x in initial]
 assert len(ids)==24 and len(set(ids))==24
 allf[ids]=1.;potential,_=geometry(allf)
 # Any intermediate amp point is within the exact corresponding
 # continuous old/full authored bounds up to float32 roundoff. Use
 # an additional 0.2um outward envelope, then same original SAT tol.
 lo=np.minimum(old.min(0),potential.min(0))-2.e-7;hi=np.maximum(old.max(0),potential.max(0))+2.e-7;L=np.array([lo[a:a+m].min(0)for a,m,*_ in G]);H1=np.array([hi[a:a+m].max(0)for a,m,*_ in G]);pairs=set()
 for i in ids:
  for j in np.flatnonzero((np.arange(len(G))!=i)&np.all((L[i]<=H1+2.e-7)&(L<=H1[i]+2.e-7),axis=1)):pairs.add(tuple(sorted((i,int(j)))))
 pairs=sorted(pairs);ps=[F['tri_pairs'](z[0],z[1],pairs)for z in tf]
 weights=np.zeros(len(G));weights[ids]=[x['source_candidate_true_arc_weight']for x in initial];history=[]
 for z in range(5):
  new,dense=geometry(weights);a=weights[grp];bad,nc,oc,tests,detail=F['contact'](new,old,a>0,tf,ps,Z['sat'])
  history.append(dict(iteration=z,actual_native_source_pair_new_sampled_contacts=nc,actual_native_source_existing_old_contacts=oc,actual_all_candidate_narrow_phase_tests=tests,actual_native_source_new_contact_group_rows=detail))
  if nc==0:break
  hold=set(bad)
  for j in list(hold):
   g=G[j];assert g[2]=='blade';hold.update(i for i in ids if G[i][2]=='blade'and G[i][3]==g[3]and G[i][5]==g[5])
  for j in hold:
   w=weights[j];weights[j]={1.:.5,.5:.25,.25:0.}[w]
 assert history[-1]['actual_native_source_pair_new_sampled_contacts']==0 and np.any(weights>0)
 accepted=[dict(group=i,actual_arc_weight=float(weights[i]))for i in ids]
 # All unselected original positions and old source attachment points
 # are bit-identical basis in EVERY new corrective key block.
 for i in range(1,K['NSTEP']):
  assert np.array_equal(dense[i][weights[grp]==0],bf[weights[grp]==0])
  for j in ids:assert np.array_equal(dense[i][G[j][0]],bf[G[j][0]])
 assert np.array_equal(dense[0],bf)and np.array_equal(dense[-1],bf)
 assert sha(rr)==pre_sha and sha(d)==d0['sha256']
 return dict(scope='Actual original native stock-readback donor03 geometry and exact old fold curve half-date values; narrow actual selected source true-blade arcs and all potentially surrounding original donor triangles both fans. Native float32 authored corrective shape block targets replayed, no newly introduced sampled local intersections. Whole tree collision/continuous contacts/actual native new source and visual proof remain separate.',source_master_sha256=M,source_author_sha256=A,exact_actual_stock_old_leaf_preflight_receipt_sha256=pre_sha,exact_actual_stock_native_old_donor_member_sha256=sha(d),exact_prior_focal_source_forecast_sha256=sha(fg),actual_original_native_old_basis_sha256=hd(bf),actual_original_native_old_fold_target_sha256=hd(qf),actual_exact_original_native_fold_curve_values_sha256=hd(ov),actual_source_all_original_native_half_date_fold_values_count=len(ov),actual_source_unique_tested_fold_values=t.tolist(),actual_old_native_endpoint_rotation_fit_m=endpoint,actual_candidate_selected_donor03_group_weight_rows=accepted,actual_candidate_corrected_blades_count=int(np.count_nonzero(weights)),actual_candidate_surrounding_triangle_source_contact_rounds=history,actual_final_native_input_sampled_new_contact_count=0,actual_exact_new_native_float32_corrective_shape_target_sha256=[hd(dense[i])for i in range(1,K['NSTEP'])],actual_candidate_original_root_points_and_unchanged_groups_exact=True,actual_source_no_new_native_save_or_render=True)
if __name__=='__main__':
 assert len(sys.argv)==4
 print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]),ensure_ascii=False,separators=(',',':')))
