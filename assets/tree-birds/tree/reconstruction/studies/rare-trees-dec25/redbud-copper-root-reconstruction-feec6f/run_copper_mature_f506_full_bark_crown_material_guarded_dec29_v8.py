#!/usr/bin/python3
"""One-shot root-coordinated mature f506 full original bark and crown source-only extraction. Same existing
Ginkgo source shared lane 4GiB AS, one CPU, 240s CPU/wall, 80MiB file cap,
2368MiB sampled RSS, 8/6GiB host start/stop floors, 400MiB disk reserve.
Distinct new state per species. No native launch, no network.
"""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;A=D/'copper_mature_f506_full_bark_crown_material_source_dec29_v8.py';C=D/'offline_copper_mature_f506_full_bark_crown_child_dec29_v8.py';P=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json'
AH='7ca24ed739e88a27b9647e397edd6517a74837f820769b06968885eb3de666dc';CH='70bfea68ca80e5c51b1f3f069a8b757419d7ed2db40f9d5f7e63b5c28e196a49';PH='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3';AS=4*1024**3;CPU=240;FS=80*1024**2
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def exact(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source pin '+str(p))
def pins(species):
 for p,h in [(A,AH),(C,CH),(P,PH)]:exact(p,h)
 exact(D/'cercis_fagus_mature_paired_lamina_source_bank_dec29_v1.py','a81697e7f53cf20e4c0a94d6048b1ae90f4b67d659273ed06e8fcfc0bb1acd1a')
 exact(D/'cercis_fagus_mature_original_lamina_paired_source_dec29_v2.py','e7555180ab63892eedbba3ecf2a30c2a7638a632da79968e16f42f59124218b9')
 exact(D/'REDBUD-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','2746ffca33798db9c91173dd88e33dac1568c19b17b0bb2390cf309bf6de6acb')
 exact(D/'REDBUD-ACTUAL-MATURE-PAIRED-LAMINA-ORIGINAL-PETIOLE-CONTACT-V2-DEC29.json','9a58af3965d127c38711e1c1aa3f2896e598f26685d01a96bd6a42ce605fd1c3')
 exact(D/'COPPER-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','fa7f0d01478f327ac225ebdf41d089b30981ddbe34ab37af7faae09300fcaa46')
 exact(D/'COPPER-ACTUAL-MATURE-PAIRED-LAMINA-ORIGINAL-PETIOLE-CONTACT-V2-DEC29.json','d2a2ba3d4dce5e3bcacc2fac970c83eabd4cf0d544b0cb98500ab003f980071a')
 exact(D/'COPPER-ACTUAL-STEM-ARM00-DEVELOPMENTAL-ROOT-V3-DEC29.json','0b1f2d581a664de02d813ddb6331b265586c5bc0eae2a1e7f1347b8947c73341')
 exact(D/'cercis_fagus_actual_mature_bark_seam_radius_transfer_dec29_v1.py','267efb8e86b62eb7139210934476abc45458ea0f19b5d9bd086c96719b464a7f')
 exact(D/'cercis_fagus_actual_bark_physical_section_material_dec29_v1.py','60fddfa6ca4f8e3a8e32093064f6d934b5bd78e4232a694b0636da8ea93f6fcc')
 exact(D/'COPPER-ACTUAL-MATURE-BARK-SEAM-RADIUS-TRANSFER-V1-DEC29.json','77ade35bc64ecbeff4e688c08d17100f9cc20f5b60f9f0b7a0506fccce0306f5')
 exact(D/'COPPER-ACTUAL-MATURE-FIVE-AXIS-ORGANIC-COMPOUND-V1-FAN0-DEC29.json','a219218034f5c00676f61fa978444337ee06071df3a589cb05cf2a581975eaec')
 exact(D/'COPPER-ACTUAL-MATURE-FIVE-AXIS-ORGANIC-COMPOUND-V1-FAN1-DEC29.json','e31563defc698fbfd6ce4f2560254898ef603b2a77e00679a5a81d05c886ada8')
 exact(D/'copper_actual_mature_five_axis_organic_compound_dec29_v1.py','a61f4a2036bdd86876562c2d8e6dc60ad800de8ba6c0f98d5df18b0a84b5f005')
 exact(D/'COPPER-ACTUAL-MATURE-ORGANIC-LOCAL-ACTOR-SUPPORT-V1-FAN0-DEC29.json','0601ad83289aef9844da6b0b6ab5a6e4a79677bb16fc734423527195781abc57')
 exact(D/'COPPER-ACTUAL-MATURE-ORGANIC-LOCAL-ACTOR-SUPPORT-V1-FAN1-DEC29.json','4dddbdcb52935420113d2f02c69180d7f6bc204a163a34438eb41b14bd7686ca')
 exact(D/'copper_actual_mature_organic_annual_support_guard_dec29_v1.py','7a606e6efd6496c6c9b2077fce88bfb983942c7c6cc2e9fa1e7847a25c9b192e')
 q=json.loads(P.read_text())[species]
 for rel,h in q.items():
  p=D.parent/rel;need(p.resolve().is_relative_to(D.parent),'source pin relative containment');exact(p,h)
 return len(q)
def available():return int(next(r.split()[1] for r in Path('/proc/meminfo').read_text().splitlines() if r.startswith('MemAvailable:')))
def rss(pid):
 try:return int(next(r.split()[1] for r in Path('/proc/'+str(pid)+'/status').read_text().splitlines() if r.startswith('VmRSS:')))
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize,'isolated parent guard')
 p=argparse.ArgumentParser();p.add_argument('species',choices=('copper-beech',));p.add_argument('operation',choices=('plan','run'));p.add_argument('workspace',type=Path);p.add_argument('--permit');a=p.parse_args()
 w=a.workspace.resolve(strict=True);exact(w/'copper-beech-dec29-actual-later-local-branch-organs-schema-v2'/'receipt.npz','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5');exact(D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json','2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932');need(w.is_dir() and not a.workspace.is_symlink(),'explicit existing workspace')
 o=w/(a.species+'-dec29-f506-mature-full-bark-crown-material-physical-section-organic-five-axis-v8');n=pins(a.species)
 raw=w/(a.species+'-dec29-f506-mature-full-original-source-v1');top=D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json';proof=D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json'
 exact(top,'2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932');exact(proof,'2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932')
 # Pin exact dependency implementing conservative candidate selection.
 exact(D/'redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2.py','f729f373b2ce0c31e371d4f49239d0e36e434657c84dffa0a4b1bfc5b11482a3')
 def raw_pin():
  g=json.loads((raw/'guard.json').read_text());need(g['result']=='success' and g['sourceExtractorSHA256']=='0a0a0c42e0da7edd76566169eac9e89be1ba9ffbe134053f9e300669a6416c52' and g['offlineChildSHA256']=='63e25c14f0835853ace9b90cfcb572d5776be8ff832d9e39fb41cdde803b92e1','actual mature original full source guard')
  exact(raw/'receipt.json',g['actualSourceReceiptSHA256']);exact(raw/'receipt.npz',g['actualSourceBundleSHA256']);return g
 geom=w/(a.species+'-dec29-f506-mature-full-organic-five-axis-compound-geometry-v7')
 def geom_pin():
  g=json.loads((geom/'guard.json').read_text());need(g['result']=='success' and g['sourceExtractorSHA256']=='8ca6d95253790716bbab578f504b44aa20e567fec8c17a79afa3129e1d1f28f3' and g['offlineChildSHA256']=='c6e318e7bf64a64cf83062b6d62d1fc5f787d79a9f2b9fa2a2cb356a605e8a38','actual full source compound strict pass');exact(geom/'receipt.json',g['actualSourceReceiptSHA256']);exact(geom/'receipt.npz',g['actualSourceBundleSHA256']);return g
 if a.operation=='run':raw_pin();geom_pin()

 if a.operation=='plan':
  need(a.permit is None,'plan does not accept execution permission')
  print(json.dumps({'species':a.species,'exactSourcePins':n,'newOutput':str(o),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'noNative':True,'runNotStarted':True},sort_keys=True));return 0
 need(a.permit=='ROOT_COORDINATED_COPPER_MATURE_F506_FULL_STEM_UPSTREAM_TRIPLE_DISTAL_PAIRED_LAMINA_BARK_CROWN_PHYSICAL_SECTION_ORGANIC_FIVE_AXIS_GUARDED_SOURCE_ONLY' and not o.exists() and not o.is_symlink(),'root-coordinated one fresh isolated source result')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'same shared host/disk reserve');
  need(pins(a.species)==n,'source pins after exclusive lane');need(not o.exists(),'new state required')
  o.mkdir(mode=0o700);(o/'home').mkdir(mode=0o700);(o/'tmp').mkdir(mode=0o700)
  cpu=min(os.sched_getaffinity(0));env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(o/'home'),'TMPDIR':str(o/'tmp'),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  receipt=o/'receipt.json';bundle=o/'receipt.npz';log=o/'source.log'
  cmd=['/usr/bin/taskset','-c',str(cpu),'/usr/bin/prlimit',f'--as={AS}:{AS}',f'--cpu={CPU}:{CPU}',f'--fsize={FS}:{FS}','--core=0:0','--','/usr/bin/python3','-I','-B',str(C),str(raw),str(geom),str(receipt),str(A)]
  start=time.monotonic();peak=0;held=None
  with log.open('xb') as f:
   pr=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=o,env=env,close_fds=True,start_new_session=True)
   while pr.poll() is None:
    peak=max(peak,rss(pr.pid))
    if available()<6*1024**2:held='shared memory below unchanged 6GiB reserve'
    elif peak>2368*1024:held='shared 2368MiB sampled process RSS ceiling'
    elif time.monotonic()-start>240:held='240s original source wall limit'
    if held:
     os.killpg(pr.pid,signal.SIGTERM)
     try:pr.wait(timeout=3)
     except subprocess.TimeoutExpired:os.killpg(pr.pid,signal.SIGKILL);pr.wait()
     break
    time.sleep(.25)
   rc=pr.wait()
  r={'kind':'Guarded mature f506 full original bark and crown source-only extraction','species':a.species,'result':'held','exit':rc,'heldReason':held,'wallSeconds':round(time.monotonic()-start,3),'sampledPeakRSSKiB':peak,'sourceLogSHA256':sha(log),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'nativeStarted':False}
  if rc==0 and held is None:
   need(pins(a.species)==n,'original source pins still exact')
   msgs=[l.removeprefix('SECOND_FLUSH_SOURCE_OFFLINE ') for l in log.read_text().splitlines() if l.startswith('SECOND_FLUSH_SOURCE_OFFLINE ')]
   need(len(msgs)==1,'one actual source offline child proof');v=json.loads(msgs[0]);need(v['noNewPrivileges']==1 and v['seccompMode']==2 and v['childFilters']==v['outerFilters']+1 and v['ASBytes']==AS and v['CPUSeconds']==CPU and v['fileBytes']==FS and v['cpuIDs']==[cpu] and v['probes']=={k:1 for k in ('IPv4','IPv6','AF_UNIX','socketpair','execve')},'actual offline source proof mismatch')
   need(receipt.is_file() and not receipt.is_symlink() and bundle.is_file() and not bundle.is_symlink(),'actual new source output')
   q=json.loads(receipt.read_text());rg=raw_pin();gg=geom_pin();need(q['actualOriginalRawReceiptSHA256']==rg['actualSourceReceiptSHA256'] and q['actualFullGeometryReceiptSHA256']==gg['actualSourceReceiptSHA256'] and q['actualFullGeometryBundleSHA256']==gg['actualSourceBundleSHA256'] and q['actualBundleSHA256']==sha(bundle) and q['actualBundleBytes']==bundle.stat().st_size and q['actualOriginalOriginalBarkAttributesPreserved'] and q['actualWholeFoliageAndReproductiveCollisionPending'] and q['actualFullSeasonalLifecyclePending'] and q['actualPhysicalSectionBarkRadius']['actualSourceProofSHA256']=='77ade35bc64ecbeff4e688c08d17100f9cc20f5b60f9f0b7a0506fccce0306f5' and q['actualPhysicalSectionBarkRadius']['actualOrganicProofSHA256']=='a219218034f5c00676f61fa978444337ee06071df3a589cb05cf2a581975eaec' and q['actualPhysicalSectionBarkRadius']['actualFieldSHA256']==q['actualArraySHA256']['bark_physical_minimum_ring_radius_m'] and q['actualOrganicFullPersistentAnnualSupport']['actualFiveAxisProofSHA256']=='a219218034f5c00676f61fa978444337ee06071df3a589cb05cf2a581975eaec' and not q['actualOrganicFullPersistentAnnualSupport']['held'],'actual full source material and source organ identity custody')
   r.update(result='success',actualSourceReceiptSHA256=sha(receipt),actualSourceBundleSHA256=sha(bundle),actualSourceBundleBytes=bundle.stat().st_size,offlineProof=v)
  with (o/'guard.json').open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
  print(json.dumps({'guardSHA256':sha(o/'guard.json'),'result':r['result'],'path':str(o)},sort_keys=True),flush=True)
  return 0 if r['result']=='success' else 1
if __name__=='__main__':sys.exit(main())
