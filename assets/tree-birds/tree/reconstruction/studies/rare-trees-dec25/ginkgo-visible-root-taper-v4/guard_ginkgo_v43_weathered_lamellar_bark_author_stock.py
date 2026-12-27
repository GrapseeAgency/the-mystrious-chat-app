"""Root-only one bounded new artist material author OR independently reopened
full stock after V42 actual full stock and held same-ray raw diagnostic.
Distinct softened physical atlas; no retry of held V42 optical shot.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo'
H=G/'guard_reconstructed_ginkgo_stock_no_bytecode_local.py';H_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
A=D/'apply_ginkgo_v43_weathered_lamellar_bark_native.py';A_SHA='0f2f85084cf675d9e761e123e332621c1487ff60cf7fc88c139c35c3870e4dcf'
S=D/'stock_ginkgo_v43_weathered_lamellar_bark.py';S_SHA='674ac6b4aed15faf176642641a3898cd40d5ab3d375113b902a1f90f08a1485b'
ATLAS_SRC=D/'ginkgo_v43_weathered_lamellar_bark_atlas.py';ATLAS_SRC_SHA='ee3f8ceb70a528d180126990671ebaa10cb4235de1227393f913e6e10d5a13c5'
ATLAS_PROOF=D/'Ginkgo-V43-Weathered-Lamellar-Bark-Atlas-Source-Proof.json';ATLAS_PROOF_SHA='61b1d521ae660067f3d45ecefa7369a29da4389f0c3cd3cefab0512edc741b93'
ATLAS_RAW='4c966dd58cc81ae8d4ab38b5e251a15d6b6fbb3c351b20e3ba8d94b2a37036f1'
MASTER='f9599aa118c9b3b1c010841bd5ed3116d3790e0ec5ecec9edce48c3a773201c7';AUTHOR='2f7b5b1e2bd22d24b3d3fae8f60fdf4e1261546e4c9b1cc2827f97261b1a2c04';AUTHOR_GUARD='e1816bd7a97eaaf58c9359c99dcfffbafffbd696a3ca82ec9363b4b0e3db4b98';STOCK='d5f554fd6cda72587d006bb944e00f50ee8831dfd857b84c85bbdc7a9537e316';STOCK_GUARD='9698a76c0c1fd87706adb569776c9e720494fc9b9e7e7050205b7a1a2e28347e';BASE_STATIC='5d8403f8a303bab91758508d0c6c4fcc4146136f736669aa9fea0a0ec79f3a5b'
HELD_LOG='6b3c8125fe74b72c6e9e8e70abaa24e3323eff405f16d9436141fd9fd94c15be';HELD_RAW='adc41d76624e47f870eef5d1f60d5b1f0e9e014aabe342775ca8f63f3ad4cbf4'
PERMIT='ROOT_GRANTED_GINKGO_V43_ONE_BOUNDED_WEATHERED_MATERIAL_AUTHOR_OR_FULL_STOCK_ONLY'
NAME='Autumn-Gold-Ginkgo-V43-Weathered-Lamellar-Bark.blend';ARN='Autumn-Gold-Ginkgo-V43-Weathered-Lamellar-Bark.author.json'
def need(x,msg):
 if not x:raise RuntimeError(msg)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable source '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 a=p.parse_args();need(sha(H)==H_SHA,'exact original native guard helper');hs={'__name__':'root_v43_weathered_guard','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs)
 need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'unchanged official author/reopen caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);need(out!=work and out not in work.parents and work not in out.parents,'fresh disjoint output/state')
 m=b/'ginkgo-v42-bark-author/Autumn-Gold-Ginkgo-V42-Evaluated-Age-Bark.blend';ar=m.with_name('Autumn-Gold-Ginkgo-V42-Evaluated-Age-Bark.author.json');ag=b/'ginkgo-v42-bark-author-state/Native-Ginkgo-V42-Bark-Author-Guard.json';st=b/'ginkgo-v42-bark-stock/Native-V42-Full-Readback.json';sg=b/'ginkgo-v42-bark-stock-state/Native-Ginkgo-V42-Bark-Full-Stock-Guard.json';bs=b/'ginkgo-native-rooted-reconstruction-static-v3/Native-Static-Readback.json';raw=b/'ginkgo-v43-weathered-bark-derived-atlas/Ginkgo-V43-Weathered-Lamellar-Bark.rgba.u8';oldlog=b/'ginkgo-v42-bark-matched-root-optic-v2-state/native-bounded-private.log';oldraw=b/'ginkgo-v42-bark-matched-root-optic-v2-state/raw/Ginkgo-V42-Repaired-Age-Bark-Matched-f0506.png'
 sources={H:H_SHA,A:A_SHA,S:S_SHA,ATLAS_SRC:ATLAS_SRC_SHA,ATLAS_PROOF:ATLAS_PROOF_SHA,m:MASTER,ar:AUTHOR,ag:AUTHOR_GUARD,st:STOCK,sg:STOCK_GUARD,bs:BASE_STATIC,raw:ATLAS_RAW,oldlog:HELD_LOG,oldraw:HELD_RAW}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'source inputs cannot be output')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged host resource floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items())and sha(hs['S'])==hs['NATIVE_SHA'],'exact actual parent, held optical raw diagnostic and distinct new source')
  a0=read(ar,AUTHOR);g=read(ag,AUTHOR_GUARD);s=read(st,STOCK);h=read(sg,STOCK_GUARD);need(a0['output_sha256']==g['candidate_sha256']==s['actual_master_sha256']==h['candidate_sha256']==MASTER and g['result']==h['result']=='success'and h['actual_full_stock_sha256']==STOCK and s['all_actual_evaluated_material_age_vertices_match_scene']and s['actual_failed_old_null_driver_replaced_with_verified_shader_field'],'actual V42 full repaired material stock preserved')
 def candidate():
  need(all(q is not None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'explicit actual candidate author guard required')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact actual new artist candidate')
  au=read(ca,a.candidate_author_sha);gu=read(cg,a.candidate_author_guard_sha);need(au['schema']=='anuxeve.ginkgo.v43.weathered-lamellar-bark-native-author'and au['source_parent_sha256']==MASTER and au['output_sha256']==a.candidate_sha and au['source_unchanged']and gu['schema']=='anuxeve.ginkgo.v43-weathered-bark-native-bounded-author-guard'and gu['candidate_sha256']==a.candidate_sha and gu['candidate_author_sha256']==a.candidate_author_sha and gu['result']=='success','exact actual new artist author guard')
  return c,ca,cg
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(q is None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual exact V42 parent only')
   c=out/NAME;ca=out/ARN;cmd=common+[str(A),'--','--master',str(m),'--author',str(ar),'--stock',str(st),'--atlas-proof',str(ATLAS_PROOF),'--atlas-proof-sha',ATLAS_PROOF_SHA,'--atlas-raw',str(raw),'--output',str(c),'--receipt',str(ca)]
   lg,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'one actual bounded distinct artist author output')
   v=json.loads(ca.read_bytes());need(v['schema']=='anuxeve.ginkgo.v43.weathered-lamellar-bark-native-author'and v['source_parent_sha256']==MASTER and v['output_sha256']==sha(c)and v['source_unchanged']and v['source_rgba_sha256']==ATLAS_RAW and len(v['actual_preserved_v42_root_geometry_and_age_frames'])==4,'actual new material changes only, root and age unchanged')
   receipt={'schema':'anuxeve.ginkgo.v43-weathered-bark-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'source_parent_sha256':MASTER,'actual_parent_full_stock_sha256':STOCK,'prior_held_optical_log_sha256':HELD_LOG,'prior_held_raw_preview_sha256':HELD_RAW,'source_artist_author_sha256':A_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual new material artist author, not a retry of held old optic. Full independent stock and new candidate optics required.'};path=work/'Native-Ginkgo-V43-Weathered-Bark-Author-Guard.json'
  else:
   c,ca,cg=candidate();q=out/'Native-V43-Weathered-Bark-Full-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--parent-stock',str(st),'--baseline-static',str(bs),'--out',str(q)]
   lg,t,rss=hs['run'](cmd,'reopen',work);verify();candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'actual fresh full independent artist stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.ginkgo.v43.weathered-lamellar-bark-independent-full-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['source_unchanged']and v['actual_parent_v42_stock_sha256']==STOCK and v['all_actual_evaluated_material_age_vertices_match_scene']and v['actual_failed_old_null_driver_replaced_with_verified_shader_field'],'exact full actual new material source/age/root stock')
   receipt={'schema':'anuxeve.ginkgo.v43-weathered-bark-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'source_parent_sha256':MASTER,'prior_held_optical_log_sha256':HELD_LOG,'source_stock_sha256':S_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual independent full stock new material candidate. No acceptance of held previous V42 optical shot.'};path=work/'Native-Ginkgo-V43-Weathered-Bark-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
