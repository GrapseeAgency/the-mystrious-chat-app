"""Biological low twig self-pruning scar: actual source fracture perimeter
barycentrically carried by the editable host skin, not a floating cap or
reconstructed peg. At each host shape key fit tangent-plane elliptical
material footprint, with bounded residual from actual curved fracture
perimeter. Native shader and visual held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(out):
 assert not out.exists()
 plan=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';assert sha(plan)=='19dd5c15321b8cbcb7d078e767664902fdcd5594e177d8c9e145aadd4921469f'
 P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v3.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 vpath=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(vpath)==P['actual_source_integrated_root_crown_v5_numeric_sha256']
 z=np.load(vpath);d=z['dates'];v=z['vertices'].astype('f8');rows=[]
 for k,r in enumerate(P['rows']):
  t=np.asarray(r['actual_cut_surface_fan0_barycentric_triangles']);b=np.asarray(r['actual_cut_surface_barycentric_weights']);assert t.shape==b.shape==(11,3)and np.min(b)>-1e-8 and np.max(np.abs(b.sum(1)-1))<1e-8
  release=r['actual_source_detach_frame'];sel=np.flatnonzero(d>=release);assert d[sel[0]]==release
  with np.load(n,allow_pickle=False)as q:old=q[f'branch_{k:02d}_primary_cut_world_vertices'][0].astype('f8')
  points=np.einsum('ij,kijc->kic',b,v[sel[:,None,None],t[None,:,:]])
  assert np.max(np.abs(points[0]-old))<5e-8
  ref=None;rr=[]
  for f,x in zip(d[sel],points):
   c=x.mean(0);y=x-c;_,_,vh=np.linalg.svd(y,full_matrices=False);u,w,norm=vh
   if np.dot(norm,np.r_[c[:2],0])<0:norm=-norm
   if ref is not None and np.dot(u,ref)<0:u=-u
   w=np.cross(norm,u);w/=np.linalg.norm(w);ref=u.copy()
   xy=np.column_stack((y@u,y@w));rad=np.max(np.abs(xy),axis=0);radial=np.linalg.norm(xy/rad,axis=1);depth=float(np.max(np.abs(y@norm)))
   assert np.min(rad)>0.002 and np.max(rad)<.12 and np.min(radial)>.6 and np.max(radial)<1.45 and depth<.012
   # Distinct moist exposed face first, outer callus begins gradually over
   # following growth, mature scar remains smaller and pigmented at same skin.
   age=float(f-release);u0=np.clip(age/110.,0.,1.);fade=float(u0*u0*(3-2*u0));shrink=1.-.45*fade
   rr.append(dict(frame=float(f),actual_surface_perimeter_world=x.tolist(),actual_tangent_center=c.tolist(),actual_tangent_long_axis=u.tolist(),actual_tangent_short_axis=w.tolist(),actual_outward_normal=norm.tolist(),actual_raw_fracture_radii_m=rad.tolist(),actual_perimeter_min_max_normalized_radius=[float(radial.min()),float(radial.max())],actual_source_max_plane_deviation_m=depth,actual_scar_material_radius_m=(rad*shrink).tolist(),actual_callus_mature_fraction=fade))
  rows.append(dict(axis=r['axis'],actual_source_release_frame=release,actual_true_barycentric_source_triangles=t.tolist(),actual_barycentric_source_weights=b.tolist(),actual_source_release_max_coordinate_error_m=float(np.max(np.abs(points[0]-old))),actual_scar_stations=rr))
 out.write_text(json.dumps(dict(scope='Source anatomical scar material station on actual continuously changing physical host. Exact fracture perimeter at detach, barycentrically transported by original host mesh; ellipse only a color/callus footprint approximant, not added geometric cap. Actual material/shader/native held.',actual_branch_source_sha256=sha(plan),actual_root_numeric_sha256=sha(vpath),actual_scar_rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
