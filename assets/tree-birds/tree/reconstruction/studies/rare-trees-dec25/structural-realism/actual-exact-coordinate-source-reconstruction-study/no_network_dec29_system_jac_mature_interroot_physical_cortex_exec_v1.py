"""Distinct installed-system native author/reopen only for bounded fresh Jac early
source specimen. Historical portable and numerical probe guards unchanged."""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D/'native_dec29_jac_mature_interroot_physical_cortex_author_stock_v1.py'
M=D/'DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
I=D/'dec29-jac-fresh-mature-whole-specimen-source-v1'
O=D/'dec29-jac-mature-interroot-physical-cortex-native-v1'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1] in ('author','stock')
mode,ms,rs,permit=sys.argv[1:];assert permit=='ROOT_COORDINATED_DEC29_JAC_MATURE_INTERROOT_PHYSICAL_CORTEX_V1_'+mode.upper()+'_ONLY'
assert len(ms)==len(rs)==64 and all(c in '0123456789abcdef'for c in ms+rs)
assert O.is_dir()and not O.is_symlink()
assert sha(P)=='d7de2ef39d3085082497b706688a30736f3925da9b0c2f7f98f3554a37cf2322'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
assert sha(I/'fresh-jac-mature-whole-specimen-source-receipt.json')=='81814bce7866db251bb1cc20b0aaea7be93045339fca4a20190a5e7b1fc2805b'
assert sha(I/'fresh-jac-mature-whole-specimen-source.npz')=='3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9'
for pp,hh in ((D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c'),(D/'dec28-jac-fresh-mature-actual-grade-root-v1/fresh-jac-mature-actual-grade-root.npz','c4ee70e1485351318b3f80aa67d1a03117c287b663091495d3b70837cd703f7f'),(D/'dec28-jac-fresh-mature-leaf-instancing-partition-v1/fresh-jac-mature-leaf-instancing-partition.npz','a874f34cd3042a554a32a8ab43e2ff41285936fc6a774284be62001717cead92')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
program=Path('/usr/bin/blender');assert not program.is_symlink()and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']).resolve(strict=True);assert str(p)==r['resolved'] and p.is_file() and p.stat().st_size==r['bytes']and sha(p)==r['sha256']
master=O/'Provisional-Jac-Mature-Interroot-Physical-Cortex-v1.blend';ar=O/'fresh-native-author-receipt.json'
if mode=='author':assert ms==rs=='0'*64 and not any(O.iterdir())
else:assert master.is_file()and not master.is_symlink()and sha(master)==ms and ar.is_file()and sha(ar)==rs and not (O/'fresh-native-stock-receipt.json').exists()
base=D/'dec29-jac-fresh-mature-whole-specimen-native-v2';base_master=base/'Provisional-Jac-Mature-Whole-Specimen-v2.blend'
for pp,hh in ((base_master,'e93738fae54360444661bd5fcec6c34f516d26c6327c510b0d2af48831fe4c4b'),(base/'fresh-native-author-receipt.json','5114a5233daaa630c97ce6f9e1cf62735eccbe12ecc0ebcc4ae0461220fa877f'),(base/'fresh-native-stock-receipt.json','575c6b63a7c6be2712f0dfabfe23c9ec1dacaec80ba5c99b8e1aaa5f3db13b86'),(D/'dec29-jac-mature-measured-root-shoulder-v2/jac-mature-measured-root-shoulder.npz','8ddbc5109a3bc0d9a2437acc95f4d88688ee1056547bdd2feb4fa27b6609eabf'),(D/'dec29-jac-mature-measured-root-shoulder-contacts-v1/jac-mature-measured-root-shoulder-contact-receipt.json','0186254d2f2a4f1ae0fdeaeb591b8a3a76fe856b8071768f83598e6d38b33efb'),(D/'dec29-jac-mature-measured-root-bark-v1/jac-mature-measured-root-bark.npz','fa35a9b2ea271aba868f896578feed8183cc6f33b6a62d323a8e648af10a59fb')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base2=D/'dec29-jac-mature-measured-root-shoulder-native-v1';base2_master=base2/'Provisional-Jac-Mature-Measured-Root-Shoulder-v1.blend'
for pp,hh in ((base2_master,'afe4c102d7330bb7dafc615040aabbca078fde45fde5466c6a1288cf0cd835fe'),(base2/'fresh-native-author-receipt.json','704e7c7e48d54cb9aefa0fad03b9efa9bc5137ebac37a0cbb99964a0b6037a17'),(base2/'fresh-native-stock-receipt.json','b955847a4cff8aa5204f0e328105a266de418b48ce86b4e93127fa71dd58bc4a'),(D/'dec29-jac-mature-graded-patchy-herbaceous-habitat-v1/fresh-jac-mature-graded-patchy-habitat.npz','fd96930383de1987bca2768d699f359559914d6de6e6144757fd9bc1a7ee37db'),(D/'dec29-jac-mature-actual-habitat-mineral-field-v2/fresh-jac-mature-mineral-habitat-field.npz','2cdc74bc8330a6e894500764613cc6300d6f24e69d305b9b531ff6b426718c86')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base3=D/'dec29-jac-mature-graded-herbaceous-habitat-native-v1';base3_master=base3/'Provisional-Jac-Mature-Graded-Herbaceous-Habitat-v1.blend'
for pp,hh in ((base3_master,'1ce805d09cd67ba02907285a3bbd450c2d774ed2ec32c39376e48536b2e00a52'),(base3/'fresh-native-author-receipt.json','d49da5b641194bbfbcb37d3ac8ed4d8b2a9951f71fa57aa30587a14777f0ffcb'),(base3/'fresh-native-stock-receipt.json','64ba0a07a0c3e750710105db5b3273ff94a84de993b42015c6e3f3f809a63330'),(D/'dec29-jac-mature-measured-root-shoulder-v3/jac-mature-measured-root-shoulder.npz','9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533'),(D/'dec29-jac-mature-measured-root-shoulder-contacts-v3-unique-v1/jac-mature-measured-root-shoulder-contact-receipt.json','3756f02360117d9a317a2af34d5e0b453577012d1b80b0f6a40542c1fd18adee'),(D/'dec29-jac-mature-measured-root-bark-v3/jac-mature-measured-root-bark.npz','e5135c02e4091f1a696f4cce8458da9b0bec015c2740cba734461b0783a198cc')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base4=D/'dec29-jac-mature-measured-root-shoulder-habitat-native-v3';base4_master=base4/'Provisional-Jac-Mature-Measured-Root-Shoulder-Habitat-v3.blend'
for pp,hh in ((base4_master,'72bc042bc52a5d7d0e7a13a8789726a49a87d82785676a8794f069aaae5faee7'),(base4/'fresh-native-author-receipt.json','19a7182e35d3a07f369002fe491df891b950d2f7bfaa39b4e35ba910d1b84d9c'),(base4/'fresh-native-stock-receipt.json','6aede7be7edf4d47f1f3755b60c89270e17e986997f16b7aa441be3157e78f7d'),(D/'dec29-jac-actual-three-lower-living-collars-v1/actual-jac-three-lower-living-collars.npz','5727f0bf01cde0393203afe713a2f6833fcbc7fb280e048f339914d1da9f66d1'),(D/'dec29-jac-actual-three-lower-living-collars-contacts-v1/actual-jac-three-lower-living-collars-contact-receipt.json','35c35354464f1a184b82a3135b385ade9bad4acdffd96c49ed1aedff498f8ea4'),(D/'dec29-jac-actual-four-lower-living-collars-material-v1/actual-jac-four-lower-living-collars-material.npz','1504f3a06f8d9c8bcf9e80919ab316be9b1e8b9f959f6fe745b715ea91dcabee')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base5=D/'dec29-jac-mature-four-lower-living-collars-habitat-native-v1';base5_master=base5/'Provisional-Jac-Mature-Four-Lower-Living-Collars-Habitat-v1.blend'
for pp,hh in ((base5_master,'a54c77b4cbdbe4b0d1b916139f7681a91fef60d02fa5026b3abbb718acdb5806'),(base5/'fresh-native-author-receipt.json','a2464ab6be76922b0ec9a12abf72bef584bd665c8c384c7e73ae61df84620e36'),(base5/'fresh-native-stock-receipt.json','af1dec9d3872b9156d923109cac55ec889db59cb1a23986f86dbb1dfed659e84'),(D/'dec29-jac-moving-ray-root-four-qualified-collars-v1/jac-moving-ray-root-four-qualified-collars.npz','f1df90752c4971c4eb636d39dd53c3f814d14dfb16c24a38cf60a83b32ecbc55'),(D/'dec29-jac-moving-ray-root-collar-directional-bark-v1/jac-moving-ray-root-collar-directional-bark.npz','cc721667f0c19608adacf7a5368ddde20eb8b9ceafacd05348e3e6f4d5822b0a'),(D/'dec29-jac-actual-settled-leaf-rachis-habitat-litter-v1/jac-actual-settled-leaf-rachis-habitat-litter.npz','ae8c62c4043830f9f34e2b19a83f408c4b837b81900b9a4c4887c8b8d144ec36')):
 assert pp.is_file()and not pp.is_symlink()and sha(pp)==hh
base6=D/'dec29-jac-mature-moving-ray-root-directional-bark-litter-native-v2';base6_master=base6/'Provisional-Jac-Mature-Moving-Ray-Root-Directional-Bark-Litter-v2.blend'
for pp,hh in ((base6_master,'2b1f7b0a57c3fa2a1ab15b26bdd1ceb7456275462bb7ddd131095f5f0df6cce3'),(base6/'fresh-native-author-receipt.json','366779d6e821b3ce69716e55fb86bf9908f4cde3fe4fe13258e76e5043e1e004'),(base6/'fresh-native-stock-receipt.json','ed203c69b4e67e932a3443b03fc3a770052df78a530ae4a3c31c3912d67f61e8'),(D/'dec29-jac-interroot-physical-cortex-relief-v4/jac-interroot-physical-cortex-relief.npz','b8244da96edb7de05af4e3973e7a7f31156f9444676640bae40312b5ea6f33c9'),(D/'dec29-jac-physical-cortex-relief-v4-complete-scope-v1/jac-physical-cortex-relief-v4-complete-scope-receipt.json','5eb48884ec860504372c7c86ebc6d34dd26f959b740f1cb024ee7c61ce403d44')):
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
if mode=='author':args+=[str(base6_master)]
else:args+=[str(master)]
args+=['--python-exit-code','17','--python',str(P),'--',mode,str(O),ms,rs,permit]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1';os.execve(str(program),args,env)
