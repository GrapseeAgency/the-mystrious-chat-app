"""Compose only selected qualified Leaf0001 juvenile and measured living
cortex field. Root geometry remains exact, all held root variants excluded.
No native launch, recovered native byte identity or acceptance claim.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from measure_dec28_silk_early_root_grade_and_living_cortex_v1 import terrain,smooth,D,S,R,sha,hd,need
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import faces,faces2tris,at
from derive_dec28_silk_early_one_pair_bipinnate_donor_v4 import build_early_one_pair
def main(out):
 assert not out.exists()
 p=need(S/'early-specimen-native-source-input.npz','8ee623ef47b38602e76794d40366772aee10fb93acf4a77f8dbdfe8199ce64d4')
 jr=need(S/'early-specimen-source-composition-receipt.json','15ac5c40482aeb2c34614cac9d7569d6f89cac73618141dda3946e70cc4200d0')
 pr=need(D/'DEC28-SILK-EARLY-ONE-PAIR-ACTUAL-HOST-SOURCE-v4.json','3f29f8530f38376c678da6518f99b8c28dfc1417c03a67865ba920c2453c47c4')
 mr=need(D/'DEC28-SILK-EARLY-ROOT-GRADE-AND-LIVING-CORTEX-v1.json','28ffca20916f5431aa7feede348d9e8eb2d3d902cc1773cf888a2e14abc346d3')
 rr=need(D/'DEC28-SILK-ACTUAL-070-CAMBIAL-FAN-RESEAT-v1.json','52ca64758574915739e537bc0b2fd5750f6c3f5153ed4742c9369a2d58083a89')
 rp=need(R/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
 J=json.loads(jr.read_bytes());P=json.loads(pr.read_bytes());M=json.loads(mr.read_bytes());A=json.loads(rr.read_bytes());assert P['actual_selected_source_pass']and len(P['rows'])==12
 with np.load(p,allow_pickle=False)as Z:arrays={k:Z[k]for k in Z.files}
 Z=arrays;F=Z['action_frames'];frames=Z['sample_frames'];plane=J['fixed_ground_plane_m'];gt=[faces2tris(faces(Z['ground_faces_flat'],Z['ground_face_offsets']),k)for k in (0,1)]
 with np.load(rp,allow_pickle=False)as raw:d=raw['axis_0000_dates'];a0=raw['axis_0000_rings'][:,0].mean(1)
 ds=np.asarray([r['frame']for r in A['rows']]);radii=np.asarray([r['actual_min_radial_exit_m']for r in A['rows']]);local=[];world=[];masks=[];tri=None;rows=[]
 for i,f in enumerate(frames):
  f=float(f);g=float(Z['growth_samples'][i]);loc=at(F,Z['actor_0001_location'],f);sc=at(F,Z['actor_0001_scale'],f);rt=at(F,Z['actor_0001_rotation'],f);Q=Rotation.from_euler('xyz',rt).as_matrix()
  if i==0:assert np.max(sc)==0;local.append(None);world.append(None)
  else:
   row=next(r for r in P['rows']if r['frame']==f);assert row['held'] is False
   q=row['source_q'];assert np.array_equal(sc,np.asarray(row['original_scale_xyz']))and np.array_equal(rt,np.asarray(row['original_euler_rad']))
   donor=build_early_one_pair(q);vv=np.asarray(donor.vertices,dtype='f8')/smooth(q);t=np.asarray(donor.triangles,dtype='i4');tri=t if tri is None else tri;assert np.array_equal(t,tri)
   vv=vv@Rotation.from_euler('x',row['local_positive_duplicate_pitch_relief_rad']).as_matrix().T
   pivot=np.asarray(row['candidate_actual_skin_socket_m']);target=(vv*sc)@Q.T;target[:,2]*=g;target+=pivot
   assert np.max(abs(np.ptp(target,axis=0)-row['candidate_world_extent_m']))<1e-10
   pre=pivot.copy();pre[2]=plane+(pre[2]-plane)/g;delta=((pre-loc)@Q)/sc;ll=vv+delta
   replay=(ll*sc)@Q.T+loc;replay[:,2]=plane+(replay[:,2]-plane)*g;assert np.max(abs(replay-target))<1e-10
   local.append(ll.astype('f4'));world.append(target.astype('f4'))
  # Same exact green mask source as earlier audited field; verify byte
  # digest before handing it to future explicit material author.
  v=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i])
  h=np.maximum(*[terrain(v[:,:2],ground,t)for t in gt]);above=v[:,2]-h;r0=np.asarray([np.interp(f,d,a0[:,j])for j in range(3)]);rh=float(np.interp(f,ds,radii))
  upper=np.r_[np.arange(132),np.arange(4225,len(v))];roof=np.arange(132,4092);c=v[:132].reshape(12,11,3).mean(1);zr=np.r_[float(np.median(h[roof])),c[0,2]];cr=np.vstack((r0[:2],c[0,:2]));u=np.clip((v[:,2]-zr[0])/(zr[1]-zr[0]),0.,1.);center=cr[0]*(1-u[:,None])+cr[1]*u[:,None];rd=np.linalg.norm(v[:,:2]-center,axis=1)
  shade=smooth(above/(2*rh));mask=np.zeros(len(v),dtype='f4');mask[upper]=shade[upper];mask[roof]=(shade[roof]*np.exp(-(rd[roof]/(2*rh))**2)).astype('f4')
  witness=M['rows'][i];assert witness['frame']==f and hd(mask)==witness['source_material_mask_sha256'] and np.all(mask[above<=0]==0)
  masks.append(mask);rows.append(dict(frame=f,source_root_exact_sha256=hd(Z['root_world_positions'][i]),source_green_field_exact_sha256=hd(mask)))
 first=local[1];local[0]=first.copy();loc=at(F,Z['actor_0001_location'],float(frames[0]));loc[2]=plane+(loc[2]-plane)*float(Z['growth_samples'][0]);world[0]=np.repeat(loc[None],len(first),axis=0).astype('f4')
 extras=dict(second_local_positions=np.asarray(local,dtype='f4'),second_world_positions=np.asarray(world,dtype='f4'),second_triangles=tri,living_cortex_weights=np.asarray(masks,dtype='f4'))
 assert all(k not in arrays for k in extras);arrays.update(extras)
 out.mkdir();payload=out/'early-specimen-green-one-pair-source-input.npz';np.savez_compressed(payload,**arrays)
 J.update(scope='Distinct source composition only: exact last actual root geometry unchanged, all held roof geometry excluded. Actual one-pair early juvenile donor Leaf0001 on old .094 actor and original old action. Exact measured living cortex mask. No native author, material shader or optical claim.',array_archive_sha256=sha(payload),array_archive_bytes=payload.stat().st_size,source_arrays={k:dict(shape=list(v.shape),sha256=hd(v))for k,v in arrays.items()},candidate_proofs={str(x.relative_to(R)):sha(x)for x in(p,jr,pr,mr,rr,rp)},source_qualified_new_leaf_actor=1,source_living_microrelief_cap_m=float(M['rows'][0]['proposed_seedling_bump_distance_m']),source_material_guidance=M['candidate_material_source'],source_green_one_pair_rows=rows)
 rec=out/'early-specimen-green-one-pair-source-receipt.json';rec.write_text(json.dumps(J,indent=2)+'\n');print(sha(rec),sha(payload),payload.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
