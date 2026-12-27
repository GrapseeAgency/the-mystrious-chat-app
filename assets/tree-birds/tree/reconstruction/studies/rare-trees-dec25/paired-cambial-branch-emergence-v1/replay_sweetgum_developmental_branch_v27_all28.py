"""Cold deterministic replay of exact V27 optimized upper source plan,
combined with the 21 lower source sculpts. All28 local actual branch
collar neighborhoods checked at all39 developmental dates; source only.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,digest,need
from actual_sweetgum_branch_collar_intersection_repair_v24 import plans_for,PARAM
from replay_sweetgum_combined_branch_emergence_v26 import replay as base_replay,PROOF as REPAIR
from optimize_sweetgum_developmental_upper_collar_path_v27 import deform,LIB
PLAN='4f63838bf1c2e75afae6c6dedbb808ec6e89a0ddc8a85da2a3540c95ef3d9aad'
def replay(V,age,index,sp,trunk,rp,plan,repairproof):
 W,_=base_replay(V,age,index,sp,trunk,rp,repairproof);source=W.copy();need(digest(W)==plan['source_key_rows'][index]['v26_sha256'],'exact actual prior combined source key')
 for r,c0,c1,k,g,tri,rl,faces in rp:
  rec=next(x for x in plan['selected_actual_source_paths']if x['axis']==r['id']);ids=np.r_[c0,c1,k.ravel()];need(ids.tolist()==rec['actual_target_source_ids'],'actual exact original host-free source target IDs')
  loc=np.full(len(V),-1,np.int32);loc[g]=np.arange(len(g));a0=loc[c0];a1=loc[c1];a2=loc[k];q=deform(source[g],a0,a1,a2,LIB[rec['selected_parameter_indices'][index]]);W[ids]=q[np.r_[a0,a1,a2.ravel()]]
 need(digest(W)==plan['source_key_rows'][index]['v27_sha256'],'exact original optimized source key replay');return source,W
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','plan','repair-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.plan)==PLAN and sha(a.repair_proof)==REPAIR,'exact prior successful actual source plan')
 plan=json.loads(a.plan.read_text());rp0=json.loads(a.repair_proof.read_text());ch,ages,keys,plans,_=setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[x for x in plans if x[0]['id']not in PARAM];checks=[(r,g,tri,rl,faces)for r,c0,c1,k,g,tri,rl,faces in rp]+[(r,g,tri,rl,faces)for r,c0,c1,k,g,tri,rl,faces in sp];mask=np.ones(len(keys[0]),bool)
 for r,c0,c1,k,*_ in rp:mask[np.r_[c0,c1,k.ravel()]]=False
 for r,c0,c1,*_ in sp:mask[np.r_[c0,c1]]=False
 held=[];rows=[];samples=[];prior=None
 def chk(age,V,B,W):
  rr=[]
  for r,g,tri,rl,faces in checks:
   old=intersections(V[g],tri,rl,faces)['transverse_triangle_pairs'];b=intersections(B[g],tri,rl,faces)['transverse_triangle_pairs'];n=intersections(W[g],tri,rl,faces)['transverse_triangle_pairs'];row={'axis':r['id'],'original':old,'v26':b,'v27':n}
   if n>old or n>b:held.append({'age':age,**row})
   rr.append(row)
  samples.append({'age':age,'actual_source_local_pairs':rr})
 for i,(age,V)in enumerate(zip(ages,keys)):
  B,W=replay(V,age,i,sp,trunk,rp,plan,rp0);need(np.array_equal(V[mask],W[mask]),'all 288921 original other source coordinates exact');chk(age,V,B,W)
  if prior:
   pa,pv,pb,pw=prior;chk((pa+age)*.5,(pv+V)*.5,(pb+B)*.5,(pw+W)*.5)
  prior=(age,V,B,W);rows.append({'age':age,'actual_original_source_sha256':digest(V),'actual_replayed_v26_sha256':digest(B),'actual_replayed_v27_sha256':digest(W),'actual_changed_source_vertices':int(np.count_nonzero(np.any(V!=W,axis=1)))});print(age,len(held),flush=True)
 j={'schema':'anuxeve.sweetgum.v27.actual-cold-replay-all28-branch-local-source','actual_source_cache_sha256':ch,'actual_optimized_source_plan_sha256':PLAN,'actual_other_native_source_vertices_unchanged':int(mask.sum()),'actual_all_organ_hosts_unchanged':True,'actual_source_keys':rows,'actual_39_date_all28_local_crossing_rows':samples,'held_new_actual_crossing_increases':held,'scope':'Actual independent deterministic source replay of V27 combined 28 collars; all39 exact keyed and midpoint neighborhoods checked. Existing residual immature crossings and native/optical/nonlocal acceptance remain.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual all28 combined source hold')
if __name__=='__main__':main()
