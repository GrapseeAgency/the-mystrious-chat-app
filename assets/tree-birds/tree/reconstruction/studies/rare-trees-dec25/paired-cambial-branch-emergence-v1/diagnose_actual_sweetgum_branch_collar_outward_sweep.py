"""Actual local branch loft geometry corrective search; no native and no
automatic claim. Compare existing source crossings against physically
outward swept first-order collar paths around actual stem perimeters.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,need
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh source diagnostic')
 _,ages,keys,plans,_=setup(a.cache);meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');tr=meta['axes'][0];trunk=dense[:tr['rings']*tr['sides']].reshape(tr['rings'],tr['sides']);rows=[]
 for r,c0,c1,child,g,tri,rl,faces in plans:
  V=keys[-1];base=intersections(V[g],tri,rl,faces)['transverse_triangle_pairs']
  if not base:continue
  loc={int(v):i for i,v in enumerate(g)};ar=np.array([loc[int(x)]for x in c0]);br=np.array([loc[int(x)]for x in c1]);vv=V[g].astype(float);q0=vv[ar];q1=vv[br];X=q0.mean(0);Y=q1.mean(0)
  center=np.array([V[k[k>=0]].mean(0)for k in trunk]);z=np.argmin(np.linalg.norm(center-X,axis=1));N=X-center[z];N[2]*=.25;N/=max(np.linalg.norm(N),1e-8);rad=q1-Y;R=float(np.linalg.norm(rad,axis=1).mean());best=[]
  for sweep in (0,.15,.3,.45,.65,.9,1.2):
   for shrink in (0,.08,.17,.28,.4):
    for w in (.35,.65,1.):
     q=vv.copy();q[ar]=q0+N*(R*sweep)+(-shrink)*(q0-X)*.60;q[br]=q1+N*(R*sweep*w)-shrink*(q1-Y)
     count=intersections(q,tri,rl,faces)['transverse_triangle_pairs'];best.append((count,sweep,shrink,w))
  best.sort();rows.append({'axis':r['id'],'baseline_adult_strict_local_pairs':base,'candidate_lowest_counts':best[:8],'actual_radius_m':R,'actual_outward_normal':N.tolist()});print(r['id'],base,best[0],flush=True)
 j={'schema':'anuxeve.sweetgum.actual-original-branch-loft-adult-corrective-sweep-diagnostic','scope':'Exact actual local adult source corrective candidate parameter search. Source only, not developmental/native proof. Candidate local intersection counts and preexisting baseline defects retained.','rows':rows};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
