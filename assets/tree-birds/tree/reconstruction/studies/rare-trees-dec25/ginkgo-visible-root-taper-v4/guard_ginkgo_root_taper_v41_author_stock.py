#!/usr/bin/env python3
"""Root-only one bounded author OR independently reopened source stock,
using exact already-pinned Ginkgo V3 seccomp supervisor and global native lock.
No uncontrolled native process, no material or render in this wrapper.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
HELPER=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo/guard_reconstructed_ginkgo_stock_no_bytecode_local.py'
HELPER_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
MASTER='62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c'
AUTHOR='539a264eb537a45d1c7966108c0a32d57ea70a7133780f6f074bfeae34725357'
AUTHOR_GUARD='37029430d592d04675cccd513cf6a0088d76eb68efaec2df9aea92719ec88353'
BASE_STATIC='5d8403f8a303bab91758508d0c6c4fcc4146136f736669aa9fea0a0ec79f3a5b'
BASE_STATIC_GUARD='2ad65761872b189741f0d982ada540e07cfc7a510563d7ef4efb669317afcc16'
BASE_LIFE='47887a6c0fd91d85c8aec0b0742664a2e7f25d0d310be33b910844f208ab14c2'
BASE_LIFE_GUARD='48a7b83c94ac79acad1f8d73be70e28ade7a0dbb7d0a987c86e911d60114e58b'
AUDIT=D/'Ginkgo-Root-Taper-v41-Monotone-Source-Audit.json';AUDIT_SHA='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
CHART=D/'Ginkgo-Root-Taper-v41-Recomputed-Chart-Proof.json';CHART_SHA='99e8c0d94f09cb86c9b7bc61463f0f62615b835824fccadbc730680b1abc35c8'
SCRIPT=D/'apply_ginkgo_root_taper_native_v41.py';SCRIPT_SHA='3c500fb3a5c628c6205249333f37099521ff2717733a9551a5ae887587cacba1'
STOCK=D/'stock_ginkgo_visible_bark_root_v41.py';STOCK_SHA='1a576af5b197667ebc2f15d6d1fc88191aa6fa99d69ab9d9ee3015c18bcd478c'
DEPS={D/'ginkgo_root_taper_v41_monotone.py':'025a02e2cb3581e5d18bc0f8d571a4525cf4613c3fbf2a58589145b012a5f276',D/'ginkgo_root_taper_v41_recomputed_chart.py':'9c64ca0e193594ae3681bd733ca8012d0124d41b93bf26292cc83ce887329ef6',R/'paired-native-source-reconstruction-basal-roots-v1/audit_exact_local_root_lifecycle.py':'3ee970df3049b6af5c55322d8c736005c55a71b07af53be3abf81a5e31e5a7b8',R/'paired-native-source-reconstruction-basal-roots-v1/audit_reconstructed_basal_roots.py':'2d01b0f93301d70e444dcbe33fcb176c88393ebf1c55e701290dcc2b7aafeed1'}
PERMIT='ROOT_GRANTED_GINKGO_V41_ONE_BOUNDED_AUTHOR_OR_STOCK_ONLY'
NAME='Autumn-Gold-Ginkgo-Root-Taper-v41.blend';ARN='Autumn-Gold-Ginkgo-Root-Taper-v41.author.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable input '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;pa=argparse.ArgumentParser()
 pa.add_argument('--scope',choices=('author','stock'),required=True);pa.add_argument('--permit',choices=(PERMIT,),required=True)
 for k in ('base','out','state'):pa.add_argument('--'+k,type=Path,required=True)
 for k in ('candidate','candidate-author','candidate-author-guard'):pa.add_argument('--'+k,type=Path)
 for k in ('candidate-sha','candidate-author-sha','candidate-author-guard-sha'):pa.add_argument('--'+k)
 a=pa.parse_args()
 need(sha(HELPER)==HELPER_SHA,'exact existing Ginkgo pinned native supervisor')
 hs={'__name__':'root_ginkgo_native_exact_helper','__file__':str(HELPER)};exec(compile(HELPER.read_bytes(),str(HELPER),'exec'),hs)
 need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'unchanged bounded helper caps')
 base=hs['path_dir'](a.base);stage=hs['path_dir'](base/'ginkgo-native-source-stage-v3-no-bytecode');cache=hs['path_dir'](base/'ginkgo-source-cache-v3');bark=hs['path_dir'](base/'ginkgo-bark-source-cache-v3')
 out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);dirs=(stage,cache,bark,out,work)
 need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'disjoint unique output/state and immutable source')
 src=base/'ginkgo-native-rooted-reconstruction-author-v3/Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend';ar=src.with_name('Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.author.json');ag=base/'ginkgo-native-rooted-reconstruction-author-v3-state/Ginkgo-Reconstructed-Native-Author-Guard.json'
 st=base/'ginkgo-native-rooted-reconstruction-static-v3/Native-Static-Readback.json';sg=base/'ginkgo-native-rooted-reconstruction-static-v3-state/Ginkgo-Reconstructed-Native-Static-Stock-Guard.json';li=base/'ginkgo-native-rooted-reconstruction-lifecycle-v3/Native-Lifecycle-Readback.json';lg0=base/'ginkgo-native-rooted-reconstruction-lifecycle-v3-state/Ginkgo-Reconstructed-Native-Lifecycle-Stock-Guard.json'
 need(all(out not in p.resolve().parents and work not in p.resolve().parents for p in (src,ar,ag,st,sg,li,lg0,AUDIT,CHART,SCRIPT,STOCK,HELPER,*DEPS)),'immutable source outside output')
 need(os.uname().machine=='x86_64' and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged resource floors')
 def verify_base():
  need(sha(HELPER)==HELPER_SHA and sha(SCRIPT)==SCRIPT_SHA and sha(STOCK)==STOCK_SHA and all(sha(p)==h for p,h in DEPS.items()),'exact readable native/proof dependency pins')
  hs['verify_input'](stage,cache,bark);hs['check_author'](src,ar,ag,MASTER,AUTHOR,AUTHOR_GUARD)
  read(AUDIT,AUDIT_SHA);read(CHART,CHART_SHA)
  for file,fh,guard,gh,scope in ((st,BASE_STATIC,sg,BASE_STATIC_GUARD,'static'),(li,BASE_LIFE,lg0,BASE_LIFE_GUARD,'lifecycle')):
   v=read(file,fh);g=read(guard,gh);need(v['master_sha256']==MASTER and v['scope']==scope and v['source_unchanged']and g['master_sha256']==MASTER and g['actual_stock_sha256']==fh and g['result']=='success','exact original independent actual '+scope)
  need(sha(hs['S'])==hs['NATIVE_SHA'],'unchanged official native binary')
 def verify_candidate():
  need(all(q is not None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'exact actual V41 candidate and author guard required')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard)
  need(all(out not in q.parents and work not in q.parents for q in (c,ca,cg))and sha(c)==a.candidate_sha and c.name==NAME and ca.name==ARN,'exact actual candidate source file')
  au=read(ca,a.candidate_author_sha);gu=read(cg,a.candidate_author_guard_sha)
  need(au['schema']=='anuxeve.ginkgo.visible-root-taper-v41-native-author'and au['source_parent_sha256']==MASTER and au['output_sha256']==a.candidate_sha and au['pure_geometry_audit_sha256']==AUDIT_SHA and au['pure_chart_proof_sha256']==CHART_SHA and au['source_unchanged'],'exact actual new native root author receipt')
  need(gu['schema']=='anuxeve.ginkgo.root-v41-native-bounded-author-guard'and gu['result']=='success'and gu['candidate_sha256']==a.candidate_sha and gu['candidate_author_sha256']==a.candidate_author_sha and gu['source_parent_sha256']==MASTER,'exact actual native V41 author guard')
  return c,ca,cg,au
 # Same shared exclusive nonblocking native lock used by root's native lane.
 lockpath=Path('/tmp/anuxeve-native.lock')
 with lockpath.open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  verify_base()
  common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(q is None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'author from exact original V3 only')
   c=out/NAME;ca=out/ARN
   cmd=common+[str(SCRIPT),'--','--master',str(src),'--master-sha',MASTER,'--cache',str(cache),'--bark',str(bark),'--stage',str(stage),'--audit',str(AUDIT),'--chart-proof',str(CHART),'--chart-proof-sha',CHART_SHA,'--output',str(c),'--receipt',str(ca)]
   native,t,rss=hs['run'](cmd,'author',work);verify_base()
   need(set(q.name for q in out.iterdir())=={NAME,ARN}and hs['safe_file'](c)==c and hs['safe_file'](ca)==ca and 1024<c.stat().st_size<80_000_000,'exact fresh bounded author output')
   v=json.loads(ca.read_text());need(v['schema']=='anuxeve.ginkgo.visible-root-taper-v41-native-author'and v['source_parent_sha256']==MASTER and v['output_sha256']==sha(c)and v['output_bytes']==c.stat().st_size and v['source_unchanged'] and v['pure_geometry_audit_sha256']==AUDIT_SHA and v['pure_chart_proof_sha256']==CHART_SHA,'actual native root author receipt')
   audit=read(AUDIT,AUDIT_SHA);need([x['sha256']for x in v['actual_native_shape_keys']]==[x['new_full_sha256']for x in audit['changed_rows']],'all actual native 20 transformed keys')
   receipt={'schema':'anuxeve.ginkgo.root-v41-native-bounded-author-guard','result':'success','source_parent_sha256':MASTER,'candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'candidate_bytes':c.stat().st_size,'source_author_sha256':SCRIPT_SHA,'source_audit_sha256':AUDIT_SHA,'source_chart_sha256':CHART_SHA,'exact_native_sha256':hs['NATIVE_SHA'],'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':native.guard,'scope':'Actual one native author only; independent stock and optics required.'}
   path=work/'Native-Ginkgo-V41-Author-Guard.json'
  else:
   c,ca,cg,au=verify_candidate();p=out/'Native-V41-Static-Readback.json'
   cmd=common+[str(STOCK),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--baseline-static',str(st),'--out',str(p)]
   native,t,rss=hs['run'](cmd,'reopen',work);verify_base();verify_candidate()
   need(set(q.name for q in out.iterdir())=={p.name} and hs['safe_file'](p)==p and p.stat().st_size<1_000_000,'exact fresh independent stock output')
   v=json.loads(p.read_text());need(v['schema']=='anuxeve.ginkgo.visible-bark-root-v41-independent-native-stock'and v['actual_native_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['source_unchanged']and v['actual_original_topology_and_roles_unchanged'] and v['actual_shape_key_sha256s']==[x['sha256']for x in au['actual_native_shape_keys']],'exact independently actual native root stock')
   receipt={'schema':'anuxeve.ginkgo.root-v41-native-bounded-stock-guard','result':'success','source_parent_sha256':MASTER,'candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_stock_sha256':sha(p),'source_stock_sha256':STOCK_SHA,'exact_native_sha256':hs['NATIVE_SHA'],'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':native.guard,'scope':'Independent actual native source stock only; matched optics separate.'}
   path=work/'Native-Ginkgo-V41-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256') or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
