"""Preserve real original stem material rest coordinates on retained detached
distal twig rings; exact cut perimeter interpolated at each measured original
source axis side segment. Actual old twig physical maturity preserved at
release, dead bark color age transitions only later. Native held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 plan=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';assert sha(plan)=='19dd5c15321b8cbcb7d078e767664902fdcd5594e177d8c9e145aadd4921469f';P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v3.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 ap=D/'actual-silk-bark-cortical-source-v1/actual-silk-bark-cortical-atlas-v1.npz';ar=ap.parent/'actual-silk-bark-cortical-source-receipt.json';assert sha(ap)=='858a62246b49848c7857f02fde9091c9db670d8c7475bd4356a15becf9500494'and sha(ar)=='ecffd92f4c89b5d06673536f231bd169d486c4ef0bb5eb5f8dd367e63fe7972a'
 E=orig.binding(base,'silk');owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha'];rows=[]
 with np.load(E['arr'],allow_pickle=False)as z,np.load(owner,allow_pickle=False)as o,np.load(ap,allow_pickle=False)as a,np.load(n,allow_pickle=False)as m:
  for j,r in enumerate(P['rows']):
   release=r['actual_source_detach_frame'];k=f'branch_{j:02d}';p=m[k+'_primary_cut_world_vertices'];s=m[k+'_secondary_world_vertices'];after=r['actual_retained_old_original_primary_distal_ring_start'];i=r['axis'];ii=r['secondary_axis']
   def world(i):
    tag=f'axis_{i:04d}';d=z[tag+'_dates'];x=E['combined'].get(i,z[tag+'_rings']);v=E['sample'](d,x,release).astype('f8');od=o[tag+'_dates'];g=o[tag+'_uniform_scale'];l=o[tag+'_location']
    return v*float(np.interp(release,od,g))+np.array([np.interp(release,od,l[:,j])for j in range(3)])
   w=world(i);ww=world(ii);tag=f'axis_{i:04d}';tag2=f'axis_{ii:04d}';aa=a[tag+'_coord'];bb=a[tag2+'_coord'];assert aa.shape==w.shape and bb.shape==ww.shape
   # Verify actual downstream source donor vertices exact float32 release.
   assert np.array_equal(w[after:].astype('f4'),p[1:])and np.array_equal(ww.astype('f4'),s)
   station=[];cut=[]
   for k0,x in enumerate(p[0].astype('f8')):
    q=w[:-1,k0];diff=w[1:,k0]-q;t=np.clip(np.einsum('ij,ij->i',x-q,diff)/np.einsum('ij,ij->i',diff,diff),0.,1.);err=np.linalg.norm(q+t[:,None]*diff-x,axis=1);ik=int(np.argmin(err));assert err[ik]<8e-8 and r['actual_cut_surface_intersection_station_range'][0]-1e-5<=ik+t[ik]<=r['actual_cut_surface_intersection_station_range'][1]+1e-5
    cut.append(aa[ik,k0]*(1-t[ik])+aa[ik+1,k0]*t[ik]);station.append([ik,float(t[ik]),float(err[ik])])
   pc=np.concatenate([np.asarray(cut,dtype='f4')[None],aa[after:]],axis=0)
   assert pc.shape==p.shape and bb.shape==s.shape
   ag=float(np.interp(release,a[tag+'_frame'],a[tag+'_age']));bg=float(np.interp(release,a[tag2+'_frame'],a[tag2+'_age']));landing=r['actual_source_ground_landing_frame'];rows.append(dict(axis=i,secondary_axis=ii,actual_release=release,actual_landing=landing,actual_perimeter_material_station=station,actual_detached_primary_rest_coords=pc.tolist(),actual_detached_primary_rest_coords_sha256=hd(pc),actual_detached_secondary_rest_coords=bb.tolist(),actual_detached_secondary_rest_coords_sha256=hd(bb),actual_primary_bark_age_at_release=ag,actual_secondary_bark_age_at_release=bg,actual_dry_physical_color_dates=[release,landing,landing+60,840.],actual_dry_physical_color_fraction=[0.,.1,1.,1.]))
 out.write_text(json.dumps(dict(scope='Exact old wood cortical material atlas carried to actual detached twig source topologies. Actual cut ring source side segment recovered from independently stored world cut vertices, not arbitrary texture reseating. Separate dry color age source; native held.',actual_branch_source_sha256=sha(plan),actual_original_wood_atlas_sha256=sha(ap),actual_detached_atlas_rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
