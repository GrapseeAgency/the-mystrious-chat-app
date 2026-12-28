"""First true Jac seedling leaf on distinct actual f15 fresh grounded source.
Exact corrected root and original source clock. Neighbor legacy source
pure adapter source topology matched, original native position bytes
explicitly not matched. No historical merged/scene/native claim."""
from pathlib import Path
import sys,json,hashlib,ast,random
from math import sin,cos,pi
import numpy as np
from scipy.spatial.transform import Rotation
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import D,need,sha,faces,at
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import sample,faces2tris,pairs,hits,unit,V,Q0
from measure_dec28_silk_early_root_grade_and_living_cortex_v1 import terrain
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import K
from derive_dec28_jac_first_imparipinnate_juvenile_v2 import build_first_jac,smooth
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def main(out):
 p=need(D/'dec28-system-corrected-ring-source-jac-v1/corrected-coordinate-reconstruction-candidate.npz','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849')
 rootp=need(D/'DEC28-JAC-f15-FRESH-GROUNDED-ACTUAL-ROOT-AXES-v3.json','996d397c6a543fc00f4c3363b095782355d551c969b0a5d3c05f33a24826bac1')
 clock=need(D/'DEC28-JAC-FIRST-LEAF-ORIGINAL-CLOCK-SOURCE-v1.json','d87681f05baf55533872eb4321985108312e93db2b51d1e0437c93fab680700c')
 donor=need(D/'DEC28-JAC-FIRST-IMPARIPINNATE-LOCAL-SOURCE-v3.json','d20b043894cf213aeed22154516c69bf191179784d2e7d1c57d8065db0fa5058')
 oldrec=need(D/'actual-jac-early-original-leaf-source-actions-pure-v3/actual-jac-early-original-leaf-source-actions-receipt-v3.json','644d7c4c55d1a67097029245471ebcb75096f28bbef365e0bfa5e2927aeb1a83')
 src=need(D.parent.parent/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
 specp=need(D.parent.parent/'cerrado-jacaranda-study/specimen.json','03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3')
 oldauthor=need(D.parent.parent/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3')
 Gp=need(D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/jac.json','b7f990f6f12a238de26e41ed4e2d59b9a95fa7883f81292a1084762fa604c352')
 R=json.loads(rootp.read_bytes());assert R['actual_new_grounded_source_pass'];J=json.loads(clock.read_bytes());L=json.loads(donor.read_bytes());assert L['actual_selected_local_donor_pass'];O=json.loads(oldrec.read_bytes());f=15.;g=R['actual_f15_original_source_factor'];plane=R['actual_fixed_initial_original_terrain_plane_m'];Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q)
 Z=np.load(p,allow_pickle=False);d=Z['axis_0000_dates'];raw=Z['axis_0000_rings'];a=sample(d,raw,f).astype('f8');stem=a.copy();stem[...,2]=plane+np.minimum(stem[...,2]-plane,0.)+g*np.maximum(stem[...,2]-plane,0.);stem=stem.astype('f4').astype('f8');assert hd(stem.astype('f4'))==R['actual_source_stem_geometry_sha256']
 rb=R['actual_new_basal_collar'];base=stem[0].copy();bc=base.mean(0);B1=base.copy();B1[:,2]-=rb['actual_measurement_derived_collar_extension_m'];B2=bc+(B1-B1.mean(0))*.62;B2[:,2]+=B1[:,2].mean()-bc[2]-rb['actual_new_terminal_taper_depth_m'];hostv=np.concatenate([stem.reshape(-1,3),B1,B2]).astype('f4').astype('f8');assert hd(hostv.astype('f4'))==rb['actual_new_host_vertex_sha256']
 HF=[list(x)for x in Q['faces'](13,11)];HF.pop(132)
 for lo,hi in ((154,143),(143,0)):
  for k in range(11):
   z=(k+1)%11;HF.append([lo+k,lo+z,hi+z,hi+k])
 HF.append(list(range(164,153,-1)));assert hd(np.asarray([x for f0 in HF for x in f0],dtype='i4'))==rb['actual_new_host_face_sha256']
 ht=[faces2tris(HF,k)for k in (0,1)];rt=[Q['indices'](3,11,k)for k in (0,1)];roots=[]
 for i,row in enumerate(R['actual_six_root_rows'],1):
  b=sample(Z[f'axis_{i:04d}_dates'],Z[f'axis_{i:04d}_rings'],f).astype('f8')[:3].copy();b[...,2]-=np.asarray(row['actual_ground_vertical_lowering_m'])[:,None];b=b.astype('f4');assert hd(b)==row['actual_new_root_geometry_sha256'];roots.append(b.astype('f8').reshape(-1,3))
 G=json.loads(Gp.read_bytes());B=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');P=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');o=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4');F=faces(c,o);gt=[faces2tris(F,k)for k in (0,1)];assert hd(B)==G['actual_original_ground_vertex_sha256'] and hd(P)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256'] and hd(c)==G['actual_original_ground_corner_vertices_sha256'] and hd(o)==G['actual_original_ground_face_offsets_sha256'];ground=B.astype('f8')+R['actual_f15_pressure']*(P.astype('f8')-B)
 def pose(row):
  F=np.asarray([x['frame']for x in row['keys']]);sc=np.asarray([x['scale_xyz']for x in row['keys']]);rot=np.asarray([x['rotation_xyz_rad']for x in row['keys']]);C=np.asarray([sample(d,raw,t).astype('f4').mean(1)for t in F],dtype='f8');u=row['actor']['station']*12;m=int(u);a=u-m;loc=((1-a)*C[:,m]+a*C[:,m+1]).astype('f4')
  sig=[hd(np.column_stack((F,loc[:,k])).astype('f4'))for k in range(3)];old=next(x for x in O['rows']if x['actor']==row['actor']['name']);match=[sig[k]==old['actual_native_curves'][f'location:{k}']['sha256']for k in range(3)]
  return at(F,sc,f),at(F,rot,f),at(F,loc,f),match
 firstproof=need(D/'DEC28-JAC-f15-FIRST-TRUE-LEAF-FRESH-ROOTED-SOURCE-v1.json','e2a760663e93ebf22c1d9905a3da592cd4598d0398297a08902f553881c33df2')
 Fp=json.loads(firstproof.read_bytes());assert Fp['actual_host_root_ground_source_pass'];oldtraits=json.loads(oldauthor.read_bytes())['real_leaf_traits'];firstvariant=J['rows'][0]['actual_original_v1_donor_variant'];baseL=oldtraits[firstvariant]['rachis_length_m']
 negative=need(D/'dec28-jac-f15-four-juvenile-fresh-rooted-source-v1/fresh-jac-four-juvenile-rooted-f15-source-receipt.json','45ed0fc81a5cfe66efa13de77957c4a2f49bdb5a50cace3005c9fe5ef304f9c5');assert not json.loads(negative.read_bytes())['actual_all_four_joint_source_pass']
 actors=[];held=[];checks=[];arr=dict(root_host_world=hostv.astype('f4'),root_host_faces_flat=np.asarray([x for f0 in HF for x in f0],dtype='i4'),root_host_face_offsets=np.r_[0,np.cumsum([len(f0)for f0 in HF])].astype('i4'),six_active_roots_world=np.asarray(roots,dtype='f4'),ground_basis=B,ground_pressure=P,ground_corners=c,ground_offsets=o)
 for k,A in enumerate(J['rows']):
  sc,rot,loc,locationmatch=pose(A);q=float(sc[1]/max(x['scale_xyz'][1]for x in A['keys']));variant=A['actual_original_v1_donor_variant'];ratio=float(oldtraits[variant]['rachis_length_m']/baseL)
  # Reference actual early Jac study Fig4G shows odd-pinnate true foliage,
  # not mature-like multipinnate comb. Continue the same five-leaflet
  # juvenile stage conservatively, while preserving distinct original
  # donor relative rachis lengths and actual source carrier q/orientation.
  M=build_first_jac(q,L['actual_local_nominal_reach_m']*ratio,L['actual_local_nominal_petiole_radius_m']*ratio);v=np.asarray(M.vertices)/smooth(q);T=np.asarray(M.triangles,dtype='i4');W=Rotation.from_euler('xyz',rot).as_matrix();P0=(v*sc)@W.T;P0[:,2]*=g
  u=A['actor']['station']*12;j=int(u);a0=u-j;c0=stem[j].mean(0);c1=stem[j+1].mean(0);center=(1-a0)*c0+a0*c1;ax=unit(c1-c0);pet=M.groups[0];dr=unit(P0[19]-P0[18]);radial=P0[:9]-P0[18];rad=float(np.max(np.linalg.norm(radial-(radial@dr)[:,None]*dr,axis=1)));ex=[hits(hostv[t],center,dr)for t in ht]
  if not all(len(x)%2 and x[0]>1.8*rad for x in ex):
   held.append([k,'actual source direct material ray finite seat unavailable']);actors.append(None);checks.append(dict(actor=k,source_station=A['actor']['station'],actual_source_both_ray_exits_m=[x.tolist()for x in ex],actual_source_radius_m=rad));continue
  pivot=center+dr*(min(x[0]for x in ex)-.72*rad);d0=pivot-center;method='direct actual original petiole ray';directex=[x.tolist()for x in ex]
  if abs(d0@ax)>np.linalg.norm(d0-ax*(d0@ax)):
   # Original V1 held only actor1 because original directed petiole has
   # strong axial component. Use exact radial material plane at same
   # original station; no donor rotation or pitch change.
   assert k==1
   radial_ray=unit(dr-ax*(dr@ax));ex=[]
   for t in ht:
    tri=hostv[t];dd=(tri-center)@ax;ex.append(hits(tri[(dd.min(1)<=1e-10)&(dd.max(1)>=-1e-10)],center,radial_ray))
   if not all(len(x)%2 and x[0]>1.8*rad for x in ex):
    held.append([k,'actual material plane radial finite seat unavailable']);actors.append(None);continue
   pivot=center+radial_ray*(min(x[0]for x in ex)-.72*rad);method='actual radial plane of same material station, original donor orientation unchanged'
  world=P0+pivot;pre=pivot.copy();pre[2]=plane+(pre[2]-plane)/g;local=(v+((pre-loc)@W)/sc).astype('f4');replay=(local.astype('f8')*sc)@W.T+loc;replay[:,2]=plane+(replay[:,2]-plane)*g;assert np.max(abs(world-replay))<1e-7;world=replay
  if k==0:assert hd(local)==Fp['actual_fresh_local_geometry_sha256']
  E=np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2)
  material=np.full(len(T),3,dtype='i4')
  for group in M.groups:
   if group[0].endswith('_lamina'):material[group[3]:group[4]]=2
  arr.update({f'leaf_{k}_local':local,f'leaf_{k}_world':world.astype('f4'),f'leaf_{k}_triangles':T,f'leaf_{k}_material_indices':material,f'leaf_{k}_original_rotation_xyz':rot.astype('f4'),f'leaf_{k}_original_scale_xyz':sc.astype('f4'),f'leaf_{k}_fresh_carrier_location_xyz':loc.astype('f4')})
  actors.append((world,T,pet,M))
  checks.append(dict(actor=k,actual_original_source_actor=A['actor'],actual_original_source_variant=variant,actual_old_source_variant_rachis_ratio=ratio,actual_original_source_q=q,actual_old_native_location_hash_matches=locationmatch,actual_original_direct_host_exits_m=directex,actual_material_seat_method=method,actual_both_host_exits_m=[x.tolist()for x in ex],actual_petiole_radius_m=rad,actual_world_pivot_m=pivot.tolist(),actual_local_pose_sha256=hd(local),actual_world_extent_m=np.ptp(world,axis=0).tolist(),actual_leaflet_count=5))
  for fan,t in enumerate(ht):
   n,h=pairs(world[T],hostv[t],Q);seat=(h[:,0]>=pet[3])&(h[:,0]<pet[4]);bad=h[~seat];checks.append(dict(actor=k,host_fan=fan,actual_narrow_pairs=n,actual_finite_petiole_contacts=int(seat.sum()),actual_distal_contacts=len(bad)))
   if not seat.any()or len(bad):held.append([k,fan,'host'])
  for fan,t in enumerate(gt):
   n,h=pairs(world[T],ground[t],Q);checks.append(dict(actor=k,ground_fan=fan,actual_narrow_pairs=n,actual_contacts=len(h)))
   if len(h):held.append([k,fan,'ground'])
  for fan,t in enumerate(rt):
   for m,r0 in enumerate(roots,1):
    n,h=pairs(world[T],r0[t],Q);checks.append(dict(actor=k,root_fan=fan,root_axis=m,actual_narrow_pairs=n,actual_contacts=len(h)))
    if len(h):held.append([k,fan,m,'root'])
  groups=[x for x in M.groups if x[0].endswith('_lamina')];total=0;own=[]
  for m,U in enumerate(groups):
   for V0 in groups[m+1:]:
    n,h=pairs(world[T[U[3]:U[4]]],world[T[V0[3]:V0[4]]],Q);total+=n
    if len(h):own.append(dict(a=U[0],b=V0[0],pairs=len(h)))
  checks.append(dict(actor=k,actual_own_lamina_narrow_pairs=total,actual_own_lamina_contacts=own))
  if own:held.append([k,'own lamina'])
 for i,a0 in enumerate(actors):
  if a0 is None:continue
  for k,b0 in enumerate(actors[i+1:],i+1):
   if b0 is None:continue
   n,h=pairs(a0[0][a0[1]],b0[0][b0[1]],Q);checks.append(dict(actor=i,neighbor=k,actual_narrow_pairs=n,actual_contacts=len(h),witness=h[:5].tolist()))
   if len(h):held.append([i,k,'neighbor'])
 result=dict(scope='Fresh distinct Jac f15 V2 four early juvenile odd-pinnate true leaf donor source candidates on actual fresh grounded root3. Existing first exact qualified geometry preserved. Conservative authentic Jac seedling Fig4G five-leaflet stage on real original actor stations, original scale/rotation clocks and original donor relative rachis lengths, no extra actors or arbitrary density. Original native old location/neighbor donor archive not claimed. Old inherited apex held; no native/continuous/lifecycle claim.',source_hashes={x.name:sha(x)for x in(p,rootp,clock,donor,oldrec,src,specp,oldauthor,Gp,firstproof,negative)},actual_source_f15_growth=g,actual_source_fixed_plane_m=plane,actual_source_ground_pressure=R['actual_f15_pressure'],actual_all_four_joint_source_pass=not held,actual_held=held,actual_source_checks=checks)
 assert not out.exists();out.mkdir()
 if not held:
  arc=out/'fresh-jac-four-juvenile-rooted-f15-source.npz';np.savez_compressed(arc,**arr);result.update(actual_source_array_sha256=sha(arc),actual_source_array_bytes=arc.stat().st_size,actual_source_array_members={k:dict(shape=list(v.shape),sha256=hd(v))for k,v in arr.items()})
 rec=out/'fresh-jac-four-juvenile-rooted-f15-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
