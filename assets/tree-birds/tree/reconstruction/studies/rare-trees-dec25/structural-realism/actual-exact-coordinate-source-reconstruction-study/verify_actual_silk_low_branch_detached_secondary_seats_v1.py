"""Check source severed twig retains real secondary attachment. Both actual
closed donor face fans and three independently directed inside rays, secondary
root cap completely within the newly cut primary, free endpoint outside.
Rigid transform preserves this exact seat for all subsequent motion."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import rays,matrix
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 plan=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';assert sha(plan)=='19dd5c15321b8cbcb7d078e767664902fdcd5594e177d8c9e145aadd4921469f';P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v3.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 E=orig.binding(base,'silk');K=E['K'];mats=[matrix(x)for x in ([.013,.018,1.],[-.021,.017,1.],[.031,-.011,1.])];rows=[]
 with np.load(n,allow_pickle=False)as z:
  for j,r in enumerate(P['rows']):
   k=f'branch_{j:02d}';p=z[k+'_primary_cut_world_vertices'].astype('f8');s=z[k+'_secondary_world_vertices'].astype('f8');t=[K['indices'](*p.shape[:2],f)for f in (0,1)];sv=p.reshape(-1,3)
   q=np.concatenate([s[0],s[0].mean(0)[None],s[-1],s[-1].mean(0)[None],s.mean(1)],axis=0);mask=np.asarray([rays(sv,x,q,m)for x in t for m in mats]);nn=s.shape[1]+1;ins=mask[:,:nn];end=mask[:,nn:2*nn];ctr=mask[:,2*nn:]
   contig=[];forbidden=False
   for a in ctr:
    ix=np.flatnonzero(~a);cut=int(ix[0])if len(ix)else len(a);contig.append(cut)
    if not a[0]or cut==len(a)or a[cut:].any():forbidden=True
   rows.append(dict(axis=r['axis'],secondary_axis=r['secondary_axis'],actual_proximal_cap_6ray_fan_inside=ins.tolist(),actual_distal_tip_all_outside=bool(not end.any()),actual_centerline_exit_stations=contig,actual_source_seat_pass=bool(ins.all()and not end.any()and not forbidden)))
 R=dict(scope='Actual secondary branch source retained inside real newly cut primary. Both face fans and six independent ray source tests; rigid body preservation. Native held.',actual_source_branch_sha256=sha(plan),actual_pass=all(r['actual_source_seat_pass']for r in rows),rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps(R))
 if not R['actual_pass']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
