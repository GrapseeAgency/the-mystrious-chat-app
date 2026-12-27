"""Cold Eucalyptus V432 from ordinary checkout, no cached/local binary input.
Exact nine stage source outputs before native. Fresh official Blender author,
independent static and selected date stock; no save after author and no render.
Do not publish if any gate fails. Publishing is a separate explicit operation."""
import argparse,hashlib,json,os,platform,re,subprocess,sys,time
from pathlib import Path
import numpy as np,scipy
CONTRACT_SHA='8627c41b66e54dfabc7846f136f6494255bf8ff29e7444a18bda1864c394139d'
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
    p=r/'fresh-replay-native-root-lane-v1/euc_v432_cold_replay_contract.json';assert h(p)==CONTRACT_SHA and not p.is_symlink();m=json.loads(p.read_bytes())
    assert platform.python_version()==m['required_python'] and np.__version__==m['required_numpy'] and scipy.__version__==m['required_scipy'],('runtime mismatch',platform.python_version(),np.__version__,scipy.__version__)
    for a in m['inputs']:check(r/a['path'],a['bytes'],a['sha256'])
    o.mkdir(mode=0o700);logs=o/'logs';logs.mkdir(mode=0o700);c=o/'caches';c.mkdir(mode=0o700)
    E=r/'eucalyptus-github-reconstruction-r1';baseenv=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    # Contract captures exact generated artifacts including large intermediate
    # JSON/raw/F32 and full combined receipt absent as a local Git blob.
    steps=[('cache','replay_e5_geometry.py',[]),('chart','positive_root_chart_from_replayed_e5_v4_timed.py',['cache']),('late','late_unsupported_bole_valleys_v2.py',['cache','chart']),('peel','physical_peel_on_replayed_e5.py',['cache']),('combined','verify_combined_mature_roll_root_source.py',['cache','late','peel']),('fields','derive_metric_age_specific_bark_strata.py',['cache']),('clearance','close_inherited_paper_skin_clearance.py',['cache','late','peel']),('additional-peels','derive_lower_bole_additive_weathered_peels_v43.py',['cache','late']),('independent-peel-age-layer','verify_v43_new_peel_age_and_cross_layer_source.py',['cache','late','peel','clearance','additional-peels'])]
    got=[]
    for label,script,deps in steps:
        stage=c/label;run([sys.executable,'-B',E/script,*[c/x for x in deps],stage],logs/(label+'.log'),1200 if label in ('additional-peels','independent-peel-age-layer') else 600,baseenv)
        expected=[a for a in m['generated_exact_expected']if a['stage']==label];assert set(x.name for x in stage.iterdir())==set(a['filename']for a in expected)
        for a in expected:check(stage/a['filename'],a['bytes'],a['sha256']);got.append(a)
        print(f'EXACT COLD SOURCE {label} {len(expected)} files',flush=True)
    assert len(got)==19;proof=dict(scope='Actual ordinary checkout cold source reconstruction; no copied cache or native binary',actual_checkout_commit=actual,actual_source_contract_sha256=CONTRACT_SHA,actual_exact_input_count=len(m['inputs']),actual_generated_file_count=len(got),actual_total_generated_bytes=sum(x['bytes']for x in got),actual_generated_exact=got)
    (o/'cold-source-proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    if pure_only:return
    assert RUNTIME.is_file() and not RUNTIME.is_symlink() and h(RUNTIME)=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
    # Same existing pinned kernel network-denial runner checks official
    # runtime and all OIDN library digests before Blender receives control.
    runner=r/'no_network_official_blender_432_exec.py';tmp=o/'native-environment';tmp.mkdir(mode=0o700)
    for d in ('home','tmp','config','cache'):(tmp/d).mkdir(mode=0o700)
    en={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(tmp/'home'),'TMPDIR':str(tmp/'tmp'),'BLENDER_USER_CONFIG':str(tmp/'config'),'XDG_CACHE_HOME':str(tmp/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
    common=['/usr/bin/flock','-n','/tmp/anuxeve-native.lock','/usr/bin/timeout','--kill-after=9s'];native=[sys.executable,str(runner),str(RUNTIME),'--disable-autoexec','--factory-startup']
    def native_run(name,seconds,args):
        assert os.statvfs(o).f_bavail*os.statvfs(o).f_frsize>2_000_000_000
        avail=int(next(z.split()[1]for z in Path('/proc/meminfo').read_text().splitlines()if z.startswith('MemAvailable:')));assert avail>=4_900_000
        log=logs/(name+'.log');run([*common,f'{seconds}s',*native,*args],log,seconds+30,en)
        s=log.read_text(errors='replace');assert not re.search(r'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent',s);return s
    mfile=o/'Rainbow-Eucalyptus-Fresh-V432.blend';native_args=[c/x for x in ['cache','chart','late','peel','combined','fields','clearance','independent-peel-age-layer']]
    log=native_run('author',240,['--background','--threads','2','--python-exit-code','17','-P',E/'native_rebuild_from_exact_replay_source_v432.py','--',mfile,*native_args,'--permit','ROOT_COORDINATED_FRESH_E5_REPLAY_SOURCE_ONLY_AUTHOR'])
    assert mfile.is_file() and mfile.stat().st_size<100_000_000 and mfile.stat().st_size>1_000_000
    nh=h(mfile);authors=[json.loads(s)for s in log.splitlines()if s.startswith('{') and '"actual_native_author_file_sha256"' in s];assert len(authors)==1 and authors[0]['actual_native_author_file_sha256']==nh and authors[0]['actual_native_author_bytes']==mfile.stat().st_size
    author=o/'actual-native-author.json';author.write_text(json.dumps(authors[0],sort_keys=True,indent=2)+'\n')
    native_stock_receipts=[]
    for mode,frame in [('static',None),('date',43),('date',135),('date',261),('date',423),('date',593),('date',696)]:
        name=mode+(f'-{frame}'if frame is not None else'');p=o/(name+'-stock.json')
        args=['--background',mfile,'--threads','2','--python-exit-code','17','-P',E/'verify_fresh_replayed_native_source_v43.py','--',mfile,nh,*[c/x for x in ['cache','chart','late','peel','fields','clearance','independent-peel-age-layer']],mode,p]
        if frame is not None:args.extend(('--frame',str(frame)))
        args.extend(('--permit','ROOT_COORDINATED_FRESH_REPLAY_INDEPENDENT_STOCK_ONLY'))
        native_run('stock-'+name,120,args);q=json.loads(p.read_bytes());assert q['actual_native_master_sha256']==nh and h(mfile)==nh
        if mode=='static':
            assert q['actual_wood_source_topology_and_26_hooks_exact'] and len(q['actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact'])==48 and len(q['actual_additional_source_native_rows'])==14
        else:assert q['actual_frame']==frame and q['actual_all_22913_evaluated_bole_vertices_max_error_m']<.0005 and q['actual_64_outer_root_tip_max_above_terrain_m']<.006 and q['actual_visible_evaluated_new_sheet_max_error_m']<.0005
        native_stock_receipts.append((p.name,h(p)))
    receipt=dict(scope='Fresh GitHub runner native source reconstruction; actual ordinary source exact cache byte replay, native author and independent selected date stock. NEW native SHA; no old local native binary identity, no optical/full lifecycle acceptance.',actual_checkout_commit=actual,actual_cold_source_proof_sha256=h(o/'cold-source-proof.json'),actual_source_contract_sha256=CONTRACT_SHA,actual_native_master_filename=mfile.name,actual_native_master_sha256=nh,actual_native_master_bytes=mfile.stat().st_size,actual_native_author_sha256=h(author),actual_independent_stock_receipt_rows=native_stock_receipts)
    (o/'native-cold-replay-publication-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source_root',type=Path);a.add_argument('out',type=Path);a.add_argument('source_commit');a.add_argument('--permit',required=True);a.add_argument('--pure-only',action='store_true');q=a.parse_args();assert q.permit=='ROOT_COORDINATED_EUC_V432_GITHUB_COLD_REPLAY_ONLY';main(q.source_root.resolve(),q.out.resolve(),q.source_commit,q.pure_only)
