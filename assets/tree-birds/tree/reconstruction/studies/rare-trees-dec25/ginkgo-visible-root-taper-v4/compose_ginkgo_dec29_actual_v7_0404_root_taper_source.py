"""Combine disjoint scoped V7 actual root recession and measured primary taper.
Preserve every other exact source vertex. Branch length held candidates remain
separate, and qualified terminal cap is recorded but not silently substituted.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--out-key',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists() and not a.out_key.exists(),'fresh distinct root+taper geometry')
 v7=pin(D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json','a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d');rt=pin(D/'Ginkgo-Dec29-Actual-V7-Root-Flare-Recession-Source.json','c3131b28bed131c14fa80d88120b3e9b5c820f5742bf7d79fce5e3a17b339404');ta=pin(D/'Ginkgo-Dec29-Actual-V7-Measured-Primary-Taper-Source.json','b76ef7c23d44091e5172189037a499570ad8c50be44d469ac1658c2b6da653c9');ap=pin(D/'Ginkgo-Dec29-Actual-V7-Living-Terminal-Cap-Source.json','fc37f42193815487bc0d3dc2bc187af3c6c33c518bf8e42828dbf9e64995c7c8')
 need(not rt['actual_held_source_stages'] and not ta['actual_held_source_stages'] and not ap['actual_held_candidates'],'actual individual scoped geometry candidates have no new scoped holds')
 root=next(x for x in rt['actual_root_stage_rows']if x['actual_age']==.404);taper=next(x for x in ta['actual_stage_rows']if x['actual_age']==.404);base=next(x for x in v7['actual_source_mother_rows']if x['age']==.404);need(root['actual_previous_geometry_sha256']==taper['actual_v7_geometry_sha256']==base['actual_candidate_geometry_sha256'],'actual exact base mother geometry')
 paths=[W/'ginkgo-dec29-actual-leader-material-internode-development-v7-3d/Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p404.f32le',W/'ginkgo-dec29-actual-v7-root-flare-recession/Ginkgo-Dec29-Actual-V7-Root-Flare-Recession-Age-0p404.f32le',W/'ginkgo-dec29-actual-v7-measured-primary-taper/Ginkgo-Dec29-Actual-V7-Measured-Primary-Taper-Age-0p404.f32le']
 for p0,h in zip(paths,[base['actual_candidate_geometry_sha256'],root['actual_new_geometry_sha256'],taper['actual_candidate_geometry_sha256']]):need(sha(p0)==h,'actual mother and corrected source geometry')
 V,R,T=[np.fromfile(p,'<f4').reshape(-1,3)for p in paths];rr=np.any(R!=V,axis=1);tt=np.any(T!=V,axis=1);need( not np.any(rr&tt) and rr.sum()==378 and tt.sum()==220,'two disjoint actual local correction domains')
 B=V.copy();B[rr]=R[rr];B[tt]=T[tt];need(np.array_equal(B[~(rr|tt)],V[~(rr|tt)]),'every unrelated actual source point exact')
 # Real original root/leaf seats: root and proximal taper held all original organ nodes.
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');org=pin(g/'Original-Organ-Rows.json',j['members']['Original-Organ-Rows.json']['sha256']);h=sorted({x['host']for q in org for x in q});need(np.array_equal(B[h],V[h]),'all actual original source organ material seats unchanged by combined root and taper')
 B.tofile(a.out_key)
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_root_taper_source','actual_exact_v7_base_sha256':sha(paths[0]),'actual_root_candidate_sha256':sha(paths[1]),'actual_taper_candidate_sha256':sha(paths[2]),'actual_combined_geometry_sha256':sha(a.out_key),'actual_combined_geometry_bytes':a.out_key.stat().st_size,'actual_root_changed_vertices':int(rr.sum()),'actual_taper_changed_vertices':int(tt.sum()),'actual_original_source_host_rows_exact':len(h),'actual_all_original_source_faces_preserved':True,'actual_separate_living_terminal_cap_candidate_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-Living-Terminal-Cap-Source.json'),'scope':'Combined two disjoint individually scoped V7 corrections; exact original geometry elsewhere and all actual original organ hosts unchanged; terminal cap patch and V7 branch-length held candidates remain separate. Whole leaf/wood/continuous/native acceptance not yet qualified.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),sha(a.out_key),flush=True)
if __name__=='__main__':main()
