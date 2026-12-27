"""Actual V26 Sweetgum residual four old annular/first-ring fold areas.
Physical true branch tangent axial unfolding, preserve actual radial
shape and topology, no organ hosts. Adult candidate search only.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,need,digest
from actual_sweetgum_branch_collar_intersection_repair_v24 import plans_for,PARAM
from replay_sweetgum_combined_branch_emergence_v26 import replay,PROOF
from diagnose_ginkgo_upper_collar_axial_folds_v4 import unfold
BASE='4986b3df837c7dfe66aa6214965ed3600d530d12f9c9db440f887669ec6930d0'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','repair-proof','base-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.repair_proof)==PROOF and sha(a.base_proof)==BASE,'exact actual source repair + combined source baseline')
 ch,ages,keys,plans,_=setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[x for x in plans if x[0]['id']not in PARAM];V=keys[-1];W,_=replay(V,1.,19,sp,trunk,rp,json.loads(a.repair_proof.read_text()));need(digest(W)==json.loads(a.base_proof.read_text())['key_rows'][-1]['new_sha256'],'actual exact V26 combined adult source');rows=[]
 for r,x,y,k,g,tri,rl,faces in rp:
  if r['id']not in (31,33,34,35):continue
  m=np.full(len(V),-1,np.int32);m[g]=np.arange(len(g));a0=m[x];a1=m[y];a2=m[k];v=W[g].astype(float);q0=v[a0];q1=v[a1];Q=v[a2];base=intersections(v,tri,rl,faces)['transverse_triangle_pairs'];best=[]
  for f0,f1 in ((.05,.15),(.15,.3),(.3,.6),(.65,.8),(1.,1.),(0.,.8),(.8,0.)):
   for s0 in (-.25,-.10,0,.20):
    for s1 in (-.2,0,.20,.4):
     for move in (0,.20,.4,.65,.85):
      for slim in (0,.15):
       par=(f0,f1,s0,s1,move,slim);q=v.copy();q[a0],q[a1],q[a2]=unfold(q0,q1,Q,par);n=intersections(q,tri,rl,faces)['transverse_triangle_pairs'];cost=float(np.max(np.linalg.norm(q-v,axis=1)));best.append((n,cost,par))
  best.sort();rows.append({'axis':r['id'],'actual_v26_baseline_local_strict_pairs':base,'actual_v26_candidate_lowest_counts':best[:12]});print(r['id'],base,best[0],flush=True)
 j={'schema':'anuxeve.sweetgum.actual-v26-upper-collar-axial-folds-v3-adult-diagnostic','source_actual_v26_proof_sha256':BASE,'actual_rows':rows,'scope':'Actual adult source residual four Sweetgum old structural upper junctions, diagnostic physical axial folds. Exact original host-free collars preserved topology. Source-only; developmental/native optics pending.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
