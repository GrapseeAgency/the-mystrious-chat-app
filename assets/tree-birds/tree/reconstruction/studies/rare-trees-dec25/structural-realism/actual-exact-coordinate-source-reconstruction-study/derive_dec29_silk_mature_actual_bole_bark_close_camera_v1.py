"""Distinct metric lower-bole/collar diagnostic camera; exact mature f451
native source geometry retained. Select actual close region from retained
root candidate and original lower trunk, no change to source master."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,unit
def main(out):
 c=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 a=need(D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3/fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 h=need(D/'dec29-silk-mature-actual-bole-bark-field-v1/silk-mature-actual-bole-bark-field.npz','d3f2752e3172dedd9bb4c964df27bdb1c1f5733bca8209442f5dc22d6b0938e1')
 A=np.load(a,allow_pickle=False);C=np.load(c,allow_pickle=False);H=np.load(h,allow_pickle=False);W=C['actual_wood_ring_world'][0];o=C['actual_wood_ring_offsets'];B=A['separate_old_integrated_root_candidate_world'][0]
 # Existing retained root crown includes underground boundary and
 # entire bole. Frame actual above-grade lower root through 1.4m
 # trunk; intentionally crop high canopy and buried roots.
 mask=(B[:,2]<1.40)&(H['retained_root_candidate_above_grade_m'][0]>=-.003);actual=B[mask];assert len(actual)>20
 ww=W[o[0]:o[1]];assert np.any(ww[:,2]>1.40)
 yaw=np.radians(33.);pit=np.radians(17.);back=unit(np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]));right=unit(np.cross([0.,0.,1.],back));up=unit(np.cross(back,right));M=np.eye(4);M[:3,:3]=np.column_stack((right,up,back));aim=np.r_[actual[:,:2].mean(0),.66];proj=(actual-aim)@M[:3,:3];scale=max((np.max(abs(proj[:,0]))+.09)*2*682/384,(np.max(abs(proj[:,1]))+.15)*2,1.95)
 M[:3,3]=aim+back*(scale+3.);rays=[]
 for x in(-1,0,1):
  for y in(-1,0,1):
   w=M[:3,3]+right*x*scale*.5*384/682+up*y*scale*.5;tt=w[2]/back[2];p=w-tt*back;assert w[2]>.20 and np.linalg.norm(p[:2])<22;rays.append([x,y,float(w[2]),float(np.linalg.norm(p[:2]))])
 assert not out.exists();out.write_text(json.dumps(dict(scope='Actual f451 mature lower bole and retained root candidate new close optical camera only. Exact source, no native mutation, intentionally excludes crown and buried root boundary. Ground safe all nine rays. Root geometry still held, no visual claim.',source_hashes={str(x.relative_to(R)):sha(x)for x in(c,a,h)},actual_source_close_points=len(actual),actual_source_close_bounds_m=[actual.min(0).tolist(),actual.max(0).tolist()],actual_camera_matrix_world=M.tolist(),actual_camera_ortho_m=scale,actual_camera_yaw_degrees=33,actual_camera_pitch_degrees=17,actual_ground_ray_checks=rays),indent=2)+'\n');print(sha(out),scale,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
