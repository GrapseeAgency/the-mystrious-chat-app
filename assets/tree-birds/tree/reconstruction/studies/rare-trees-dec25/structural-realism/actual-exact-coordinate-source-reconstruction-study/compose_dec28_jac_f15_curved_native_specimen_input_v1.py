"""Native-ready distinct actual curved living seedling, preserving exact
prior portrait and diagnostic camera for honest visual comparison.
New root/leaf source arrays are independently verified; prior input and
matched draft remain unchanged. No native launch."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from compose_dec28_jac_f15_fresh_native_specimen_input_v2 import D,need,sha,hd,faces,faces2tris,terrain,proj,smooth,K,pairs
def main(out):
 p=need(D/'dec28-jac-f15-curved-cylindrical-hypocotyl-source-v3/fresh-jac-f15-curved-cylindrical-hypocotyl-source.npz','24752e599b9559228ef17a5fafa29cde90e23ae523bd5896a0c9f5c051c17709')
 r=need(p.parent/'fresh-jac-f15-curved-cylindrical-hypocotyl-source-receipt.json','2060be803e28f7538885c8d1b57079ffc778ce888966af435d9ba43ae361e073')
 old=need(D/'dec28-jac-f15-fresh-native-source-input-v2/fresh-jac-f15-native-source-input-receipt.json','e80a9d458927bd1ed503276e27e82c277dcaf9f136ea0fe03299590e20d8b811')
 oldz=need(old.parent/'fresh-jac-f15-native-source-input.npz','205e09dc2d55dec930970a100f29c70323db77bcc99d90f796d282d617f5b8da')
 A=json.loads(r.read_bytes());O=json.loads(old.read_bytes());assert A['actual_source_all_pass'];Z=dict(np.load(p,allow_pickle=False));B=dict(np.load(oldz,allow_pickle=False));assert set(Z)<=set(B)or ('apex_corrected_compact_source_row_map'not in Z)
 # Original source arrays preserved aside from independently corrected
 # stem triangulation and the four actual rigid material translations.
 for k in Z:
  if k not in B:continue
  if k in ('apex_corrected_compact_host_world','apex_corrected_compact_host_triangles')or any(k==f'leaf_{i}_{tag}'for i in range(4)for tag in ('world','fresh_carrier_location_xyz')):continue
  assert np.array_equal(Z[k],B[k]),k
 g=O['source_original_young_growth'];plane=O['source_fixed_initial_ground_plane'];pressure=O['source_true_ground_pressure'];ground=Z['ground_basis'].astype('f8')+pressure*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'));assert np.array_equal(ground.astype('f4'),B['ground_f15_world'])
 gt=[faces2tris(faces(Z['ground_corners'],Z['ground_offsets']),i)for i in(0,1)];host=Z['apex_corrected_compact_host_world'].astype('f8');above=host[:,2]-np.maximum(*[terrain(host[:,:2],ground,t)for t in gt]);ref=O['source_young_cortex_reference_min_actual_material_exit_m'];mask=smooth(above/(2*ref)).astype('f4');assert np.all(mask[above<=0]==0)
 Z.update(ground_f15_world=B['ground_f15_world'],fresh_young_cortex_mask=mask,diagnostic_camera_matrix_world=B['diagnostic_camera_matrix_world'])
 # Old prior geometry is no longer the source row map; source array
 # omission is intentional and explicitly verified.
 leaves=[];w=[]
 for i in range(4):
  local=Z[f'leaf_{i}_local'].astype('f8');scale=Z[f'leaf_{i}_original_scale_xyz'].astype('f8');rotation=Z[f'leaf_{i}_original_rotation_xyz'].astype('f8');loc=Z[f'leaf_{i}_fresh_carrier_location_xyz'].astype('f8')
  world=(local*scale)@Rotation.from_euler('xyz',rotation).as_matrix().T+loc;world[:,2]=plane+(world[:,2]-plane)*g;V=Z[f'leaf_{i}_world'].astype('f8');err=float(np.max(abs(world-V)));assert err<3e-6,(i,err);leaves.append(V);w.append(dict(actor=i,actual_clock_and_rigid_new_material_translation_world_error_m=err))
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);cp=[];ht=host[Z['apex_corrected_compact_host_triangles']]
 for tt in gt:
  B0=ground[tt];_,h=pairs(ht,B0,Q)
  for i,j in h:cp.extend(Q['contact_points'](ht[i],B0[j]).tolist())
 cp=np.asarray(cp);assert len(cp)>0;plant=np.concatenate((host[above>0],cp,*leaves));camera=O['source_diagnostic_camera'];uv=proj(plant,np.asarray(camera['camera_matrix_world']),camera['orthographic_scale_m']);lo=uv.min(0);hi=uv.max(0);assert np.all(lo>0)and np.all(hi<[384,682]),(lo,hi)
 out.mkdir();ar=out/'fresh-jac-f15-native-source-input.npz';np.savez_compressed(ar,**Z)
 result=dict(O);result.update(scope='Distinct actual curved cylindrical hypocotyl and four rigid old-clock juvenile material seats. Old root, terminal apex and source portrait/diagnostic view retained; static f15 no historical/native/full lifecycle visual claim.',source_hashes={**O['source_hashes'],**{str(x.relative_to(D)):sha(x)for x in(p,r,old,oldz)}},source_diagnostic_camera_scope='Exact prior independently viewed camera retained for comparative fresh source. Actual corrected plant projected full fit inside same frame; no native acceptance.',actual_corrected_full_plant_pixel_bounds=[lo.tolist(),hi.tolist()],actual_corrected_source_plant_height_m=float(np.ptp(plant[:,2])),actual_source_ground_contact_witnesses=len(cp),actual_rigid_leaf_fresh_translation_world_witnesses=w,source_array_sha256=sha(ar),source_array_bytes=ar.stat().st_size,source_array_members={k:dict(shape=list(x.shape),sha256=hd(x))for k,x in Z.items()})
 rec=out/'fresh-jac-f15-native-source-input-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),sha(ar),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
