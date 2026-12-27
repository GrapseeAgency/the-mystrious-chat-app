"""Incremental rigorous continuous proof for actual root mesh nonpositive
Z-only grade refinement. Existing exact old XY graph/crown topology and
all unchanged geometry source witnesses preserved. All changed roof faces
bounded against unchanged old nonroot wood, true soil/grass swept grid;
root upper/under separation through exact linear source intervals. New
old-grass possible contacts explicitly held, not claimed accepted."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,plan,pin,out):
 assert not out.exists()and sha(plan)==pin;P=json.loads(plan.read_bytes());assert P['actual_source_old_geometry_exact_all_58_dates']and P['actual_root_only_nonpositive_z']and P['actual_all_six_mature_dorsal_root_regions_retained'];n=plan.parent/'actual-silk-root-grade-contact-refinement-all-age-v7.npz';assert sha(n)==P['actual_new_source_numeric_sha256'];old=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(old)==P['actual_prior_numeric_sha256']=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a';Z=np.load(n);O=np.load(old);V=Z['vertices'].astype('f8');W=O['vertices'].astype('f8');d=Z['dates'];assert np.array_equal(d,O['dates'])and np.array_equal(Z['faces_flat'],O['faces_flat'])and np.array_equal(Z['face_offsets'],O['face_offsets'])and np.array_equal(V[:,:,:2],W[:,:,:2]);delta=V-W;assert delta[:,:,2].max()<=0 and delta[:,:,2].min()>=-.045 and not delta[d<=221].any();changed=np.flatnonzero(np.any(delta[:,:,2]!=0,axis=0));assert changed.min()>=264 and changed.max()<132+132*29
 F=[Z['faces_flat'][Z['face_offsets'][j]:Z['face_offsets'][j+1]].tolist()for j in range(len(Z['face_offsets'])-1)];T0=[triangulate(F,k)for k in (0,1)];T=[t[np.isin(t,changed).any(1)]for t in T0];assert all(np.all(t>=132)and np.all(t<132+132*30)for t in T)
 prior=D/'ACTUAL-SILK-INTEGRATED-ROOT-CROWN-ALL-AGE-V5-FULL-SOURCE-SEAL-v1.json';Q=json.loads(prior.read_bytes());assert Q['actual_new_integrated_crown_full_source_seal_pass']and Q['actual_full_halfdate_other_wood_pass']and Q['actual_full_halfdate_new_transition_self_contact_pass']and Q['actual_continuous_old_upper_above_roof_lower_m']>0
 # The entire root roof XY parameterization and all original triangle
 # indices are identical, so its old continuous quadratic no-fold proof
 # still applies exactly. The old upper above-roof bound only increases.
 # Under is a plane at each source key and linearly interpolated between.
 roof=V[:,132:132+132*30,2];under=V[:,132+132*30:,2];assert np.all(under==under[:,:1]);lower=float(np.min(roof-under[:,:1]));assert lower>0
 # Old global source wood bounds are exact and unchanged; for the lower
 # changed roof specifically, use actual active joint source intervals
 # starting after first changed source key. Generic whole-axis broad phase.
 bound=D/'actual-silk-integrated-root-crown-all-age-other-wood-bounds-v1.json';B=json.loads(bound.read_bytes());assert B['actual_old_axes']==569;active_first=float(d[np.flatnonzero(np.any(delta[:,:,2]!=0,axis=1))[0]-1]);assert active_first>=221
 ind=np.unique(np.concatenate([t.reshape(-1)for t in T]));rr=V[d>=active_first][:,ind].reshape(-1,3);lo=rr.min(0);hi=rr.max(0);E=orig.binding(base,'silk');K=E['K'];owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha'];rows=[];potential=[];count=0
 with np.load(E['arr'],allow_pickle=False)as q,np.load(owner,allow_pickle=False)as o:
  for r in B['rows']:
   i=r['axis'];ll=np.asarray(r['actual_conservative_global_world_aabb_min']);hh=np.asarray(r['actual_conservative_global_world_aabb_max']);sep=max(float(np.max(lo-hh)),float(np.max(ll-hi)))
   if sep<=K['TOL']:
    k=f'axis_{i:04d}';dd=q[k+'_dates'];a=E['combined'].get(i,q[k+'_rings']);od=o[k+'_dates'];og=o[k+'_uniform_scale'];ol=o[k+'_location'];birth=max(float(od[1]),active_first);tt=np.unique(np.r_[dd[dd>=birth],od[od>=birth],birth,840.]);
    x=np.asarray([E['sample'](dd,a,float(f)).reshape(-1,3)for f in tt],dtype='f8');xmin=x.min(1);xmax=x.max(1);sc=np.interp(tt,od,og);lc=np.column_stack([np.interp(tt,od,ol[:,j])for j in range(3)]);pr=np.stack([v*sc[s,None]for v in (xmin[:-1],xmin[1:],xmax[:-1],xmax[1:])for s in (slice(None,-1),slice(1,None))]);ll=(pr.min(0)+np.minimum(lc[:-1],lc[1:])).min(0);hh=(pr.max(0)+np.maximum(lc[:-1],lc[1:])).max(0);sep=max(float(np.max(lo-hh)),float(np.max(ll-hi)));count+=len(tt)-1
   if sep<=K['TOL']:potential.append(i)
   rows.append(dict(axis=i,actual_incremental_whole_life_changed_roof_margin_m=sep,actual_axis_proven_disjoint=sep>K['TOL']))
 # New potential cells from these changed face trajectories must stay in
 # old exclusion mask (old new meadow blades and local ten corrections
 # proved complete all-age face envelopes outside that same mask).
 ep=D/'actual-silk-root-ecology-exclusion-source-v1/actual-silk-root-ecology-exclusion-receipt-v1.json';assert sha(ep)=='0e72f05576e6d06f2b8856424169416f49937d359271cd070ef69f3145cbfc33';Ep=json.loads(ep.read_bytes());en=ep.parent/'actual-silk-root-ecology-exclusion-v1.npz';assert sha(en)==Ep['actual_source_exclusion_numeric_sha256'];g=np.load(en);gmin=g['terrain_min'];gmax=g['terrain_max'];oldex=g['root_exclusion'];origin=Ep['actual_grid_origin_m'];step=Ep['actual_grid_cell_m'];N=Ep['actual_grid_shape'][0];newmask=np.zeros_like(oldex);pairs=0
 def idx(v):return np.floor((v-origin)/step).astype('i4')
 for i in range(len(d)-1):
  if not (np.any(delta[i])or np.any(delta[i+1])):continue
  for t in T:
   a=V[i,t];b=V[i+1,t];low=np.minimum(a.min(1),b.min(1));high=np.maximum(a.max(1),b.max(1));L=idx(low[:,:2]);H=idx(high[:,:2]);
   for j in range(len(t)):
    x,y=L[j];xx,yy=H[j];assert 0<=x<=xx<N and 0<=y<=yy<N;pairs+=1;mn=float(gmin[x:xx+1,y:yy+1].min());mx=float(gmax[x:xx+1,y:yy+1].max());
    if high[j,2]<mn-.0017 or low[j,2]>mx+.1452:continue
    newmask[x:xx+1,y:yy+1]=True
 newoutside=int(np.count_nonzero(newmask&~oldex));R=dict(scope='Actual incremental continuous root-grade source proof: exact unchanged XY continuous roof parameterization and upper/buried anatomy, positive entire roof-over-under separation all linear intervals, actual conservative changed roof vs all old nonroot wood active joint intervals, existing actual full meadow exclusion grid covers all new possible changed root blade slab cells. Prior unchanged source old contact witnesses remain. Exact root cap/old original grass donor and any possible other wood need separate independent proof; no native/optics.',actual_source_plan_sha256=pin,actual_prior_full_root_seal_sha256=sha(prior),actual_changed_source_vertices=len(changed),actual_changed_source_triangles_each_fan=[len(t)for t in T],actual_first_changed_interval_frame=active_first,actual_continuous_old_exact_XY_proof_retained=True,actual_minimum_entire_roof_above_under_m=lower,actual_all_unchanged_wood_axis_count=569,actual_new_changed_roof_proven_disjoint_axes=569-len(potential),actual_remaining_possible_old_wood_axes=potential,actual_joint_interval_rechecks=count,actual_new_changed_roof_grass_swept_interval_checks=pairs,actual_new_possible_grass_cells_outside_original_protective_exclusion=newoutside,actual_existing_grass_full_face_source_separation_preserved=newoutside==0,actual_old_original_grass_and_low_branch_cap_source_held=True,actual_axis_rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps({k:v for k,v in R.items()if k!='actual_axis_rows'}),flush=True)
 if newoutside:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve())
