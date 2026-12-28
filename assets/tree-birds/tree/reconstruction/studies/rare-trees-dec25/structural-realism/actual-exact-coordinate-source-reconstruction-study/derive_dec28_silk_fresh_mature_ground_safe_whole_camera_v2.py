"""Independent physically grounded whole-tree orthographic viewpoint.
Exact mature source canopy/wood/root bounds, actual original apron and
prior viewed optic custody. No source geometry or previous camera edits."""
import json,sys,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
def main(out):
 A=D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3';a=need(A/'fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 C=D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1';c=need(C/'fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 H=D/'dec28-silk-fresh-mature-graded-habitat-v4';h=need(H/'fresh-silk-mature-graded-habitat.npz','c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a')
 L=need(D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5/fresh-silk-mature-bipinnate-leaf-donors.npz','43cd810e756e7b5c5f3bad2173a645c23fb18a4465e082d4bf8e337295f76f85')
 O=D/'dec28-silk-fresh-mature-habitat-whole-undenoised-draft-v1';png=need(O/'Persian-Silk-Fresh-Mature-Habitat-Whole-Undenoised-Draft.png','dc57dc75205a31c612c4f2a3dca2b5a664e5465b4d62f4fd994b49ecf8b1f446');rr=need(O/'fresh-silk-mature-habitat-whole-draft-receipt.json','c40f00d364f543fc22d9cd51645ac830982736f3e25db354a52208388ec3883b')
 X=np.load(a,allow_pickle=False);W=np.load(c,allow_pickle=False);G=np.load(h,allow_pickle=False);J=np.load(L,allow_pickle=False);prior=json.loads(rr.read_bytes())['settings'];old=np.asarray(prior['camera_matrix_world']);oldscale=prior['camera_ortho_scale'];assert np.max(abs(old-X['fresh_whole_adult_compare_camera_world']))<3e-6
 # Exact visible old 569 wood axes + separate actual basal candidate
 # and conservative world AABBs of actual full donor shapes under all
 # f451 rigid instance poses. No hidden duplicate roots included.
 root=X['separate_old_integrated_root_candidate_world'][0];wood=W['actual_wood_ring_world'][0,W['actual_wood_ring_offsets'][7]:];pts=np.concatenate((root,wood)).astype('f8');pts=pts[pts[:,2]>=-.03774]
 corners=[]
 from itertools import product
 for k in range(2,7):
  v=J[f'donor_{k}_vertices'];lo=v.min(0);hi=v.max(0);b=np.asarray(list(product(*zip(lo,hi))));ids=np.flatnonzero(W['source_actor_donor_variants']==k);M=W['source_actor_world_basis'][0,ids];p=W['source_actor_world_locations'][0,ids];corners.append(np.einsum('kij,nj->kni',M,b)+p[:,None,:])
 pts=np.concatenate((pts,np.concatenate(corners).reshape(-1,3)));assert np.isfinite(pts).all()
 # New camera avoids below-grade near-plane origins. Viewpoint yaw is
 # selected by actual projected crown widths, not a narrower/cropped
 # tree; preserve at least 8% horizontal margin, actual grade region.
 # Use a moderate 14-degree downward view, whole crown, not macro.
 elev=math.radians(14);ratio=384/682;radius=float(np.min(np.linalg.norm(G['fresh_distant_apron_vertices'][-96:,:2],axis=1)));rows=[]
 for yaw in range(0,360,5):
  t=math.radians(yaw);z=np.array([math.cos(t)*math.cos(elev),math.sin(t)*math.cos(elev),math.sin(elev)]);x=unit(np.cross([0.,0.,1.],z));y=unit(np.cross(z,x));B=np.column_stack((x,y,z));P=pts@B;lo=P.min(0);hi=P.max(0);width=hi[0]-lo[0];height=hi[1]-lo[1]
  # leave entire natural crown and actual rooted trunk, plus 0.9m
  # lower habitat screen region. No cropping hidden by orientation.
  scale=max(width/ratio/.90,(height+.9+.40)/.90);uc=(hi[0]+lo[0])*.5;vc=(hi[1]+lo[1]-.50)*.5;center=x*uc+y*vc
  depth=max(float(hi[2]+3),float((.35+y[2]*scale*.5-center[2])/z[2]));origin=center+z*depth
  rays=[]
  for xx in(-1,0,1):
   for yy in(-1,0,1):
    start=origin+x*xx*scale*ratio*.5+y*yy*scale*.5;dist=-start[2]/(-z[2]);hit=start-z*dist;rays.append([xx,yy,float(start[2]),float(dist),*hit.tolist(),float(np.linalg.norm(hit[:2]))])
  rel=P[:,:2]-np.array([uc,vc]);normalized=rel/np.array([scale*ratio*.5,scale*.5]);maxabs=np.max(np.abs(normalized),axis=0)
  if min(r[2]for r in rays)<.34 or min(r[3]for r in rays)<=0 or max(r[-1]for r in rays)>radius-1 or max(maxabs)>.95:continue
  M=np.eye(4);M[:3,:3]=B;M[:3,3]=origin;rows.append(dict(yaw_deg=yaw,actual_ground_safe_elevation_deg=14,ortho_scale_m=scale,actual_projected_width_m=width,actual_projected_height_m=height,actual_max_normalized_projected_extent=maxabs.tolist(),actual_ground_rays=rays,camera_matrix_world=M.tolist(),actual_apron_outer_radius_m=radius))
 assert rows;best=min(rows,key=lambda q:q['ortho_scale_m']);assert min(x[3]for x in best['actual_ground_rays'])>0
 oldr=[]
 for xx in(-1,0,1):
  for yy in(-1,0,1):
   s=old[:3,3]+old[:3,0]*xx*oldscale*ratio*.5+old[:3,1]*yy*oldscale*.5;tt=-s[2]/(-old[2,2]);p=s-old[:3,2]*tt;oldr.append([xx,yy,float(s[2]),float(tt),*p.tolist()])
 assert min(q[3]for q in oldr)<0
 q=dict(scope='New independent source camera plan derived from all actual visible mature source wood/root and conservative full donor instance corner bounds. Root grade near-plane ray correction; no source edits or native image, optical acceptance held. Previous matched draft preserved.',source_hashes={str(p.relative_to(D)):sha(p)for p in(a,c,h,L,png,rr)},actual_old_camera_ground_rays=oldr,actual_old_camera_ortho_scale_m=oldscale,actual_old_lower_rays_begin_below_grade=True,actual_new_candidate_count=len(rows),actual_new_compared_points=len(pts),actual_selected_new_camera=best,actual_selected_camera_name='Mature whole | ground-safe fresh viewpoint',actual_projection_no_source_geometry_change=True)
 out.write_text(json.dumps(q,indent=2)+'\n');print(sha(out),best['yaw_deg'],best['ortho_scale_m'],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
