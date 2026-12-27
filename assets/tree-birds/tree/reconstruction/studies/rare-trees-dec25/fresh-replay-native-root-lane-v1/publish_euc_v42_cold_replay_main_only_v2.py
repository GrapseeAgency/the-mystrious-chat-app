"""Optional explicit GitHub Actions publication of newly authored native V42.
Never run locally on worker. Normal additive fast-forward only; no force,
no personal credentials, no alternate transfer. GitHub job token supplied by
the authorized checkout. Verify committed/remote readback bytes.
"""
import argparse,hashlib,json,os,re,shutil,subprocess
from pathlib import Path

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def invoke(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def main(repo,src,rare,publish,permit):
    assert permit=='ROOT_APPROVED_GITHUB_ACTIONS_EUC_V42_ADDITIVE_PUBLICATION'
    assert os.environ.get('GITHUB_ACTIONS')=='true'
    assert os.environ.get('GITHUB_REPOSITORY')=='GrapseeAgency/the-mystrious-chat-app'
    assert repo==Path(os.environ['GITHUB_WORKSPACE']).resolve()
    assert re.fullmatch('[0-9a-f]{40}',os.environ['SOURCE_COMMIT'])
    source_commit=os.environ['SOURCE_COMMIT'];assert invoke(repo,'rev-parse','HEAD')==source_commit
    assert invoke(repo,'status','--porcelain')==''
    remote=invoke(repo,'remote','get-url','origin');assert remote in ('https://github.com/GrapseeAgency/the-mystrious-chat-app','https://github.com/GrapseeAgency/the-mystrious-chat-app.git')
    pub=src/'native-cold-replay-publication-receipt.json';receipt=json.loads(pub.read_bytes())
    assert receipt['actual_checkout_commit']==source_commit and receipt['actual_source_contract_sha256']=='1d5b46ad1ec822479769927a353c76497ecad77e5e76ba86f8da5019e5418369'
    b=src/receipt['actual_native_master_filename'];assert b.name=='Rainbow-Eucalyptus-Fresh-V42.blend' and sha(b)==receipt['actual_native_master_sha256'] and b.stat().st_size==receipt['actual_native_master_bytes'] and b.stat().st_size<100_000_000
    assert sha(src/'cold-source-proof.json')==receipt['actual_cold_source_proof_sha256'] and sha(src/'actual-native-author.json')==receipt['actual_native_author_sha256']
    files=['Rainbow-Eucalyptus-Fresh-V42.blend','cold-source-proof.json','actual-native-author.json',pub.name]
    names=[x[0]for x in receipt['actual_independent_stock_receipt_rows']];assert names==['static-stock.json','date-43-stock.json','date-135-stock.json','date-261-stock.json','date-696-stock.json']
    for name,d in receipt['actual_independent_stock_receipt_rows']:
        assert sha(src/name)==d and json.loads((src/name).read_bytes())['actual_native_master_sha256']==sha(b);files.append(name)
    assert not Path(rare).is_absolute() and all(x not in ('.','..','')for x in Path(rare).parts)
    # Contract is exact from the immutable source commit; verify the same
    # original source bytes survive in whichever latest main is used.
    contract=repo/rare/'fresh-replay-native-root-lane-v1/euc_v42_cold_replay_contract.json'
    assert sha(contract)==receipt['actual_source_contract_sha256']
    pins=json.loads(contract.read_bytes())['inputs']
    rel_contract=str(contract.relative_to(repo))
    outrel=str(Path(rare)/'rainbow-eucalyptus'/('github-cold-native-v42-'+source_commit[:12]))
    paths=[outrel+'/'+n for n in files];hashes={p:sha(src/n) for p,n in zip(paths,files)}
    def latest_main():
        subprocess.run(['git','-C',str(repo),'fetch','--no-tags','--depth=256','origin','refs/heads/main:refs/remotes/origin/main'],check=True)
        tip=invoke(repo,'rev-parse','refs/remotes/origin/main')
        subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',source_commit,tip],check=True)
        assert hashlib.sha256(subprocess.check_output(['git','-C',str(repo),'show',f'{tip}:{rel_contract}'])).hexdigest()==receipt['actual_source_contract_sha256']
        for a in pins:
            rel=str(Path(rare)/a['path']);b=subprocess.check_output(['git','-C',str(repo),'show',f'{tip}:{rel}']);assert len(b)==a['bytes'] and hashlib.sha256(b).hexdigest()==a['sha256'],rel
        return tip
    def absent(tip):
        # Check remote Git tree, not a potentially hidden sparse local path.
        r=subprocess.run(['git','-C',str(repo),'cat-file','-e',f'{tip}:{outrel}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        assert r.returncode!=0,('Publication directory already exists; no overwrite',tip,outrel)
    def payload(tip):
        for rel,d in hashes.items():
            actual=hashlib.sha256(subprocess.check_output(['git','-C',str(repo),'show',f'{tip}:{rel}'])).hexdigest();assert actual==d,(rel,d,actual)
    def attach(tip):
        assert invoke(repo,'status','--porcelain')==''
        subprocess.run(['git','-C',str(repo),'switch','--detach',tip],check=True)
        assert invoke(repo,'rev-parse','HEAD')==tip and invoke(repo,'status','--porcelain')==''
    # Source replay may take 50 min while other workers publish ordinary
    # checkpoints. Start publication from latest remote main, if and only if
    # exact immutable source inputs still match. No force, no merge of unrelated
    # local content, no overwriting historical paths.
    tip=latest_main();absent(tip);attach(tip);out=repo/outrel;assert not out.exists();out.mkdir(parents=True)
    for name,rel in zip(files,paths):
        p=src/name;assert p.is_file() and not p.is_symlink();q=out/name
        shutil.copyfile(p,q);assert sha(q)==hashes[rel]
    subprocess.run(['git','-C',str(repo),'add','--',*paths],check=True)
    assert set(invoke(repo,'diff','--cached','--name-only').splitlines())==set(paths)
    for rel,d in hashes.items():assert hashlib.sha256(subprocess.check_output(['git','-C',str(repo),'show',f':{rel}'])).hexdigest()==d
    subprocess.run(['git','-C',str(repo),'-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com','commit','-m','Save newly rebuilt Rainbow Eucalyptus V42 native and stock receipts'],check=True)
    new=invoke(repo,'rev-parse','HEAD');assert invoke(repo,'rev-parse','HEAD^')==tip;payload(new)
    first=new
    for attempt in range(2):
        push=subprocess.run(['git','-C',str(repo),'push','--porcelain','origin','HEAD:refs/heads/main'],capture_output=True,text=True)
        text=push.stdout+'\n'+push.stderr
        print(text,flush=True)
        rt=latest_main()
        already=subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',new,rt]).returncode==0
        if already:
            payload(rt);remote_tip=rt;break
        # Only one bounded retry for ordinary non-fast-forward; if the
        # service reported a different error or a collision, hold with no
        # alternate push or transport. Never overwrite remote output.
        assert push.returncode!=0 and attempt==0 and re.search(r'\[rejected\].*(fetch first|non-fast-forward)',text,re.I),('Unverified publication',push.returncode)
        absent(rt);attach(rt)
        subprocess.run(['git','-C',str(repo),'-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com','cherry-pick',first],check=True)
        new=invoke(repo,'rev-parse','HEAD');assert invoke(repo,'rev-parse','HEAD^')==rt
        assert set(invoke(repo,'diff-tree','--no-commit-id','--name-only','-r',new).splitlines())==set(paths);payload(new)
    else:raise RuntimeError('Native publication held after bounded retries')
    result=dict(scope='Actual GitHub main byte-for-byte remote readback of fresh native and source/stock receipts',source_commit=source_commit,publication_commit=new,remote_readback_tip=remote_tip,readback_files=hashes)
    with publish.open('x')as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('repo',type=Path);a.add_argument('cold_output',type=Path);a.add_argument('rare_relative_path');a.add_argument('readback_receipt',type=Path);a.add_argument('--permit',required=True);q=a.parse_args();main(q.repo.resolve(),q.cold_output.resolve(),q.rare_relative_path,q.readback_receipt.resolve(),q.permit)
