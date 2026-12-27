"""Actual 13.3125y source root emergence and primary branch anatomical
macro cameras, based on real source geometry bounds and native portrait
azimuth instead of visual guess. Read-only source plan, no render."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v175 import pose,grade
from maple_source_live_closed_growth_front_v14 import visible,lookup
def H(b):return hashlib.sha256(b).hexdigest()
def norm(v):return v/max(np.linalg.norm(v),1e-12)
def main(cache,agecache,out):
 raw=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);P=json.loads((agecache/'source-proof.json').read_bytes());assert H(raw)==P['actual_source_geometry_sha256'];age=P['actual_every_integer_movie_frame_age'][365];assert age==13.3125;V,_,_=pose(D,age);z=visible(D,lookup(D),age);A=D['axis_records'];portrait=norm(np.array([.35,-7.,0.]));root_ids=np.unique(np.concatenate([f for f,o in zip(z['source_faces'],z['source_face_owners'])if A[o]['role']=='root']));R=V[root_ids];d=R[:,2]-grade(R[:,:2]);ex=R[d>=-.006];assert len(ex)>20
 rc=np.r_[np.median(ex[:,:2],axis=0),float(grade(np.median(ex[:,:2],axis=0)))+.055];radius=float(np.max(np.linalg.norm(ex[:,:2]-rc[:2],axis=1)));scale=max(.5,2.3*radius);camera=portrait*math.cos(math.radians(32))+np.array([0.,0.,math.sin(math.radians(32))]);root=dict(kind='root',actual_target_xyz=rc.tolist(),actual_camera_view_from_target_direction=camera.tolist(),actual_ortho_scale_m=scale,actual_visible_root_source_vertex_ids=root_ids[(d>=-.006)].tolist(),actual_root_visible_source_max_radial_extent_m=radius)
 branches=[]
 for i in (5,7):
  a=A[i];boundary=np.asarray(a['shared_parent_boundary']);c0=V[boundary].mean(0);c1=V[a['mesh_rings'][0]].mean(0);direction=norm(c1-c0);side=norm(np.cross(direction,[0,0,1.]));side*=1. if side@portrait>=0 else -1.;view=side*math.cos(math.radians(12))+np.array([0.,0.,math.sin(math.radians(12))]);target=c0+.35*(c1-c0);R=V[np.asarray([r for row in a['collar_rows']for r in row])];width=float(np.max(np.linalg.norm(R-target,axis=1)));branches.append(dict(kind=f'primary-branch-{i}',actual_axis=i,actual_source_parent_boundary_ids=boundary.tolist(),actual_child_first_ring_ids=a['mesh_rings'][0],actual_target_xyz=target.tolist(),actual_camera_view_from_target_direction=view.tolist(),actual_ortho_scale_m=max(.34,5.0*width),actual_source_collar_max_radial_extent_m=width))
 q=dict(scope='Actual source matched mature root and anatomical primary branch optic targets, exact visible source geometry at f366. Native stock and photographic rendering still pending.',actual_source_geometry_sha256=H(raw),actual_source_frame=366,actual_source_age_years=age,actual_macro_size_px=[512,512],actual_actual_original_camera_azimuth=portrait.tolist(),actual_actual_plans=[root]+branches);assert not out.exists();out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(out.read_bytes()),[(x['kind'],x['actual_ortho_scale_m'])for x in q['actual_actual_plans']])
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','agecache','out')];a=p.parse_args();main(a.cache,a.agecache,a.out)
