"""Fail-closed actual source precision correction. V41 exact pose replay
computed true source float64 ring seat but persisted the coordinate as f32,
so later exact donor mesh replay lost final roundoff bits. Retain V41 receipt
and failed V2 macro preflight. Use exact V3 independently source-proved
float64 host positions, retain all original V41 pose matrices/scales/IDs/
donor hashes, verify every actual active donor full geometry byte-exact."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from ginkgo_tagged_terminal_annual_renewal_source_v3 import sha,digest,need
PLAN='96ab967893f0970e37706e81e58b1b122a4f672c8874147f2ab6bd3b6d525bfc'
POSE='16695541520fde25f3a84c19deb1eebd3ae83ebd96c42a4d23f5c33a61e31825'
def main():
 p=argparse.ArgumentParser()
 for n in ('stage','plan','pose','out','receipt'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.receipt.exists()and sha(a.plan)==PLAN and sha(a.pose)==POSE,'actual exact source pose and original full-precision host authority')
 need(sha(a.stage/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact actual fan donor source');sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 p0=json.loads(a.plan.read_text());q=json.loads(a.pose.read_text());by={x['stable_new_leaf_id']:x for x in p0['actual_new_unique_leaf_rows']};donors={}
 for r in q['actual_new_leaf_actor_rows']:
  v=np.asarray(lamina('ginkgo',r['actual_species_donor_variant'])[0],np.float32);need(digest(v)==r['actual_original_donor_vertex_sha256'],'actual exact donor shape');donors[r['stable_new_leaf_id']]=v.astype(float)
 count=bad=0;maxdelta=0.;maxmesh=0.;first=None
 for s,t in zip(q['actual_all_frame_leaf_poses'],p0['actual_640_frame_renewal_source']):
  need(s['frame']==t['frame'] and s['actual_season_clock']==t['actual_season_clock'],'actual exact same source clock')
  for x in s['actual_leaf_rows']:
   if not x['active']:continue
   sid=x['stable_id'];r=by[sid];V=donors[sid];R=np.asarray(x['actual_leaf_orientation_matrix'],float);fac=x['actual_leaf_scale'];prev=np.asarray(x['actual_world_petiole_seat'],float);exact=np.asarray(t['new_annual_sections'][r['annual_extension_year']-1]['actual_attached_new_leaf_host_xyz'][sid%10],float);need(np.array_equal(exact.astype(np.float32).astype(float),prev),'actual V41 serialized seat exactly f32 round of authoritative real host')
   before=((V@R.T)*fac+prev).astype(np.float32);after=((V@R.T)*fac+exact).astype(np.float32);need(digest(after)==x['actual_donor_world_sha256'],'actual every authoritative full precision source donor mesh exact');h=digest(before);delta=float(np.linalg.norm(exact-prev));meshdelta=float(np.linalg.norm(after.astype(float)-before.astype(float),axis=1).max());maxdelta=max(maxdelta,delta);maxmesh=max(maxmesh,meshdelta);count+=1
   if h!=x['actual_donor_world_sha256']:
    bad+=1
    if first is None:first={'frame':s['frame'],'stable_id':sid,'actual_v41_serialized_pose_donor_sha256':h,'actual_original_expected_donor_sha256':x['actual_donor_world_sha256'],'actual_prior_f32_seat':prev.tolist(),'actual_original_exact_source_seat':exact.tolist()}
   x['actual_v41_serialized_petiole_seat_f32']=prev.tolist();x['actual_world_petiole_seat']=exact.tolist()
 need(count==q['actual_attached_annual_leaf_frame_witness_count']==804 and bad>0,'actual original V41 source donor serialization issue reproduced and all corrected')
 q['schema']='anuxeve.ginkgo.tagged-terminal-renewal-v411-exact-local-annual-leaf-pose-source';q['actual_prior_v41_exact_geometry_pose_source_sha256']=POSE;q['scope']+=' Distinct V411 serialization correction retains true float64 physical world seat from independently exact source V3 to reconstruct all active donor mesh hashes; matrices/scale/identity/time unmodified.';a.out.write_text(json.dumps(q,sort_keys=True,separators=(',',':'))+'\n');j={'schema':'anuxeve.ginkgo.tagged-annual-leaf-v411-actual-pose-serialization-precision-source','actual_prior_v41_pose_sha256':POSE,'actual_original_exact_host_plan_sha256':PLAN,'actual_new_v411_pose_sha256':sha(a.out),'actual_original_v41_serialized_donor_hash_mismatches':bad,'actual_reconstructed_new_exact_donor_meshes':count,'actual_new_hash_mismatches':0,'actual_max_source_seat_f32_roundoff_m':maxdelta,'actual_max_donor_vertex_roundoff_m':maxmesh,'actual_first_reproduced_mismatch':first,'actual_all_source_actor_clock_matrices_scales_and_donor_geometry_unchanged':True,'scope':'Exact previous source pose serialization precision diagnosis and distinct corrected JSON source geometry. Full woody and leaf-leaf clearance/native remain separate.'};a.receipt.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),sha(a.receipt),bad,count,maxdelta,maxmesh,flush=True)
if __name__=='__main__':main()
