"""Fresh source-only static Jac f15 native specimen input. All four
juvenile material seats, grounded axes and corrected apex already qualified.
No historic native restoration. Explicit separate source-derived camera
and size-aware living/soil diagnostic materials; original source portrait
to be reconstructed separately under exact old camera recipe."""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import D,need,sha,faces,proj
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import faces2tris,unit,pairs
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import K
from measure_dec28_silk_early_root_grade_and_living_cortex_v1 import terrain
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2*x)
def area(p):
 a=p[:,1]-p[:,0];b=p[:,2]-p[:,0];return .5*np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()
def main(out):
 p=need(D/'dec28-jac-f15-four-juvenile-apex-source-v1/fresh-jac-f15-four-juvenile-apex-source.npz','4444f651da1f33fbbc1b47c5adacfdf7e5d882756f78be4fbb70c4dc5a833961')
 r=need(p.parent/'fresh-jac-f15-four-juvenile-apex-source-receipt.json','cba3b28d0177be0a2ef864e0ed4050ee8809ecb3160f1b0cb915afc32adff13b')
 j=need(D/'dec28-jac-f15-four-juvenile-fresh-rooted-source-v2/fresh-jac-four-juvenile-rooted-f15-source-receipt.json','1128245ca83e8b026d61c65195291aad0ff7f41c41f35cf1db13d65fe1b3249e')
 clk=need(D/'DEC28-JAC-FIRST-LEAF-ORIGINAL-CLOCK-SOURCE-v1.json','d87681f05baf55533872eb4321985108312e93db2b51d1e0437c93fab680700c')
 bio=need(D/'DEC28-JAC-PROVISIONAL-SEEDLING-REFERENCE-AND-CLOCK-CONSTRAINT-v1.json','2e23f9bf0e1838c99f4aeb8e6d559f5c87dc789b2b31b0c3446d197d51539bea')
 A=json.loads(r.read_bytes());J=json.loads(j.read_bytes());assert A['actual_new_apex_source_pass']and J['actual_all_four_joint_source_pass'];Z=dict(np.load(p,allow_pickle=False));g=J['actual_source_f15_growth'];plane=J['actual_source_fixed_plane_m'];ground=Z['ground_basis'].astype('f8')+J['actual_source_ground_pressure']*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'));gt=[faces2tris(faces(Z['ground_corners'],Z['ground_offsets']),k)for k in (0,1)];host=Z['apex_corrected_compact_host_world'].astype('f8');h=np.maximum(*[terrain(host[:,:2],ground,t)for t in gt]);above=host[:,2]-h
 ref=min(min(x['actual_both_host_exits_m'][0][0],x['actual_both_host_exits_m'][1][0])for x in J['actual_source_checks']if 'actual_original_source_actor'in x);assert ref>0
 mask=smooth(above/(2*ref)).astype('f4');assert np.all(mask[above<=0]==0)
 arr=Z.copy();arr.update(ground_f15_world=ground.astype('f4'),fresh_young_cortex_mask=mask)
 leaves=[Z[f'leaf_{k}_world'].astype('f8')for k in range(4)];lam=[Z[f'leaf_{k}_triangles'][Z[f'leaf_{k}_material_indices']==2]for k in range(4)]
 # The genuine lower base lies on a long source stem triangle crossing
 # grade; its topologically available vertex rows alone start >ground.
 # Include actual mesh/soil intersection witnesses to avoid a cropped
 # fake-short seedling (V1 diagnostic bounds omitted basal contact).
 prior=need(D/'dec28-jac-f15-fresh-native-source-input-v1/fresh-jac-f15-native-source-input-receipt.json','1fa734edd795599120d0e7aace2cb61d94c794fd5ba454b8c4407f3200d2fc87')
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q)
 ht=Z['apex_corrected_compact_host_triangles'];A0=host[ht];cp=[]
 for t in gt:
  G0=ground[t];_,hh=pairs(A0,G0,Q)
  for ai,bi in hh:
   pts=Q['contact_points'](A0[ai],G0[bi]);cp.extend(pts.tolist())
 cp=np.asarray(cp);assert len(cp)>0
 plant=np.concatenate([host[above>0],cp,*leaves]);physical_height=float(np.ptp(plant[:,2]));assert .085<physical_height<.105
 candidates=[]
 for az in range(0,360,45):
  for elev in (35,45,55):
   a=math.radians(az);e=math.radians(elev);back=unit(np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]));right=unit(np.cross((0.,0.,1.),back));up=np.cross(back,right);basis=np.column_stack([right,up,back]);pp=plant@basis;lo=pp.min(0);hi=pp.max(0);target=((lo+hi)/2)@basis.T;ortho=float(max(hi[1]-lo[1],(hi[0]-lo[0])*682/384)*1.18);eye=target+back*max(.4,ortho*4.);M=np.eye(4);M[:3,:3]=basis;M[:3,3]=eye
   areas=[float(area(proj(v,M,ortho)[t]))for v,t in zip(leaves,lam)];score=sum(areas);candidates.append(dict(azimuth_deg=az,elevation_deg=elev,actual_view_plane_vertical_height_fraction=float((hi[1]-lo[1])/physical_height),orthographic_scale_m=ortho,camera_matrix_world=M.tolist(),camera_eye_m=eye.tolist(),camera_target_m=target.tolist(),unoccluded_projected_lamina_triangle_area_sum_px2=areas,score=score))
 camera=max((x for x in candidates if x['actual_view_plane_vertical_height_fraction']>=.65),key=lambda x:x['score']);arr['diagnostic_camera_matrix_world']=np.asarray(camera['camera_matrix_world'],dtype='f8')
 out.mkdir();arc=out/'fresh-jac-f15-native-source-input.npz';np.savez_compressed(arc,**arr)
 result=dict(scope='Distinct actual grounded provisional Jac f15 static source native-ready input, fresh apex and four true juvenile leaves, six physically buried source roots. Exact source arrays and derived material/diagnostic camera, no historical native/continuous/full-life claim. Original source portrait to be retained separately and never confused with new diagnostic.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,r,j,clk,bio,prior)},source_frame=15,source_original_clock_witness_sha256=sha(clk),source_original_young_growth=g,source_fixed_initial_ground_plane=plane,source_true_ground_pressure=J['actual_source_ground_pressure'],source_young_cortex_reference_min_actual_material_exit_m=ref,source_young_cortex_microrelief_distance_m=.05*ref,source_young_cortex_color_rule='Original Jac rachis green .100,.138,.032, exact mature brown root material preserved; abovegrade continuous mask by true actual soil distance. UNESP exact species seedling hypocotyl glabrous yellow-green, no coarse adult bark.',source_soil_material_rule='Exact original warm oxidized Cerrado soil color palette and old ground geometry; fresh diagnostic mineral-grain texture scale 1400 per metre and 0.00018m bump distance within general mineral sand size context, not measured site-specific grain distribution. Original material on disk unchanged. USDA NRCS SSIR45 p111 sand 0.05–2mm: https://www.nrcs.usda.gov/sites/default/files/2022-10/SSIR45.pdf#page=111',source_soil_microtexture_scale_per_m=1400.,source_soil_microrelief_distance_m=.00018,source_diagnostic_camera=camera,actual_source_plant_height_with_true_ground_intersection_m=physical_height,actual_source_ground_contact_witnesses=len(cp),source_diagnostic_camera_candidates=candidates,source_diagnostic_camera_scope='New separate selected physically framed plant from actual abovegrade root, true stem-ground intersection witnesses and four source leaf bounds 18% margin; require view-plane vertical extent at least65% of actual plant height, then score actual unoccluded projected source lamina triangle area, not a native visibility claim. Preserve original source portrait separately.',source_array_sha256=sha(arc),source_array_bytes=arc.stat().st_size,source_array_members={k:dict(shape=list(v.shape),sha256=hd(v))for k,v in arr.items()})
 rec=out/'fresh-jac-f15-native-source-input-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),sha(arc),camera['orthographic_scale_m'],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
