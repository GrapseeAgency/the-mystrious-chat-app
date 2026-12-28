"""Native-ready fresh reference-guided static biological Jac seedling.
Original four actor source and prior native remain intact. Actual root,
opposite protophyll and cotyledon source, exact soil aggregates re-screened,
new physically centered close camera. No native execution or old timing.
"""
from pathlib import Path
import json,sys,math
import numpy as np
from compose_dec28_jac_f15_fresh_native_specimen_input_v2 import D,need,sha,hd,faces,faces2tris,terrain,proj,smooth,K,pairs,unit,area
def main(out):
 p=need(D/'dec28-jac-fresh-opposite-cotyledon-protophyll-stage-v1/fresh-jac-cotyledon-protophyll-stage-source.npz','c87730e037cb440aa64a38714d6e42d95673fc314388a90f523db7e99b080e65')
 r=need(p.parent/'fresh-jac-cotyledon-protophyll-stage-source-receipt.json','be27efef34a6369cb58e07f62c85e9307351c9efb4d8f991f7a202c7715d42c0')
 h=need(D/'dec28-jac-f15-grounded-soil-aggregate-source-v3/fresh-jac-f15-grounded-soil-aggregates-source.npz','b9c2a2a2c50e4fcbe73e95a16a310a5542e67620ce0b0889eeaf467c6d0085e8')
 hr=need(h.parent/'fresh-jac-f15-grounded-soil-aggregates-source-compact-receipt.json','387222130931e24157c507ff004aad7e21c0e9dad0708ccc99586dd78b0f1ffd')
 old=need(D/'dec28-jac-f15-fresh-native-source-input-v2/fresh-jac-f15-native-source-input-receipt.json','e80a9d458927bd1ed503276e27e82c277dcaf9f136ea0fe03299590e20d8b811')
 clk=need(D/'DEC28-JAC-FIRST-LEAF-ORIGINAL-CLOCK-SOURCE-v1.json','d87681f05baf55533872eb4321985108312e93db2b51d1e0437c93fab680700c')
 A=json.loads(r.read_bytes());H=json.loads(hr.read_bytes());O=json.loads(old.read_bytes());assert A['actual_new_static_biological_source_pass']and H['actual_source_all_terrain_contacts_qualified'];Z=dict(np.load(p,allow_pickle=False));X=dict(np.load(h,allow_pickle=False));assert set(X)==set(H['actual_source_array_hashes'])
 for k,v in X.items():assert hd(v)==H['actual_source_array_hashes'][k]
 for k,v in Z.items():assert hd(v)==A['actual_source_array_hashes'][k]
 B=Z['original_ground_basis'];P=Z['original_ground_pressure'];ground=B.astype('f8')+O['source_true_ground_pressure']*(P.astype('f8')-B.astype('f8'));gt=[faces2tris(faces(Z['original_ground_corners'],Z['original_ground_offsets']),i)for i in(0,1)];root=Z['fresh_rooted_stem_world'].astype('f8');rt=root[Z['fresh_rooted_stem_triangles']]
 above=root[:,2]-np.maximum(*[terrain(root[:,:2],ground,t)for t in gt]);ref=A['actual_source_both_fans'][0]['actual_new_juvenile_hypocotyl_radius_m'];mask=smooth(above/(2*ref)).astype('f4');assert np.all(mask[above<=0]==0)
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);cp=[]
 for t in gt:
  tri=ground[t];_,hit=pairs(rt,tri,Q)
  for ai,bi in hit:cp.extend(Q['contact_points'](rt[ai],tri[bi]).tolist())
 cp=np.asarray(cp);assert len(cp)>0
 leaves=[Z[f'fresh_organ_{i}_world'].astype('f8')for i in range(4)];lam=[Z[f'fresh_organ_{i}_triangles'][Z[f'fresh_organ_{i}_material_indices']==2]for i in range(4)];plant=np.concatenate((root[above>0],cp,*leaves));height=float(np.ptp(plant[:,2]));assert .085<height<.13
 # Re-screen all 180 physical aggregates against fresh source tree. Old
 # underground roots unchanged; this checks the altered new root/stem and
 # actual four organs, with exact per-aggregate AABB cull.
 shapes=[rt]+[V[Z[f'fresh_organ_{i}_triangles']]for i,V in enumerate(leaves)]
 for v in Z['six_actual_roots_world']:
  for f in(0,1):shapes.append(v.astype('f8')[Q['indices'](3,11,f)])
 bounds=[(T.min((0,1)),T.max((0,1)))for T in shapes];V=X['soil_aggregate_source_world'];F=X['soil_aggregate_triangles'];off=X['soil_aggregate_vertex_offsets'];nn=0;cc=0
 for a,b in zip(off[:-1],off[1:]):
  x=V[a:b];T=F[np.all((F>=a)&(F<b),axis=1)];assert len(T)>0;lo=x.min(0);hi=x.max(0)
  for s,(sl,sh) in zip(shapes,bounds):
   if np.all(lo<=sh)&np.all(hi>=sl):
    nn+=1;n,k=pairs(V.astype('f8')[T],s,Q);cc+=n;assert not len(k)
 # Physically centered close portrait; score view across both opposite
 # leaf/cotyl pairs rather than overfavouring one large lamina.
 candidates=[]
 for az in range(0,360,30):
  for elev in(25,35,45):
   a=math.radians(az);e=math.radians(elev);back=unit(np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]));right=unit(np.cross((0.,0.,1.),back));up=np.cross(back,right);basis=np.column_stack((right,up,back));pp=plant@basis;lo=pp.min(0);hi=pp.max(0);target=((lo+hi)/2)@basis.T;ortho=float(max(hi[1]-lo[1],(hi[0]-lo[0])*682/384)*1.16);eye=target+back*max(.4,4*ortho);M=np.eye(4);M[:3,:3]=basis;M[:3,3]=eye
   ar=[float(area(proj(v,M,ortho)[t]))for v,t in zip(leaves,lam)];score=float(min(ar)+.25*sum(ar))
   candidates.append(dict(azimuth_deg=az,elevation_deg=elev,actual_view_plane_vertical_height_fraction=float((hi[1]-lo[1])/height),orthographic_scale_m=ortho,camera_matrix_world=M.tolist(),camera_eye_m=eye.tolist(),camera_target_m=target.tolist(),unoccluded_projected_lamina_triangle_area_sum_px2=ar,score=score))
 C=max((v for v in candidates if v['actual_view_plane_vertical_height_fraction']>=.7),key=lambda x:x['score'])
 uv=proj(plant,np.asarray(C['camera_matrix_world']),C['orthographic_scale_m']);assert np.all(uv.min(0)>0)and np.all(uv.max(0)<[384,682])
 Z.update(X);Z.update(ground_f15_world=ground.astype('f4'),fresh_young_cortex_mask=mask,diagnostic_camera_matrix_world=np.asarray(C['camera_matrix_world'],dtype='f8'))
 assert not out.exists();out.mkdir();ar=out/'fresh-jac-cotyledon-native-source-input.npz';np.savez_compressed(ar,**Z)
 result=dict(O);result.update(scope='Fresh reference-guided static biological Jac stage with opposite cotyledons and true protophyll pair. Original actor old actions preserved externally and as metadata, not retimed or represented as fresh stage clock. Stage use source-standing size and diagnostic frame slot15 only; no actual historic chronology or native/full visual acceptance.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,r,h,hr,old,clk)},source_original_clock_witness_sha256=sha(clk),fresh_source_biological_phase='Fig4G opened cotyledons and opposite protophylls, exact species provisional',actual_fresh_source_stage_archive_sha256=sha(p),actual_original_actor_count_preserved_in_prior_source=4,actual_true_protophyll_count=2,actual_new_cotyledon_count=2,actual_existing_habitat_count=180,actual_fresh_plant_habitat_AABB_candidate_count=nn,actual_fresh_plant_habitat_contact_narrow_pair_count=cc,actual_fresh_plant_habitat_contacts=0,source_diagnostic_camera=C,source_diagnostic_camera_candidates=candidates,source_diagnostic_camera_scope='Fresh biological reference stage; independent new physical camera full actual plant fit, optimize lowest visible projected geometry of all four organs. Prior original source portrait reconstructed separately for custody. No native optical claim.',actual_source_plant_height_with_true_ground_intersection_m=height,actual_source_ground_contact_witnesses=len(cp),actual_fresh_source_full_plant_pixel_bounds=[uv.min(0).tolist(),uv.max(0).tolist()],source_young_cortex_reference_min_actual_material_exit_m=ref,source_young_cortex_microrelief_distance_m=.05*ref,source_array_sha256=sha(ar),source_array_bytes=ar.stat().st_size,source_array_members={k:dict(shape=list(x.shape),sha256=hd(x))for k,x in Z.items()})
 rec=out/'fresh-jac-cotyledon-native-source-input-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),sha(ar),C['orthographic_scale_m'],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
