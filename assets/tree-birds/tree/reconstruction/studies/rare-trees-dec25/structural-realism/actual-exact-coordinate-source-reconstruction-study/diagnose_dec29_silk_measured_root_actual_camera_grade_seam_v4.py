"""Actual orthographic close camera raster depth diagnostic from exact
source root and actual grade, not art render. Determine whether visible
base silhouette truly seats on ground or overhang causes separated shadow."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha
def main(out):
 H=need(D/'dec29-silk-mature-measured-root-shoulder-v4/silk-mature-measured-root-shoulder.npz','3784337bc8d99d34e2c37c27a91e4b8b3f263097a16cccc34007a3a7c8747bc5')
 G=need(D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3/fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 C=need(D/'DEC29-SILK-MATURE-ACTUAL-BOLE-BARK-CLOSE-CAMERA-v1.json','4cab079689a3226f816225f775d7e13bf9364e11694e725bbe9f07e2d2090ec1')
 H0=np.load(H,allow_pickle=False);A=np.load(G,allow_pickle=False);P=json.loads(C.read_bytes());M=np.asarray(P['actual_camera_matrix_world']);s=float(P['actual_camera_ortho_m']);W,Hgt=384,682;dx=s/Hgt
 def project(v):
  q=(v.astype('f8')-M[:3,3])@M[:3,:3];return np.column_stack((q[:,0]/dx+W/2-.5,q[:,1]/dx+Hgt/2-.5,q[:,2]))
 def tri(c,o,fan):
  ff=[]
  for a,b in zip(o[:-1],o[1:]):
   f=c[a:b].tolist();f=f[fan:]+f[:fan];ff.extend((f[0],f[i],f[i+1])for i in range(1,len(f)-1))
  return np.asarray(ff,dtype='i4')
 def raster(v,f):
  V=project(v);Z=np.full((Hgt,W),-np.inf)
  for ids in f:
   q=V[ids];lo=np.maximum(np.floor(q[:,:2].min(0)).astype(int),0);hi=np.minimum(np.ceil(q[:,:2].max(0)).astype(int),[W-1,Hgt-1])
   if np.any(lo>hi):continue
   a=q[1,:2]-q[0,:2];b=q[2,:2]-q[0,:2];det=a[0]*b[1]-a[1]*b[0]
   if abs(det)<1e-10:continue
   xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1));u=((xx-q[0,0])*b[1]-(yy-q[0,1])*b[0])/det;t=(a[0]*(yy-q[0,1])-a[1]*(xx-q[0,0]))/det;ok=(u>=-1e-9)&(t>=-1e-9)&(u+t<=1+1e-9);d=q[0,2]+u*(q[1,2]-q[0,2])+t*(q[2,2]-q[0,2]);r=Z[lo[1]:hi[1]+1,lo[0]:hi[0]+1];np.maximum(r,np.where(ok,d,-np.inf),out=r)
  return Z
 rows=[];arrays={}
 for fan in(0,1):
  rv=raster(H0['vertices'],tri(H0['faces_flat'],H0['face_offsets'],fan));gv=raster(A['exact_original_ground_selected_world'][0],tri(A['exact_original_ground_face_corners'],A['exact_original_ground_face_offsets'],fan));vis=np.isfinite(rv)&(rv>gv+1e-6);assert vis.any()
  bottom=[];depth=[];height=[];where=[]
  for k in range(W):
   y=np.flatnonzero(vis[:,k])
   if len(y)==0:continue
   j=int(y.min());gap=float(rv[j,k]-gv[j,k]);assert np.isfinite(gap);bottom.append([k,j]);depth.append(gap)
   # Same camera pixel ray; physical vertical root-to-grade distance
   # inferred from analytical depth difference, not a visual guess.
   height.append(gap*M[2,2]);where.append((M[:3,3]+M[:3,0]*(k+.5-W/2)*dx+M[:3,1]*(j+.5-Hgt/2)*dx+M[:3,2]*rv[j,k]).tolist())
  tt=np.asarray(height);depth=np.asarray(depth);rows.append(dict(fan=fan,actual_visible_root_pixels=int(vis.sum()),actual_bottom_silhouette_columns=len(bottom),actual_grade_gap_depth_m_quantile=np.percentile(depth,[0,10,50,90,100]).tolist(),actual_vertical_height_above_same_ray_ground_m_quantile=np.percentile(tt,[0,10,50,90,100]).tolist(),actual_silhouette_columns_with_gt_10mm_vertical_gap=int(sum(tt>.01)),actual_silhouette_columns_with_gt_30mm_vertical_gap=int(sum(tt>.03)),actual_bottom_root_contact_world_bounds=[np.min(where,axis=0).tolist(),np.max(where,axis=0).tolist()]))
  arrays[f'fan_{fan}_bottom_pixels']=np.asarray(bottom,dtype='i4');arrays[f'fan_{fan}_vertical_source_gap_m']=tt.astype('f4');arrays[f'fan_{fan}_world_root_points']=np.asarray(where,dtype='f4');arrays[f'fan_{fan}_root_visibility']=vis
 assert not out.exists();out.mkdir();r=out/'silk-measured-root-camera-grade-seam-receipt.json';n=out/'silk-measured-root-camera-grade-seam.npz';np.savez_compressed(n,**arrays);r.write_text(json.dumps(dict(scope='Actual close camera geometric source raster root/true grade depth comparison, both actual triangulations. Physical source ray distances, not render pixel segmentation/lighting or material claim.',source_hashes={str(x.relative_to(R)):sha(x)for x in(H,G,C)},actual_source_camera_ortho_scale=s,actual_source_resolution=[W,Hgt],actual_source_pixel_size_m=dx,actual_rows=rows,actual_archive_sha256=sha(n),actual_archive_bytes=n.stat().st_size),indent=2)+'\n');print(sha(r),sha(n),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
