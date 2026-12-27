"""Pure prepare exact clean source stage after pre-native Sweetgum V2
optic stage roster hold. Original expected source and all 8 known
incidental historical pyc members remain unmodified; independently
reproduced main872 stage bytes exactly restored in distinct directory.
No native launch, deletion, overwritten directory or bypass.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
STAGE='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb'
OLD_POST='d8e3b6e219b503ac9fc18a33e13dd5ff09440f50fc2b89528fc6b8e5dc2ac219'
COLD='5dc35e73ce158ab637a6e81c97c59c67e86b239651e3e16433d5551cb56b0c70'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser()
 for n in ('dirty','cold-stage','cold-proof','old-post','failed-out','failed-state','fresh-stage','receipt'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.fresh_stage.exists()and not a.receipt.exists()and sha(a.old_post)==OLD_POST and sha(a.cold_proof)==COLD,'exact immutable cold replay and old actual postvalidation')
 need(all(x.is_dir()and not x.is_symlink()and not list(x.iterdir())for x in (a.failed_out,a.failed_state)),'actual failed pre-native optical scope had no output or raw state')
 manifest=a.dirty/'source-stage-manifest.json';m=json.loads(manifest.read_text());need(sha(manifest)==STAGE and sha(a.cold_stage/manifest.name)==STAGE,'exact original and independent cold source stage manifest')
 roster=set(m['files'])|{manifest.name};need({x.name for x in a.dirty.iterdir()}==roster|{'__pycache__'} and {x.name for x in a.cold_stage.iterdir()}==roster,'exact expected original roster and previously known extra bytecode only')
 old=json.loads(a.old_post.read_text());extra=old['incidental_source_cache_proof'];py=a.dirty/'__pycache__';need(len(extra)==8 and {x.name for x in py.iterdir()}=={r['name']for r in extra}and all((py/r['name']).is_file()and not (py/r['name']).is_symlink()and (py/r['name']).stat().st_size==r['bytes']and sha(py/r['name'])==r['sha256']and r['code_objects_equal']and r['exact_recompiled_bytecode_bytes']for r in extra),'same exact eight historical already proved incidental pyc, never removed')
 for n,r in m['files'].items():
  for d in (a.dirty,a.cold_stage):
   q=d/n;need(q.is_file()and not q.is_symlink()and q.stat().st_size==r['bytes']and sha(q)==r['sha256'],'every original and cold source expected member byte exact '+n)
 a.fresh_stage.mkdir(mode=0o700)
 for n in sorted(roster):shutil.copyfile(a.cold_stage/n,a.fresh_stage/n)
 need({x.name for x in a.fresh_stage.iterdir()}==roster and sha(a.fresh_stage/manifest.name)==STAGE and all(sha(a.fresh_stage/n)==r['sha256']and(a.fresh_stage/n).stat().st_size==r['bytes']for n,r in m['files'].items()),'exact clean stage original roster and all source bytes')
 j={'schema':'anuxeve.sweetgum.v2-optic-distinct-exact-clean-stage-v3-source-proof','original_stage_manifest_sha256':STAGE,'independent_main872_cold_replay_receipt_sha256':COLD,'original_actual_pure_author_postvalidation_sha256':OLD_POST,'original_expected_files_all_exact':True,'original_dirty_stage_extra_members':['__pycache__'],'original_historical_incidental_pyc_exact':extra,'distinct_clean_stage_roster_manifest_sha256':STAGE,'distinct_clean_stage_expected_members':m['files'],'distinct_clean_stage_manifest_bytes':manifest.stat().st_size,'prior_pre_native_held_output_empty':True,'prior_pre_native_held_state_empty':True,'scope':'Distinct cold source roster copy from independent main872 source-only exact reconstruction; original dirty roster preserved and all expected bytes confirmed, same historical 8 pyc exact. No native launched; prior pre-native hold remains empty.'}
 a.receipt.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.receipt),len(roster))
if __name__=='__main__':main()
