"""Actual Silk abovegrade young-growth map proof. For all early halfdates
all physically active original nonroot wood vertices lie above fixed
initial ground plane and above every root triangle that straddles that
plane. Thus all possible original root-child and wood-wood contact
surfaces share exactly one invertible affine map, while buried root
points retain source coordinates. Reproductive/leaf proof separate."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,plan,out):
 assert not out.exists();P=json.loads(plan.read_bytes())
 p=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-source-v5.json';assert sha(p)==P['actual_integrated_root_source_sha256'];r=json.loads(p.read_bytes());n=p.parent/'actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(n)==r['actual_source_numeric_archive_sha256']
 z=np.load(n);dd=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];top=[triangulate(F,f)for f in(0,1)]
 E=orig.binding(base,'silk');o=orig.owner_path(base,'silk');assert sha(o)==orig.OWNER_PINS['silk']['owner_archive_sha'];Q={};O={}
 with np.load(E['arr'],allow_pickle=False)as a,np.load(o,allow_pickle=False)as b:
  for i in range(7,orig.RING_PINS['silk']['total_axes']):
   k=f'axis_{i:04d}';d=a[k+'_dates'];x=E['combined'].get(i,a[k+'_rings']);od=b[k+'_dates'];g=b[k+'_uniform_scale'];l=b[k+'_location']
   if od[1]>221.:continue
   Q[i]=(d,x);O[i]=(od,g,l)
 plane=P['actual_fixed_initial_original_ground_plane_m'];clock=np.asarray(P['actual_positive_monotone_growth_clock'],dtype='f4');rows=[];held=[]
 for f in np.arange(1.,221.01,.5):
  h=float(np.interp(f,clock[:,0],clock[:,1]));v=E['sample'](dd,V,f).astype('f8');mixedmax=[]
  for t in top:
   z=v[t,2];mix=(z.min(1)<plane)&(z.max(1)>plane)
   mixedmax.append(float(z[mix].max())if mix.any()else plane)
  mm=max(mixedmax);active=0;mn=float('inf');bad=[]
  for i,(d,x)in Q.items():
   od,g,l=O[i];scale=float(np.interp(f,od,g))
   if f<od[1]or scale<=1e-8:continue
   w=E['sample'](d,x,f).astype('f8')*scale+np.array([np.interp(f,od,l[:,j])for j in range(3)]);zmin=float(w[:,:,2].min());active+=1;mn=min(mn,zmin)
   if zmin<=mm+2e-7:bad.append(dict(axis=i,actual_min_wood_z=zmin,actual_highest_mixed_root_triangle_z=mm,actual_plane=plane))
  rows.append(dict(frame=float(f),actual_active_old_wood_axes=active,actual_highest_mixed_root_triangle_z=mm,actual_min_old_wood_z=mn if active else None,actual_conservative_shared_affine_source_gap_m=(mn-mm)*h if active else None,actual_held=bad));held.extend(dict(frame=float(f),**b)for b in bad)
 R=dict(scope='Silk actual young abovegrade affine source wood map. All active nonroot physical original wood vertices above all mixed-plane root triangles, both polygon fans, so any possible source wood/root overlap lies exclusively in one injective common affine map. Source old contacts not increased; native/organ/optical held.',actual_growth_clock_source_sha256=sha(plan),actual_early_halfdates=len(rows),actual_possible_early_wood_axes=len(Q),actual_active_wood_axis_halfdate_poses=sum(x['actual_active_old_wood_axes']for x in rows),actual_shared_affine_min_conservative_gap_m=min(x['actual_conservative_shared_affine_source_gap_m']for x in rows if x['actual_active_old_wood_axes']),actual_held_count=len(held),actual_held_rows=held,actual_pass=not held,rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps({k:v for k,v in R.items()if k not in ('rows','actual_held_rows')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
