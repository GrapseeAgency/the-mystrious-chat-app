"""Future root-assigned Jacaranda V3.1 pure support materializer guard.
Requires exact actual V3 clean source, actual structural archives and independent
stock key phase proof supplied by root. No Blender process or native output.
"""
from pathlib import Path
import ctypes,errno,hashlib,json,os,resource,sys
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==14
script,master,helper,arrays,pre,out,keys=map(Path,sys.argv[1:8])
M,A,P,N,I,K=sys.argv[8:14]
assert all(len(h)==64 and all(c in '0123456789abcdef'for c in h)for h in (M,A,P,N,I,K))
runtime=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
assert sha(runtime)=='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
assert script.name=='jacaranda_v31_growth_ownership_receipt_path_correction.py' and sha(script)=='44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638'
assert script.parent.resolve()==Path(__file__).resolve().parent
assert master.name=='cerrado-jacaranda-native-v3-living-junctions.blend'and master.parent.name=='v3-structural-clean-native-source'
assert sha(master)==M and sha(master.with_suffix('.author.json'))==A
proof=master.parent/'neutral-factory-ui-identity-proof.json'
assert sha(proof)==I and sha(keys)==K and keys.resolve().is_relative_to(master.parent.resolve())
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
assert sha(arrays)==N and sha(pre)==P and arrays.parent.resolve()==pre.parent.resolve()
a=json.loads(master.with_suffix('.author.json').read_text());i=json.loads(proof.read_text());p=json.loads(pre.read_text())
assert a['sha256']==M and a['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional'in a['status']
assert i['clean_master_sha256']==M and i['author_receipt_sha256']==A and i['actual_private_browser_path_count']==0
v=a['structural_living_junction_revision']
assert v['exact_prior_native_master_sha256']=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
assert v['exact_prior_native_author_sha256']=='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3'
assert v['exact_offline_full_stored_key_precompute_receipt_sha256']==P and v['exact_offline_corrected_array_archive_sha256']==N
assert v['existing_wood_axes_retained']==802 and v['existing_absolute_key_blocks_structurally_corrected']==31427 and v['existing_leaf_flower_and_fruit_actors_reseated']==9092
assert p['slug']=='cerrado-jacaranda-study' and p['array_archive_sha256']==N and p['array_archive_bytes']==arrays.stat().st_size
assert p['original_axes']==802 and p['original_stored_key_blocks']==31427 and len(p['axes'])==802
assert out.parent.resolve()==script.parent.resolve() and out.name=='jacaranda-v31-offline-emergence-attempt1'
assert not out.exists()and not out.is_symlink()and os.access(out.parent,os.W_OK)
libc=ctypes.CDLL(None,use_errno=True);sec=ctypes.CDLL('libseccomp.so.2')
if libc.prctl(38,1,0,0,0):raise SystemExit('PR_SET_NO_NEW_PRIVS failed')
sec.seccomp_init.argtypes=(ctypes.c_uint32,);sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,);sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
sec.seccomp_load.argtypes=(ctypes.c_void_p,);sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Offline kernel filter initialization failed')
for n in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 nr=sec.seccomp_syscall_resolve_name(n.encode('ascii'))
 if nr>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0):raise SystemExit('Offline kernel filter rule failed')
if sec.seccomp_load(ctx):raise SystemExit('Offline kernel filter load failed')
sec.seccomp_release(ctx)
aff=os.sched_getaffinity(0);assert aff;os.sched_setaffinity(0,{min(aff)})
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(130,145))
resource.setrlimit(resource.RLIMIT_FSIZE,(256*1024**2,256*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(128,128))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,128)
env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':str(script.parent),'TMPDIR':str(script.parent),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONNOUSERSITE':'1'}
os.execve(str(runtime),[str(runtime),'-B',str(script),'--materialize',str(master),str(helper),str(arrays),str(pre),M,A,P,N,I,str(out)],env)
