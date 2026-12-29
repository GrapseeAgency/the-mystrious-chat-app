"""Actual source full tree fit, including leaf/wood geometry; no model edits or render.
Use explicit vertical sensor fit and portrait aspect; old height-only camera noted
as insufficient. Ground/background out of scope; no source actor clipped.
"""
import argparse,json,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p,h):
 if sha(p)!=h:raise RuntimeError('actual exact source key '+str(p))
 return json.loads(p.read_bytes())
def need(b,m):
 if not b:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual camera source')
 small=pin(D/'Ginkgo-Dec28-Actual-V6-Axillary-Material-Availability-Source.json','9fd57d5d231dfbc3da749d01410fe1e74b359f29f449ae0f66e542bd846ac6d8');large=pin(D/'Ginkgo-Dec29-Actual-V6-Later-Material-Crown-Source.json','535e69a848a8243fba22b63cf954ecc284c26941a4dcf046fe3a5e209b7f5e6d')['actual_later_age_rows'][0]
 direction=np.array([2.8,-3.6,.55]);direction/=np.linalg.norm(direction);right=np.cross(-direction,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-direction);lens=52.;sensor_h=36.;aspect=360/540;tv=sensor_h/(2*lens);th=tv*aspect;fraction=.88
 rows=[]
 for age,j,actors,keyname in ((.345,small,small['actual_0345_display_source_rows'],'actual_world_exact_float32_bounds_m'),(.404,large,large['actual_current_source_rows'],'actual_source_world_float32_bounds_m')):
  key=W/'ginkgo-dec28-actual-leader-material-internode-development-v6'/('Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-'+f'{age:.3f}'.replace('.','p')+'.f32le');need(sha(key)==j['actual_v6_geometry_sha256'],'actual fitted geometry')
  wood=np.fromfile(key,'<f4').reshape(-1,3).astype(float);bounds=np.asarray([r[keyname]for r in actors]);corners=np.array([[q[k,i]for i,k in enumerate(bits)]for q in bounds for bits in itertools.product((0,1),repeat=3)]);X=np.vstack((wood,corners))
  center=(X.min(0)+X.max(0))*.5;R=X-center;x=R@right;y=R@up;z=R@direction
  dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));loc=center+dist*direction;depth=dist-z;need(np.min(depth)>0,'actual camera in front of all source geometry')
  ndc=np.column_stack((x/(depth*th),y/(depth*tv)));need(np.max(np.abs(ndc))<=fraction+1e-12,'entire actual wood and every actor bounds visible with margin')
  rows.append({'actual_age':age,'actual_source_geometry_sha256':sha(key),'actual_source_wood_vertex_count':len(wood),'actual_source_leaf_bound_count':len(actors),'actual_source_all_bounds_m':[X.min(0).tolist(),X.max(0).tolist()],'actual_camera_location_m':loc.tolist(),'actual_camera_target_m':center.tolist(),'actual_camera_forward':(-direction).tolist(),'actual_camera_right':right.tolist(),'actual_camera_up':up.tolist(),'actual_distance_m':dist,'actual_lens_mm':lens,'actual_sensor_fit':'VERTICAL','actual_sensor_height_mm':sensor_h,'actual_render_aspect':aspect,'actual_normalized_screen_bounds':[ndc.min(0).tolist(),ndc.max(0).tolist()],'actual_min_camera_depth_m':float(depth.min()),'actual_min_margin_per_full_screen_fraction':(1-float(np.abs(ndc).max()))*.5})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v6_later_full_portrait_fit','actual_stage_camera_rows':rows,'scope':'Actual source wood points and conservative all-visible fan bounds fit without clipping, 6% nominal edge margin. Explicit camera projection; no native render, artistic acceptance, or source scene mutation.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),[(q['actual_age'],q['actual_distance_m'],q['actual_normalized_screen_bounds'])for q in rows])
if __name__=='__main__':main()
