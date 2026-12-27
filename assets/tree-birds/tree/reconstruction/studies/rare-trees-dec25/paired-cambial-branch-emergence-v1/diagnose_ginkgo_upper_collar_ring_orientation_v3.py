"""Actual remaining upper collar self-intersections (annulus twist and
broad immature perimeter). Reframe two original loft rings to the exact
topological child-ring correspondences, preserving parent aperture and
branch centerline. Adult parameter search only, no developmental claim.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,need
from actual_ginkgo_branch_collar_intersection_repair_v21 import plans_for
def child_map(a,b,k,off,flat):
 out=[]
 for i,x in enumerate(b):
  y=b[(i+1)%len(b)];matches=[]
  for f in np.flatnonzero(flat[off[:-1]]==x):
   q=flat[off[f]:off[f+1]]
   if len(q)==4 and q[1]==y and q[2]in k and q[3]in k:matches.append(int(q[3]))
  need(len(matches)==1,'exact actual matching annulus child topology');out.append(matches[0])
 need(len(set(out))==len(b),'exact child correspondence bijective');return np.asarray(out)
def reframe(q0,q1,child,C0,C1,parameters):
 u0,u1,scale0,scale1,w0,w1,shift=parameters
 c=child.mean(0);rad=child-c;d=C1-C0;d/=max(np.linalg.norm(d),1e-8)
 mid0=q0.mean(0);mid1=q1.mean(0);length=max(float(np.dot(c-mid0,d)),1e-7)
 p0=mid0+(c-mid0)*u0+d*shift*length;p1=mid1+(c-mid1)*u1+d*shift*length
 target0=p0+rad*scale0;target1=p1+rad*scale1
 return q0*(1-w0)+target0*w0,q1*(1-w1)+target1*w1
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh source diagnostic')
 _,ages,keys,p0,_=setup(a.cache);trunk,plans=plans_for(a.cache,p0,len(keys[0]));off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');V=keys[-1];rows=[]
 for r,x,y,k,g,tri,rl,faces in plans:
  if r['id']not in (29,30,31):continue
  mp=child_map(x,y,k[0],off,flat);m=np.full(len(V),-1,np.int32);m[g]=np.arange(len(g));a0=m[x];a1=m[y];a2=m[mp];v=V[g].astype(float);q0=v[a0];q1=v[a1];child=v[a2];C0=V[k[0]].mean(0).astype(float);C1=V[k[1]].mean(0).astype(float);base=intersections(v,tri,rl,faces)['transverse_triangle_pairs'];best=[]
  for u0 in (-.15,0,.15):
   for u1 in (-.35,-.10,.10):
    for s0 in (1.15,1.45,1.9,2.4):
     for s1 in (1.02,1.20,1.45):
      for w0,w1 in ((.6,.85),(.85,1.),(1.,1.)):
       for shift in (0.,-.15):
        par=(u0,u1,s0,s1,w0,w1,shift);q=v.copy();q[a0],q[a1]=reframe(q0,q1,child,C0,C1,par);n=intersections(q,tri,rl,faces)['transverse_triangle_pairs'];cost=float(np.max(np.linalg.norm(q-v,axis=1)));best.append((n,cost,par))
  best.sort();rows.append({'axis':r['id'],'actual_original_baseline_local_strict_pairs':base,'actual_topological_child_correspondence':mp.tolist(),'best_candidates':best[:12]});print(r['id'],best[0],flush=True)
 j={'schema':'anuxeve.ginkgo.actual-upper-collar-ring-orientation-repair-v3-adult-diagnostic','scope':'Actual original collar topology child correspondence; annulus orientation geometry adult source parameter search. Source-only, all developmental samples pending.','rows':rows};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
