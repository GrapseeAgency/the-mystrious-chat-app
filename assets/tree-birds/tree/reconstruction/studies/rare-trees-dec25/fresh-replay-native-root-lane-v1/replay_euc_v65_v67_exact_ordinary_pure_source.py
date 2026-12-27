"""Pure deterministic ordinary-source replay. No Blender, no network,
no publication, no native binary dependency. Audit-only verifies complete
ordinary source bytes and exact stage DAG without executing source stages.
Full replay regenerates every cache from ordinary files in a new directory."""
import argparse,hashlib,json,os,platform,re,subprocess,sys
from pathlib import Path
import numpy as np,scipy
CONTRACT_SHA='6838882becded1ef0c408a0233766ce3a55b0f8de1dcea8a6c86ff24df2975da'
CONTRACT='fresh-replay-native-root-lane-v1/euc_v65_v67_exact_ordinary_source_replay_contract.json'
def h(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(p,r):
    assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and h(p)==r['sha256'],p
def safe(p):
    q=Path(p);assert not q.is_absolute()and all(x not in ('','.','..')for x in q.parts);return q
def audit(root,m):
    inputs={x['path']:x for x in m['inputs']};assert len(inputs)==len(m['inputs'])
    for key,x in inputs.items():checked(root/safe(key),x)
    expected={x['stage']+'/'+x['filename']:x for x in m['generated_exact_expected']};assert len(expected)==len(m['generated_exact_expected'])
    made=set();files=set();labels=set()
    for s in m['steps']:
        label=s['label'];assert label not in labels;labels.add(label);assert s['script']in inputs and s['script'].endswith('.py');out=[a.removeprefix('cache:')for a in s['expected_outputs']];assert len(set(out))==len(out)and all(x in expected and x not in files for x in out)
        create=s.get('created_directory');pre=s.get('precreate_directory')
        for d in (create,pre):
            if d is not None:assert d not in made and len(safe(d).parts)==1
        for a in s['arguments']:
            kind,key=a.split(':',1);safe(key)
            if kind=='source':assert key in inputs
            else:
                assert kind=='cache'
                if key==create or key in out:continue
                assert key in made or key in files,(label,key)
        for d in (create,pre):
            if d is not None:made.add(d)
        for x in out:assert x.split('/')[0]in made
        files.update(out)
    assert files==set(expected) and made=={x.split('/')[0]for x in expected}
    return inputs,expected
def main(root,o,commit,snapshot,audit_only):
    assert root.is_dir()and not root.is_symlink()and not o.exists()
    if snapshot:
        assert commit is None
    else:
        assert commit and re.fullmatch('[0-9a-f]{40}',commit)
        actual=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip();assert actual==commit
    p=root/CONTRACT;assert p.is_file()and not p.is_symlink()and h(p)==CONTRACT_SHA;m=json.load(open(p))
    assert platform.python_version()==m['required_python'] and np.__version__==m['required_numpy'] and scipy.__version__==m['required_scipy']
    inputs,expected=audit(root,m);o.mkdir(mode=0o700)
    receipt={'scope':'Actual exact ordinary source inputs and stage DAG audit only; no generated source replay or native execution.'if audit_only else 'Actual full ordinary source cache byte replay; no native execution, no publication.','actual_source_contract_sha256':CONTRACT_SHA,'actual_source_commit':commit,'actual_snapshot_only_no_git_identity_claim':snapshot,'actual_ordinary_source_input_count':len(inputs),'actual_expected_generated_file_count':len(expected),'actual_expected_generated_bytes':sum(x['bytes']for x in expected.values()),'actual_stage_count':len(m['steps']),'actual_all_ordinary_source_inputs_exact':True,'actual_all_stage_dependencies_resolved':True,'actual_full_pure_replay_completed':False,'actual_native_execution':False}
    if audit_only:
        (o/'source-input-dag-audit.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(json.dumps(receipt,sort_keys=True),flush=True);return
    c=o/'caches';logs=o/'logs';c.mkdir(mode=0o700);logs.mkdir(mode=0o700)
    env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(o),'TMPDIR':str(o),'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
    actual=[]
    for s in m['steps']:
        script=root/safe(s['script']);assert script.is_file()
        if s.get('created_directory'):assert not(c/safe(s['created_directory'])).exists()
        if s.get('precreate_directory'):(c/safe(s['precreate_directory'])).mkdir(mode=0o700)
        args=[]
        for a in s['arguments']:
            kind,key=a.split(':',1);args.append((root if kind=='source'else c)/safe(key))
        log=logs/(s['label']+'.log')
        with log.open('xb')as f:subprocess.run([sys.executable,'-B',str(script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=s['wall_seconds'],check=True)
        for x in s['expected_outputs']:
            key=x.removeprefix('cache:');r=expected[key];checked(c/safe(key),r);actual.append(r)
        print('EXACT PURE STAGE',s['label'],len(s['expected_outputs']),flush=True)
    assert {str(p.relative_to(c))for p in c.rglob('*')if p.is_file()}==set(expected)
    for k,r in expected.items():checked(c/safe(k),r)
    receipt.update(actual_full_pure_replay_completed=True,actual_generated_file_count=len(actual),actual_generated_exact=actual)
    out=o/'pure-cold-source-proof.json';out.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(h(out),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source_root',type=Path);a.add_argument('out',type=Path);m=a.add_mutually_exclusive_group(required=True);m.add_argument('--source-commit');m.add_argument('--ordinary-snapshot',action='store_true');a.add_argument('--permit',required=True);a.add_argument('--audit-only',action='store_true');q=a.parse_args();assert q.permit=='ROOT_COORDINATED_EUC_V65_V67_PURE_ORDINARY_SOURCE_REPLAY_ONLY';main(q.source_root.resolve(),q.out.resolve(),q.source_commit,q.ordinary_snapshot,q.audit_only)
