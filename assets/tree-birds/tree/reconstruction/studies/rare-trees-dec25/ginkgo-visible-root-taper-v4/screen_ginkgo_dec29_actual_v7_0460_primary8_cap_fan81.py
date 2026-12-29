"""Actual later primary8 organic terminal cap versus the sole real current
fan81 broad bound overlap; exact source leaf material, host, rest and scale.
No source position change. Check real canonical triangles both diagonals."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual cap/leaf narrow scope')
 cap=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Live-Primary-Terminal-Caps-Source.json','064772ba49d2527a68119f9dd4bb4fc10679176f269104df7310efb5f8b6fef5');need(cap['actual_held_cap_axis_ids']==[8],'actual only broad cap leaf hold');c=next(q for q in cap['actual_current_living_cap_rows']if q['source_axis']==8);need(c['actual_source_overlapping_leaf_bounds_held_ids']==[81]and not any(x['actual_strict_self_hits']or x['actual_strict_nonincident_original_wood_hits']for x in c['actual_local_wood_checks']),'actual prior cap wood/self passed')
 src=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Material-Crown-Source.json','2180d2a57c0b89d119ab0d1e8524ae56f1c402c8d85377cf52e2f8b7976645e3');r=next(x for x in src['actual_current_source_rows']if x['source_id']==81)
 key=W/'Ginkgo-Dec29-Actual-V7-0460-Primary-Arch-Float-Material-Repair.f32le';need(sha(key)==src['actual_current_wood_sha256'],'actual current wood');V=np.fromfile(key,'<f4').reshape(-1,3).astype(float);C=np.vstack((V[c['actual_source_unchanged_tip_ring_ids']],c['actual_source_cap_vertices_m']));need(dig(C)==c['actual_source_cap_patch_sha256'],'actual exact cap patch')
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');q=next(x for x in short['actual_material_donor_rows']if x['actual_source_variant']==r['actual_original_source_actor']['source_variant']);v=np.asarray(q['actual_new_vertices_m']);need(not r['actual_current_curve_source_file'] and dig(v,'<f8')==r['actual_current_physical_donor_sha256'],'actual original physical donor identity');X=v*r['actual_source_weight']@np.asarray(r['actual_source_rest_matrix']).T+V[r['actual_source_host']];need(dig(X)==r['actual_current_source_world_sha256'],'actual exact source leaf81 world')
 rows=[]
 for d in (0,1):
  S,F=triangulate(c['actual_candidate_faces_local'],range(len(c['actual_candidate_faces_local'])),d);S,F,T=valid(C,S,F);S1,F1=triangulate(q['actual_new_triangles'],range(len(q['actual_new_triangles'])),d);S1,F1,T1=valid(X,S1,F1);P=broad(T,T1,idx(T1));H,_=hit_pairs(T,T1,P,faceA=F,faceB=F1);rows.append({'diag':d,'actual_narrow_candidate_pairs':len(P),'actual_held_strict_cap_leaf_pairs':sorted(H)})
 out={'schema':'anuxeve.ginkgo.dec29.actual_v7_0460_primary8_cap_fan81','actual_prior_cap_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Live-Primary-Terminal-Caps-Source.json'),'actual_current_crown_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Material-Crown-Source.json'),'actual_cap_axis':8,'actual_only_candidate_source_leaf':81,'actual_cap_leaf_contact_rows':rows,'actual_held':any(q['actual_held_strict_cap_leaf_pairs']for q in rows),'scope':'Actual source primary8 organic tip cap versus sole actual leaf broad overlap in full747 source bounds. Original unchanged cap ring and leaf world geometry, both source strict narrow diagonals. No other wood/leaf/full crown/lifecycle/native acceptance.'};a.out.open('x').write(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),out['actual_held'],rows,flush=True)
if __name__=='__main__':main()
