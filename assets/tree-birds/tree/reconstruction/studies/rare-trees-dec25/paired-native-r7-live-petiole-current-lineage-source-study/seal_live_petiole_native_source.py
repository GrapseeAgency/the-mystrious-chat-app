#!/usr/bin/env python3
"""Seal the separately source-proved current R7 live-petiole native source, no Blender or remote write."""
import json,hashlib,re,ast,copy
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent;W=B/'paired-native-r7-direct-original-root-fork-source-study';F=B/'paired-petiole-living-seats-variable-source-study'
def inf(p):
 with p.open('rb')as f:return {'bytes':p.stat().st_size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}
def emit(p,j):
 with p.open('x')as f:json.dump(j,f,sort_keys=True,indent=2);f.write('\n')
def main():
 base=json.loads((W/'source-manifest.json').read_bytes());old=json.loads((F/'source-manifest.json').read_bytes());assert inf(F/'source-manifest.json')['sha256']=='1cf7672c5bc3b98a6ed9b9a8f2bde6ae736eedbaf9113fab46e795a4a9ef05d3'
 m={k:copy.deepcopy(v)for k,v in base.items()if k in ('exact_existing_runtime_guard','exact_import_file_dependencies','exact_stock_runtime','import_dirs','species')};m['schema']='anuxeve.rare-tree.r7-real-living-petiole-flight-return-source-manifest.v1';m['scope']='Exact existing native R7 rooted physical source, previous proven original physically seated leaf rotations, new separate living attribute and continuous return to the original fall rotation. Earlier exact actor fields, root/wood/material/ground and seasonal clock protected. R8L separately authored, not combined by assumption. One bounded native author or stock to be coordinated by root; no optical acceptance.'
 dep=m['exact_import_file_dependencies'];dep[str((F/'source-manifest.json').relative_to(B))]=inf(F/'source-manifest.json');src=['native_physically_seated_petiole_author_reopen.py']
 for k in ('ginkgo','sweetgum'):
  src+=[f'{k}-Final-Native-Cohort-{v}-Living-Seated-Rest-Angles.json'for v in range(4)]+[f'{k}-Final-Actual-Petiole-Whole-Wood-Source-Gate.json',f'{k}-Actual-Petiole-Strict-Local-Centerline-Proof.json']
 for n in src:
  q=F/n;assert inf(q)==old['files'][n];dep[str(q.relative_to(B))]=old['files'][n]
 for k in ('ginkgo','sweetgum'):
  p=m['species'][k];keep={'cache','master','master_name','master_relative_path','old_source_proof','old_source_proof_sha','old_species_stage','peak','prior_author','prior_author_relative','prior_guard','prior_guard_relative','prior_readback','prior_readback_relative','prior_reopen_guard','prior_reopen_guard_relative','stock_script','stored_scene_name','wood_vertices'};p={n:x for n,x in p.items()if n in keep};m['species'][k]=p
  lab='Autumn-Gold-Ginkgo'if k=='ginkgo'else'American-Sweetgum';ed='5.2'if k=='ginkgo'else'4.1';title='Autumn Gold Ginkgo'if k=='ginkgo'else'American Sweetgum';p.update({'new_master_name':f'{lab}-Living-Petioles-and-Flight-v{ed}r8P.blend','new_scene_name':f'{title} | Living Petioles V{ed}r8P','edition':f'native-v{ed}r8P-live-petiole-flight-handoff','rebind_proof':f'{k}-Actual-R7-Live-Petiole-Current-Root-Disjoint-Source-Rebind.json','handoff_proof':f'{k}-Actual-R7-Live-Petiole-Exact-Flight-Handoff-Source-Proof.json','old_petiole_stage':F.name,'old_whole_proof_relative':F.name+'/'+f'{k}-Final-Actual-Petiole-Whole-Wood-Source-Gate.json','old_local_proof_relative':F.name+'/'+f'{k}-Actual-Petiole-Strict-Local-Centerline-Proof.json','original_organ_records':old['actual_parents'][k]['original_organ_records'],'expected_rows':5478 if k=='ginkgo'else 21387});m['import_dirs'][k].insert(0,F.name)
  assert inf(B/p['master_relative_path'])==p['master']and inf(B/p['prior_readback_relative'])==p['prior_readback']
  q=B/p['cache']/'Original-Organ-Rows.json';assert inf(q)==p['original_organ_records'];dep[str(q.relative_to(B))]=p['original_organ_records']
 names=sorted(q.name for q in P.iterdir()if q.suffix in ('.py','.json')and q.name not in ('source-manifest.json','source-handoff-manifest.json','r7_live_petiole_native_guard.py'))
 m['files']={n:inf(P/n)for n in names}
 for n,pin in dep.items():assert inf(B/n)==pin, n
 emit(P/'source-manifest.json',m);print(inf(P/'source-manifest.json'),len(dep),len(names))
if __name__=='__main__':main()
