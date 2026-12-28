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
 A=J['rows'][0];assert A['actor']['station']==.07 and A['actor']['first']==1;sc,rot,loc,locationmatch=pose(A);q=float(sc[1]/max(x['scale_xyz'][1]for x in A['keys']));M=build_first_jac(q,L['actual_local_nominal_reach_m'],L['actual_local_nominal_petiole_radius_m']);v=np.asarray(M.vertices)/smooth(q);T=np.asarray(M.triangles,dtype='i4');W=Rotation.from_euler('xyz',rot).as_matrix();P0=(v*sc)@W.T;P0[:,2]*=g
 u=.07*12;c=(1-u)*stem[0].mean(0)+u*stem[1].mean(0);ax=unit(stem[1].mean(0)-stem[0].mean(0));pet=M.groups[0];dr=unit(P0[19]-P0[18]);radial=P0[:9]-P0[18];rad=float(np.max(np.linalg.norm(radial-(radial@dr)[:,None]*dr,axis=1)));ex=[hits(hostv[t],c,dr)for t in ht];assert all(len(x)%2 and x[0]>1.8*rad for x in ex)
 pivot=c+dr*(min(x[0]for x in ex)-.72*rad);d0=pivot-c;assert abs(d0@ax)<=np.linalg.norm(d0-ax*(d0@ax));world=P0+pivot
 pre=pivot.copy();pre[2]=plane+(pre[2]-plane)/g;local=(v+((pre-loc)@W)/sc).astype('f4');replay=(local.astype('f8')*sc)@W.T+loc;replay[:,2]=plane+(replay[:,2]-plane)*g;assert np.max(abs(world-replay))<1e-7;world=replay
 checks=[];held=[];neighborheld=[]
 for k,t in enumerate(ht):
  n,h=pairs(world[T],hostv[t],Q);seat=(h[:,0]>=pet[3])&(h[:,0]<pet[4]);bad=h[~seat];checks.append(dict(host_fan=k,actual_narrow_pairs=n,actual_finite_petiole_contacts=int(seat.sum()),actual_distal_contacts=len(bad)))
  if not seat.any()or len(bad):held.append(['host',k])
 for k,t in enumerate(gt):
  n,h=pairs(world[T],ground[t],Q);checks.append(dict(ground_fan=k,actual_narrow_pairs=n,actual_contacts=len(h)))
  if len(h):held.append(['ground',k])
 for k,t in enumerate(rt):
  for i,r0 in enumerate(roots,1):
   n,h=pairs(world[T],r0[t],Q);checks.append(dict(root_fan=k,axis=i,actual_narrow_pairs=n,actual_contacts=len(h)))
   if len(h):held.append(['root',k,i])
 # Source-only legacy neighbors from exact historical author recipe and
 # verified specimen with non-native vector adapter. Match topology,
 # retain position hash mismatches explicitly; never call exact archived.
 spec=json.loads(specp.read_bytes());nodes=[x for x in ast.parse(src.read_bytes()).body if isinstance(x,(ast.ClassDef,ast.FunctionDef))and x.name in ('G','leaf_shape')];assert [x.name for x in nodes]==['G','leaf_shape'];NS=dict(V=V,Z=V((0,0,1)),Q=spec,H=spec['habit'],A=False,W=2*pi,Quaternion=Q0,sin=sin,cos=cos,pi=pi,random=random);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),NS)
 legacy={}
 for variant in (0,1):
  B0,traits=NS['leaf_shape'](variant,True,0);assert traits==json.loads(oldauthor.read_bytes())['real_leaf_traits'][variant];v0=np.asarray(B0.p,dtype='f4');corn=np.asarray([x for f0 in B0.f for x in f0],dtype='i4');offs=np.r_[0,np.cumsum([len(f0)for f0 in B0.f])].astype('i4');oref=O['donors'][variant];assert hd(corn)==oref['actual_original_corners_sha256']and hd(offs)==oref['actual_original_offsets_sha256'];rawsha=hd(v0);sy=min(1.10,.26/max(.001,float(v0[:,1].max())));v0[:,0]*=1.10;v0[:,1]*=sy;legacy[variant]=(v0.astype('f8'),[list(x)for x in B0.f],dict(source_variant=variant,source_position_sha256=rawsha,old_native_position_expected_sha256=oref['actual_original_native_position_sha256'],source_native_position_exact=rawsha==oref['actual_original_native_position_sha256'],source_living_v2_geometry_sha256=hd(v0),old_native_living_v2_expected_sha256=oref['actual_exact_living_v2_recipe_xy_position_sha256'],source_topology_exact=True,actual_botanical_traits=traits))
 for row in J['rows'][1:]:
  sc0,ro0,lo0,matches=pose(row)
  if max(sc0)<=0:continue
  variant=row['actual_original_v1_donor_variant'];vv,ff,proof=legacy[variant];other=(vv*sc0)@Rotation.from_euler('xyz',ro0).as_matrix().T+lo0;other[:,2]=plane+(other[:,2]-plane)*g
  for fan in (0,1):
   n,h=pairs(world[T],other[faces2tris(ff,fan)],Q);checks.append(dict(neighbor=row['actor']['name'],donor_fan=fan,actual_legacy_source_only=True,actual_original_native_location_hash_matches=matches,actual_narrow_pairs=n,actual_source_adapter_contact_pairs=len(h)))
   if len(h):neighborheld.append([row['actor']['name'],fan])
 result=dict(scope='Distinct actual f15 first Jac odd-pinnate donor rooted on fresh source V3, no historical merged/native host. Exact root and original source carrier clock; finite direct .070 material root seat, actual terrain and buried roots. Legacy neighbors pure source only, exact topology but original native position mismatches explicitly held. No cotyledon or whole-life acceptance.',source_hashes={x.name:sha(x)for x in(p,rootp,clock,donor,oldrec,src,specp,oldauthor,Gp)},actual_source_first_actor=A['actor'],actual_original_first_location_curve_hash_matches=locationmatch,actual_source_q=q,actual_first_world_petiole_radius_m=rad,actual_rooted_center_m=c.tolist(),actual_paired_fan_exits_m=[x.tolist()for x in ex],actual_world_pivot_m=pivot.tolist(),actual_fresh_local_geometry_sha256=hd(local),actual_fresh_world_extent_m=np.ptp(world,axis=0).tolist(),actual_host_root_ground_source_pass=not held,actual_source_adapter_neighbor_screen_pass=not neighborheld,actual_legacy_native_position_archive_still_held=True,actual_legacy_donor_source_proofs=[x[2]for x in legacy.values()],actual_checks=checks,actual_held=held,actual_neighbor_held=neighborheld)
 assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(sha(out),held,neighborheld,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
