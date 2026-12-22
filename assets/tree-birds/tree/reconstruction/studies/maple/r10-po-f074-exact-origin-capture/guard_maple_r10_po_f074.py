from pathlib import Path
import ctypes, errno, hashlib, json, os, resource, signal, subprocess, time

ROOT=Path(__file__).resolve().parent
import sys
assert len(sys.argv)==3 and sys.argv[1]=='--execute-once'
SOURCE=Path(sys.argv[2]).resolve(strict=True)
BIN=Path('/usr/bin/blender')
SCRIPT=ROOT/'capture_maple_r10_po_f074.py'
OUT=ROOT/'f074-R10-PO-Origin.meshzip'
LOG=ROOT/'f074-capture-phases.private.log'

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def readnum(p,label):
    for line in Path(p).read_text().splitlines():
        if line.startswith(label+':'): return int(line.split()[1])
    raise RuntimeError(f'missing {label}')
def child():
    resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,)*2)
    resource.setrlimit(resource.RLIMIT_FSIZE,(40*1024**2,)*2)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    lib=ctypes.CDLL('libseccomp.so.2')
    lib.seccomp_init.argtypes=[ctypes.c_uint32]
    lib.seccomp_init.restype=ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes=[ctypes.c_char_p]
    lib.seccomp_rule_add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint]
    lib.seccomp_load.argtypes=[ctypes.c_void_p]
    lib.seccomp_release.argtypes=[ctypes.c_void_p]
    ctx=lib.seccomp_init(0x7fff0000)
    if not ctx: raise RuntimeError('seccomp init failed')
    for call in (b'socket',b'socketpair',b'connect',b'accept',b'accept4',b'bind',b'listen',b'io_uring_setup'):
        num=lib.seccomp_syscall_resolve_name(call)
        if num<0 or lib.seccomp_rule_add(ctx,0x00050000|errno.EPERM,num,0)!=0:
            raise RuntimeError(f'network isolation failed {call}')
    if lib.seccomp_load(ctx)!=0: raise RuntimeError('seccomp load failed')
    lib.seccomp_release(ctx)

before=SOURCE.stat()
sha=digest(SOURCE)
assert sha=='6f0cb704f9a9e36c4ec14cfac36fa57bee022b578bcfd5ada8077f1d9c0304c3'
assert before.st_size==104018052
assert digest(BIN)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
assert digest(SCRIPT)=='5882ae0bb9df75ce73c3908eab22434b808334379b7b21868c657597b19d96d2'
assert not OUT.exists() and not OUT.with_suffix(OUT.suffix+'.partial').exists() and not LOG.exists()
available=readnum('/proc/meminfo','MemAvailable')
assert available>=8000000, f'start floor {available}'
env={'PATH':'/usr/bin:/bin','HOME':str(ROOT),'LANG':'C.UTF-8','TMPDIR':str(ROOT),
     'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','PYTHONNOUSERSITE':'1'}
started=time.monotonic(); peak=0; low=available; reason=''
try:
    with LOG.open('xb') as log:
        proc=subprocess.Popen([str(BIN),'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','2',
            '--python-exit-code','17','--python',str(SCRIPT),'--',str(SOURCE),'74',str(OUT)],
            env=env,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
            start_new_session=True,preexec_fn=child,close_fds=True)
        while proc.poll() is None:
            low=min(low,readnum('/proc/meminfo','MemAvailable'))
            try: peak=max(peak,readnum(f'/proc/{proc.pid}/status','VmHWM'))
            except (FileNotFoundError,ProcessLookupError,RuntimeError): pass
            if time.monotonic()-started>=120: reason='wall cap'
            elif peak>5600000: reason='RSS cap'
            elif low<1500000: reason='host memory floor'
            if reason:
                try: os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                break
            time.sleep(.12)
        rc=proc.wait()
finally:
    after=SOURCE.stat()
    assert (before.st_mode,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_mode,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
    assert digest(SOURCE)==sha
    print(f'wall_sec={time.monotonic()-started:.2f} peak_VmHWM_KiB={peak} min_host_KiB={low} stopped={reason}',flush=True)
result=LOG.read_text(errors='replace')
phases={'factory_verified','load_begin','load_end','frame_begin','frame_end','depsgraph_begin','depsgraph_end',
 'zip_open_begin','enumeration_and_stream_write_begin','enumeration_progress','enumeration_and_stream_write_end',
 'zip_metadata_begin','zip_close_end','zip_crc_begin','zip_crc_end','sealed'}
fields={'stage','phase','elapsed_s','rows','prototypes','expanded_bytes','actor_ndjson_bytes','packed_bytes'}
for line in result.splitlines():
    if line.startswith('PROFILE_CAPTURE_PHASE '):
        row=json.loads(line.partition(' ')[2])
        if row.get('stage')==74 and row.get('phase') in phases and row.keys()<=fields:
            if all(isinstance(value,(int,float)) for key,value in row.items() if key!='phase'):
                print('PROFILE_CAPTURE_PHASE',json.dumps(row,sort_keys=True),flush=True)
if OUT.is_file() and not reason and rc==0:
    print('PROFILE_CAPTURE_OUTPUT',OUT.stat().st_size,digest(OUT),flush=True)
assert not reason and rc==0 and OUT.is_file() and 'PROFILE_CAPTURE_STAGE 74 ' in result
assert OUT.stat().st_size<=16*1024**2, 'final pack over 16MiB, do not use'
