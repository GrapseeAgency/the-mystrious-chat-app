"""Actual mature Sweetgum organic living terminals vs every true broad-overlap
leaf in complete 49,035 actor source. No movement or donor/clock changes."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh cap/leaf narrow receipt')
 c=pin(D/'Sweetgum-Dec29-Actual-Mature-Live-Primary-Terminal-Caps-Source.json','1dc31664263186a4ddf88193045c26abc0e1679b1a13c2dd3122a8e37e4714af')
 s=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9')
 i=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f')
 m=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 def read(n,t,old=True):
  d=(W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances' if old else W/'sweetgum-dec29-actual-mature-whole-source')/n
  need(sha(d)==(i if old else s)['members'][n]['sha256'],'actual exact '+n);return np.fromfile(d,t)
 ids=read('SourceActorId.i32le','<i4');weights=read('SourceMatureSummerWeight.f64le','<f8');var=read('DonorVariant.i32le','<i4');h=read('SourceHostId.i32le','<i4');V=read('MatureWoodVertices.f32le','<f4',False).reshape(-1,3);M=read('MatureLeafRest.f64le','<f8',False).reshape(-1,3,3);B=read('MatureLeafBounds.f32le','<f4',False).reshape(-1,2,3)
 need(len(ids)==49035 and len(np.unique(ids))==len(ids),'actual all original actors');ind={int(x):k for k,x in enumerate(ids)};donors={}
 for q in m['actual_all8_original_source_donors']:
  if q['nursery']:continue
  z=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/q['actual_output_file'],q['actual_output_sha256']);donors[q['source_variant']]=z
 rows=[]
 for q in c['actual_current_living_cap_rows']:
  axis=q['source_axis'];need(not q['actual_source_overlapping_fruit_bounds_held_ids']and not any(x['actual_strict_self_hits'] or x['actual_strict_nonincident_original_wood_hits']for x in q['actual_local_wood_checks']),'actual prior cap local wood and current fruit bound clear')
  C=np.vstack((V[q['actual_source_unchanged_tip_ring_ids']].astype(float),q['actual_source_cap_vertices_m']));need(dig(C)==q['actual_source_cap_patch_sha256'],'actual exact cap source')
  for d in (0,1):
   _,F,T=valid(C,*triangulate(q['actual_candidate_faces_local'],range(len(q['actual_candidate_faces_local'])),d))
   for leaf in q['actual_source_overlapping_leaf_bounds_held_ids']:
    k=ind[leaf];z=donors[var[k]];X=np.asarray(z['vertices'],float)*weights[k]@M[k].T+V[h[k]]
    need(np.array_equal(np.asarray([X.min(0),X.max(0)],'<f4'),B[k]),'actual exact source world bounds')
    _,FF,U=valid(X,*triangulate(z['faces'],range(len(z['faces'])),d));l=T.min(1);hT=T.max(1);ll=U.min(1);hh=U.max(1);aa=np.flatnonzero(np.all((l<hh.max(0)+1e-9)&(hT>ll.min(0)-1e-9),axis=1));bb=np.flatnonzero(np.all((ll<hT.max(0)+1e-9)&(hh>l.min(0)-1e-9),axis=1));P=broad(T[aa],U[bb],idx(U[bb]))if len(aa)and len(bb)else np.empty((0,2),np.int32);H,_=hit_pairs(T[aa],U[bb],P,faceA=F[aa],faceB=FF[bb])
    rows.append({'axis':axis,'leaf':leaf,'diag':d,'actual_world_sha256':dig(X),'narrow_pairs':len(P),'held':sorted(H)})
 out={'schema':'anuxeve.sweetgum.dec29.actual.mature.primary_cap_canopy','actual_source_cap_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Live-Primary-Terminal-Caps-Source.json'),'actual_current_source_canopy_count':len(ids),'actual_current_all_cap_count':len(c['actual_current_living_cap_rows']),'actual_cap_leaf_checks':rows,'actual_held_rows':[q for q in rows if q['held']],'actual_remaining_held_axis_ids':sorted({q['axis']for q in rows if q['held']}),'scope':'Actual mature primary living tip caps and all conservative source leaf overlap candidates. Exact original physical source hosts, leaf rest, size, and IDs; both diagonals; no fruit, wood or self intersection under original source checks; no native or full canopy/artistic acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(rows),len(out['actual_held_rows']),out['actual_remaining_held_axis_ids'])
if __name__=='__main__':main()
