"""Root-only distinct current installed Ginkgo static specimen native execution.
Same established system identity and kernel no-network syscall deny list.
Actual source input pins, fresh output only, no native render or old master.
"""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
M=R/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
A=D/'author_ginkgo_dec29_actual_v7_0404_living_native_canonical.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1]in ('author','reopen')
mode=sys.argv[1];w=Path(sys.argv[2]);state=Path(sys.argv[3]);permit=sys.argv[4]
assert permit=='ROOT_COORDINATED_GINKGO_DEC29_ACTUAL_V7_0404_LIVING_NATIVE_CANONICAL_ONLY'
assert w.is_dir() and not w.is_symlink()
assert state==w/f'ginkgo-dec29-actual-v7-0404-living-native-canonical-{mode}' and state.is_dir() and not state.is_symlink()
prior_hold=w/'ginkgo-dec28-actual-native-larger-0345-retirement-author'
assert all(sha(prior_hold/n)==h for n,h in {'guard.json': 'e9a7ec0cae7ddcc399b2633ad5a906e1b8f4074b54be3b75f92740efc2ff36c5', 'native.log': '18df030b68255493d5e5b1e5abab85484926cf22b57e9a080cd4b9554bfac6dc'}.items()) and not (prior_hold/'receipt.json').exists() and not (prior_hold/'actual-autumn-gold-larger-0345.blend').exists()
cache=w/'ginkgo-dec28-v3-cache-cold';key=w/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Combined.f32le';bark=w/'ginkgo-dec29-actual-v7-0404-combined-bark-binding';oldkey=w/'Ginkgo-Dec28-Actual-Young236-Established-Leader-Dormant29-Corrected.f32le';oldbark=w/'ginkgo-dec28-young236-bark-fields-final-wider-leader-v2';projector=w/'ginkgo-dec28-young236-final-wider-leader-grain-projector-fields';custody=w/'Ginkgo-Dec28-Actual-Young236-Initial-Native-Custody.json';master=w/'ginkgo-dec29-actual-v7-0404-living-native-canonical-author'/'actual-autumn-gold-v7-0404-living-canonical.blend';receipt=state/'receipt.json'
assert not receipt.exists() and sha(A)=='81f77e4889a375c44b08f51d3ff0403c2f706ba3184d3dea17ae339600ea3076'
for p,h in (
 (cache/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'),(oldkey,'0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12'),(oldbark/'Ginkgo-Dec28-Actual-Young236-Bark-Silhouette-Source-Manifest.json','0f1614e9f707feff2dc90cb3e933fc3a09d8566ec4df6a91e13eeaf1cb844d0d'),
 (D/'Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder-Source-Candidate.json','ee3069a3fa070f136980c5de9ce1e952a9ea5ce605ddf080b02ecfcfb78c3370'),(D/'Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder-Local-Clearance.json','8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539'),(R/'ginkgo-tagged-shoot-anatomy-v1/Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json','f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3'),(R/'ginkgo-tagged-shoot-anatomy-v1/Ginkgo-Dec28-Actual-Young236-Targeted-Fan-Radial-Rest-Source-Candidate.json','39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72'),(D/'Ginkgo-Dec28-Actual-Young236-Original-Near-Meadow-Source.json','f21a3d1718446e7d577ee363ffa5a800ae0f069d5e64843393398df9b86ed497'),(D/'Ginkgo-Dec28-Actual-Young236-Original-Near-Meadow-Compact-Receipt.json','61aa16ac136ccea839b638ec50f44d7e8df183f21eb5c8d2fb68d55c08653f3b')):
 assert p.is_file() and not p.is_symlink() and sha(p)==h
for p,h in (
 (custody,'417252e3a3175e06ed8a8e5980297f19b8d55a693e831e557fac707a37b4fae3'),
 (w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend','4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068'),
 (D/'ginkgo_dec28_young236_initial_native_custody.py','b718d81e71b3c306181d38fefa5ea052d29595b71960a8c6f97d9bb5cfcc692d'),
 (D/'ginkgo_dec28_actual_primary_grain_projector_native_nodes.py','4606c8cb7938a790dea652b9f0b38ed95faf90871e322608b12fd42b56ad079e'),
 (projector/'Ginkgo-Dec28-Actual-Final-Wider-Leader-Grain-Projector-Field-Manifest.json','893bc6f16361a2950f91fe9b13dc1a66b68ff1ec8b6a402a33a0b17207834fec'),
 (D/'Ginkgo-Dec28-Actual-Young236-Primary-Subordinate-Taper-Source-Candidate.json','bca20ac3b003837eaf2fd92fe6ed6a86acbd72fa34a405cfe493a9968d3864cd'),
 (D/'Ginkgo-Dec28-Actual-Young236-Primary-Subordinate-Taper-Local-Clearance.json','8d6cf6dc44d1568209c3e73e6a7a5660ac9f4c52dfad264bd3033f47f267a501'),
 (D/'Ginkgo-Dec28-Actual-Young236-Primary-Taper-All27-Leaf-Clearance.json','635dbf8e22ed2e13966ecb97336c99311a812ded278700a7464adca7c7639533')):
 assert p.is_file() and not p.is_symlink() and sha(p)==h
for p,h in (
 (w/'ginkgo-dec28-young236-native-initial-draft-whole'/'draft.png','944f6c20c5c326e56f67b913e83de1c55142271c4c7cc640271ee0e58e92cbec'),
 (D/'author_ginkgo_dec28_actual_young236_native_static_specimen_v2.py','d9c417003c934e5c7535cf92263924bd78f14e9c398b9d99546735a3a50729fb'),
 (D/'no_network_ginkgo_dec28_young236_native_static_v2_exec.py','2d0dd3bcceb82a3ddee833a6262c24cb2f17820fd0c9731c054ed90a20b36636'),
 (D/'run_ginkgo_dec28_actual_young236_native_static_v2_guarded.py','82c1ea443c689d752ea448eb98155f0288be062807cb9cf3aec1f027b0ce9d2b'),
 (D/'Ginkgo-Dec28-Actual-Young236-Primary-Shoot-Extension-Fan-Development-Source-Candidate.json','d91bc31b191f9d6bcc70b747eec6c9b747f6e387ab1f668d2323306108938a2a'),
 (D/'Ginkgo-Dec28-Actual-Young236-Wider-Primary-Targeted-Four-Fan-Rest-Source-Candidate.json','c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d'),
 (D/'Ginkgo-Dec28-Actual-Young236-Established-Leader-Growth-Scale-Source-Candidate.json','b749f6e05d62d27a8d044f73f61bade22e53d053aa42c3736f7772d010de5a94'),
 (D/'Ginkgo-Dec28-Actual-Leader-Scale-Dormant29-Collar-Repair-Source.json','bbcf019fc6a6844cb6d1d28e5710ebfb5e3ab0333dc82b1314d94d013ac4a35b'),
 (D/'Ginkgo-Dec28-Actual-Young236-Final-Leader-Dormant29-Fan9-Source-Clearance.json','8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca')):
 assert p.is_file() and not p.is_symlink() and sha(p)==h
assert sha(key)=='dc29963dd040a7ecc4b43fdeea7f70ba4082c6ad552a16f784a401571b961636'
for rel,h in {'ginkgo-dec28-young236-native-v3-author/actual-autumn-gold-young236-v3.blend': 'ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3', 'ginkgo-dec28-young236-native-v3-author/guard.json': 'f8a046df67c0a2c905bb3f1c484a4130544d2a74d4abed95d11c9b1685d7cbd9', 'ginkgo-dec28-young236-native-v3-author/receipt.json': '3f4a95b99282fda39dfd5aa38c1e390d275e11d5b0fd453ece476dbe98a5cac5', 'ginkgo-dec28-young236-native-v3-reopen/guard.json': 'ab11bedd4f29e61e1fdf3475dc38366e97dd5998bb2526609c57216bb073f7e2', 'ginkgo-dec28-young236-native-v3-reopen/receipt.json': '000b0906f1e7c21586bbea675a7d82b9716501a14b2332b67148e3ce7a0e85a6', 'ginkgo-dec28-young236-native-v3-draft-whole/draft.png': '717a0687127201a2b7011a129cf5e54e028cb6352403053833ea0a1f1188d78f'}.items():
 p=w/rel;assert p.is_file() and not p.is_symlink() and sha(p)==h
for rel,h in {'compose_ginkgo_dec28_actual_0345_larger_native_source.py': '4690e941b5ffce0fb4b9d6ccc50656de3f2c37a406c31ccc5fb4dacdec01a14b', 'Ginkgo-Dec28-Actual-0345-Larger-Native-Source-Composition.json': '279de7185bea3748117a7a25cb40fc5c18e71809e1357ac0e43ad5bd7c414a70', 'Ginkgo-Dec28-Actual-0345-Larger-Bark-Metrics-Source-Manifest.json': '04b55bbc0713eb5f308e10786c381ce514c80c3f658a83790b5a80e0bb148007', 'Ginkgo-Dec28-Actual-0345-Original-Yard-Meadow-Source.json': 'a4dca2b01eac9bfc2b9e27bedd1afd54c7fab620433755a23cb8de39ef4a6944', 'Ginkgo-Dec28-Actual-0290-0345-Transported-Fan-Development-Source.json': 'a95677a981a1bdd94ecb6a585e9db1f008bc4ce0fc88e4c08c42b507ca583322', 'Ginkgo-Dec28-Actual-Fan59662-Growth-Bound-Foot-Source.json': '9a5d4645dd3bfc9dea4fc4392ceb1e53026ea4bd1c9d40959e437537f4ff96e2', 'Ginkgo-Dec28-Actual-Transported-Young-Collar-Contacts-Source.json': '6f53db89f38113fb4fd9e3108c40e2ac299edf9921ec772f6e577a173276ea14'}.items():
 p=D/rel;assert p.is_file() and not p.is_symlink() and sha(p)==h
for rel,h in {'compose_ginkgo_dec28_actual_0345_larger_retirement_native_source.py': 'c6ff86cefccf17a7755a7c82fe63b024925f4b45576084a11b01698b57dbfeca', 'Ginkgo-Dec28-Actual-0345-Larger-Retirement-Native-Source-Composition.json': '963fbdee4934af14005994cd2ab087176488142b2a761ca2b4da80af8645f234', 'Ginkgo-Dec28-Actual-Main-Cohort-Age-Retirement-Source.json': '3f7d1740869053cc329fed38a2fb27183c1c29ce7f0937804ae8483cb9691731', 'Ginkgo-Dec28-Actual-0345-Main-Retirement-Fullsize-Source-Clearance.json': '7ffd0e81c80ca681cc73532d97479dc090c2f76835e0d0e5638eedf7087de2ff', 'author_ginkgo_dec28_actual_0345_larger_native_specimen.py': 'caaebf8501f713b3361d8d31722fc31048b728e3f6aa01e385e3fb2013bccb2f'}.items():
 pp=D/rel;assert pp.is_file() and not pp.is_symlink() and sha(pp)==h
for rel,h in {'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-author/actual-autumn-gold-larger-0345.blend': '491c43fbc4cf64359802001da9c2e2727f1ad052c526bdb5f17a786dd223f65e', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-author/guard.json': '9f0fe1709a825912006afbb36904c21c60769ab0c72fbbde10fa4632ce9ab663', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-author/receipt.json': 'b80565551b8bce56b50a7c9328f6f8aeddafb14eb1c3598c7e0f9371b96d6113', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-reopen/guard.json': 'b70fdbfb23bf8ce6772b187cb3f36a3bfa9e904e22c221842d99b114c5291043', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-reopen/receipt.json': 'e7952796c38810986bfd5ddff483b9fea31c0df9fb279aa96d5be341a390837c', 'ginkgo-dec28-actual-native-larger-0345-retirement-draft-whole/draft.png': '9c9a11b91fca817b99adef7bcb307b1410ca664d52b2b2a409b4043d956ae228', 'ginkgo-dec28-actual-native-larger-0345-retirement-draft-whole/receipt.json': '76fdfd26ee3b5d71a74e0fcf778db9405cada88314703c3cd6f70980e3127663'}.items():
 pp=w/rel;assert pp.is_file() and not pp.is_symlink() and sha(pp)==h
for rel,h in {'compose_ginkgo_dec28_actual_v6_0345_native_subset_source.py': '9ae41e5f28ba6cdb4f7ff93183d364ef757fa19cf34f300e7e4f8fe606f774fb', 'Ginkgo-Dec28-Actual-V6-0345-Native-Subset-Source-Composition.json': '68ccf7503f983335919cf9e692d3eb991bf478588e3570c62f425e3f6b282f45', 'Ginkgo-Dec28-Actual-Leader-Material-Internode-Development-V6-Source.json': '35e71cc04ea478e27913da2a4ca58abd682d87c56bce42c4343c0615ff3fa6ac', 'Ginkgo-Dec28-Actual-V6-0345-Retirement-Fan-Source.json': '0f41f1fe54bdf6514a31f4c1c004e83868395b5df0cee3f5c0b61eec1f80c19e', 'Ginkgo-Dec28-Actual-V6-Axillary-Material-Availability-Source.json': '9fd57d5d231dfbc3da749d01410fe1e74b359f29f449ae0f66e542bd846ac6d8', 'Ginkgo-Dec28-Actual-V6-0345-Bark-Binding-Source.json': '06215a0aa37613c73f79549f1d214f57764fcc5aebb162d6927232f44b0b0ce5', 'Ginkgo-Dec28-Actual-V6-0345-Original-Yard-Meadow-Source.json': '852d6e6d5d285f4c355365d7c6f19e9cb9da50324e82547d4b572803ac1d76a2', 'Ginkgo-Dec28-Actual-V6-Nursery-Local-Material-Support.json': '60598f2a8cf5b1ab3b5a1f58e4eb28e33bb46719fae0b11996e3a5583166c712', 'Ginkgo-Dec28-Actual-V6-Nursery-Fan4-Radial-Material-Rest.json': '056193c3fbb2ca924dd787bea23363118720f37bb187dc27817bd882e3e7e0a2'}.items():
 pp=D/rel;assert pp.is_file() and not pp.is_symlink() and sha(pp)==h
for rel,h in {'compose_ginkgo_dec29_actual_v7_0404_living_native_source.py': '9b330fea9739a15c1a5121ec8255f7de65c47d72f11c5693b518319b294e0a75', 'Ginkgo-Dec29-Actual-V7-0404-Living-Native-Source-Composition.json': '4bbebbf321c5eafb55ea00ae8cf660e096d7fed79b561910067a4aebebde7b37', 'Ginkgo-Dec29-Actual-V7-0404-Combined-Crown-Source.json': '38c1606bb0bf8510784d7dae89f777581b8966112906387322a3f86bb0ede710', 'Ginkgo-Dec29-Actual-V7-0404-Combined-Bark-Binding-Source.json': 'ca514e9fdffd829d76dc2939b330d8f604ed36f1ca1384d963d7e82b7a702272', 'Ginkgo-Dec29-Actual-V7-0404-Combined-Yard-Meadow-Source.json': 'd22755a44e382f4383a7839aa0f26f56111ecd0b0079f3f912dc36c396ccc9f2', 'Ginkgo-Dec29-Actual-V7-Living-Terminal-Cap-Source.json': 'fc37f42193815487bc0d3dc2bc187af3c6c33c518bf8e42828dbf9e64995c7c8', 'Ginkgo-Dec29-Actual-V6-0404-Standalone-Native-Actors-Source.json': 'ca6adff6c5e344c87dd6f5a56c5aa76083c7e32b29b760fb901d126bc13b3eb1'}.items():
 pp=D/rel;assert pp.is_file() and not pp.is_symlink() and sha(pp)==h
for rel,h in {'ginkgo-dec28-actual-v6-0345-native-subset-author/actual-autumn-gold-v6-0345-subset.blend': 'cbf667b069ae7450a194c79ef4fdd2d2ba799bc6d5b1d5f22ea9ef4a43a1ec09', 'ginkgo-dec28-actual-v6-0345-native-subset-author/guard.json': '59c6a933470d3774f5b7d9644042f5d83e1bc280b0b458c667da7edaa2bf670a', 'ginkgo-dec28-actual-v6-0345-native-subset-author/receipt.json': 'ad3cd591e128ec8abcab304ce79e926a99cea3437ca6b09a39317e1b20b30f6c', 'ginkgo-dec28-actual-v6-0345-native-subset-reopen/guard.json': '26dbbd3091dcb875e0c708b0254f2db0fd8559510d18945b008c15a4a7a98cd2', 'ginkgo-dec28-actual-v6-0345-native-subset-reopen/receipt.json': '37ac5e770b34ea595a5cf876be1885a0e785d8f53a9f74a8cd6ad019fb32abc5', 'ginkgo-dec29-actual-v6-0345-native-subset-draft-whole/guard.json': 'fbe14474b56f1a5393bffa520f5555a341156252577b6e17738ab4cb09840128', 'ginkgo-dec29-actual-v6-0345-native-subset-draft-whole/receipt.json': '92bc108047dd8fad50fd8aee1a296c93ac75f14fde2cedee85dc3e97f55f961c', 'ginkgo-dec29-actual-v6-0345-native-subset-draft-whole/draft.png': '25a1f8db0555f43ec8585bff56d51332360893502167846ac361497c7ebcdca2'}.items():
 pp=w/rel;assert pp.is_file() and not pp.is_symlink() and sha(pp)==h
for rel,h in {'compose_ginkgo_dec29_actual_v7_0404_living_native_canonical_source.py': '537801f3f9f4964dba8f2303021c9d4fa00b7cc3ce6b61c19eb8a77738a49dfb', 'Ginkgo-Dec29-Actual-V7-0404-Living-Native-Canonical-Source-Composition.json': '124714e4adf2c5488b1a69f4f24b7ec3b0ad43801f6fa95a046a874b25e75f44', 'Ginkgo-Dec29-Actual-V7-0404-Living-Native-Canonical-Runtime-Comparison.json': '39b9193de1fe9fc928fb662117541ffcb1ba9f2f731de77073a2aa162a290120'}.items():
 pp=D/rel;assert pp.is_file() and not pp.is_symlink() and sha(pp)==h
held=w/'ginkgo-dec29-actual-v7-0404-living-native-author'
assert sha(held/'guard.json')=='19ac1731e2e74f656b26b6487ab0abd7e2d925b36892f234f90de4bb96b3b7d8' and sha(held/'native.log')=='0d5eae45c079b5300b81197fcceb9e1ddce332861956ae929912cfc1ed0e5f1a' and not (held/'receipt.json').exists() and not (held/'actual-autumn-gold-v7-0404-living.blend').exists()
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
program=Path('/usr/bin/blender');assert program.is_file() and not program.is_symlink() and sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True)
 assert str(resolved)==r['resolved'] and resolved.is_file() and resolved.stat().st_size==r['bytes'] and sha(resolved)==r['sha256']
tail=[]
if mode=='author':assert not master.exists()
else:
 p=master.with_name('receipt.json');j=json.loads(p.read_bytes())
 assert j['schema']=='anuxeve.ginkgo.dec29.actual_v7_0404.living_native_canonical_static_specimen' and j['mode']=='author' and j['master_sha256']==sha(master)
 tail=['--master-sha',j['master_sha256']]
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
# Preserve root-coordinated tighter native author/reopen caps.
limit=5*1024**3 if mode=='author' else 6*1024**3
filelim=80_000_000 if mode=='author' else 1_000_000
cpu=210 if mode=='author' else 135
resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))
resource.setrlimit(resource.RLIMIT_FSIZE,(filelim,filelim))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,512)
args=[str(program),'--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','17','--python',str(A),'--','--mode',mode,'--cache',str(cache),'--bark',str(bark),'--projector',str(projector),'--prior-custody',str(custody),'--prior-custody-sha','417252e3a3175e06ed8a8e5980297f19b8d55a693e831e557fac707a37b4fae3','--key',str(key),'--master',str(master),'--receipt',str(receipt),*tail]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1'
os.execve(str(program),args,env)
