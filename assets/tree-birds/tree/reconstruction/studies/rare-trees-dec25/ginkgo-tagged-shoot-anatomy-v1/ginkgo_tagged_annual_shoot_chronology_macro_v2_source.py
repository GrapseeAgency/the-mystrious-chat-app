"""Distinct V2 actual tagged annual developmental macro source. Follow the exact
same original terminal-ring attachment across every saved developmental
phase, keep one physical FOV/lens/relative local anatomical viewing direction.
No camera zoom masquerading as tree growth. Native renders only after actual
integrated source+stock gates; this is the physical source framing plan."""
import argparse,json,math
from pathlib import Path
import numpy as np
from ginkgo_tagged_terminal_annual_renewal_source_v3 import CACHE,CLOCK,TAG,sha,digest,need,keypos,layout,evaluate,wind,tip_repair,extension,unit
from ginkgo_tagged_terminal_annual_leaf_pose_v41_exact_local_source import PLAN,PROOF
POSE='16695541520fde25f3a84c19deb1eebd3ae83ebd96c42a4d23f5c33a61e31825'
FRAMES=(175,196,210,226,250,304,352,375,390,414,438,467,506,585,615,640)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','plan','proof','pose','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.clock)==CLOCK and sha(a.plan)==PLAN and sha(a.proof)==PROOF and sha(a.pose)==POSE,'exact actual annual source and individual leaf poses')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'actual original raw source');j=json.loads(cm.read_text());meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');rr=dense[meta['offset'][TAG]:meta['offset'][TAG]+35].reshape(7,5);src=json.loads(a.plan.read_text());ps=json.loads(a.pose.read_text());need(src['exact_original_terminal_ring_ids']==rr[-1].tolist(),'actual same original terminal branch ring')
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le'):need(sha(a.cache/n)==j['members'][n]['sha256'],'actual exact original indexed source')
 ages=np.asarray(j['keyages'],float);keys=[];nv=j['expected_source_counts'][0]
 for age in ages:
  n='Wood-Age-'+format(age,'.3f').replace('.','p')+'.f32le';need(sha(a.cache/n)==j['members'][n]['sha256'],'actual original full source raw key');V=np.memmap(a.cache/n,dtype='<f4',mode='r',shape=(nv,3));keys.append(np.array(V[rr.ravel()],np.float32))
 need(sha(a.stage/'botanical_presets.py')=='5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74','exact original source wind species')
 import sys;sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 from botanical_geometry import lamina
 need(sha(a.stage/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact actual fan donor source')
 donor={r['stable_new_leaf_id']:np.asarray(lamina('ginkgo',r['actual_species_donor_variant'])[0],np.float32).astype(float)for r in ps['actual_new_leaf_actor_rows']}
 clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];a0=layout(clock['["Growth age"]']['actual_native_key_rows']);s0=layout(clock['["Season clock"]']['actual_native_key_rows']);g=evaluate(a0,np.asarray(FRAMES),0);y=evaluate(s0,np.asarray(FRAMES),0)
 lens=70.;sensor=24.;vertical=.62;distance=vertical*lens/sensor;rows=[]
 for f,age,season in zip(FRAMES,g,y):
  q=tip_repair(keypos(keys,ages,np.full(35,age),np.arange(35)).reshape(7,5,3),age).astype(np.float32);Q=wind(q.reshape(-1,3),age,f/24,SPEC['ginkgo']['height']).reshape(q.shape);C=Q.mean(1);P=C[-1];T=unit(C[-1]-C[-2]);radial=unit(np.array([P[0],P[1],0.]));N=unit(radial-T*np.dot(radial,T))
  if np.linalg.norm(N)<.5:N=unit(np.cross(T,np.array([0,0,1.])))
  U=unit(np.cross(T,N));# Choose a consistent local 15-degree raised angle.
  if U[2]<0:U=-U
  V=unit(N*.9659258263+U*.2588190451);target=P+T*.105;location=target+V*distance;view=unit(target-location);right=unit(np.cross(view,np.array([0.,0.,1.])));up=unit(np.cross(right,view))
  parent=Q[-1].copy();segs=[];pts=[Q.reshape(-1,3)];focus=[Q[-2:].reshape(-1,3)];expected=src['actual_640_frame_renewal_source'][f-1]
  for annual in (1,2,3):
   S,_,gr=extension(q,annual,season)
   if gr==0:break
   q=S.astype(np.float32);W=wind(q.reshape(-1,3),age,f/24,SPEC['ginkgo']['height']).reshape(q.shape);need(digest(W)==expected['new_annual_sections'][annual-1]['actual_world_new_shoot_geometry_sha256'],'exact actual source renewal for tracked branch');segs.append({'actual_annual_cycle':annual,'actual_source_shoot_length_m':expected['new_annual_sections'][annual-1]['actual_new_shoot_length_m'],'actual_terminal_ring_center_m':W[-1].mean(0).tolist()});pts.append(W.reshape(-1,3));focus.append(W.reshape(-1,3))
  # Focal macro deliberately includes original penultimate+terminal rings,
  # growing new shaft and actual posed fan/petiole donors, not the distant
  # parent branch base. Record full original context crop separately.
  for leaf in ps['actual_all_frame_leaf_poses'][f-1]['actual_leaf_rows']:
   if not leaf['active']:continue
   Vleaf=((donor[leaf['stable_id']]@np.asarray(leaf['actual_leaf_orientation_matrix']).T)*leaf['actual_leaf_scale']+np.asarray(leaf['actual_world_petiole_seat'])).astype(np.float32);need(digest(Vleaf)==leaf['actual_donor_world_sha256'],'actual posed source leaf geometry for camera framing');focus.append(Vleaf.astype(float))
  def extent(Pts,loc,view,right,up):
   d=Pts-loc;z=d@view;need(np.min(z)>.1,'actual tracked geometry in front of camera');x=(d@right)/z*lens/sensor;y0=(d@up)/z*lens/sensor;return [float(x.min()),float(x.max()),float(y0.min()),float(y0.max())]
  full=extent(np.concatenate(pts),location,view,right,up);focal=extent(np.concatenate(focus),location,view,right,up);inside=all(-.5<x<.5 for x in focal)
  # A second constant physical close shot of the original bud/union is
  # distinct from whole-shoot chronology; it does not enlarge/decrease
  # relative anatomical scale between dates.
  tight_field=.085;tight_dist=tight_field*lens/sensor;tight_target=P+T*.010;tight_location=tight_target+V*tight_dist;tight_view=unit(tight_target-tight_location);tight_right=unit(np.cross(tight_view,np.array([0.,0.,1.])));tight_up=unit(np.cross(tight_right,tight_view));tight=extent(parent,tight_location,tight_view,tight_right,tight_up)
  rows.append({'frame':f,'actual_source_age':float(age),'actual_source_season_clock':float(season),'actual_original_terminal_ring_world_sha256':digest(parent),'actual_original_terminal_ring_center_m':P.tolist(),'actual_same_local_parent_tangent':T.tolist(),'actual_camera_location_m':location.tolist(),'actual_camera_look_target_m':target.tolist(),'actual_camera_lens_mm':lens,'actual_camera_sensor_height_mm':sensor,'actual_camera_target_distance_m':distance,'actual_constant_world_vertical_field_at_target_m':vertical,'actual_full_original_context_ndc_extent':full,'actual_focal_terminal_renewal_and_leaf_ndc_extent':focal,'actual_all_focal_geometry_inside_square_ray_field':inside,'actual_tight_original_bud_union_camera':{'lens_mm':lens,'sensor_height_mm':sensor,'constant_vertical_field_m':tight_field,'location_m':tight_location.tolist(),'target_m':tight_target.tolist(),'actual_original_terminal_ring_ndc_extent':tight},'actual_new_annual_live_sections':segs,'actual_attached_new_leaf_ids':[r['stable_id']for r in ps['actual_all_frame_leaf_poses'][f-1]['actual_leaf_rows']if r['active']]})
 out={'schema':'anuxeve.ginkgo.tagged-annual-long-shoot-chronology-macro-v2-source','actual_source_plan_sha256':PLAN,'previous_v1_full_original_context_crop_plan_sha256':'fe0627c43f9c4eabeba4cdb6267c5eb53c525d415f6dd5671cd711c28a545852','actual_new_leaf_pose_sha256':POSE,'actual_original_tagged_axis':TAG,'actual_same_original_terminal_ring_ids':rr[-1].tolist(),'actual_fixed_camera_lens_mm':lens,'actual_fixed_physical_field_m':vertical,'actual_native_candidate_resolution':[384,384],'actual_16_chronological_physical_camera_rows':rows,'scope':'Physical same anatomical original branch terminal-ring tracking through attached annual extension and new leaf cohort. Constant world-scale FOV and constant local relative view; not actual native scene, optical output, or artistic acceptance. Distinct whole focal shoot and tight actual ring crop. Native only after actual integrated stock.'};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(rows),flush=True)
if __name__=='__main__':main()
