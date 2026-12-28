"""Fresh mature Albizia green frost leaf release source. Representative
actual whole compound leaves from same common adult actor population,
separate physical seconds from compressed original artist date. Actual
conservative source-wood sweep and exact true soil first landing;
no full cohort wind/grass/leaf-leaf/native physical claim."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from measure_dec28_silk_actual_early_station_support_v1 import D,need,sha,hd,unit
from compose_dec28_jac_f15_fresh_native_specimen_input_v2 import terrain,faces,faces2tris
def dist2(points,A,B):
 d=B-A;norm=np.einsum('ij,ij->i',d,d);v=points[:,None,:]-A[None,:,:];t=np.clip(np.einsum('kij,ij->ki',v,d)/np.maximum(norm,1e-16),0,1);q=v-t[:,:,None]*d;return np.einsum('kij,kij->ki',q,q)
def main(out):
 A=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4';a=need(A/'fresh-silk-mature-whole-canopy-common-subset-source.npz','f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a')
 B=D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5';b=need(B/'fresh-silk-mature-bipinnate-leaf-donors.npz','43cd810e756e7b5c5f3bad2173a645c23fb18a4465e082d4bf8e337295f76f85');br=need(B/'fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 H=D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3';h=need(H/'fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 Z=dict(np.load(a,allow_pickle=False));W=dict(np.load(b,allow_pickle=False));G=dict(np.load(h,allow_pickle=False));J=json.loads(br.read_bytes());frames=Z['source_frames'];fi=int(np.flatnonzero(frames==650.)[0]);assert np.array_equal(frames,G['source_frames'])
 g=G['exact_original_ground_selected_world'][fi].astype('f8');gt=[faces2tris(faces(G['exact_original_ground_face_corners'],G['exact_original_ground_face_offsets']),s)for s in(0,1)];groundtris=[g[t]for t in gt]
 # Exact old wood ring center/radius capsules; conservative union of both
 # endpoint ring radial maximum encloses each polygonal segment.
 AA=[];BB=[];RR=[];AX=[]
 for i,(N,M)in enumerate(Z['actual_wood_ring_shapes']):
  p,q=Z['actual_wood_ring_offsets'][i:i+2];V=Z['actual_wood_ring_world'][fi,p:q].astype('f8').reshape(N,M,3);C=V.mean(1);r=np.linalg.norm(V-C[:,None],axis=2).max(1);AA.extend(C[:-1]);BB.extend(C[1:]);RR.extend(np.maximum(r[:-1],r[1:]));AX.extend([i]*(N-1))
 AA=np.asarray(AA);BB=np.asarray(BB);RR=np.asarray(RR);AX=np.asarray(AX);lo=np.minimum(AA,BB)-RR[:,None];hi=np.maximum(AA,BB)+RR[:,None];D0=np.asarray([x['actual_lamina_area_both_sides_m2']*.5 for x in J['rows']]);variants=Z['source_actor_donor_variants'];ev=Z['source_actor_events'];ids=Z['source_actor_ids'];loc=Z['source_actor_world_locations'][fi];basis=Z['source_actor_world_basis'][fi];parent=Z['source_actor_axis'];rad=Z['source_actor_parent_radius_and_petiole_base'][fi]
 candidates=np.flatnonzero((ev[:,0]>=642)&(ev[:,0]<=658));order=sorted(candidates,key=lambda j:(-np.linalg.norm(loc[j,:2]),loc[j,2]));arr={};report=[];rejected=[]
 for i in order:
  if len(report)>=10:break
  k=int(variants[i]);tag=f'donor_{k}';V=W[tag+'_vertices'].astype('f8').copy()
  # preserve physical full leaf geometry, only same prior adaptive root
  # ring as source actor. Never scale detached mature compound frond.
  center0=V[63].copy();V[:7]=center0+(V[:7]-center0)*float(rad[i,2]);c=V.mean(0);center0=V[63].copy();radius=float(np.max(np.linalg.norm(V-c,axis=1)));orientation=basis[i].astype('f8');start=loc[i].astype('f8')+orientation@c;ax=int(parent[i]);rng=np.random.default_rng(50123+int(ids[i]));Y=orientation[:,1]
  # Conservative real drag, bounded chosen wind demonstration. Mass
  # estimate from true donor lamina area, .10mm tissue/calculated
  # density plus rachis; no claim measured individual leaf mass.
  area=float(D0[k-2]);mass=area*.0001*550+.00030;rho=1.225;Cd=1.05;air=np.array([rng.uniform(-.20,.20),rng.uniform(-.20,.20),0.]);pos=start.copy();vel=Y*.18;dt=.045;positions=[pos.copy()];velocities=[vel.copy()]
  for frame in range(320):
   rel=vel-air;acc=np.array([0.,0.,-9.81])-.5*rho*Cd*area*np.linalg.norm(rel)*rel/mass;vel+=dt*acc;pos+=dt*vel;positions.append(pos.copy());velocities.append(vel.copy())
   if pos[2]<.06+radius:break
  P=np.asarray(positions);ts=np.arange(len(P))*dt;assert len(P)>5
  # AABB and capsule screen of swept conservative leaf sphere. At initial
  # own petiole physical attachment allow only the own source twig until
  # first radius clearance; other branches never waived.
  boxlo=P.min(0)-radius;boxhi=P.max(0)+radius;near=np.flatnonzero(np.all(lo<=boxhi,axis=1)&np.all(hi>=boxlo,axis=1))
  if not len(near):continue
  # Midstep checks with conservative half-step displacement radius. No
  # arbitrary pass at sampled times when sweep could cross a branch.
  mid=(P[1:]+P[:-1])*.5;inflate=np.linalg.norm(np.diff(P,axis=0),axis=1)*.5;D2=dist2(mid,AA[near],BB[near]);sweep=(radius+inflate[:,None]+RR[near][None,:])**2;hit=D2<=sweep
  own=AX[near]==ax;ownrows=np.any(hit[:,own],axis=1);clear=np.flatnonzero(~ownrows)
  if len(clear)==0 or clear[0]>12 or np.any(ownrows[clear[0]:]):rejected.append([int(ids[i]),'own source twig not finite release']);continue
  hit[:clear[0],own]=False
  if hit.any():rejected.append([int(ids[i]),'conservative other wood sweep']);continue
  # Source donor leaf settles leaf plane close to gravity-normal grade.
  # Whole actual mesh is moved to first exact upper terrain fan contact,
  # not flattened below soil. No grass/contact restitution modeled.
  x=orientation[:,0].copy();x[2]=0;x=unit(x);y=np.cross([0.,0.,1.],x);M=np.column_stack((x,y,[0.,0.,1.]));local=(V-c)@M.T;xy=P[-1,:2]+local[:,:2];low=xy.min(0)-.01;high=xy.max(0)+.01
  gtloc=[]
  for tr,t in zip(groundtris,gt):
   good=np.all(tr[:,:,:2].max(1)>=low,axis=1)&np.all(tr[:,:,:2].min(1)<=high,axis=1);gtloc.append(t[good])
  height=np.maximum(*[terrain(xy,g,t)for t in gtloc]);z=float(np.max(height-local[:,2]));final=np.array([*P[-1,:2],z]);world=local+final;clearance=world[:,2]-height
  assert float(clearance.min())>=-1e-10 and float(clearance.min())<1e-8
  # Last conservative sphere sweep from previous simulated point to
  # contact pose; ensure same wood capsule source remains clear.
  m=(P[-1]+final)*.5;er=radius+.5*np.linalg.norm(P[-1]-final);ds=dist2(m[None,:],AA,BB)[0]
  if np.any(ds<=(RR+er)**2):rejected.append([int(ids[i]),'landing sphere wood']);continue
  # Source leaf rotation is slow actual artistic tumble about local
  # transverse axis; conservative sphere clearance encloses ALL rotation.
  q0=Rotation.from_matrix(orientation);q1=Rotation.from_matrix(M);from scipy.spatial.transform import Slerp
  qq=Slerp([0.,1.],Rotation.from_quat(np.vstack((q0.as_quat(),q1.as_quat()))));u=np.linspace(0,1,len(P));rot=qq(u).as_matrix();rot[-1]=M;P[-1]=final
  tag=f'actor_{int(ids[i])}';arr[tag+'_time_seconds']=ts.astype('f4');arr[tag+'_center_world']=P.astype('f4');arr[tag+'_rotation']=rot.astype('f4');arr[tag+'_final_world']=world.astype('f4');report.append(dict(source_actor_id=int(ids[i]),actual_parent_axis=ax,actual_original_event_artist_frame=float(ev[i,0]),actual_selected_reference_source_frame=650.0,physical_seconds_not_artist_frames=float(ts[-1]),actual_source_estimated_mass_kg=mass,actual_exact_donor_lamina_area_m2=area,actual_conservative_sphere_radius_m=radius,actual_initial_own_parent_clearance_steps=int(clear[0]),actual_other_wood_capsule_sweeps=len(near)*(len(P)-1),actual_no_other_wood_contact=True,actual_true_final_ground_contact_minimum_m=float(clearance.min()),actual_final_world_source_sha256=hd(world.astype('f4')),actual_final_xy_m=final[:2].tolist()))
 result=dict(scope='Representative actual complete mature Albizia green frost leaf falling source, original event artist frame held separate from physical seconds. True source wood capsules conservative swept spheres, exact original mature ground upper two fans for first landing. Estimated drag and wind, full leaf unchanged. Full all-actor release, actual foliage-to-foliage/surface grass, stable contact/restitution and native optics remain held.',source_hashes={str(q.relative_to(D)):sha(q)for q in(a,b,br,h)},actual_selected_source_pass=bool(report),actual_total_source_cohort=2690,actual_candidate_count=len(candidates),actual_validated_representatives=len(report),actual_rejected_candidates=rejected,rows=report)
 assert not out.exists();out.mkdir()
 if report:
  ar=out/'fresh-silk-selected-physical-leaf-fall-landing-source.npz';np.savez_compressed(ar,**arr);result.update(actual_archive_sha256=sha(ar),actual_archive_bytes=ar.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()})
 r=out/'fresh-silk-selected-physical-leaf-fall-landing-source-receipt.json';r.write_text(json.dumps(result,indent=2)+'\n');print(sha(r),len(report),len(rejected),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
