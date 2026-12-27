"""Actual Sweetgum structural upper collar source. Six positive living
age-corrected repair paths retained; one last axis35 old-fold source
uses exact dynamic no-new-crossing key and midpoint path instead of
arbitrary shifting of a failed timing. Same original source host/mesh.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,digest,need
from actual_sweetgum_branch_collar_intersection_repair_v24 import plans_for,transform as base_transform
NEG='d4a2909b892937bb5402ca8d9b19d6d2985f05d4596f8268b6ec5b349fc39c62'
LIB=[(0.,0.,0.),(.17,0.,.60),(0.,0.,1.),(.08,0.,1.),(.25,0.,.6),(.46,0.,.3),(.17,.18,.60),(.08,.18,.6),(.36,0.,.3),(.17,0.,.30),(0.,0.,.30),(0.,0.,.60),(0.,0.,.80),(0.,0.,1.20),(.17,.30,.60),(.36,.18,.60),(.25,.18,1.)]
def deform(v,a,b,k,n,param):
 q=v.copy();q0=v[a].astype(float);q1=v[b].astype(float);X=q0.mean(0);Y=q1.mean(0);R=float(np.linalg.norm(q1-Y,axis=1).mean());Q=v[k].astype(float);C=Q.mean(1);shrink,sweep,child_sweep=param
 q[a]=(q0+n*R*sweep-(q0-X)*shrink*.6).astype(np.float32);q[b]=(q1+n*R*sweep*.75-(q1-Y)*shrink).astype(np.float32);q[k]=(Q+n[None,None,:]*R*child_sweep*np.array([1.,.58,.23])[:,None,None]-(Q-C[:,None,:])*shrink*np.array([.70,.38,.15])[:,None,None]).astype(np.float32);return q
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','negative','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.negative)==NEG,'exact actual prior V24 held age source')
 ch,ages,keys,plans,_=setup(a.cache);trunk,rp=plans_for(a.cache,plans,len(keys[0]));other=[x for x in rp if x[0]['id']!=35];r,c0,c1,k,g,tri,rl,faces=next(x for x in rp if x[0]['id']==35);loc=np.full(len(keys[0]),-1,np.int32);loc[g]=np.arange(len(g));a0=loc[c0];a1=loc[c1];a2=loc[k];base=[base_transform(V,age,trunk,other)for age,V in zip(ages,keys)];local=[V[g]for V in base];options=[];oldmid=[];oldkey=[]
 for i,(age,V,v)in enumerate(zip(ages,base,local)):
  center=np.array([V[x[x>=0]].mean(0)for x in trunk]);x=v[a0].mean(0);n=x-center[np.argmin(np.linalg.norm(center-x,axis=1))];n[2]*=.25;n/=max(np.linalg.norm(n),1e-8);old=intersections(v,tri,rl,faces)['transverse_triangle_pairs'];oldkey.append(old);opts=[]
  for j,q in enumerate(LIB):
   if old==0 and j:continue
   w=deform(v,a0,a1,a2,n,q);cnt=intersections(w,tri,rl,faces)['transverse_triangle_pairs'];delta=float(np.max(np.linalg.norm(w-v,axis=1)))
   if cnt<=old:opts.append((j,cnt,delta,w))
  opts.sort(key=lambda x:(x[1],x[2]));opts=opts[:8]
  if not any(x[0]==0 for x in opts):opts.append((0,old,0.,v))
  options.append(opts)
  if i:oldmid.append(intersections(.5*(local[i-1]+v),tri,rl,faces)['transverse_triangle_pairs'])
 cost={j:(q[1]+.15*q[2]*1000,[])for j,q in enumerate(options[0])}
 for i in range(1,len(options)):
  nxt={}
  for j,q in enumerate(options[i]):
   best=None
   for prev,(score,path)in cost.items():
    z=options[i-1][prev];cnt=intersections(.5*(q[3]+z[3]),tri,rl,faces)['transverse_triangle_pairs']
    if cnt>oldmid[i-1]:continue
    c=score+q[1]+cnt+.15*q[2]*1000+1.5*float(np.linalg.norm(np.asarray(LIB[q[0]])-np.asarray(LIB[z[0]])))
    if best is None or c<best[0]:best=(c,path+[prev])
   if best is not None:nxt[j]=best
  need(nxt,'identity route must be physically allowed');cost=nxt
 j,(_,path)=min(cost.items(),key=lambda x:x[1][0]);sel=[options[i][x]for i,x in enumerate(path+[j])]
 ids=np.r_[c0,c1,k.ravel()];locids=np.r_[a0,a1,a2.ravel()];out=[];held=[];samples=[];prior=None;mask=np.ones(len(keys[0]),bool)
 for rr,x,y,kk,*_ in rp:mask[np.r_[x,y,kk.ravel()]]=False
 def chk(age,V,W):
  rr=[]
  for axis,x,y,kk,gg,t,role,f in rp:
   o=intersections(V[gg],t,role,f)['transverse_triangle_pairs'];n=intersections(W[gg],t,role,f)['transverse_triangle_pairs'];row={'axis':axis['id'],'old':o,'new':n}
   if n>o:held.append({'age':age,**row})
   rr.append(row)
  samples.append({'age':age,'axes':rr})
 for i,(age,V,W)in enumerate(zip(ages,keys,base)):
  q=W.copy();q[ids]=sel[i][3][locids];need(np.array_equal(q[mask],V[mask]),'all other original native source coords exact');chk(age,V,q)
  if prior:
   pa,pv,pq=prior;chk((pa+age)*.5,(pv+V)*.5,(pq+q)*.5)
  prior=(age,V,q);out.append({'age':age,'original_sha256':digest(V),'new_sha256':digest(q),'actual_changed_source_vertices':int(np.count_nonzero(np.any(q!=V,axis=1)))});print(age,len(held),flush=True)
 proof={'schema':'anuxeve.sweetgum.actual-seven-branch-collar-repair-v25-progressive-path-source','actual_source_cache_sha256':ch,'source_prior_v24_negative_sha256':NEG,'axis35_candidate_parameter_library':LIB,'axis35_selected_parameter_indices':[x[0]for x in sel],'axis35_target_original_ids':ids.tolist(),'source_original_other_vertices_unchanged':int(mask.sum()),'original_organ_hosts_unchanged':True,'source_key_rows':out,'actual_local_39_date_crossing_rows':samples,'held_actual_new_crossing_increases':held,'scope':'Exact source 20 keys/19 midpoints of seven actual old junctions, six repair paths plus independently optimized physically gradual axis35 path. No native or nonlocal optical claim.'};a.out.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held));need(not held,'actual developmental path hold')
if __name__=='__main__':main()
