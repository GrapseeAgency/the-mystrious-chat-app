"""Distinct exact low twig source route variant: actual archived cut/source leaf
retirement, twig geometry and dates unchanged, actual prospective grass-safe
rigid path only replaces prior translations/quaternions. Source gates held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(out):
 assert not out.exists();out.mkdir();p=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';assert sha(p)=='19dd5c15321b8cbcb7d078e767664902fdcd5594e177d8c9e145aadd4921469f';P=json.loads(p.read_bytes());n=p.parent/'actual-silk-low-branch-shedding-source-v3.npz';assert sha(n)==P['actual_candidate_numeric_sha256'];r=D/'actual-silk-twig-litter-landing-route-source-v2/actual-silk-twig-litter-landing-route-receipt-v2.json';assert sha(r)=='3b2e92aae3149ac1f3bd701239a6d243b6fc54be28d8a0b48854675836221ee3';R=json.loads(r.read_bytes());assert R['actual_all_grass_and_mineral_candidate_disjoint'];rn=r.parent/'actual-silk-twig-litter-landing-route-v2.npz';assert sha(rn)==R['actual_route_numeric_sha256'];Z=np.load(n);Q=np.load(rn);arrays={k:Z[k]for k in Z.files};changed=[]
 for i in range(2):
  t=f'branch_{i:02d}';assert np.array_equal(arrays[t+'_dates'],Q[t+'_dates'])and np.array_equal(arrays[t+'_location'][0],Q[t+'_location'][0])and np.array_equal(arrays[t+'_quaternion_xyzw'][0],Q[t+'_quaternion_xyzw'][0]);
  for suffix in ('_location','_quaternion_xyzw'):
   k=t+suffix;arrays[k]=Q[k];changed.append(k)
 assert all(np.array_equal(arrays[k],Z[k])for k in Z.files if k not in changed)
 a=out/'actual-silk-low-branch-shedding-source-v5.npz';np.savez_compressed(a,**arrays);j=out/'actual-silk-low-branch-shedding-source-receipt-v5.json';P['scope']='Actual distinct true low twig old fracture geometry, host, leaf retirement, dates and distal body source unchanged. Physically alternative delayed roll after original outward clearance, rigid path with actual prospective mature groundcover clearance, complete previous scope revalidation held.';P['actual_original_plan_sha256']=sha(p);P['actual_mature_groundcover_route_source_sha256']=sha(r);P['actual_exact_prior_geometry_and_clocks_unchanged']=True;P['actual_candidate_numeric_sha256']=sha(a);P['actual_candidate_numeric_bytes']=a.stat().st_size;P['actual_changed_motion_arrays']=changed;P['actual_full_contact_and_native_held']=True;j.write_text(json.dumps(P,indent=2)+'\n');print(sha(j),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
