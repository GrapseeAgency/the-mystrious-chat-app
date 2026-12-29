"""Distinct installed-system native author/reopen only for bounded Silk early
source specimen. Historical portable and numerical probe guards unchanged."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'native_dec29_silk_mature_two_living_collars_author_stock_v2.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
I=D/'dec28-silk-fresh-mature-graded-habitat-v4'
O=D/'dec29-silk-mature-two-living-collars-native-v2'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1] in ('author','stock')
mode,ms,rs,permit=sys.argv[1:];assert permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_TWO_LIVING_COLLARS_V2_'+mode.upper()+'_ONLY'
assert len(ms)==len(rs)==64 and all(c in '0123456789abcdef'for c in ms+rs)
assert O.is_dir()and not O.is_symlink()
assert sha(P)=='68d6d33f8aac7dd201b6f3affa4d8477b928da3a5aafee83f3b40207d62aee52'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
assert sha(I/'fresh-silk-mature-graded-habitat-receipt.json')=='976614db647d2b040871c18be106b06876fc06736985edcbe0eccf28fac29f82'
assert sha(I/'fresh-silk-mature-graded-habitat.npz')=='c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a'
prior=D/'dec28-silk-early-green-one-pair-native-v1'
for pp,hh in ((prior/'Persian-Silk-Early-Green-One-Pair-v1.blend','c8f119040a8399f93a3ec203f52ab83f1bb018cead594060e25e87915b1aae2f'),(prior/'early-source-specimen-author-receipt.json','652702e895ef565eddd01fab50291374cf377ec552d6362241785a638d3f29d2'),(prior/'early-source-specimen-stock-receipt.json','30c0cd3d04f7910b82a8a49c76605c3a64a7c9aa697edfe9798d4c8ea18e178d')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
prior2=D/'dec28-silk-f22-apex-five-juvenile-native-v1'
for pp,hh in ((prior2/'Persian-Silk-f22-Apex-Five-Juvenile-v1.blend','bea5bae6c31aecf913bb10a39cd15517eeb4f814cbc3c9713145c3defcd7235e'),(prior2/'fresh-native-author-receipt.json','204c572a7fed94545f7ec90f60a6f0ade0d0ab3f2ad729f2f60b17b8da22eb7b'),(prior2/'fresh-native-stock-receipt.json','a4b355b3841dfeb9ea531fbc12d0b07fee8a6e3f6ff3754fa2af6e042e2eb60b')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
program=Path('/usr/bin/blender');assert not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']).resolve(strict=True);assert str(p)==r['resolved'] and p.is_file() and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
master=O/'Persian-Silk-Mature-Two-Living-Collars-v2.blend';ar=O/'fresh-native-author-receipt.json'
if mode=='author':assert ms==rs=='0'*64 and not any(O.iterdir())
else:assert master.is_file()and not master.is_symlink()and sha(master)==ms and ar.is_file()and sha(ar)==rs and not (O/'fresh-native-stock-receipt.json').exists()
base=D/'dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1';base_master=base/'Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend'
for pp,hh in ((base_master,'7897b1c0008fb378da84233b3815766255df66486fd7f4f40b89e1ee374895a4'),(base/'fresh-native-author-receipt.json','c568f62de16d8b1ba7e121346f0a897b4c7a1bb9dbd81a9d9f8182592ac0284c'),(base/'fresh-native-stock-receipt.json','ec1aa24c823151dc85154fb62e0a75c23ad401d2a3e876f841b79e5ffa294add')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base2=D/'dec28-silk-fresh-mature-habitat-whole-native-v1';base2_master=base2/'Persian-Silk-Fresh-Mature-Habitat-Whole-v1.blend'
for pp,hh in ((base2_master,'5031570397c4e0fbbc3f9aa0225357730c2f95be3ebf9f53927695b1b3535438'),(base2/'fresh-native-author-receipt.json','575e1d9f99045e5bb54922dd2805b75deff358ef4229f59f43697478e536c608'),(base2/'fresh-native-stock-receipt.json','b333bce5b52204e89110a60f2bc228fed9e7a5503d95663e2007f26d0aa45d28'),(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9'),(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery-receipt.json','de5683211b4156cf32698885b359c1543f2f067244b3bb3d8814d073d56b2a33'),(D/'dec28-silk-fresh-mature-ground-material-field-v2/fresh-silk-mature-ground-material-field.npz','eebf7987a9355749fef524dd9a3760a22411fbaa17ef5cf1779b731a8a6dd449'),(D/'dec28-silk-fresh-mature-ground-material-field-v2/fresh-silk-mature-ground-material-field-receipt.json','07dc808573e94dca25debf5715d79354c0581fd32c947a13478903652913c602'),(D/'DEC28-SILK-MATURE-GROUND-SAFE-WHOLE-CAMERA-v2.json','65b24d935a5352935684b00f7e866fe5431864b46996e10286c4f66c4894b58d')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base3=D/'dec28-silk-fresh-mature-crown-soil-groundsafe-native-v1';base3_master=base3/'Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-v1.blend'
for pp,hh in ((base3_master,'ec99a3804e58d3cfb5f5e3aba600c820edcf57d3ed61ca1860925c31566fc589'),(base3/'fresh-native-author-receipt.json','87e462bc32edeaa26ac526abe97cff6d2c64f7fc598b74fd1d940e0f887827d1'),(base3/'fresh-native-stock-receipt.json','b3b392554db73b91c52a8bfab001f911c06323fc96a01300dd8c18583d77c199'),(D/'dec29-silk-mature-actual-bole-bark-field-v1/silk-mature-actual-bole-bark-field.npz','d3f2752e3172dedd9bb4c964df27bdb1c1f5733bca8209442f5dc22d6b0938e1'),(D/'dec29-silk-mature-actual-bole-bark-field-v1/silk-mature-actual-bole-bark-field-receipt.json','6e0e6f31a15f40cc801ba5ca0cd31d7c35312e5e120c3cd10c34dca1c8f8d664')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base4=D/'dec29-silk-mature-actual-bole-bark-native-v1';base4_master=base4/'Persian-Silk-Mature-Actual-Bole-Bark-v1.blend'
for pp,hh in ((base4_master,'cb052d10a5215fb89ee272c7138df8c9285bd262697951a3eaa00c6b63fca09f'),(base4/'fresh-native-author-receipt.json','05e12d969ffc25e1cb0c48e93494ec59f3583f2b87ae14f87735a52061edafe0'),(base4/'fresh-native-stock-receipt.json','447b6a72ce7c7aa2bdd2a43e6f099490f7d651d8277fa64d81e795600e9ac6c7'),(D/'dec29-silk-mature-measured-root-shoulder-v2/silk-mature-measured-root-shoulder.npz','e4f16f34a4d187c4840fd609bb0154cd6e6213ab10a75f03fbfb93202de615a8'),(D/'dec29-silk-mature-measured-root-shoulder-contacts-v1/silk-mature-measured-root-shoulder-contact-receipt.json','4b37f47a682a72f874c88726f99fc5dcf206328d68aed40a5df2027444fa0f57'),(D/'dec29-silk-mature-measured-root-bark-v2/silk-mature-measured-root-bark.npz','60491c740b004196f92a12cbbdf9e0659f7d1ca39891026b9783a155d7c39a16')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base5=D/'dec29-silk-mature-measured-root-shoulder-native-v1';base5_master=base5/'Persian-Silk-Mature-Measured-Root-Shoulder-v1.blend'
for pp,hh in ((base5_master,'ef5ec74e970a82508a919cbe970bef7f0c93a9c33f2d9732f9b06fe4988842c8'),(base5/'fresh-native-author-receipt.json','0c08bf81441d4ae6934e12b00d7faadb48a1b5073586dc37c67a4db0f3225bf0'),(base5/'fresh-native-stock-receipt.json','505aee91cb59f4e47499529947fde0c7c67e2287539c1c91c14febb915f5ae1f'),(D/'dec29-silk-actual-low-branch459-local-collar-v1/actual-silk-low-branch459-local-collar.npz','40d9a102a803f57d29252afcf41db418a3b5a1a27db7d65f36f97f6ce9c8b2bc'),(D/'dec29-silk-actual-low-branch459-local-collar-contacts-v1/actual-silk-low-branch459-local-collar-contact-receipt.json','274b4a48f600db2d4b5063691b5603f3e521a72829e116eae998c6d563aed51d'),(D/'dec29-silk-measured-root-two-living-collars-material-v1/silk-two-living-collars-material.npz','1da0058a9dfe2847213a6a11f87e1a6259c142655271cefa1eabd7e6fd1d3f14')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
libname=ctypes.util.find_library('seccomp')
if not libname:raise SystemExit('libseccomp missing: refuse current mathutils probe')
libc=ctypes.CDLL(None,use_errno=True)
if libc.prctl(38,1,0,0,0):raise SystemExit(f'PR_SET_NO_NEW_PRIVS failed: {ctypes.get_errno()}')
sec=ctypes.CDLL(libname,use_errno=True)
sec.seccomp_init.argtypes=(ctypes.c_uint32,)
sec.seccomp_init.restype=ctypes.c_void_p
sec.seccomp_syscall_resolve_name.argtypes=(ctypes.c_char_p,)
sec.seccomp_syscall_resolve_name.restype=ctypes.c_int
sec.seccomp_rule_add.argtypes=(ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint)
sec.seccomp_load.argtypes=(ctypes.c_void_p,)
sec.seccomp_release.argtypes=(ctypes.c_void_p,)
ctx=sec.seccomp_init(0x7fff0000)
if not ctx:raise SystemExit('Could not allocate seccomp filter')
for name in ('socket','socketpair','socketcall','connect','bind','listen','accept','accept4','recvfrom','recvmsg','recvmmsg','sendto','sendmsg','sendmmsg','io_uring_setup','io_uring_enter','io_uring_register','ptrace','bpf'):
 n=sec.seccomp_syscall_resolve_name(name.encode('ascii'))
 if n>=0 and sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n,0):raise SystemExit(f'Failed to block {name}; refusing system probe')
if sec.seccomp_load(ctx):raise SystemExit('Failed to load seccomp: refuse system probe')
sec.seccomp_release(ctx)
# Same old guard hard resource limits; no increased time/memory/file caps.
resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3))
resource.setrlimit(resource.RLIMIT_CPU,(280,300))
resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,512)
args=[str(program),'--background','--disable-autoexec','--threads','1']
if mode=='author':args+=[str(base5_master)]
else:args+=[str(master)]
args+=['--python-exit-code','17','--python',str(P),'--',mode,str(O),ms,rs,permit]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
