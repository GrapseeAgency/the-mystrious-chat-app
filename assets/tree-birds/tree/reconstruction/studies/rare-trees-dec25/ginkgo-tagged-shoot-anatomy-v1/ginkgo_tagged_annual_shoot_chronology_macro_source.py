"""Actual tagged annual developmental macro camera source. Follow the exact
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
 clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];a0=layout(clock['["Growth age"]']['actual_native_key_rows']);s0=layout(clock['["Season clock"]']['actual_native_key_rows']);g=evaluate(a0,np.asarray(FRAMES),0);y=evaluate(s0,np.asarray(FRAMES),0)
 lens=70.;sensor=24.;vertical=.46;distance=vertical*lens/sensor;rows=[]
 for f,age,season in zip(FRAMES,g,y):
  q=tip_repair(keypos(keys,ages,np.full(35,age),np.arange(35)).reshape(7,5,3),age).astype(np.float32);Q=wind(q.reshape(-1,3),age,f/24,SPEC['ginkgo']['height']).reshape(q.shape);C=Q.mean(1);P=C[-1];T=unit(C[-1]-C[-2]);radial=unit(np.array([P[0],P[1],0.]));N=unit(radial-T*np.dot(radial,T))
  if np.linalg.norm(N)<.5:N=unit(np.cross(T,np.array([0,0,1.])))
  U=unit(np.cross(T,N));# Choose a consistent local 15-degree raised angle.
  if U[2]<0:U=-U
  V=unit(N*.9659258263+U*.2588190451);target=P+T*.125;location=target+V*distance;view=unit(target-location);right=unit(np.cross(view,np.array([0.,0.,1.])));up=unit(np.cross(right,view))
  parent=Q[-1].copy();segs=[];pts=[Q.reshape(-1,3)];expected=src['actual_640_frame_renewal_source'][f-1]
  for annual in (1,2,3):
   S,_,gr=extension(q,annual,season)
   if gr==0:break
   q=S.astype(np.float32);W=wind(q.reshape(-1,3),age,f/24,SPEC['ginkgo']['height']).reshape(q.shape);need(digest(W)==expected['new_annual_sections'][annual-1]['actual_world_new_shoot_geometry_sha256'],'exact actual source renewal for tracked branch');segs.append({'actual_annual_cycle':annual,'actual_source_shoot_length_m':expected['new_annual_sections'][annual-1]['actual_new_shoot_length_m'],'actual_terminal_ring_center_m':W[-1].mean(0).tolist()});pts.append(W.reshape(-1,3))
  Pts=np.concatenate(pts);d=Pts-location;z=d@view;x=(d@right)/z*lens/sensor;y0=(d@up)/z*lens/sensor;need(np.min(z)>.1,'actual source branch in front of tracked camera')
  # Native optic may add context beyond this tagged stem. Geometric crop
  # feasibility recorded explicitly, no simulated optical acceptance.
  rows.append({'frame':f,'actual_source_age':float(age),'actual_source_season_clock':float(season),'actual_original_terminal_ring_world_sha256':digest(parent),'actual_original_terminal_ring_center_m':P.tolist(),'actual_same_local_parent_tangent':T.tolist(),'actual_camera_location_m':location.tolist(),'actual_camera_look_target_m':target.tolist(),'actual_camera_lens_mm':lens,'actual_camera_sensor_height_mm':sensor,'actual_camera_target_distance_m':distance,'actual_constant_world_vertical_field_at_target_m':vertical,'actual_source_tagged_geometry_ndc_extent':[float(x.min()),float(x.max()),float(y0.min()),float(y0.max())],'actual_new_annual_live_sections':segs,'actual_attached_new_leaf_ids':[r['stable_id']for r in ps['actual_all_frame_leaf_poses'][f-1]['actual_leaf_rows']if r['active']]})
 out={'schema':'anuxeve.ginkgo.tagged-annual-long-shoot-chronology-macro-source','actual_source_plan_sha256':PLAN,'actual_new_leaf_pose_sha256':POSE,'actual_original_tagged_axis':TAG,'actual_same_original_terminal_ring_ids':rr[-1].tolist(),'actual_fixed_camera_lens_mm':lens,'actual_fixed_physical_field_m':vertical,'actual_native_candidate_resolution':[384,384],'actual_16_chronological_physical_camera_rows':rows,'scope':'Physical same anatomical original branch terminal-ring tracking through attached annual extension and new leaf cohort. Constant world-scale FOV and constant local relative view; not actual native scene, optical output, or artistic acceptance. Native only after actual integrated stock.'};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(rows),flush=True)
if __name__=='__main__':main()
