"""Adult source candidate exact original first branch-ring and collar
repair. Distinct from V1 outward loft-only search. All tested proximal
rings are original host-free geometry; no leaf station edited.
"""
import argparse,json
from pathlib import Path
import numpy as np
from actual_asymmetric_branch_collar_source import setup,intersections,sha,need
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh actual source diagnostic')
 _,ages,keys,plans,_=setup(a.cache);meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');tr=meta['axes'][0];trunk=dense[:tr['rings']*tr['sides']].reshape(tr['rings'],tr['sides']);off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');F=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off));hosts={r['host']for rr in json.loads((a.cache/'Original-Organ-Rows.json').read_text())for r in rr};rows=[]
 for r,c0,c1,child,*_ in plans:
  if r['id']not in (27,29,31,32,33,34,35):continue
  V=keys[-1];target=np.r_[c0,c1,child[:3].ravel()];need(not hosts.intersection(target)and np.all(target>=0),'actual all proximal source wood host free');affected=np.unique(F[np.isin(flat,target)]);local=affected
  for _ in range(3):
   v=np.unique(np.concatenate([flat[off[f]:off[f+1]]for f in local]));local=np.unique(F[np.isin(flat,v)])
  g=np.unique(np.concatenate([flat[off[f]:off[f+1]]for f in local]));map_=np.full(len(V),-1,np.int32);map_[g]=np.arange(len(g));tt=[];roles=[];fids=[]
  for f in local:
   vv=flat[off[f]:off[f+1]]
   for k in range(1,len(vv)-1):tt.append(map_[vv[[0,k,k+1]]]);roles.append(2 if int(f)in affected else 1);fids.append(int(f))
  tri=np.asarray(tt);rl=np.asarray(roles);faces=np.asarray(fids);vv=V[g].astype(float);ar=map_[c0];br=map_[c1];cr=map_[child[:3]];q0=vv[ar];q1=vv[br];X=q0.mean(0);Y=q1.mean(0);center=np.array([V[k[k>=0]].mean(0)for k in trunk]);z=np.argmin(np.linalg.norm(center-X,axis=1));N=X-center[z];N[2]*=.25;N/=max(np.linalg.norm(N),1e-8);R=float(np.linalg.norm(q1-Y,axis=1).mean());Q=vv[cr];C=Q.mean(1);base=intersections(vv,tri,rl,faces)['transverse_triangle_pairs'];best=[]
  for shrink in (0,.08,.17,.25,.36,.46,.60):
   for sweep in (0,.18,.36,.60,.85,1.10,1.45):
    for child_sweep in (0,.30,.60,1.0,1.4):
     q=vv.copy();q[ar]=q0+N*R*sweep-(q0-X)*shrink*.6;q[br]=q1+N*R*sweep*.75-(q1-Y)*shrink;q[cr]=Q+N[None,None,:]*R*child_sweep*np.array([1.,.58,.23])[:,None,None]-(Q-C[:,None,:])*shrink*np.array([.70,.38,.15])[:,None,None]
     count=intersections(q,tri,rl,faces)['transverse_triangle_pairs'];cost=sweep+child_sweep+shrink
     best.append((count,cost,shrink,sweep,child_sweep))
  best.sort();rows.append({'axis':r['id'],'baseline_adult_strict_local_pairs':base,'candidate_lowest_counts':best[:8],'actual_radius_m':R,'actual_outward_normal':N.tolist(),'actual_local_triangles':len(tri),'actual_changed_proximal_rows':len(target)});print(r['id'],base,best[0],flush=True)
 j={'schema':'anuxeve.sweetgum.actual-original-branch-loft-proximal-adult-corrective-sweep-v2','scope':'Exact adult local collar and first three host-free original child wood rings. Local strict triangle pairs in actual expanded neighborhood. No native or developmental claim. Existing pre-fix intersections preserved as negative evidence.','rows':rows};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
