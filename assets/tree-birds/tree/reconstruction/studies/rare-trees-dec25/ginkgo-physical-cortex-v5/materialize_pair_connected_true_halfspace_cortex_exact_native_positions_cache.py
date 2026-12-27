"""Derived local numerical position cache for bounded actual connected
physical cortex authors. Exact source plan+positive strict whole-geometry
proof required; no native. Source generator+proof remain ordinary readable
source of truth; derived arrays need not be published."""
import argparse,json,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True)
 for n in ('cache','root-proof','plan','point-proof','strict-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('plan-sha','point-proof-sha','strict-proof-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh actual derived connected cortex source arrays')
 for q,h in ((a.plan,a.plan_sha),(a.point_proof,a.point_proof_sha),(a.strict_proof,a.strict_proof_sha)):need(sha(q)==h,'actual exact independently source-checked geometry proof')
 if a.species=='ginkgo':
  from ginkgo_v571_connected_cortex_true_triangle_halfspace_support_source import point,V47 as ROOT,CACHE
  sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'));from ginkgo_root_taper_v41_monotone import setup,transform;from ginkgo_v46_rounded_root_shoulder_source import correct,domains;from ginkgo_v47_gradual_root_grade_recession_source import recess
  key='source_v47_full_sha256'
 else:
  sys.path.insert(0,str(R/'sweetgum-trunk-physical-cork-geometry-v3'));from sweetgum_v371_connected_narrow_nonpeeling_physical_cork_true_halfspace_source import point,V231 as ROOT,CACHE
  sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'));from root_taper_source import setup,transform;from sweetgum_v22_rounded_root_shoulder_source import correct,domains;from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
  key='source_v23_full_sha256'
 need(sha(a.root_proof)==ROOT and sha(a.cache/'Reconstructed-Cambial-Source-Cache.json')==CACHE,'actual exact root and native source cache')
 doc=json.loads(a.plan.read_text());proof=json.loads(a.point_proof.read_text());strict=json.loads(a.strict_proof.read_text());rp=json.loads(a.root_proof.read_text());need(proof['actual_plan_sha256']==a.plan_sha and strict['actual_source_connected_ribbon_plan_sha256']==a.plan_sha and strict['actual_source_point_proof_sha256']==a.point_proof_sha and len(strict['actual_39_source_samples'])==39 and not strict['actual_strict_crossing_holds'] and doc['actual_original_recessed_root_source_proof_sha256']==ROOT,'exact actual source strict clear physical geometry')
 roots,ages,keys,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);hosts=np.asarray(doc['actual_host_vertex_ids'],np.int32);rows=doc['actual_source_vertices'];out={};a.out.mkdir()
 for i,(age,V)in enumerate(zip(ages,keys)):
  W=recess(correct(transform(V,age,roots),age,roots,tr,trids),age,roots);r=doc['actual_source_key_rows'][i];need(digest(W)==rp['source_key_rows'][i][key] and digest(W[hosts])==r['source_host_vertices_sha256'],'actual exact source parent root geometry and actual connected skin hosts')
  Q=np.asarray([point(W,x,age)[0]for x in rows],np.float32);need(digest(Q)==r['actual_physical_ribbon_source_positions_sha256'],'actual exact physical connected source skin shape')
  f=a.out/f'Connected-Cortex-Key-{i:02d}.f32le';Q.astype('<f4',copy=False).tofile(f);out[f.name]={'sha256':sha(f),'bytes':f.stat().st_size,'shape':list(Q.shape),'age':age};print(age,flush=True)
 manifest={'schema':'anuxeve.'+a.species+'.connected-physical-cortex-derived-native-position-cache','actual_source_plan_sha256':a.plan_sha,'actual_source_point_proof_sha256':a.point_proof_sha,'actual_source_strict_proof_sha256':a.strict_proof_sha,'actual_original_root_source_sha256':ROOT,'members':out};f=a.out/'Connected-Cortex-Source-Position-Cache.json';f.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n');print(sha(f),len(out),flush=True)
if __name__=='__main__':main()
