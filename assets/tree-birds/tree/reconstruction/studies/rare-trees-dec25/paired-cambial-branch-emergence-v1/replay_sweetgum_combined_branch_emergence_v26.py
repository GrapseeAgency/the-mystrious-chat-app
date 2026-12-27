"""Actual unified Sweetgum: 21 asymmetric natural collar sculpts plus
seven original structurally intersecting upper-branch repairs, including
axis35 positive progressive source path. No duplicate modified domains.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,digest,need
from actual_asymmetric_branch_collar_source_v12 import author as sculpt
from actual_sweetgum_branch_collar_intersection_repair_v24 import plans_for,transform as repair,PARAM
from actual_sweetgum_branch_collar_intersection_repair_v25_path import deform,LIB
PROOF='601468fa4cb0018bcab01bfa4047630ffa2ffd326e33a7978b428d4da3a38b96'
SCULPT='df3a327f813a82189b79d7159b181baa96c5b1db87aa684e3b62d85eefcd4c55'
def replay(V,age,i,sp,trunk,rp,proof):
 other=[x for x in rp if x[0]['id']!=35];W=repair(V,age,trunk,other);r,c0,c1,k,g,tri,rl,faces=next(x for x in rp if x[0]['id']==35);loc=np.full(len(V),-1,np.int32);loc[g]=np.arange(len(g));a0=loc[c0];a1=loc[c1];a2=loc[k];v=W[g];center=np.array([W[q[q>=0]].mean(0)for q in trunk]);x=v[a0].mean(0);n=x-center[np.argmin(np.linalg.norm(center-x,axis=1))];n[2]*=.25;n/=max(np.linalg.norm(n),1e-8);z=deform(v,a0,a1,a2,n,LIB[proof['axis35_selected_parameter_indices'][i]]);ids=np.r_[c0,c1,k.ravel()];need(ids.tolist()==proof['axis35_target_original_ids'],'actual exact original source IDs');W[ids]=z[np.r_[a0,a1,a2.ravel()]]
 need(digest(W)==proof['source_key_rows'][i]['new_sha256'],'actual independent exact structural source key replay')
 W,stats=sculpt(W,age,sp,'sweetgum');return W,stats
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','repair-proof','sculpt-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.repair_proof)==PROOF and sha(a.sculpt_proof)==SCULPT,'exact actual independent repair/collar positive source')
 proof=json.loads(a.repair_proof.read_text());ch,ages,keys,plans,_=setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[q for q in plans if q[0]['id']not in PARAM];need(len(sp)==21 and len(rp)==7,'actual distinct branch domains');checks=[(r,g,tri,rl,faces)for r,c0,c1,k,g,tri,rl,faces in rp]+[(r,g,tri,rl,faces)for r,c0,c1,k,g,tri,rl,faces in sp];mask=np.ones(len(keys[0]),bool)
 for r,c0,c1,k,*_ in rp:mask[np.r_[c0,c1,k.ravel()]]=False
 for r,c0,c1,*_ in sp:mask[np.r_[c0,c1]]=False
 rows=[];held=[];samples=[];prior=None
 def chk(age,V,W):
  rr=[]
  for r,g,tri,rl,faces in checks:
   o=intersections(V[g],tri,rl,faces)['transverse_triangle_pairs'];n=intersections(W[g],tri,rl,faces)['transverse_triangle_pairs'];row={'axis':r['id'],'old':o,'new':n}
   if n>o:held.append({'age':age,**row})
   rr.append(row)
  samples.append({'age':age,'actual_local_pairs':rr})
 for i,(age,V)in enumerate(zip(ages,keys)):
  W,stats=replay(V,age,i,sp,trunk,rp,proof);need(np.array_equal(V[mask],W[mask]),'all original other source vertices exact');chk(age,V,W)
  if prior:
   pa,pv,pw=prior;chk((pa+age)*.5,(pv+V)*.5,(pw+W)*.5)
  prior=(age,V,W);rows.append({'age':age,'original_sha256':digest(V),'new_sha256':digest(W),'actual_changed_source_vertices':int(np.count_nonzero(np.any(V!=W,axis=1))),'actual_lower_collar_sculpts':stats});print(age,len(held),flush=True)
 j={'schema':'anuxeve.sweetgum.actual-combined-branch-emergence-v26-source','actual_original_source_cache_sha256':ch,'actual_positive_structural_repair_source_sha256':PROOF,'actual_lower_collar_sculpt_source_sha256':SCULPT,'actual_21_lower_sculpts':len(sp),'actual_7_upper_repairs':len(rp),'actual_other_source_vertices_unchanged':int(mask.sum()),'original_organ_hosts_unchanged':True,'key_rows':rows,'actual_all28_local_39_date_crossing_samples':samples,'held_new_crossing_increases':held,'scope':'Actual combined source 28 first-order collar zones, 20 exact keys and 19 midpoint local checks. Remaining old crossing anatomy explicit; no actual native/optical acceptance.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual combined Sweetgum local source hold')
if __name__=='__main__':main()
