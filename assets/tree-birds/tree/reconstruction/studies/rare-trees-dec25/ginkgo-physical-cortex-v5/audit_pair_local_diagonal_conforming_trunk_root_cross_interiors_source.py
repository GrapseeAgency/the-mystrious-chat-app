"""Exact combined cross-interior audit of independently strict trunk and
root cortex source patches. No global full-mother reread needed: both
positive independent proofs already cover same actual root mother. Check
both actual skin triangulations across all20 exact source keys+19 mids,
including all potentially overlapping root/trunk lamellae without changing
the actual source visibility floor. No native launch."""
import argparse,json
from pathlib import Path
import numpy as np
from audit_pair_connected_physical_cortex_ribbon_interiors_source import cross,tris
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need
def load(plan,ps,point,pts,strict,ss,cache,cs):
 for p,h in ((plan,ps),(point,pts),(strict,ss),(cache/'Connected-Cortex-Source-Position-Cache.json',cs)):need(sha(p)==h,'actual exact connected physical source dependency '+p.name)
 a=json.loads(plan.read_text());q=json.loads(point.read_text());s=json.loads(strict.read_text());c=json.loads((cache/'Connected-Cortex-Source-Position-Cache.json').read_text());root=a['actual_original_recessed_root_source_proof_sha256'];need(q['actual_plan_sha256']==ps and s['actual_source_connected_ribbon_plan_sha256']==ps and s['actual_source_point_proof_sha256']==pts and s['actual_original_recessed_root_proof_sha256']==root and not s['actual_strict_crossing_holds'] and len(s['actual_39_source_samples'])==39 and c['actual_source_plan_sha256']==ps and c['actual_source_point_proof_sha256']==pts and c['actual_source_strict_proof_sha256']==ss and c['actual_original_root_source_sha256']==root,'actual independently positive matching source trunk/root strict evidence')
 parts=[];ptr=0;F=a['actual_faces'];Q=[]
 for v in a['actual_source_ribbons']:
  o=v['actual_source_vertex_start'];n=v['actual_source_vertex_count'];nf=v['actual_source_face_count'];need(ptr==v['actual_source_face_start']and v['actual_explicit_local_host_diagonal_triangles'],'actual explicit source local triangle range');f=[[x-o for x in r]for r in F[ptr:ptr+nf]];ptr+=nf;need(all(len(r)==3 and all(0<=x<n for x in r)for r in f),'actual same explicit connected source triangle faces');parts.append((o,n,[np.asarray(f,np.int32)]))
 need(ptr==len(F),'actual full physical ribbon face roster')
 for i,k in enumerate(a['actual_source_key_rows']):
  p=cache/f'Connected-Cortex-Key-{i:02d}.f32le';h=c['members'][p.name];need(sha(p)==h['sha256']==k['actual_physical_ribbon_source_positions_sha256'] and h['age']==k['age'],'actual exact local source-derived physical connected geometry key');v=np.fromfile(p,dtype='<f4').reshape(-1,3);need(len(v)==len(a['actual_source_vertices'])and digest(v)==h['sha256'],'actual exact connected ribbon source vertices');Q.append(v)
 return root,[k['age']for k in a['actual_source_key_rows']],parts,Q

def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True)
 for t in ('trunk','root'):
  for n in ('plan','point','strict','cache'):p.add_argument('--'+t+'-'+n,type=Path,required=True);p.add_argument('--'+t+'-'+n+'-sha',required=True)
 p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh actual source combined clearance proof');r,ages,partsA,A=load(a.trunk_plan,a.trunk_plan_sha,a.trunk_point,a.trunk_point_sha,a.trunk_strict,a.trunk_strict_sha,a.trunk_cache,a.trunk_cache_sha);r2,bages,partsB,B=load(a.root_plan,a.root_plan_sha,a.root_point,a.root_point_sha,a.root_strict,a.root_strict_sha,a.root_cache,a.root_cache_sha);need(r==r2 and ages==bages and len(ages)==20,'actual same rooted mother source and lifecycle age keys');rows=[];held=[]
 def check(age,V,W):
  if age<=.30:rows.append({'age':age,'source_visibility_zero':True,'actual_candidate_pairs':0,'strict_cross_hits':0});return
  a=[V[o:o+n].astype(float)for o,n,t in partsA];b=[W[o:o+n].astype(float)for o,n,t in partsB];u=np.asarray([q.min(0)for q in b]);v=np.asarray([q.max(0)for q in b]);nc=nh=0
  for i,x in enumerate(a):
   lo=x.min(0);hi=x.max(0);hit=np.flatnonzero(np.all((lo<=v+1e-9)&(hi>=u-1e-9),axis=1));
   for j in hit:
    for d in (0,):
     for z in (0,):
      n,h=cross(x[partsA[i][2][d]],b[j][partsB[j][2][z]]);nc+=n;nh+=h
      if h:held.append({'age':age,'trunk_ribbon':i,'root_ribbon':int(j),'trunk_diagonal':d,'root_diagonal':z,'strict_cross_hits':h})
  rows.append({'age':age,'actual_candidate_pairs':nc,'strict_cross_hits':nh});print(age,nc,nh,flush=True)
 for i,age in enumerate(ages):
  check(age,A[i],B[i]);
  if i+1<len(ages):check(.5*(age+ages[i+1]),.5*(A[i]+A[i+1]),.5*(B[i]+B[i+1]))
 j={'schema':'anuxeve.'+a.species+'.actual-connected-trunk-root-physical-cortex-cross-interiors-source','actual_original_root_source_sha256':r,'actual_trunk_plan_sha256':a.trunk_plan_sha,'actual_root_plan_sha256':a.root_plan_sha,'actual_trunk_strict_source_sha256':a.trunk_strict_sha,'actual_root_strict_source_sha256':a.root_strict_sha,'actual_39_source_samples':rows,'actual_strict_crossing_holds':held,'scope':'Exact explicit original conforming skin triangles (no alternate native skin diagonal), all true visible trunk/root overlapping ribbon candidates, 20 actual keys and19 midpoint states. Independent positive same mother wood clearance retained. Actual native stock and optical judgment separate.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held),flush=True);need(not held,'actual source trunk/root physical cortical ribbon cross interior hold')
if __name__=='__main__':main()
