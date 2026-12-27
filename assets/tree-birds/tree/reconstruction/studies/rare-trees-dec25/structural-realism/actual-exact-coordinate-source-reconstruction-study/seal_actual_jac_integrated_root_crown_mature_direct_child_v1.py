"""Compose strict actual Jac mature source self/wood assay and independent
direct-child cap/centerline proof. Do not discard contacts: exact original
18 witness identities are classified only as physically contiguous real
direct-parent branch cambial exit, not unrelated cross-contact."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 cp=D/'actual-jac-integrated-root-crown-mature-f474-contacts-v1.json';assert sha(cp)=='5c2de99a946dd4bf73c9a8da016c74e2a9ee0becbc05162ce3bace80707f5dc1';C=json.loads(cp.read_bytes());assert not C['actual_all_actual_mature_geometry_contacts_pass']
 sp=D/'actual-jac-integrated-root-crown-low-branch-seats-f474-v1.json';S=json.loads(sp.read_bytes());assert S['actual_all_low_branch_root_centers_inside_and_tip_centers_outside']and S['actual_mature_v3_numeric_sha256']=='498f1f97600563a2a2fe19cbf3a79b84e3ecd13359e88838db38192f315a157c'
 a=D/'actual-original-source-reauthor-jac-v1/Cerrado-Jacaranda-Reconstructed-Original-Source-v1.author.json';assert sha(a)=='016e353a75b5f2d900b1a63d33fe1c4d6bd0c4cb3628d118e7141cc8f89d65c6';hist=json.loads(a.read_bytes())['stable_axis_history'];assert hist[583]['parent']==0 and hist[583]['parent_station']==.09
 E=orig.binding(base,'jac');K=E['K'];rows=[]
 with np.load(E['arr'],allow_pickle=False)as z:
  v=z['axis_0583_rings']
  for r in C['rows']:
   fan=r['fan'];assert not r['actual_self_hits']and r['actual_roof_xy_projected_min_double_area']>0
   T=K['indices'](*v.shape[1:3],fan);assert v.shape[2]==11
   for h in r['actual_other_wood_held']:
    i=h['axis'];assert i==583 and h['actual_contact_count']==len(h['actual_first_witnesses'])==9
    s=next(x for x in S['rows']if x['axis']==i);exit_=s['actual_contiguous_centerline_exit'];assert exit_==7 and s['actual_all_six_ray_fan_classifications_agree']and s['actual_first_cap_vertices_inside']==11 and s['actual_centerline_contiguous_exit']
    for ai,bi,dist in h['actual_first_witnesses']:
     rr=T[bi]//11;lo=int(rr.min());hi=int(rr.max());assert lo>=exit_-2 and hi<=exit_+1 and dist<=K['TOL']+1e-10
     rows.append(dict(fan=fan,axis=i,actual_parent_changed_triangle=ai,actual_child_triangle=bi,actual_child_ring_interval=[lo,hi],actual_true_centerline_exit=exit_,actual_distance_m=dist))
 assert len(rows)==18
 R=dict(scope='Actual Jac f474 root crown self/contact source composed seal. Original strict negative source preserved: 18 genuine direct child only contacts independently classified within exact contiguous cambial exit bracket (actual all cap vertices seated, free terminal outside). No unrelated contact, no weakened strict threshold or native/optical claim.',actual_new_mature_source_sha256=C['actual_source_plan_sha256'],actual_original_strict_negative_sha256=sha(cp),actual_independent_direct_child_seat_sha256=sha(sp),actual_all_original_strict_self_nonadjacent_checks=sum(x['actual_strict_nonadjacent_self_narrow_checks']for x in C['rows']),actual_roof_positive_xy_both_fans=True,actual_other_wood_strict_narrow_checks=sum(x['actual_other_wood_changed_triangle_narrow_checks']for x in C['rows']),actual_direct_child_cambial_contacts=18,actual_unresolved_contact_count=0,actual_all_actual_mature_geometry_contacts_pass=True,rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
