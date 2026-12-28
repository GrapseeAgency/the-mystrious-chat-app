"""Distinct root-coordinated installed Blender static specimen launcher.
No old portable guard bypass: exact current runtime identity, same no-network
syscalls, unchanged tighter original Sweetgum resource limits, one fixed script.
"""
import ctypes,ctypes.util,hashlib,json,errno,os,resource,sys
from pathlib import Path
D=Path(__file__).resolve().parent
M=D.parent/'structural-realism/actual-exact-coordinate-source-reconstruction-study/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json'
A=D/'author_sweetgum_dec28_actual_0345_larger_native_specimen_canonical.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5 and sys.argv[1] in ('author','reopen')
mode=sys.argv[1];base=Path(sys.argv[2]);key=Path(sys.argv[3]);state=Path(sys.argv[4]);w=base.parent
assert base.name=='sweetgum-dec28-cold-source' and base.is_dir() and not base.is_symlink()
anchor=w/'Sweetgum-Dec28-Actual-V4-Lower-Established-Leader-Material-Scale.f32le'
assert sha(anchor)=='f1b083e445dbf60ec65c7b9a740658471c257583311165ee2c9174e11942c54d'
assert key==w/'sweetgum-dec28-continuous-v6-correction-transport-to0460'/'Sweetgum-Dec28-Actual-Transport-Age-0p345.f32le'
assert sha(key)=='97146e8b2d8eb19a1b89e6a7d2bbedd933a0c46073de69162fd4eb57bdfa41a2'
assert state==w/f'sweetgum-dec28-native-static-0345-larger-canonical-{mode}' and state.is_dir() and not state.is_symlink()
master=w/'sweetgum-dec28-native-static-0345-larger-canonical-author'/'actual-sweetgum-larger-0345.blend'
receipt=state/'receipt.json';assert not receipt.exists()
assert sha(w/'sweetgum-dec28-native-static-0345-larger-author'/'guard.json')=='dde48e260098d2e7b1f90b4fb5e4d88c8034250d02a1444cb933593ca9018833'
assert sha(w/'sweetgum-dec28-native-static-0345-larger-author'/'native.log')=='8952b2ee4d65ebfa6531704dafa00987c56934ff65ae8d143543f9a6ba639a57'
assert not (w/'sweetgum-dec28-native-static-0345-larger-author'/'actual-sweetgum-larger-0345.blend').exists()
assert sha(A)=='3b6d3a1be68828557032f4f3e85c59b26bebe056bc2b69afff0fc5244fbcadfa'
assert sha(M)=='5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1'
program=Path('/usr/bin/blender')
assert program.is_file() and not program.is_symlink()
assert sha(program)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
for r in json.loads(M.read_bytes())['current_system_runtime']:
 p=Path(r['path']);resolved=p.resolve(strict=True)
 assert str(resolved)==r['resolved'] and resolved.is_file() and resolved.stat().st_size==r['bytes'] and sha(resolved)==r['sha256']
for name,h in (
 ('Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json','58321a4671f88b72bc05323754aa605960455180e8b9fc64ef9229505f2200b0'),
 ('Sweetgum-Dec28-Actual-Root-Recession-Local-Source-Clearance.json','47e08f73b99b7809b6991fbb5a77c0d87010a35d20334799de020e425b8bc153'),
 ('Sweetgum-Dec28-Actual-Established-Crown-Physical-Source-Clearance.json','6a848dcb606e6fb88baf3b703297f6069144a9a727982e0f93537e8d7d34207f'),
 ('Sweetgum-Dec28-Targeted-Actual-Radial-Rest-Source-Candidate.json','85ab5df83aa144f3a4add505dceb036b0a4ff847887e0d9ef9bb8f2ac64f81f9'),
 ('Sweetgum-Dec28-Remaining14-Actual-Radial-Rest-All28-Physical-Source-Candidate.json','44b72917714509027f0d87bea425b109d86295c2593b0664ad3c281b3e1b337c'),
 ('Sweetgum-Dec28-Residual50102-Actual-Petiole-Roll-Source-Candidate.json','6d4af0cc6a6e3d442d45f336c5c3ec1c9382dfa136d71f22328062ba7fd1611e'),
 ('Sweetgum-Dec28-Actual-Original-Yard-Near-Grass-Source-Restore.json','fe47237b530e2d392b2cbc5fef46cbbbcda4ff8aee50ae0f9d024716dc2c3544'),
 ('Sweetgum-Dec28-Actual-Original-Yard-Near-Grass-Compact-Receipt.json','a8f2e4280bd26a2e92833ae132936dad5ff1ad585a756445f75ffcd3317b175f')):
 p=D/name;assert p.is_file() and not p.is_symlink() and sha(p)==h
old=w/'sweetgum-dec28-native-static-0236-author'/'actual-sweetgum-juvenile.blend'
assert old.is_file() and not old.is_symlink() and sha(old)=='021b71f9af0a59c79d6e8bf662d3a7b55dd8af01c446396fd2cf1a666ad19ab3'
for name,h in (
 ('Sweetgum-Dec28-Actual-Distal-Axillary-Leaf-Source-Candidate.json','ceb2b73dee9f87ce04ffc04d07934250b81ce3a94d704df66f8a8c0d9bd8e889'),
 ('Sweetgum-Dec28-Actual-Distal-Petiole-Foot-Source-Candidate.json','7beeac1148b2d968fcea46dac49006f12f19465e185033f5dcf85f538613e30d'),
 ('Sweetgum-Dec28-Actual-Basal-Cambial-Root-Flare-Source-Candidate.json','b314375d6d9e143b84a121baca463148b338e448922d5aaf9c54fedfae9b1ea8'),
 ('Sweetgum-Dec28-Actual-Basal-Cambial-Flare-Local-Source-Clearance.json','8137054f3b0fdb819dd9faaba3871862f1472206b6f1f1f6fb0238ac9a3b3ea7'),
 ('Sweetgum-Dec28-Actual-Flare-Original-Meadow-XY-Clearance.json','83875cd0d4fe01d6fd05e5fe73ef23306937651a6e506d70e5480a027856733c')):
 p=D/name;assert p.is_file() and not p.is_symlink() and sha(p)==h
for rel,h in (
 ('sweetgum-dec28-native-static-0236-v2-author/actual-sweetgum-juvenile-v2.blend','51a3d3118d5a2cf91046b0137522ccab7e6f137009d7cb6ef8f438e775e3f730'),
 ('sweetgum-dec28-native-static-0236-v2-author/receipt.json','8aca62f886357102dc71c59ee63edeba7d551bb789cb7f3b6166e30d5927a6ae'),
 ('sweetgum-dec28-native-static-0236-v2-author/guard.json','71e19095691b93b4aeb24ea2d4acb595c480147a5743e7e08c9ccc7b3febbff6'),
 ('sweetgum-dec28-native-static-0236-v2-reopen/receipt.json','5d492fa113398917432babe5c9d2eabd8491edcf5b227b1467348ed209be34b8'),
 ('sweetgum-dec28-native-static-0236-v2-reopen/guard.json','ffeada448a0f848651882adceef5776f755351587620c7fc2060a6fce44dae32'),
 ('sweetgum-dec28-native-static-0236-v2-draft-whole/draft.png','fb1b42c0c1bcd7fcd716f5f0390789c5decba884b9dec1d6a2c1496d18c2ab19'),
 ('sweetgum-dec28-native-static-0236-v2-draft-root/draft.png','fb90d8f419baa001880307ee82c6173297c9786d2f375892ef3e8bcbb132cf0d')):
 p=w/rel;assert p.is_file() and not p.is_symlink() and sha(p)==h
for name,h in (
 ('Sweetgum-Dec28-Actual-Juvenile-Primary-Shoot-Extension-Source-Candidate.json','5b6d9baeb67b3bc70b765c7eedd1e8d143cbe261accbdce916d4a51d5d08fcaa'),
 ('Sweetgum-Dec28-Actual-Primary-Extension-Wood-Leaf-Source-Clearance.json','5f70b8c8ffe53527196b168f02981ed734f107aafefa580ffd9a672e3083b6c5')):
 p=D/name;assert p.is_file() and not p.is_symlink() and sha(p)==h
old3=w/'sweetgum-dec28-native-static-0236-v3-author'/'actual-sweetgum-juvenile-v3.blend'
assert old3.is_file() and not old3.is_symlink() and sha(old3)=='a8f11002bb9153684fe28527f6d9cee75e6c9f79acf6adf534eb12ae21f02e86'
for name,h in (
 ('Sweetgum-Dec28-Actual-Upper-Leader-Heteroblasty-Source-Clearance.json','b9cf94afd42ccb1647b15a8d48c5bbfb8871bf360d3164b7d43f1ddeeaf013d5'),
 ('Sweetgum-Dec28-Actual-Upper-Leader-Heteroblasty-Exact-Foot-Source-Clearance.json','5fec40d25d7d7ef88104c180e352d408346d8920078fb27dfd34af2511917290'),
 ('Sweetgum-Dec28-Actual-Upper-Leader-Heteroblasty-Three-Source-Clearance.json','42a1825c1204cf85608cc93e4c4719a94bd868786bbe38f292aab1f59b682198')):
 p=D/name;assert p.is_file() and not p.is_symlink() and sha(p)==h
for rel,h in (
 ('sweetgum-dec28-native-static-0236-v4-author/actual-sweetgum-juvenile-v4.blend','4d1aafb7a22b3bff357910f7d14902e894f6c4b2c594511b0038c4a66e60ef74'),
 ('sweetgum-dec28-native-static-0236-v4-author/receipt.json','b2a4c6ba6cb4fb82bed011a3b109ca0c3f6feaae9fe125dec7d2181fa589214d'),
 ('sweetgum-dec28-native-static-0236-v4-author/guard.json','c3b58c3862d8607a0f9ce3618ba957d6fc045f72a35b1daaa47cdaee7ecad33d'),
 ('sweetgum-dec28-native-static-0236-v4-reopen/receipt.json','60affbf06e80faa6a7154fdbf3f38d6e4b827fe60b8d3114149bee5f3c9a3ec4'),
 ('sweetgum-dec28-native-static-0236-v4-reopen/guard.json','3a48e0cf5509fd963c95e93684cab875cae8277003df9d814c89465dab3d40e0'),
 ('sweetgum-dec28-native-static-0236-v4-draft-whole/draft.png','6ce3abe204cbf517659efce4656b55ac2070f4503734b62aead71dfd94d7013f')):
 p=w/rel;assert p.is_file() and not p.is_symlink() and sha(p)==h
donordir=w/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3';barkdir=w/'sweetgum-dec28-actual-0345-larger-bark-metrics'
assert donordir.is_dir() and not donordir.is_symlink() and barkdir.is_dir() and not barkdir.is_symlink()
for p,h in (
 (D/'author_sweetgum_dec28_actual_age0236_static_specimen_v5.py','79fddeb7b0b67b0efa1918aefeefc0f56131a95c0a140559362faedefa772b93'),
 (D/'no_network_sweetgum_dec28_static_specimen_v5_exec.py','fb78065590bc73603e9dceb15c2aac97664fdfdaef499dfaa7e649ef2efa85b2'),
 (D/'run_sweetgum_dec28_age0236_native_specimen_v5_guarded.py','6b41ea41bf9904af02d377b00490893172b6d7f9623013b7ee886d8808320437'),
 (D/'sweetgum_dec28_actual_established_grain_projector_native_nodes.py','a4e6aa0fe6d5bffdf180e712bbdeecec3439ebb8ae25b13b52424e88a91b30fb'),
 (D/'Sweetgum-Dec28-Actual-V4-Lower-Established-Leader-And-All30-Source-Clearance.json','13a4e5bebd98a5d72f9c89cf93896772367faadd512aa59faa00ffa6388440c1'),
 (D/'Sweetgum-Dec28-Actual-V4-Lower-Leader-Collar-Explicit-Triangles-Source-Clearance.json','80961d4a7ffb0452cf0a384cf2cf02bee771b9ef0af5692deee11d83ea3eab38'),
 (D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9'),
 (D/'Sweetgum-Dec28-Actual-Complete-Established-Young-Refined-Donor-Source-Clearance.json','ff155aa9b480885c9d244cab41799327718c9b156a988b3593831621d915d2cd'),
 (D/'Sweetgum-Dec28-Actual-Complete-Established-Bark-Metrics-Source-v2-Manifest.json','29963d61829947f4aa688d47b20298b653ed8b16201f09a4e70c0ef15fff1fc3')):
 assert p.is_file() and not p.is_symlink() and sha(p)==h
for rel,h in {'compose_sweetgum_dec28_actual_0345_larger_native_source_canonical.py': '23cf653192deabf246584e38e123fc5c0740a7c800d140705ad44a48e0c8bd2a', 'Sweetgum-Dec28-Actual-0345-Larger-Native-Canonical-Source-Composition.json': '5c00c2041c4b2d27e7d804d553d7dcc07a0e054d871f829a52fd6c00771496f3', 'compose_sweetgum_dec28_actual_0345_larger_native_source.py': '9528ae22b7357fa605460553e9556ddeb7c43f85b9266fbea6be5b65e97d2279', 'Sweetgum-Dec28-Actual-0345-Larger-Native-Source-Composition.json': '14eb77fc98b123eb99214d574c9122ea752f562889b2ed288787ba286e554845', 'Sweetgum-Dec28-Actual-0345-Larger-Bark-Metrics-Source-Manifest.json': '452f2318af51ba1fbb21b1003d9d53b9b8414e68a5c327afaac706a3b1902732', 'Sweetgum-Dec28-Actual-0345-Original-Yard-Meadow-Source.json': '3ba087167c6e780b15f69d666c5cb3fa0022a7e579f2007a1e2e3a27a34a56e5', 'Sweetgum-Dec28-Actual-0345-Main-Retirement-Fullsize-Source-Clearance.json': '3537953bd2bd08b508a2ba7b78213f0491978c89c30060dc449a1100cb043c82', 'Sweetgum-Dec28-Actual-0345-New-Primary-Extension-Contacts-Source.json': '85bcc5139f42d2ba5ac9a396f2b4706f8cc3421330d851ab9191997ca85fa07e', 'screen_sweetgum_dec28_actual_complete_established_v4_v5_refined_donors.py': '6ac90c8b6f4a0f782612f3a294fb92189e8ad78d07927bd542466f9b37b71f0c'}.items():
 p=D/rel;assert p.is_file() and not p.is_symlink() and sha(p)==h
for rel,h in {'sweetgum-dec28-native-static-0236-v6-author/actual-sweetgum-juvenile-v6.blend': '758d979146c5b1d279756d2fe7e214ac7fcd8ed4807be5ceb912c265b1abdaec', 'sweetgum-dec28-native-static-0236-v6-author/guard.json': 'eed2688c16052c81b0dc48585d1b36252d7212b53444ed8c7be3a7079a50dded', 'sweetgum-dec28-native-static-0236-v6-author/receipt.json': 'c951cbb8a70a6d4ab91c0670bef904776a06192081b25701c3d80aed536495bb', 'sweetgum-dec28-native-static-0236-v6-reopen/guard.json': 'e825b5b0f33e25ee4aa1d9716be02f5353355d0e975fd55593cf3e555ce20a24', 'sweetgum-dec28-native-static-0236-v6-reopen/receipt.json': 'eb39b5706bf2148f312018c33f13106ff7053bb81dabe48e3e03f49543d21ffa', 'sweetgum-dec28-native-static-0236-v6-draft-whole/draft.png': '388d5714aadc50eb1914f3e7e4f2a574442ef3f67e0d80410bb9a03d4cb702ec'}.items():
 p=w/rel;assert p.is_file() and not p.is_symlink() and sha(p)==h
tail=[]
if mode=='author':assert not master.exists()
else:
 prev=master.with_name('receipt.json');j=json.loads(prev.read_bytes())
 assert j['schema']=='anuxeve.sweetgum.dec28.actual_age0345.native_larger_canonical_static_specimen' and j['mode']=='author' and j['master_sha256']==sha(master)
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
# Preserve the original Sweetgum tighter native author/reopen caps.
limit=5*1024**3 if mode=='author' else 6*1024**3
filelim=80_000_000 if mode=='author' else 1_000_000
cpu=210 if mode=='author' else 135
resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))
resource.setrlimit(resource.RLIMIT_FSIZE,(filelim,filelim))
resource.setrlimit(resource.RLIMIT_NOFILE,(512,512))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
os.closerange(3,512)
args=[str(program),'--background','--factory-startup','--disable-autoexec','--threads','2','--python-exit-code','17','--python',str(A),'--','--mode',mode,'--cold',str(base),'--anchor',str(anchor),'--key',str(key),'--donordir',str(donordir),'--barkdir',str(barkdir),'--master',str(master),'--receipt',str(receipt),*tail]
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG','LC_ALL','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','SDL_AUDIODRIVER','BLENDER_USER_CONFIG','XDG_CACHE_HOME'}}
env['PYTHONDONTWRITEBYTECODE']='1'
os.execve(str(program),args,env)
