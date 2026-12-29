"""Actual mature Albizia crown day/night donor pose source partition.
Physically hinged true V5 leaflet geometry (0/20/40deg locally qualified),
actual original adaptive root and complete distal seam retained, corrected
upper/lower material source exact, 2850 source identities/gates unchanged.
Discrete source snapshots only, no full canopy collision or optical claim."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 B=need(D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5/fresh-silk-mature-bipinnate-leaf-donors.npz','43cd810e756e7b5c5f3bad2173a645c23fb18a4465e082d4bf8e337295f76f85')
 P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a')
 C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d')
 M=need(D/'dec29-silk-mature-actual-bipinnate-surface-material-v1/silk-mature-actual-bipinnate-surface-material.npz','bdd770b5c17c0e79eee166e2e3d493436398f23c5ddafe2aa8725cad4b33a90d')
 H=D/'dec28-silk-fresh-mature-nyctinastic-leaflet-motion-v1'
 h=H/'fresh-silk-mature-nyctinastic-leaflet-motion.npz';hr=H/'fresh-silk-mature-nyctinastic-leaflet-motion-receipt.json';J=json.loads(hr.read_bytes());need(h,J['actual_archive_sha256']);assert J['actual_all_motion_poses_qualified']and not J['actual_pose_holds']
 Z=np.load(B,allow_pickle=False);X=np.load(P,allow_pickle=False);K=np.load(C,allow_pickle=False);A=np.load(M,allow_pickle=False);Q=np.load(h,allow_pickle=False);assert len(K['source_actor_ids'])==2850 and np.array_equal(K['source_actor_ids'],A['actual_source_actor_ids'])
 arr={};rows=[]
 for k in range(2,7):
  tag=f'donor_{k}';v=Z[tag+'_vertices'];f=Z[tag+'_triangles'];roots=np.r_[np.arange(14),63];mask=np.all(np.isin(f,roots),axis=1);dist=np.unique(f[~mask]);seam=np.intersect1d(roots,dist)
  pose=Q[tag+'_qualified_vertices'];angles=Q[tag+'_qualified_rotation_deg'];assert tuple(angles)==(0.,20.,40.)and np.array_equal(pose[0],v)
  assert all(np.array_equal(p[roots],v[roots])for p in pose)
  d=pose[:,dist];assert np.array_equal(d[0],X[tag+'_distal_vertices'])and all(np.array_equal(pose[i,seam],v[seam])for i in range(3))
  assert len(A[tag+'_distal_material_indices'])==len(X[tag+'_distal_triangles'])
  arr[tag+'_distal_pose_vertices']=d;arr[tag+'_angles_deg']=angles;arr[tag+'_distal_triangles']=X[tag+'_distal_triangles'];arr[tag+'_distal_material_indices']=A[tag+'_distal_material_indices'];rows.append(dict(variant=k,actual_source_donor_poses=[0,20,40],actual_old_exact_root_and_seam_unchanged=True,actual_original_open_pose_exact=True,actual_distal_source_vertex_count=len(dist),actual_lower_material_face_count=int(np.sum(A[tag+'_distal_material_indices']==4))))
 # Generic illustrative local day/night transition; actual source
 # circadian posture separate from phenological season clocks.
 # Discrete endpoints from only physically qualified source poses.
 hours=np.array([0,4,6,8,12,16,18,20,24],dtype='f4');angle=np.array([40,40,20,0,0,0,20,40,40],dtype='f4');poses=np.tile((angle/20).astype('i1')[None,None,:],(len(K['source_frames']),len(K['source_actor_ids']),1));g=K['source_actor_gate'];poses=np.where(g[:,:,None]>0,poses,-1).astype('i1')
 # Younger unfolding/detached source stages retain exact original
 # phenotype gates and can be visually treated separately; no
 # collapsing mature blades as seasonal shrink effect.
 arr.update(source_frames=K['source_frames'],actual_source_actor_ids=K['source_actor_ids'],actual_source_actor_generation=K['source_actor_generation'],actual_source_actor_gate=g,actual_source_actor_open_fraction=K['source_actor_open_fraction'],actual_example_local_hours=hours,actual_example_donor_angle_deg=angle,actual_discrete_donor_pose_index=poses)
 assert not out.exists();out.mkdir();p=out/'silk-mature-crown-nyctinasty-shared-pose-source.npz';np.savez_compressed(p,**arr);r=out/'silk-mature-crown-nyctinasty-shared-pose-source-receipt.json';r.write_text(json.dumps(dict(scope='Actual mature donor physical day/night hinge discrete pose partition, exact existing root/seam/geometry and corrected lower face material. Actual existing mature seasonal gates and actor IDs immutable. Generic illustrative dawn/dusk hours, not measured exact species circadian calendar. Old source donor same-pinna near-neighbor local checked, cross-pinna and whole crown/continuous between-pose contacts, native/optical remain held.',source_hashes={str(v.relative_to(R)):sha(v)for v in(B,P,C,M,h,hr)},actual_source_partition_pass=True,actual_source_actor_count=len(K['source_actor_ids']),actual_source_seasonal_gates_exact=True,actual_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
