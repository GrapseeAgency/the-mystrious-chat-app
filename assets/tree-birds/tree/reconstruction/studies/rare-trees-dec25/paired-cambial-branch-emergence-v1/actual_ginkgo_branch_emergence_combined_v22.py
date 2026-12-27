"""Exact combined 18 lower natural collar sculpts and six structural branch
juncture corrections on original actual Ginkgo source. No overlap between
sculpt and correction target sets; full local adjacency proof with one source.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,digest,need
from actual_asymmetric_branch_collar_source_v11 import author as sculpt
from actual_ginkgo_branch_collar_intersection_repair_v21 import plans_for,transform as repair,PARAM
SOURCE_S='2e7d87e22d48a069fabc7b54f0499e027feefb7c3e5527781d7ded702e1fa6ee'
SOURCE_R='47e09f59c0df6dcc8a5ca83da765a1497c00ebb38083ea27d2d6807439c3aa92'
def transform(V,age,sculptplans,trunk,repairplans):
 W,stats=sculpt(V,age,sculptplans,'ginkgo');return repair(W,age,trunk,repairplans),stats
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','sculpt-proof','repair-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.sculpt_proof)==SOURCE_S and sha(a.repair_proof)==SOURCE_R,'exact actual separating component passes')
 ch,ages,keys,plans,_=setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[q for q in plans if q[0]['id']not in PARAM];need(len(sp)==18 and len(rp)==6,'actual distinct lower and upper branch targets');mask=np.ones(len(keys[0]),bool)
 for r,x,y,k,*_ in rp:mask[np.r_[x,y,k.ravel()]]=False
 for r,x,y,*_ in sp:mask[np.r_[x,y]]=False
 checks=[(r,g,tri,rl,faces)for r,x,y,k,g,tri,rl,faces in rp]+[(r,g,tri,rl,faces)for r,x,y,k,g,tri,rl,faces in sp]
 held=[];rows=[];samples=[];prior=None
 def verify(age,V,W):
  one=[]
  for r,g,tri,rl,faces in checks:
   o=intersections(V[g],tri,rl,faces);n=intersections(W[g],tri,rl,faces);q={'axis':r['id'],'old':o['transverse_triangle_pairs'],'new':n['transverse_triangle_pairs']}
   if q['new']>q['old']:held.append({'age':age,**q,'witnesses':n['witnesses']})
   one.append(q)
  samples.append({'age':age,'actual_source_local_crossings':one})
 for age,V in zip(ages,keys):
  W,stats=transform(V,age,sp,trunk,rp);need(np.array_equal(V[mask],W[mask]),'all original other source vertices exact');verify(age,V,W)
  if prior:
   pa,pv,pw=prior;verify(.5*(pa+age),.5*(pv+V),.5*(pw+W))
  prior=(age,V,W);rows.append({'age':age,'original_sha256':digest(V),'candidate_sha256':digest(W),'actual_changed_vertices':int(np.count_nonzero(np.any(V!=W,axis=1))),'actual_cuff_sculpts':stats});print(age,len(held),flush=True)
 j={'schema':'anuxeve.ginkgo.combined-actual-branch-emergence-source-v22','actual_original_cache_sha256':ch,'exact_prior_sculpt_source_sha256':SOURCE_S,'exact_prior_structural_repair_source_sha256':SOURCE_R,'sculpted_branch_count':len(sp),'structural_rootward_junction_count':len(rp),'untouched_original_vertices':int(mask.sum()),'source_original_organ_host_positions_exact':True,'all_actual_source_key_rows':rows,'all_actual_local_intersection_samples':samples,'held_new_crossing_increases':held,'scope':'One combined actual 20 shape keys plus 19 midpoint independent local source check. Six old crossing junction repairs, 18 asymmetric natural lower cuff/upper ridge sculpts. No full nonlocal/native/optical or final artistic claim.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual combined local branch emergence crossing hold')
if __name__=='__main__':main()
