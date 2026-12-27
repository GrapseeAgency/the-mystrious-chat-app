"""One bounded actual read-only Sweetgum V1 material age diagnostic;
exact source and original static/lifecycle receipts retained."""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
H=R/'paired-native-source-reconstruction-basal-roots-v1/guard_reconstructed_sweetgum_stock_after_pure_postvalidation.py';H_SHA='4420541aa9922d8ad9b32fc4b94cd4c34eb30567feeec89364e63d49c2ff98bb'
SOURCE=D/'diagnose_sweetgum_shader_age_native_v1.py';SOURCE_SHA='3990e0449bc2db2e9eee7f156e11189250d0211758ca539cfb6ad052c95640cd'
RAW=D/'Sweetgum-Actual-Saved-Shader-Age-Wood-Driver-SDNA-Diagnostic.json';RAW_SHA='15018ccd44e663f1f5c16186033c65b4ae0bb2097b98eecbe331057391e90b08'
MASTER='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
PERMIT='ROOT_GRANTED_SWEETGUM_V1_SHADER_AGE_ONE_READONLY_DIAGNOSTIC_ONLY'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(sha(H)==H_SHA and sha(SOURCE)==SOURCE_SHA and sha(RAW)==RAW_SHA,'exact original supervisor and raw shader defect diagnostic')
 hs={'__name__':'root_actual_sweetgum_age_diag','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs);need(hs['AS']['reopen']==6*1024**3 and hs['FILES']['reopen']==1_000_000 and hs['WALL']['reopen']==135 and hs['RSS_EARLY_KIB']==2368*1024,'unchanged official reopen limits')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);need(out!=work and out not in work.parents and work not in out.parents,'fresh independent output and state')
 master=b/'native-rooted-reconstruction-author-v1/American-Sweetgum-Rooted-Reconstruction-v1.blend';ar=master.with_name('American-Sweetgum-Rooted-Reconstruction-v1.author.json');post=b/'native-rooted-reconstruction-author-v1-pure-postvalidation.json'
 st=b/'native-rooted-reconstruction-static-v1/Native-Static-Readback.json';li=b/'native-rooted-reconstruction-lifecycle-v1/Native-Lifecycle-Readback.json'
 sources={H:H_SHA,SOURCE:SOURCE_SHA,RAW:RAW_SHA,master:MASTER,ar:'5824ebd7a9b159461315838c6d832ed2422782c9577a9d1958a0db13f84bf13f',post:'d8e3b6e219b503ac9fc18a33e13dd5ff09440f50fc2b89528fc6b8e5dc2ac219',st:'db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1',li:'6cd7cef80a9873e2f1967b70af91254344a6838edb1423227b1e66e67fd9d77d'}
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items())and sha(hs['S'])==hs['NATIVE_SHA'],'exact actual original native source and official binary')
  need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'immutable originals cannot be output')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=100*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'actual diagnostic host floors')
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify()
  path=out/'Sweetgum-Actual-Shader-Age-Diagnostic.json';cmd=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(SOURCE),'--','--candidate','v1','--master',str(master),'--out',str(path)]
  failure=None
  try:lg,t,rss=hs['run'](cmd,'reopen',work)
  except BaseException as e:failure=e
  verify()
  if failure:raise failure
  need(set(q.name for q in out.iterdir())=={path.name}and 500<path.stat().st_size<1_000_000,'one actual native read-only diagnostic')
  q=json.loads(path.read_bytes());need(q['schema']=='anuxeve.sweetgum.actual-shader-age-driver-readonly-diagnostic'and q['native_master_sha256']==MASTER and q['source_unchanged']and [r['frame']for r in q['frames']]==[1,82,506,615],'actual exact readonly driver diagnostic')
  g=work/'Native-Sweetgum-Shader-Age-Diagnostic-Guard.json';receipt={'schema':'anuxeve.sweetgum.shader-age-readonly-native-diagnostic-guard','actual_master_sha256':MASTER,'actual_native_diagnostic_sha256':sha(path),'source_raw_diagnostic_sha256':RAW_SHA,'source_script_sha256':SOURCE_SHA,'effective_guard':lg.guard,'wall_s':t,'sampled_peak_rss_kib':rss,'scope':'Actual native driver diagnostic only; repair and independent full stock remain required.'}
  with g.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'diagnostic_sha256':sha(path),'diagnostic_guard_sha256':sha(g),'wall_s':t},sort_keys=True),flush=True)
if __name__=='__main__':main()
