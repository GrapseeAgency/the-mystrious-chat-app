"""Read-only pure geometric route exploration for genuinely different detached
Silk branch landing direction/roll. Actual rooted cut and source date fixed;
all alternative poses bounded against actual mature grass/mineral donor faces.
A zero potential result is only this scope; wood/soil/leaf/repro remain held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from derive_actual_silk_integrated_root_crown_all_age_v5 import soil
from verify_actual_silk_detached_twigs_ecological_grass_envelope_v1 import fans
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def smooth(x):return x*x*(3.-2.*x)
def main(out):
 assert not out.exists();out.mkdir();pp=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';gp=D/'actual-silk-ecological-groundcover-source-v1/actual-silk-ecological-groundcover-source-receipt-v1.json';op=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';lp=D/'actual-silk-ecological-grass-litter-clearance-source-v1/actual-silk-ecological-grass-litter-clearance-receipt-v1.json';assert sha(pp)=='19dd5c15321b8cbcb7d078e767664902fdcd5594e177d8c9e145aadd4921469f'and sha(gp)=='adc9be9918318f44d911e8f20126a023abcb7236667bd5808079b4b9cce86f79'and sha(op)=='3dec1a25965445a7ed62f2def8a44ae1fe234d407c72488327d9f56e3b8873ef'and sha(lp)=='a189ec37312bf73e62ee711910856cf63bd345623b776981aeb3ceec036b6c06';P=json.loads(pp.read_bytes());G=json.loads(gp.read_bytes());O=json.loads(op.read_bytes());C=json.loads(lp.read_bytes());pn=pp.parent/'actual-silk-low-branch-shedding-source-v3.npz';gn=gp.parent/'actual-silk-ecological-groundcover-source-v1.npz';on=op.parent/'actual-silk-ground-ecology-numeric-v3.npz';cn=lp.parent/'actual-silk-ecological-grass-litter-clearance-v1.npz';assert sha(pn)==P['actual_candidate_numeric_sha256']and sha(gn)==G['actual_source_numeric_archive_sha256']and sha(on)==O['actual_numeric_archive_sha256']and sha(cn)==C['actual_new_numeric_sha256']
 # Actual native artist author readback at f451/738/840: both growth/pressure
 # exactly one; old native source grass weight identically zero after f451.
 ar=D/'actual-silk-root-cortex-ground-ecology-native-v1/actual-silk-root-cortex-ground-ecology-author-receipt.json';assert sha(ar)=='d8eca2ed02230a832f3ba6076c4ee2478a145d3fcb8726d6fba890927bee2f5e';A=json.loads(ar.read_bytes());assert A['actual_native_ecological_artist_author_pass']and all(x['actual_original_soil_pressure_weight']==x['actual_new_independent_blade_growth_weight']==1 for x in A['actual_actual_source_pose_samples']if x['frame']>=451)
 g=np.load(cn);v=g['growth'].astype('f8')+g['pressure'].astype('f8')-g['basis'].astype('f8');f=g['faces'];assert len(f)==18970
 lo=v[f].min(axis=1);hi=v[f].max(axis=1)
 with np.load(on)as z:
  a=next(x for x in O['rows']if x['actor']=='Native uneven grass and shallow pebbles');k=a['archive_tag'];w=z[k+'_positions'];assert np.array_equal(z[a['actual_shape_keys'][0]['archive']],w);clock=z[a['actual_shape_action_curves'][0]['array']];assert np.all(clock[clock[:,0]>=451,1]==0);c=z[k+'_corners'];off=z[k+'_offsets'];mi=z[k+'_material_index'];ff=[c[off[j]:off[j+1]]for j in range(len(mi))];ol=np.asarray([w[x].min(0)for x in ff]);oh=np.asarray([w[x].max(0)for x in ff]);lo=np.concatenate((lo,ol));hi=np.concatenate((hi,oh))
 z=np.load(pn);terrain=soil();result=[];arrays={}
 for branch in (0,1):
  t=f'branch_{branch:02d}';pv=z[t+'_primary_cut_world_vertices'].astype('f8');sv=z[t+'_secondary_world_vertices'].astype('f8');center=z[t+'_center'].astype('f8');local=np.concatenate([pv.reshape(-1,3),sv.reshape(-1,3)])-center;d=z[t+'_dates'].astype('f8');ground,w=terrain(float(d[0]));assert abs(w-1)<1e-14
  cut=pv[0].mean(0);outward=cut[:2]/np.linalg.norm(cut[:2]);heading=np.arctan2(outward[1],outward[0]);axis=pv[-1].mean(0)-cut;axis/=np.linalg.norm(axis);T=np.concatenate((fans(*pv.shape[:2]),fans(*sv.shape[:2])+pv.shape[0]*pv.shape[1]));rad=np.linalg.norm(local[T],axis=2).max(1);u=(d-d[0])/(d[-1]-d[0]);rows=[];best=None
  # Actual original route included only as reference, followed by different
  # natural outward drift and terminal roll. All candidates preserve original
  # release source cut, true rigid geometry and no abrupt transport.
  variants=[(0.,.24,0.,.65)] if branch==0 else [(0.,float(dist),float(roll),float(start))for dist in (.28,.30,.32,.34,.36,.40,.44)for roll in (-90.,-75.,-105.,-60.,90.)for start in (.65,.70,.75,.80,.60)]
  def contact(q,Q):
   Q=Q.astype('f8');Q/=np.linalg.norm(Q,axis=1)[:,None];R=Rotation.from_quat(Q).as_matrix();W=np.einsum('fij,vj->fvi',R,local)+q[:,None];theta=2*np.arccos(np.clip(abs(np.sum(Q[:-1]*Q[1:],axis=1)),0,1));hit=set()
   for j in range(len(d)-1):
    delta=2*rad*np.sin(theta[j]/2)+.000020;ww=W[j:j+2,T];tl=ww.min(axis=(0,2))-delta[:,None];th=ww.max(axis=(0,2))+delta[:,None];ids=np.flatnonzero(((lo<=th.max(0))&(hi>=tl.min(0))).all(axis=1));
    if len(ids):
     h=((lo[ids,None]<=th[None])&(hi[ids,None]>=tl[None])).all(axis=2).any(1);hit.update(int(k)for k in ids[h])
   return sorted(set(k//10 for k in hit if k<len(f))),sorted(k-len(f)for k in hit if k>=len(f))
  for a,dist,roll,start in variants:
   theta=heading+np.radians(a);unit=np.array([np.cos(theta),np.sin(theta),0.]);R0,_=Rotation.align_vectors(unit[None],axis[None]);Rf=Rotation.from_rotvec(unit*np.radians(roll))*R0;slerp=Slerp([0.,1.],Rotation.concatenate([Rotation.identity(),R0]));end=center[:2]+unit[:2]*dist;lf=Rf.apply(local)
   if np.max(abs(lf[:,:2]+end))>1.38:continue
   zland=float(np.max(ground(lf[:,:2]+end)-lf[:,2])+.0002);q=[];Q=[];safe=True
   for tt in u:
    s=float(smooth(tt));rotation_fraction=float(smooth(np.clip((tt-start)/(1-start),0.,1.)));xy=center[:2]+unit[:2]*((.24+.10*branch)*(1-rotation_fraction)+dist*rotation_fraction)*(.75*tt+.25*s);R=Rotation.from_rotvec(unit*np.radians(roll)*rotation_fraction)*slerp([s])[0];v0=R.apply(local)
    if np.max(abs(v0[:,:2]+xy))>1.38:safe=False;break
    zc=center[2]+(zland-center[2])*tt**1.25;zc=max(zc,float(np.max(ground(v0[:,:2]+xy)-v0[:,2])+.0002));q.append([*xy,zc]);Q.append(R.as_quat())
   if not safe:continue
   q=np.asarray(q,dtype='f4');Q=np.asarray(Q,dtype='f4');new,old=contact(q,Q);score=len(new)+len(old);row=dict(actual_drift_angle_deg=a,actual_drift_distance_m=dist,actual_terminal_roll_deg=roll,actual_roll_begin_fraction=start,actual_potential_new_blades=new,actual_potential_old_faces=old,actual_combined_potential_count=score);rows.append(row)
   if best is None or score<best[0]:best=(score,row,q,Q);print(branch,score,a,dist,roll,start,flush=True)
   if score==0:break
  assert best;score,row,q,Q=best;arrays[t+'_dates']=d.astype('f4');arrays[t+'_location']=q;arrays[t+'_quaternion_xyzw']=Q;result.append(dict(actual_axis=P['rows'][branch]['axis'],actual_best=row,actual_variants_screened=len(rows),actual_source_all_mature_grass_and_mineral_disjoint=score==0,actual_all_screened=rows))
 a=out/'actual-silk-twig-litter-landing-route-v2.npz';np.savez_compressed(a,**arrays);p=out/'actual-silk-twig-litter-landing-route-receipt-v2.json';p.write_text(json.dumps(dict(scope='Distinct late independent rigid roll after actual original outward clearance; landing direction/roll search against all actually mature old/new grass and mineral donor surfaces, conservative continuous per-triangle envelope. Uses 10 resolved local rooted blade direction candidates; original held variant preserved. Wood/terrain face/leaf/flower/fruit/native held.',actual_original_twig_plan_sha256=sha(pp),actual_original_grass_source_sha256=sha(gp),actual_local_candidate_grass_source_sha256=sha(lp),actual_original_ground_source_sha256=sha(op),actual_native_mature_grass_clock_readback_sha256=sha(ar),actual_route_numeric_sha256=sha(a),actual_all_grass_and_mineral_candidate_disjoint=all(x['actual_source_all_mature_grass_and_mineral_disjoint']for x in result),actual_rows=result),indent=2)+'\n');print(sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
