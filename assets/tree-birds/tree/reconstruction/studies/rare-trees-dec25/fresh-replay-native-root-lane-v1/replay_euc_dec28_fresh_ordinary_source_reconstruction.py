"""New independent pure source reconstruction after the cloud reset.
Original 144-input V65–V67 contract and gate remain untouched and held.
The new contract records the lost provenance drafts and verifies each of
142 surviving original bytes, the intact original stage DAG, and all 60
old generated-output byte expectations. No native Blender or publication.
Full execution is root-coordinated only; audit-only does not run stages.
"""
from pathlib import Path
import argparse,ctypes,ctypes.util,errno,fcntl,hashlib,json,os,platform,re,resource,shutil,signal,subprocess,sys,time
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np, scipy
ROOT=Path(__file__).resolve().parent.parent
D=ROOT/'fresh-replay-native-root-lane-v1'
NEW='d2b0bf2c060dc4113b2693cca2479a7bb389be8dd2f875461f6a46521b00a759'
OLD='6838882becded1ef0c408a0233766ce3a55b0f8de1dcea8a6c86ff24df2975da'
AUDIT='951b2b40db55e4df70b185f9ad1b3384aa52b76dc4bac4c02c49612b13d99dd1'
PERMIT='ROOT_COORDINATED_EUC_DEC28_FRESH_ORDINARY_SOURCE_RECONSTRUCTION_ONLY'
def h(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(n):
    p=Path(n);assert not p.is_absolute() and all(x not in ('','.','..') for x in p.parts);return p
def check(p,r):assert p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and h(p)==r['sha256'],str(p)
def read_contract():
    p=D/'euc_dec28_fresh_ordinary_source_reconstruction_contract.json';q=D/'euc_v65_v67_exact_ordinary_source_replay_contract.json';a=D/'euc-dec28-restored-ordinary-execution-dag-audit.json'
    assert h(p)==NEW and h(q)==OLD and h(a)==AUDIT
    m=json.loads(p.read_bytes());old=json.loads(q.read_bytes());audit=json.loads(a.read_bytes())
    assert m['original_exact_gate_passed'] is False and audit['original_exact_gate_passed'] is False
    assert m['original_contract_sha256']==OLD and m['recovery_read_only_audit_sha256']==AUDIT
    for k in ('steps','generated_exact_expected','required_python','required_numpy','required_scipy'):assert m[k]==old[k],k
    by={x['path']:x for x in old['inputs']};surv={x['path']:x for x in m['surviving_original_inputs']};missing={x['path']:x for x in m['missing_historical_provenance']}
    assert len(by)==144 and len(surv)==142 and len(missing)==2 and not set(surv).intersection(missing)
    assert by=={**surv,**missing}
    for k,r in surv.items():check(ROOT/safe(k),r)
    # Exact historical drafts remain a recorded absence. If independently
    # restored later, hand it back for a new custody review, not silent reuse.
    for k in missing:assert not (ROOT/safe(k)).exists()
    expected={x['stage']+'/'+x['filename']:x for x in m['generated_exact_expected']}
    made=set();files=set();labels=set()
    for s in m['steps']:
        label=s['label'];assert label not in labels;labels.add(label);assert s['script'] in surv
        out=[x.removeprefix('cache:') for x in s['expected_outputs']];assert len(set(out))==len(out) and all(x in expected and x not in files for x in out)
        create=s.get('created_directory');pre=s.get('precreate_directory')
        for d in (create,pre):
            if d is not None:assert d not in made and len(safe(d).parts)==1
        for a in s['arguments']:
            kind,k=a.split(':',1);safe(k)
            if kind=='source':assert k in surv
            else:
                assert kind=='cache'
                if k==create or k in out:continue
                assert k in made or k in files,(label,k)
        for d in (create,pre):
            if d is not None:made.add(d)
        assert all(x.split('/')[0] in made for x in out);files.update(out)
    assert len(labels)==33 and len(expected)==60 and files==set(expected) and made=={x.split('/')[0] for x in expected}
    return m,surv,expected
def memory_available():
    for l in Path('/proc/meminfo').read_text().splitlines():
        if l.startswith('MemAvailable:'):return int(l.split()[1])
    raise RuntimeError('no MemAvailable')
def write(p,q):
    with p.open('x') as f:json.dump(q,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def deny_network():
    # Child-only kernel filter, fails closed. No alternate network route.
    # This is a pure Python source process; not a substitute native launcher.
    name=ctypes.util.find_library('seccomp')
    if not name:raise RuntimeError('libseccomp unavailable')
    c=ctypes.CDLL(None,use_errno=True)
    if c.prctl(38,1,0,0,0):raise RuntimeError('PR_SET_NO_NEW_PRIVS failed')
    sc=ctypes.CDLL(name)
    sc.seccomp_init.argtypes=(ctypes.c_uint32,);sc.seccomp_init.restype=ctypes.c_void_p
    sc.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sc.seccomp_syscall_resolve_name.restype=ctypes.c_int
    sc.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
    sc.seccomp_load.argtypes=(ctypes.c_void_p,);sc.seccomp_release.argtypes=(ctypes.c_void_p,)
    ctx=sc.seccomp_init(0x7fff0000)
    if not ctx:raise RuntimeError('seccomp init failed')
    for n in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
        nr=sc.seccomp_syscall_resolve_name(n.encode())
        if nr>=0 and sc.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0):raise RuntimeError('network restriction failed '+n)
    if sc.seccomp_load(ctx):raise RuntimeError('seccomp load failed')
    sc.seccomp_release(ctx)
    os.nice(15);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2))
def stop(p):
    if p.poll() is None:
        os.killpg(p.pid,signal.SIGTERM)
        try:p.wait(timeout=5.)
        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
def run(o,audit_only,permit):
    m,inputs,expected=read_contract()
    assert permit==PERMIT and not o.exists() and not o.is_symlink()
    runtime={'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__}
    req={k:m['required_'+k] for k in runtime}
    receipt={'scope':'Fresh Dec28 reconstruction audit; no historical exact gate claim.',
             'contract_sha256':NEW,'original_contract_sha256':OLD,'read_only_audit_sha256':AUDIT,
             'historical_required_inputs':144,'surviving_exact_inputs':142,'missing_historical_provenance':m['missing_historical_provenance'],
             'historical_exact_gate_passed':False,'actual_named_stage_count':33,'actual_expected_generated_count':60,
             'actual_runtime':runtime,'required_runtime':req,'runtime_exact':runtime==req,'full_source_reconstruction_completed':False,
             'actual_native_execution':False,'native_eligible':False,'actual_completed_stages':[]}
    if audit_only:
        o.mkdir(mode=0o700);write(o/'fresh-audit-only.json',receipt);print(h(o/'fresh-audit-only.json'),flush=True);return
    assert runtime==req,'exact original runtime unavailable'
    assert memory_available()>=m['runtime_protection']['minimum_available_mem_kib'],'host preflight hold'
    assert o.parent.is_dir() and shutil.disk_usage(o.parent).free>max(2000000000,2*sum(r['bytes'] for r in expected.values())),'disk preflight hold'
    with open('/tmp/anuxeve-native.lock','a+') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise RuntimeError('shared native/source lane occupied')
        assert memory_available()>=m['runtime_protection']['minimum_available_mem_kib'],'host preflight hold after lock'
        o.mkdir(mode=0o700);c=o/'caches';c.mkdir(mode=0o700);logs=o/'logs';logs.mkdir(mode=0o700)
        env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(o),'TMPDIR':str(o),'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
        completed=[]
        try:
            for s in m['steps']:
                check(ROOT/safe(s['script']),inputs[s['script']])
                assert memory_available()>=m['runtime_protection']['watchdog_floor_kib'],'stage memory hold'
                if s.get('created_directory'):assert not (c/safe(s['created_directory'])).exists()
                if s.get('precreate_directory'):(c/safe(s['precreate_directory'])).mkdir(mode=0o700)
                args=[]
                for a in s['arguments']:
                    k,n=a.split(':',1)
                    if k=='source':check(ROOT/safe(n),inputs[n])
                    args.append((ROOT if k=='source' else c)/safe(n))
                with (logs/(s['label']+'.log')).open('xb') as f:
                    p=subprocess.Popen([sys.executable,'-B',str(ROOT/safe(s['script'])),*map(str,args)],stdout=f,stderr=subprocess.STDOUT,env=env,start_new_session=True,preexec_fn=deny_network)
                    start=time.monotonic()
                    try:
                        while p.poll() is None:
                            if time.monotonic()-start>s['wall_seconds']:raise RuntimeError('original stage wall timeout '+s['label'])
                            if memory_available()<m['runtime_protection']['watchdog_floor_kib']:raise RuntimeError('host memory watchdog '+s['label'])
                            time.sleep(1.)
                        if p.returncode:raise RuntimeError('stage failure '+s['label']+' '+str(p.returncode))
                    finally:stop(p)
                for a in s['expected_outputs']:
                    n=a.removeprefix('cache:');check(c/safe(n),expected[n])
                completed.append(s['label']);receipt['actual_completed_stages']=completed.copy()
                print('EXACT FRESH SOURCE STAGE',s['label'],len(s['expected_outputs']),flush=True)
            assert {str(p.relative_to(c)) for p in c.rglob('*') if p.is_file()}==set(expected)
            for n,r in expected.items():check(c/safe(n),r)
        except BaseException as err:
            receipt['held_reason']=str(err);write(o/'fresh-held-reconstruction.json',receipt);raise
        receipt.update(full_source_reconstruction_completed=True,actual_output_count=len(expected),actual_outputs_exact=list(expected.values()))
        write(o/'fresh-source-reconstruction-complete.json',receipt);print(h(o/'fresh-source-reconstruction-complete.json'),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--permit',required=True);p.add_argument('--audit-only',action='store_true');a=p.parse_args()
    run(a.output.resolve(),a.audit_only,a.permit)
