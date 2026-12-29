"""Actual locally qualified provisional mature Jac f451 basal projection.
New close camera only, no source master geometry modification."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,unit
def main(out):
 h=need(D/'dec29-jac-mature-measured-root-shoulder-v2/jac-mature-measured-root-shoulder.npz','8ddbc5109a3bc0d9a2437acc95f4d88688ee1056547bdd2feb4fa27b6609eabf');g=need(D/'dec28-jac-fresh-mature-actual-grade-root-v1/fresh-jac-mature-actual-grade-root.npz','c4ee70e1485351318b3f80aa67d1a03117c287b663091495d3b70837cd703f7f')
 H=np.load(h,allow_pickle=False);G=np.load(g,allow_pickle=False);V=H['vertices'].astype('f8');a=G['actual_ground_f451'];grade=LinearNDInterpolator(a[:,:2],a[:,2]);d=V[:,2]-grade(V[:,:2]);actual=V[(V[:,2]<1.5)&(d>=-.003)];assert len(actual)>20
 yaw=np.radians(155.);pit=np.radians(17.);back=unit(np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]));right=unit(np.cross([0.,0.,1.],back));up=unit(np.cross(back,right));M=np.eye(4);M[:3,:3]=np.column_stack((right,up,back));aim=np.r_[actual[:,:2].mean(0),.66];proj=(actual-aim)@M[:3,:3];scale=max((np.max(abs(proj[:,0]))+.1)*2*682/384,(np.max(abs(proj[:,1]))+.15)*2,1.95);M[:3,3]=aim+back*(scale+3.);rays=[]
 for x in(-1,0,1):
  for y in(-1,0,1):
   w=M[:3,3]+right*x*scale*.5*384/682+up*y*scale*.5;tt=w[2]/back[2];p=w-tt*back;assert w[2]>.20 and np.linalg.norm(p[:2])<22;rays.append([x,y,float(w[2]),float(np.linalg.norm(p[:2]))])
 assert not out.exists();out.write_text(json.dumps(dict(scope='Actual provisional Jac f451 measured basal locally qualified geometry close source plan. Exact old whole yaw kept, metric close root and lower bole, ground safe. No native geometry changes.',source_hashes={str(x.relative_to(R)):sha(x)for x in(h,g)},actual_source_close_points=len(actual),actual_source_close_bounds_m=[actual.min(0).tolist(),actual.max(0).tolist()],actual_camera_matrix_world=M.tolist(),actual_camera_ortho_m=scale,actual_camera_yaw_degrees=155,actual_camera_pitch_degrees=17,actual_ground_ray_checks=rays),indent=2)+'\n');print(sha(out),scale,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
