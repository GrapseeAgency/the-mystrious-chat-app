"""Actual existing old physical paper inventory in matched close camera,
physical extent and actual source shell connectivity (no optical acceptance)."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def main(receipt,out):
 R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');p=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=p.read_text();ns={'__file__':str(p)};exec(compile(s[:s.index('for id in chosen:')],str(p),'exec'),ns);act=ns['active'];r=receipt.read_bytes();J=json.loads(r);assert J['actual_image_sha256']=='823bebfee327b0c19712c7008324dea70ed56d3b2d8a95dab7635b3f02821252';M=np.asarray(J['actual_camera_matrix']);rows=[]
 for i,(_,v,F)in act.items():
  x=np.asarray(v,'f8');c=(x-M[:3,3])@M[:3,:3];center=x.mean(0);n=center.copy();n[2]=0;n/=max(np.linalg.norm(n),1e-14);face=float(n@M[:3,2]);# positive toward camera
  rows.append(dict(id=int(i),verts=len(x),faces=len(F),center=center.tolist(),camera_bounds=[c.min(0).tolist(),c.max(0).tolist()],camera_face_direction_dot=face,physical_projected_width_height_m=np.ptp(c,axis=0)[:2].tolist(),source_geometry_sha256=H(x.astype('<f8').tobytes())))
 out.write_text(json.dumps(dict(scope='Exact source old physical paper inventory projected into actual V7512 close camera. Geometry projection only, no render/artist claim.',actual_prior_native_receipt_sha256=H(r),actual_original_paper_count=len(rows),rows=rows),sort_keys=True,indent=2)+'\n');print('\n'.join(str(x)for x in sorted(rows,key=lambda z:z['camera_face_direction_dot']*z['physical_projected_width_height_m'][0]*z['physical_projected_width_height_m'][1],reverse=True)[:15]))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.receipt,a.out)
