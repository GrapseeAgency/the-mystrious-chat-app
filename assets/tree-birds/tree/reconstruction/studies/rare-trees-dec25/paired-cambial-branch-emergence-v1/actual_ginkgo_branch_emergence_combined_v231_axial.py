"""Ginkgo actual source combined natural branch emergence V23. Distinct
upper three old annular self-fold corrections: axial flattening and small
living proximal axis separation; exact source topology/host/collar retained.
Adult candidate had six known baseline junctions all zero strict local pairs.
Test all 20 native source keys and 19 exact mids, not native or optics.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,digest,need,smooth
from actual_ginkgo_branch_emergence_combined_v22 import transform as base_transform
from actual_ginkgo_branch_collar_intersection_repair_v21 import plans_for,PARAM
from diagnose_ginkgo_upper_collar_axial_folds_v4 import unfold
DIAG='1677eea1be138bfa5d43d06026774fa798b4b10d4d7c1296a8e5e11de11c6f11'
DIAG31='f26c3a26a68cb8964f8ac65beb1a9dd9dccaddd96517e910e8b7236a40df2c0e'
BASE='2b4601dafe66fc3bb2974a45496b90d60b2db09f4d55ec7acdcfcb360264460e'
FOLD={29:(.15,.30,0.,.20,.20,0.),30:(.15,.30,-.20,.20,.20,0.),31:(.05,.15,-.10,.35,.55,0.)}
def transform(V,age,sp,trunk,rp):
 W,stats=base_transform(V,age,sp,trunk,rp)
 for r,a,b,k,*_ in rp:
  if r['id']not in FOLD:continue
  par=np.asarray(FOLD[r['id']])*smooth(.70,.94,age)
  W[a],W[b],W[k]=[v.astype(np.float32)for v in unfold(W[a].astype(float),W[b].astype(float),W[k].astype(float),par)]
 return W,stats
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','base-proof','diag','diag31','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.base_proof)==BASE and sha(a.diag)==DIAG and sha(a.diag31)==DIAG31,'exact original successful combined base and three actual adult candidate diagnostics')
 ch,ages,keys,plans,_=setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[x for x in plans if x[0]['id']not in PARAM];checks=[(r,g,tri,rl,faces)for r,a,b,k,g,tri,rl,faces in rp]+[(r,g,tri,rl,faces)for r,a,b,k,g,tri,rl,faces in sp];mask=np.ones(len(keys[0]),bool)
 for r,c0,c1,k,*_ in rp:mask[np.r_[c0,c1,k.ravel()]]=False
 for r,c0,c1,*_ in sp:mask[np.r_[c0,c1]]=False
 held=[];rows=[];samples=[];prior=None
 def check(age,V,B,W):
  rr=[]
  for r,g,tri,rl,faces in checks:
   old=intersections(V[g],tri,rl,faces);prev=intersections(B[g],tri,rl,faces);new=intersections(W[g],tri,rl,faces);row={'axis':r['id'],'original':old['transverse_triangle_pairs'],'v22':prev['transverse_triangle_pairs'],'v23':new['transverse_triangle_pairs']}
   if row['v23']>row['original'] or row['v23']>row['v22']:held.append({'age':age,**row,'witnesses':new['witnesses']})
   rr.append(row)
  samples.append({'age':age,'actual_source_local_pairs':rr})
 for age,V in zip(ages,keys):
  B,_=base_transform(V,age,sp,trunk,rp);W,stats=transform(V,age,sp,trunk,rp);need(np.array_equal(V[mask],W[mask]),'all actual other source coords unchanged');check(age,V,B,W)
  if prior:
   pa,pv,pb,pw=prior;check(.5*(pa+age),.5*(pv+V),.5*(pb+B),.5*(pw+W))
  prior=(age,V,B,W);rows.append({'age':age,'original_sha256':digest(V),'v22_sha256':digest(B),'v23_sha256':digest(W),'changed_vertices':int(np.count_nonzero(np.any(V!=W,axis=1)))});print(age,len(held),flush=True)
 j={'schema':'anuxeve.ginkgo.actual-combined-branch-emergence-v231-axial-unfold-source','actual_source_cache_sha256':ch,'source_v22_proof_sha256':BASE,'source_adult_actual_diagnostics_sha256':[DIAG,DIAG31],'actual_axial_fold_correction_parameters':FOLD,'unchanged_other_original_vertices':int(mask.sum()),'original_organ_hosts_unchanged':True,'key_rows':rows,'actual_local_39_dates':samples,'held_new_pair_increases':held,'scope':'One actual source combined 18 lower cuff/ridges and six structural upper repairs; additional axial unfolding of three original annular self-folds. Strict local source proof only. Original source host/clock/topology untouched; nonlocal/native/optic pending.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual development branch source hold')
if __name__=='__main__':main()
