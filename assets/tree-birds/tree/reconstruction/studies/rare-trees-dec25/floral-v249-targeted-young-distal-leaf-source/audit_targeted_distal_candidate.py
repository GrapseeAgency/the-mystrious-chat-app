"""Pure source candidate selective V249 distal leaves, no native/transfer.
Same official bundled Python, exact former complete native graph receipt,
exact original shared cambial topology, and actual census/old nodes.
No candidate actual physical limit/donor claim until separately calculated.
"""
import resource,sys,json,hashlib,os
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
for d in ('floral-pair-engine-v2.3-root-ribs','floral-v2421-apical-runtime-source','floral-v243-branch-flush-bark-source','floral-v245-young-branch-anatomy-source','floral-v246-mature-cambial-union-source','floral-v24731-coupled-collar-age-source'):sys.path.insert(0,str(ROOT/d))
sys.path.insert(0,str(D))
from plant_graph import graph
from sealed_cambial_skin_v246 import SealedSkinV246
from targeted_distal_live_nodes import plan_targeted_live_nodes
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(115,115));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
 census=ROOT/'floral-v249-actual-juvenile-distal-census/actual-exact-distal-living-shoot-coverage-source-census.json';assert sha(census)=='33b7b397e9753e6a626c8df90281acdeaf260dad4702a60b216a54dd888da204'
 priorp=ROOT/'floral-v245-young-branch-anatomy-source/actual-source-terminal-branch-node-candidate-proof.json';old=json.loads(priorp.read_text());data=json.loads(census.read_text());assert sha(priorp)==data['source_exact_existing_fixed_branch_leaf_ledger_file_sha256']
 body=ROOT/'floral-v24731-coupled-collar-age-source/coupled_collar_age_skin_v24731.py';assert sha(body)=='ba75f2394e0126cafe9536f77d2a1f5b0177712c210e01a58a12b92cb483bbaf'
 out=D/'targeted-distal-f180-source-node-candidate.json';assert not out.exists()
 results=[]
 for d in data['species']:
  slug=d['species'];q=next(v for v in old['species']if v['species']==slug);cfg,axes,sites=graph(slug);skin=SealedSkinV246(cfg,axes,slug)
  plan=plan_targeted_live_nodes(cfg,axes,sites,skin,slug,d,q['nodes'])
  plan['exact_original_v246_shared_v24731_mixed_topology']=skin.proof;plan['source_actual_census_sha256']=sha(census);plan['source_exact_existing_v245_node_proof_sha256']=sha(priorp);plan['source_exact_v24731_juvenile_age_radius_source_sha256']=sha(body)
  print(slug,'candidate nodes',len(plan['source_candidate_distinct_fixed_leaf_nodes']),plan['source_gap_potential_improvement_witnesses'],'omissions',plan['source_omitted_physically_unseatable_candidates'],flush=True)
  results.append(plan);del skin,axes,sites
 out.write_text(json.dumps(dict(scope='Actual corrected source evidence candidate only, no current tree changes, no native physical proof or optical acceptance.',species=results),indent=2)+'\n')
