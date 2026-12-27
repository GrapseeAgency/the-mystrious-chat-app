"""One root-only bounded observed shader driver diagnostic; no stock
predicate changes, no native material mutation/render/save."""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
H=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo/guard_reconstructed_ginkgo_stock_no_bytecode_local.py';H_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
SOURCE=D/'diagnose_ginkgo_shader_age_native.py';SOURCE_SHA='806abcb1416a5ff5f854a10554a6ee23d250e5625c3dbeab5a8ee518358d4579'
V3='62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c';V41='fcb8cf276cd48ea659dd2414b65479e8b55bb3b79ada74dba274bbffe627cc14'
FAIL='befea4709aa777d633fc17efae9b4223075be37a8f215de5c4a967027c1504c2'
PERMIT='ROOT_GRANTED_GINKGO_SHADER_AGE_ONE_READONLY_DIAGNOSTIC_ONLY'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--candidate',choices=('v3','v41'),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(sha(H)==H_SHA and sha(SOURCE)==SOURCE_SHA,'exact official helper and diagnostic script')
 hs={'__name__':'root_actual_ginkgo_age_diag','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs);need(hs['AS']['reopen']==6*1024**3 and hs['FILES']['reopen']==1_000_000 and hs['WALL']['reopen']==135 and hs['RSS_EARLY_KIB']==2368*1024,'unchanged actual reopen guard limits')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True)
 need(out!=work and out not in work.parents and work not in out.parents,'fresh independent output and state')
 if a.candidate=='v3':master=b/'ginkgo-native-rooted-reconstruction-author-v3/Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend';expected=V3
 else:master=b/'ginkgo-root-taper-v41-author/Autumn-Gold-Ginkgo-Root-Taper-v41.blend';expected=V41
 orig_guard=b/'ginkgo-native-rooted-reconstruction-author-v3-state/Ginkgo-Reconstructed-Native-Author-Guard.json';root_guard=b/'ginkgo-root-taper-v41-author-state/Native-Ginkgo-V41-Author-Guard.json';failed=b/'ginkgo-root-taper-v41-stock-state/native-bounded-private.log'
 def verify():
  need(sha(H)==H_SHA and sha(SOURCE)==SOURCE_SHA and sha(master)==expected and sha(orig_guard)=='37029430d592d04675cccd513cf6a0088d76eb68efaec2df9aea92719ec88353'and sha(root_guard)=='e78ec4b8cd7faa04be46bc082b41a537074a32fc302e06905c94b2861c1b7941' and sha(failed)==FAIL and sha(hs['S'])==hs['NATIVE_SHA'],'exact actual native parent(s), preserved full stock hold and official binary')
  need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in (master,orig_guard,root_guard,failed,H,SOURCE)),'source not within outputs')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=100*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'actual diagnostic resource floors')
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify()
  path=out/'Ginkgo-Actual-Shader-Age-Diagnostic.json';cmd=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(SOURCE),'--','--candidate',a.candidate,'--master',str(master),'--out',str(path)]
  failure=None
  try:lg,t,rss=hs['run'](cmd,'reopen',work)
  except BaseException as e:failure=e
  verify()
  if failure:raise failure
  need(set(q.name for q in out.iterdir())=={path.name}and 500<path.stat().st_size<1_000_000,'one actual read-only native diagnostic')
  q=json.loads(path.read_text());need(q['schema']=='anuxeve.ginkgo.actual-shader-age-driver-readonly-diagnostic'and q['native_master_sha256']==expected and q['source_unchanged']and [r['frame']for r in q['frames']]==[1,82,506,615],'exact observed actual driver diagnostic')
  receipt={'schema':'anuxeve.ginkgo.shader-age-readonly-native-diagnostic-guard','candidate':a.candidate,'actual_master_sha256':expected,'actual_native_diagnostic_sha256':sha(path),'source_stock_hold_log_sha256':FAIL,'source_script_sha256':SOURCE_SHA,'effective_guard':lg.guard,'wall_s':t,'sampled_peak_rss_kib':rss,'scope':'Actual native diagnostic only; previous full stock hold remains.'}
  g=work/'Native-Ginkgo-Shader-Age-Diagnostic-Guard.json'
  with g.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'candidate':a.candidate,'diagnostic_sha256':sha(path),'diagnostic_guard_sha256':sha(g),'wall_s':t},sort_keys=True),flush=True)
if __name__=='__main__':main()
