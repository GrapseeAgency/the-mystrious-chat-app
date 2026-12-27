"""Cold Eucalyptus V44 from ordinary checkout, no cached/local binary input.
Exact pure source stages only. No native author, no render, no publication."""
import argparse,hashlib,json,os,platform,re,subprocess,sys,time
from pathlib import Path
import numpy as np,scipy
CONTRACT_SHA='04bd1b7139a5266bde1fe8c7ba7d4a7e75cff37a047a95392863e42102329f78'
RUNTIME=Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender')
def h(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,n,d):
    assert p.is_file() and not p.is_symlink() and p.stat().st_size==n and h(p)==d,p
def run(args,log,wall,env):
    with log.open('xb') as f:
        subprocess.run([str(x)for x in args],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=wall,check=True)
def main(r,o,source_commit,pure_only):
    assert r.is_dir() and not r.is_symlink() and not o.exists()
    assert re.fullmatch('[0-9a-f]{40}',source_commit)
    actual=subprocess.check_output(['git','-C',str(r),'rev-parse','HEAD'],text=True).strip();assert actual==source_commit
    p=r/'fresh-replay-native-root-lane-v1/euc_v44_cold_source_contract_draft.json';assert h(p)==CONTRACT_SHA and not p.is_symlink();m=json.loads(p.read_bytes())
    assert platform.python_version()==m['required_python'] and np.__version__==m['required_numpy'] and scipy.__version__==m['required_scipy'],('runtime mismatch',platform.python_version(),np.__version__,scipy.__version__)
    for a in m['inputs']:check(r/a['path'],a['bytes'],a['sha256'])
    o.mkdir(mode=0o700);logs=o/'logs';logs.mkdir(mode=0o700);c=o/'caches';c.mkdir(mode=0o700)
    E=r/'eucalyptus-github-reconstruction-r1';baseenv=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    # Contract captures exact generated artifacts including large intermediate
    # JSON/raw/F32 and full combined receipt absent as a local Git blob.
    steps=[('cache','replay_e5_geometry.py',[]),('chart','positive_root_chart_from_replayed_e5_v4_timed.py',['cache']),('late','late_unsupported_bole_valleys_v2.py',['cache','chart']),('peel','physical_peel_on_replayed_e5.py',['cache']),('combined','verify_combined_mature_roll_root_source.py',['cache','late','peel']),('fields','derive_metric_age_specific_bark_strata.py',['cache']),('clearance','close_inherited_paper_skin_clearance.py',['cache','late','peel']),('additional-peels','derive_lower_bole_additive_weathered_peels_v43.py',['cache','late']),('independent-peel-age-layer','verify_v43_new_peel_age_and_cross_layer_source.py',['cache','late','peel','clearance','additional-peels']),('secondary-flakes','derive_v44_small_torn_flake_layers.py',['cache','late','peel','clearance','independent-peel-age-layer']),('secondary-witness','verify_v44_all_lifted_flake_witnesses.py',['cache','late','secondary-flakes']),('pale-weather-bounds','audit_v44_broad_pale_weather_source_bounds.py',['cache','fields'])]
    got=[]
    for label,script,deps in steps:
        stage=c/label;run([sys.executable,'-B',E/script,*[c/x for x in deps],stage],logs/(label+'.log'),1200 if label in ('additional-peels','independent-peel-age-layer','secondary-flakes','secondary-witness') else 600,baseenv)
        expected=[a for a in m['generated_exact_expected']if a['stage']==label];assert set(x.name for x in stage.iterdir())==set(a['filename']for a in expected)
        for a in expected:check(stage/a['filename'],a['bytes'],a['sha256']);got.append(a)
        print(f'EXACT COLD SOURCE {label} {len(expected)} files',flush=True)
    assert len(got)==24;proof=dict(scope='Actual ordinary checkout cold source reconstruction; no copied cache or native binary',actual_checkout_commit=actual,actual_source_contract_sha256=CONTRACT_SHA,actual_exact_input_count=len(m['inputs']),actual_generated_file_count=len(got),actual_total_generated_bytes=sum(x['bytes']for x in got),actual_generated_exact=got)
    (o/'cold-source-proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    assert pure_only
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source_root',type=Path);a.add_argument('out',type=Path);a.add_argument('source_commit');a.add_argument('--permit',required=True);q=a.parse_args();assert q.permit=='ROOT_COORDINATED_EUC_V44_PURE_COLD_SOURCE_ONLY';main(q.source_root.resolve(),q.out.resolve(),q.source_commit,True)
