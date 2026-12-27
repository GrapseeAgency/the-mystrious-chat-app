"""Actual residual collar self-folds in same original loft faces. Remove
longitudinal overhang along true living branch axis while retaining each
ring's exact native radial silhouette and connectivity. Adult source scan.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,need
from actual_ginkgo_branch_collar_intersection_repair_v21 import plans_for,transform
def unfold(q0,q1,Q,par):
 f0,f1,s0,s1,move,slim=par;C=Q.mean(1);t=C[1]-C[0];length=np.linalg.norm(t);t/=max(length,1e-8);A=q0.mean(0);B=q1.mean(0)
 d0=q0-A;d1=q1-B
 v0=q0-t*(d0@t)[:,None]*f0+(s0*length)*t;v1=q1-t*(d1@t)[:,None]*f1+(s1*length)*t
 R=Q-C[:,None,:];new=Q+move*length*np.array([1.,.57,.24])[:,None,None]*t-R*slim*np.array([1.,.5,.17])[:,None,None]
 return v0,v1,new
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh actual source diagnostic')
 _,ages,keys,p0,_=setup(a.cache);trunk,plans=plans_for(a.cache,p0,len(keys[0]));V=keys[-1];W=transform(V,1.,trunk,plans);rows=[]
 for r,x,y,k,g,tri,rl,faces in plans:
  if r['id']!=31:continue
  m=np.full(len(V),-1,np.int32);m[g]=np.arange(len(g));a0=m[x];a1=m[y];a2=m[k];v=W[g].astype(float);q0=v[a0];q1=v[a1];Q=v[a2];base=intersections(v,tri,rl,faces)['transverse_triangle_pairs'];best=[]
  for f0,f1 in ((.10,.25),(.15,.3),(.20,.35),(.25,.4),(.05,.15),(.15,.40),(.25,.30)):
   for s0 in (-.10,0,.10):
    for s1 in (.30,.35,.40,.45,.50):
     for move in (.55,.60,.65,.70,.75):
      for slim in (0,.03,.07):
       par=(f0,f1,s0,s1,move,slim);q=v.copy();q[a0],q[a1],q[a2]=unfold(q0,q1,Q,par);n=intersections(q,tri,rl,faces)['transverse_triangle_pairs'];cost=float(np.max(np.linalg.norm(q-v,axis=1)));best.append((n,cost,par))
  best.sort();rows.append({'axis':r['id'],'actual_v21_baseline_local_strict_pairs':base,'actual_v21_candidate_lowest_counts':best[:12]});print(r['id'],base,best[0],flush=True)
 j={'schema':'anuxeve.ginkgo.actual-v21-upper-collar-axial-folds-v41-adult-diagnostic','scope':'Adult actual V21 corrected geometry residual collar longitudinal folds. Same actual rings and connectivity; projected along exact branch tangent. Source-only not developmental/native result.','rows':rows};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
