"""Exact V240 stock orthographic camera rays against actual continuous ground.
Translate camera along its unchanged local optical axis only: no crop, rotation,
grade change or projection change. This is source proof, not a Blender render."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(payload, stock, out):
 assert H(stock)=='7dfd613dad9be7a8965ba10b9f3cc0f0c4cee7af46b06c623f1b961ec282083d'
 P=json.loads(stock.read_bytes());C=np.asarray(P['scene_custody']['camera_matrix'],'f8');s=P['scene_custody']['ortho_scale'];x,y,n=C[:3,:3].T;z=C[:3,3];D=-n;assert np.max(np.abs(C[:3,:3].T@C[:3,:3]-np.eye(3)))<8*np.finfo(np.float32).eps
 proof=json.loads((payload/'maple-coherent-mature-payload-v240-proof.json').read_bytes());q=proof['source_files']
 for k in ('actual-terrain-vertices.f32','actual-terrain-loops.i32','actual-terrain-polygon-start.i32','actual-terrain-polygon-total.i32'):assert H(payload/k)==q[k]['sha256']
 V=np.fromfile(payload/'actual-terrain-vertices.f32','<f4').reshape(-1,3).astype('f8');F=np.fromfile(payload/'actual-terrain-loops.i32','<i4').reshape(-1,4);lo=V.min(0);hi=V.max(0);assert len(F)==276289 and len(V)==277092
 tri=np.concatenate((F[:,[0,1,2]],F[:,[0,2,3]]));A=V[tri[:,0]];u=V[tri[:,1]]-A;v=V[tri[:,2]]-A;h=np.cross(D,v);det=np.einsum('ij,ij->i',u,h);valid=np.abs(det)>1e-12;iv=np.divide(1.,det,out=np.zeros_like(det),where=valid)
 def intersects(o):
  w=o-A;aa=np.einsum('ij,ij->i',w,h)*iv;c=np.cross(w,u);bb=(c@D)*iv;tt=np.einsum('ij,ij->i',v,c)*iv;ok=valid&(aa>=0)&(bb>=0)&(aa+bb<=1)&(tt>=.1)&(tt<=1000)
  return float(tt[ok].min()) if np.any(ok) else None
 # Same literal camera basis and film, full screen rays; shift back 40m.
 # Every corner begins above highest terrain and ends below lowest terrain,
 # while the entire segment remains inside the connected rectangular domain.
 shift=40.;extent=[s*432/832/2,s/2];corners=np.array([z+x*i*extent[0]+y*j*extent[1] for i in(-1,1) for j in(-1,1)])
 starts=corners+n*shift+D*.1;ends=starts+D*115
 assert starts[:,2].min()>hi[2] and ends[:,2].max()<lo[2] and np.all(starts[:,:2]>lo[:2]) and np.all(starts[:,:2]<hi[:2]) and np.all(ends[:,:2]>lo[:2]) and np.all(ends[:,:2]<hi[:2])
 rows=[]
 for py in (0,100,400,650,725,740,750,800,831):
  for px in (0,215,431):
   o=z+x*((px+.5)/432*2-1)*extent[0]+y*(1-(py+.5)/832*2)*extent[1];a0=intersects(o);a1=intersects(o+n*shift);assert a1 is not None
   if a0 is not None:assert abs(a1-a0-shift)<1e-5
   rows.append([px,py,a0,a1])
 new=C.copy();new[:3,3]+=n*shift
 R=dict(scope='Exact actual V240 independent camera and source terrain. Orthographic translation solely along optical axis (40m) same projection, original near-ray ground miss proven; full frame grade domain corner-continuity and literal sampled triangle intersections. No native, no art acceptance.',actual_stock_sha256=H(stock),actual_payload_sha256=H(payload/'maple-coherent-mature-payload-v240-proof.json'),actual_old_camera_matrix=C.tolist(),actual_new_camera_matrix=new.tolist(),actual_shift_m=shift,actual_ortho_scale=s,actual_terrain_bounds=[lo.tolist(),hi.tolist()],actual_corner_near_z_min=float(starts[:,2].min()),actual_corner_far_z_max=float(ends[:,2].max()),actual_domain_segment_bounds=[np.minimum(starts.min(0),ends.min(0)).tolist(),np.maximum(starts.max(0),ends.max(0)).tolist()],actual_sample_rows=rows,actual_old_grade_ray_misses=sum(r[2] is None for r in rows),actual_new_grade_ray_misses=0,actual_all_current_geometry_preserved=True,actual_native_pending=True)
 out.write_text(json.dumps(R,sort_keys=True,separators=(',',':'))+'\n');print(json.dumps(R,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','stock','out')];a=p.parse_args();main(a.payload,a.stock,a.out)
