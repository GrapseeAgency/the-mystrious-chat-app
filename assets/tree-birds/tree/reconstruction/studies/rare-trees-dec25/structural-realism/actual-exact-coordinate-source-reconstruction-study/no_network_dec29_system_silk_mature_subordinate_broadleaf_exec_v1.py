"""Distinct installed-system native author/reopen only for bounded Silk early
source specimen. Historical portable and numerical probe guards unchanged."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'native_dec29_silk_mature_subordinate_broadleaf_author_stock_v1.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
I=D/'dec28-silk-fresh-mature-graded-habitat-v4'
O=D/'dec29-silk-mature-subordinate-broadleaf-native-v1'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1] in ('author','stock')
mode,ms,rs,permit=sys.argv[1:];assert permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_SUBORDINATE_BROADLEAF_V1_'+mode.upper()+'_ONLY'
assert len(ms)==len(rs)==64 and all(c in '0123456789abcdef'for c in ms+rs)
assert O.is_dir()and not O.is_symlink()
assert sha(P)=='512b0f529c71766ffa6718a9973bef614db407fedf509af0b9c2520719ace224'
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
master=O/'Persian-Silk-Mature-Subordinate-Broadleaf-v1.blend';ar=O/'fresh-native-author-receipt.json'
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
for pp,hh in ((base4_master,'cb052d10a5215fb89ee272c7138df8c9285bd262697951a3eaa00c6b63fca09f'),(base4/'fresh-native-author-receipt.json','05e12d969ffc25e1cb0c48e93494ec59f3583f2b87ae14f87735a52061edafe0'),(base4/'fresh-native-stock-receipt.json','447b6a72ce7c7aa2bdd2a43e6f099490f7d651d8277fa64d81e795600e9ac6c7'),(D/'dec29-silk-mature-measured-root-shoulder-v3/silk-mature-measured-root-shoulder.npz','9b93a6db25ec4c7f6fa1b40cc4e8f490c0f337f16fd7ffee1d548db878b3a95a'),(D/'dec29-silk-mature-measured-root-shoulder-contacts-v3/silk-mature-measured-root-shoulder-contact-receipt.json','dd2cc3f3c8f11e506d47aabde1bceb93648972a63607651ac5f93924147dce18'),(D/'dec29-silk-mature-measured-root-bark-v3/silk-mature-measured-root-bark.npz','a54d82cbc85713560eea303f2518071d85adff94f955b7ad1b05c2c0c05a021a')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
for pp,hh in ((D/'dec29-silk-asymmetric-root-two-qualified-collars-v1/silk-asymmetric-root-two-qualified-collars.npz','c330250d7b414dfe1fc6d16d5deab538112c42a7e65fd2a26cc6e92a4e5c9a87'),(D/'dec29-silk-asymmetric-root-two-qualified-collars-v1/silk-asymmetric-root-two-qualified-collars-receipt.json','4c6195a36394916cba15e253734eb9407fa37ce9daa1ca7f3a2a7e0dbb21cf2d'),(D/'dec29-silk-asymmetric-root-two-qualified-collars-contacts-v1/silk-asymmetric-root-two-qualified-collars-contact-receipt.json','a6b00f6ec460a6ac72f801f714c89f46c9d708e9e8cae292cfd3be614c6de320')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base5=D/'dec29-silk-asymmetric-root-two-qualified-collars-native-v1';base5_master=base5/'Persian-Silk-Asymmetric-Root-Two-Qualified-Collars-v1.blend'
for pp,hh in ((base5_master,'ee7dea08da84cd79345ac56d5953e77dc042725d955c24e58a2041a7724ee7b0'),(base5/'fresh-native-author-receipt.json','da629084ca7796eb8c85bbb14963e7553cfeb2ae52bedbfbc534bcaecb45ebda'),(base5/'fresh-native-stock-receipt.json','10f3c367b4f4fda7820bebff550e5ccedd8c256f26d8c6f52040c253012a5bd6'),(D/'dec29-silk-mature-graded-patchy-herbaceous-habitat-v1/fresh-silk-mature-graded-patchy-habitat.npz','d14e3730d43abb7f987dd32c7678ce62bd3500cb85bc9b26eecf1ed820fbc7ae'),(D/'dec29-silk-actual-settled-leaf-rachis-habitat-litter-v1/silk-actual-settled-leaf-rachis-habitat-litter.npz','d2b1e04a6469cafd5a2f9b204eb0fcff8e968c2d31c20a2f5091d65688b2ecd8'),(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d'),(D/'dec29-silk-mature-actual-bipinnate-surface-material-v1/silk-mature-actual-bipinnate-surface-material.npz','bdd770b5c17c0e79eee166e2e3d493436398f23c5ddafe2aa8725cad4b33a90d')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base6=D/'dec29-silk-mature-ground-litter-differentiated-canopy-native-v1';base6_master=base6/'Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-v1.blend'
for pp,hh in ((base6_master,'99f24cbcb6a12a3a1cde3f8e7b6a3f89b184c456bffdc61a82e34b65f12ff762'),(base6/'fresh-native-author-receipt.json','f370c1e3436390bdccf7d590bfef6552b9351a3412b33a4b7c095397150ba738'),(base6/'fresh-native-stock-receipt.json','d8993f8921abcdbb73d8e9551dda743dd69c42ff36ee52c9005c757dc2c9cdbd'),(D/'dec29-silk-moving-ray-root-two-qualified-collars-v1/silk-moving-ray-root-two-qualified-collars.npz','50c3a6b946d6f8949c7c7cbf1fb81e6608b8f58f1fe1bfb3948b975ac3fac36e'),(D/'dec29-silk-moving-ray-root-collar-directional-bark-v2/silk-moving-ray-root-collar-directional-bark.npz','34ed4f3b548bd7d0b93e032d2cba7f8259150abcf78fd7e02503e4aac8201879')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base7=D/'dec29-silk-mature-moving-ray-physical-cortex-native-v1';base7_master=base7/'Persian-Silk-Mature-Moving-Ray-Physical-Cortex-v1.blend'
for pp,hh in ((base7_master,'a438d0557ecb81a67586053678cd8cabd3ca4532cae2f1c6e5ef8f9c1e03fec2'),(base7/'fresh-native-author-receipt.json','488a6d32751b0f79a069bbc2becaf6aa736a2d848a85816f7528a1012b1c586d'),(base7/'fresh-native-stock-receipt.json','edc9ecd892d7bfc42f184a83827bdb9446720d2a0d17e639a9bb4a8c0d13aafd')):
 assert pp.is_file() and not pp.is_symlink() and sha(pp)==hh
base8=D/'dec29-silk-mature-physical-cortex-crown-habitat-native-v1';base8_master=base8/'Persian-Silk-Mature-Physical-Cortex-Crown-Habitat-v1.blend'
for pp,hh in ((base8_master,'f6ecb5250c099293b02fe33b088a887e4f9a3bffc99af36fd3844bee4ffa7552'),(base8/'fresh-native-author-receipt.json','6dc928a7a27bfa8de148959a37f147bfda35731ecd96562e2d7859df1dbfea9b'),(D/'dec29-silk-mature-physical-cortex-crown-habitat-canonical-stock-v2/fresh-native-stock-receipt.json','cf5b3c96ea4300316f5df2f3fc83e8e17a41d15bdf1563449652393cdd2a5ddb'),(D/'dec29-silk-mature-physical-cortex-crown-habitat-canonical-stock-v2-state/native.log','40adbd19153569a58d7db04c0615446f412418e58edea4cf69e4811f05aad8ab'),(D/'dec29-silk-mature-physical-cortex-crown-habitat-native-v1-stock-state/native.log','0aadcf77784a7723ba903e7e57559d6993b621f4bfaf1d657fe55215e3637824')):
 assert pp.is_file() and not pp.is_symlink() and sha(pp)==hh
base9=D/'dec29-silk-mature-taper-cork-lenticels-native-v1';base9_master=base9/'Persian-Silk-Mature-Taper-Cork-Lenticels-v1.blend'
for pp,hh in ((base9_master,'80efe7ea1b5300dcb38bba5ee7959cf13a7390fadddd2cc91f3422f1b0156e71'),(base9/'fresh-native-author-receipt.json','0b3e2c4c6b7206518fee347896118f41ee7fb14b1565e2dae1f9e242264850c8'),(base9/'fresh-native-stock-receipt.json','7c5f09b7b13967643adb8b179d76c5a7aca5dd31630c5f39d80b7feecbc627c6')):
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
if mode=='author':args+=[str(base9_master)]
else:args+=[str(master)]
args+=['--python-exit-code','17','--python',str(P),'--',mode,str(O),ms,rs,permit]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
