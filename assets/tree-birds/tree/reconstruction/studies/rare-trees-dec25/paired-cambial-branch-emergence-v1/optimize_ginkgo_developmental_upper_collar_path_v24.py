"""Actual Ginkgo six upper living branch collars, progressive source
geometry path selection using exact positive V231 base and original raw
source. Each candidate is physically bounded shape deformation. Dynamic
programming retains only no-new-crossing key/mid transitions, with soft
smoothness penalty on adjacent deformation changes. No native or optic.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,digest,need
from actual_ginkgo_branch_collar_intersection_repair_v21 import plans_for,PARAM
from actual_ginkgo_branch_emergence_combined_v231_axial import transform
from diagnose_ginkgo_upper_collar_axial_folds_v4 import unfold
BASE='f7863118eb36b205ee03011bd60ff26358456c0b6a40eed520112514e2bab01e'
# Each tuple: axial flat lower/upper, axial offset lower/upper,
# branch rootward axis translation, radial slimming.
LIB=[(0.,0.,0.,0.,0.,0.),(.15,.30,0.,.20,.20,0.),(.15,.30,-.20,.20,.20,0.),(.05,.15,-.10,.35,.55,0.),(.10,.20,0.,.15,.20,.10),(.20,.40,0.,.20,.35,.15),(.30,.55,-.10,.15,.35,.22),(.45,.65,-.10,.20,.40,.25),(.65,.85,-.15,.15,.55,.30),(.20,.30,0.,.10,.10,.28),(.05,.10,0.,.10,.15,.40),(.30,.45,0.,.10,.15,.40),(.60,.75,-.15,.10,.25,.48),(.15,.30,0.,.30,.50,.10),(.15,.30,-.10,.35,.65,.12),(.25,.40,-.10,.45,.70,.10),(.10,.20,0.,.40,.75,.20)]
def deform(local,a0,a1,a2,p):
 q=local.copy();q[a0],q[a1],q[a2]=unfold(local[a0].astype(float),local[a1].astype(float),local[a2].astype(float),p)
 return q.astype(np.float32)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','base-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.base_proof)==BASE,'exact proven actual source V231')
 ch,ages,keys,plans,_=setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[x for x in plans if x[0]['id']not in PARAM];sourceproof=json.loads(a.base_proof.read_text());W=[]
 for age,V,r in zip(ages,keys,sourceproof['key_rows']):
  x,_=transform(V,age,sp,trunk,rp);need(digest(x)==r['v23_sha256'],'actual exact prior V231 native source row');W.append(x)
 result=[];changes={}
 for r,c0,c1,k,g,tri,rl,faces in rp:
  loc=np.full(len(keys[0]),-1,np.int32);loc[g]=np.arange(len(g));a0=loc[c0];a1=loc[c1];a2=loc[k];bas=[x[g]for x in W];choices=[];oldkey=[];oldmid=[]
  for i,v in enumerate(bas):
   old=intersections(v,tri,rl,faces)['transverse_triangle_pairs'];oldkey.append(old);opts=[]
   for j,q in enumerate(LIB):
    if old==0 and j:continue
    z=deform(v,a0,a1,a2,q);n=intersections(z,tri,rl,faces)['transverse_triangle_pairs']
    if n<=old:
     delta=float(np.max(np.linalg.norm(z-v,axis=1)));opts.append((j,n,delta,z))
   opts.sort(key=lambda x:(x[1],x[2]));opts=opts[:7];ident=(0,old,0.,v)
   if not any(x[0]==0 for x in opts):opts.append(ident)
   choices.append(opts)
   if i:oldmid.append(intersections(.5*(bas[i-1]+v),tri,rl,faces)['transverse_triangle_pairs'])
  # Exact pairwise actual source midpoint restrictions and modest deformation
  # smoothness. Identity always gives a feasible route.
  cost={ii:(x[1]+.10*x[2]*1000,[])for ii,x in enumerate(choices[0])}
  for i in range(1,len(choices)):
   newcost={}
   for j,x in enumerate(choices[i]):
    best=None
    for prev,(score,path)in cost.items():
     y=choices[i-1][prev];mid=intersections(.5*(x[3]+y[3]),tri,rl,faces)['transverse_triangle_pairs']
     if mid>oldmid[i-1]:continue
     smooth=float(np.linalg.norm(np.asarray(LIB[x[0]])-np.asarray(LIB[y[0]])))
     cand=(score+x[1]+mid+.10*x[2]*1000+1.2*smooth,path+[prev])
     if best is None or cand[0]<best[0]:best=cand
    if best is not None:newcost[j]=best
   need(newcost,'identity path must always remain feasible');cost=newcost
  end,(score,path)=min(cost.items(),key=lambda x:x[1][0]);path=path+[end];sels=[choices[i][j]for i,j in enumerate(path)]
  keycounts=[x[1]for x in sels];midcounts=[intersections(.5*(p[3]+q[3]),tri,rl,faces)['transverse_triangle_pairs']for p,q in zip(sels[:-1],sels[1:])]
  record={'axis':r['id'],'source_old_key_pairs':oldkey,'source_new_key_pairs':keycounts,'source_old_mid_pairs':oldmid,'source_new_mid_pairs':midcounts,'selected_parameter_indices':[x[0]for x in sels],'maximum_actual_additional_displacement_m':max(x[2]for x in sels),'actual_target_source_ids':np.r_[c0,c1,k.ravel()].tolist()}
  result.append(record);print(r['id'],sum(oldkey)+sum(oldmid),sum(keycounts)+sum(midcounts),flush=True)
  for i,sel in enumerate(sels):
   changes.setdefault(i,[]).append((g[np.r_[a0,a1,a2.ravel()]],sel[3][np.r_[a0,a1,a2.ravel()]]))
 # Combined exact full local source verification after all selections, not
 # merely individually optimized candidate paths.
 final=[];held=[];samples=[]
 for i,(age,V)in enumerate(zip(ages,W)):
  q=V.copy()
  for ids,v in changes[i]:q[ids]=v
  final.append(q)
  for r,c0,c1,k,g,tri,rl,faces in rp:
   old=intersections(V[g],tri,rl,faces)['transverse_triangle_pairs'];new=intersections(q[g],tri,rl,faces)['transverse_triangle_pairs'];samples.append({'age':age,'axis':r['id'],'v231':old,'v24':new})
   if new>old:held.append(samples[-1])
   if i:
    old=intersections(.5*(W[i-1][g]+V[g]),tri,rl,faces)['transverse_triangle_pairs'];new=intersections(.5*(final[i-1][g]+q[g]),tri,rl,faces)['transverse_triangle_pairs'];samples.append({'age':(ages[i-1]+age)*.5,'axis':r['id'],'v231':old,'v24':new})
    if new>old:held.append(samples[-1])
 out={'schema':'anuxeve.ginkgo.actual-progressive-developmental-upper-collar-path-v24','actual_source_cache_sha256':ch,'source_v231_proof_sha256':BASE,'candidate_parameter_library':LIB,'selected_actual_source_paths':result,'source_key_rows':[{'age':age,'v231_sha256':digest(v),'v24_sha256':digest(q)}for age,v,q in zip(ages,W,final)],'actual_combined_local_key_midpoint_samples':samples,'held_combined_new_increases':held,'scope':'Physical additional upper collar developmental source paths; original host topology retained. Exact 20 keys and 19 midpoint restrictions during path choice and combined source re-evaluation. No native or continuous all-time/nonlocal acceptance.'}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'combined actual developmental branch source hold')
if __name__=='__main__':main()
