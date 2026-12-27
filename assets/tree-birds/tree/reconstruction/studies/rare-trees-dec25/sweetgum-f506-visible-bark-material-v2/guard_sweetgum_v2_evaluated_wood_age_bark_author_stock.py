"""Root-only bounded Sweetgum V2 evaluated-age material repair author OR
independently reopened full stock following actual preserved V41 stock
hold and actual saved/runtime driver diagnostic. Same official limits.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v1';B=D
H=G/'guard_reconstructed_sweetgum_stock_after_pure_postvalidation.py';H_SHA='4420541aa9922d8ad9b32fc4b94cd4c34eb30567feeec89364e63d49c2ff98bb'
A=D/'apply_sweetgum_v2_evaluated_wood_age_bark.py';A_SHA='9bfe1402ba45ffc8217dfa3a125bbeae6aa73bbd9bbc58bb5de87b6df6f5a994'
S=D/'stock_sweetgum_v2_evaluated_wood_age_bark.py';S_SHA='f57dc1b7347c084070a1bd5b63b0b812769b9d04528c6f892f55185ad2040908'
RAW=D/'Sweetgum-Actual-Saved-Shader-Age-Wood-Driver-SDNA-Diagnostic.json';RAW_SHA='15018ccd44e663f1f5c16186033c65b4ae0bb2097b98eecbe331057391e90b08'
RAW_SRC=D/'read_sweetgum_actual_saved_shader_age_wood_driver_sdna_v1.py';RAW_SRC_SHA='8c4cef2bfbcd14bfc16b75ba376951d7cf3f0f594c624dd1a919573b44711670'
NATIVE_DIAG_SRC=D/'diagnose_sweetgum_shader_age_native_v1.py';NATIVE_DIAG_SRC_SHA='3990e0449bc2db2e9eee7f156e11189250d0211758ca539cfb6ad052c95640cd'
NATIVE_DIAG_GUARD=D/'guard_sweetgum_shader_age_driver_diagnostic_v1.py';NATIVE_DIAG_GUARD_SHA='fe7d24a86aea0179af04775b28ac620fc6ac8c7552e816efc836faf5b182b0b9'
ATLAS_SRC=B/'age_specific_visible_bark_atlas.py';ATLAS_SRC_SHA='1a537da3bd8c58fcef7c80f7c89f6908dd776597e4d79f80dda078cef044245f'
ATLAS_PROOF=B/'Sweetgum-Visible-Physical-Bark-Atlas-Source.json';ATLAS_PROOF_SHA='48b43140507533dee81e4f5fcaf97df8a76b2edd873b8815d8782fe5961a30f5'
ATLAS_RAW_SHA='5a4bc67cb99898c2d8d957ba0a7ed257c023b8214d2e306410242b82766254bf'
MASTER='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
AUTHOR='5824ebd7a9b159461315838c6d832ed2422782c9577a9d1958a0db13f84bf13f'
AUTHOR_GUARD='d8e3b6e219b503ac9fc18a33e13dd5ff09440f50fc2b89528fc6b8e5dc2ac219'
BASE_STATIC='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1'

PERMIT='ROOT_GRANTED_SWEETGUM_V2_ONE_BOUNDED_REPAIRED_MATERIAL_AUTHOR_OR_FULL_STOCK_ONLY'
NAME='American-Sweetgum-V2-Evaluated-Age-Bark.blend';ARN='American-Sweetgum-V2-Evaluated-Age-Bark.author.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable source '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('native-diagnostic-sha','native-diagnostic-guard-sha'):p.add_argument('--'+n,required=True)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 for n in ('candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 a=p.parse_args();need(sha(H)==H_SHA,'exact actual original pinned native supervisor');hs={'__name__':'root_ginkgo_v42_bounded_helper','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs)
 need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'unchanged native bounded safety caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);need(out!=work and out not in work.parents and work not in out.parents,'fresh disjoint output and state')
 src=b/'native-rooted-reconstruction-author-v1/American-Sweetgum-Rooted-Reconstruction-v1.blend';ar=src.with_name('American-Sweetgum-Rooted-Reconstruction-v1.author.json');ag=b/'native-rooted-reconstruction-author-v1-pure-postvalidation.json'
 nd=b/'sweetgum-v1-age-diagnostic/Sweetgum-Actual-Shader-Age-Diagnostic.json';ng=b/'sweetgum-v1-age-diagnostic-state/Native-Sweetgum-Shader-Age-Diagnostic-Guard.json'
 atlas=b/'sweetgum-v2-material-derived-atlas/Sweetgum-Visible-Physical-Bark-Atlas.rgba.u8';base_st=b/'native-rooted-reconstruction-static-v1/Native-Static-Readback.json'
 sources={H:H_SHA,A:A_SHA,S:S_SHA,RAW:RAW_SHA,RAW_SRC:RAW_SRC_SHA,NATIVE_DIAG_SRC:NATIVE_DIAG_SRC_SHA,NATIVE_DIAG_GUARD:NATIVE_DIAG_GUARD_SHA,ATLAS_SRC:ATLAS_SRC_SHA,ATLAS_PROOF:ATLAS_PROOF_SHA,atlas:ATLAS_RAW_SHA,src:MASTER,ar:AUTHOR,ag:AUTHOR_GUARD,base_st:BASE_STATIC,nd:a.native_diagnostic_sha,ng:a.native_diagnostic_guard_sha}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'actual immutable source outside output/state')
 need(os.uname().machine=='x86_64' and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'original resource floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items()) and sha(hs['S'])==hs['NATIVE_SHA'],'exact native parent, preserved stock hold, actual diagnostic and physical atlas dependencies')
  d=json.loads(nd.read_bytes());g=json.loads(ng.read_bytes());need(d['candidate']=='v1'and d['native_master_sha256']==MASTER and d['source_unchanged']and g['actual_native_diagnostic_sha256']==a.native_diagnostic_sha and g['source_raw_diagnostic_sha256']==RAW_SHA,'exact actual readonly native driver diagnostic')
 def verify_candidate():
  need(all(x is not None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual repaired V42 author+guard required')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact actual repaired native candidate')
  ar0=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(ar0['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author'and ar0['output_sha256']==a.candidate_sha and ar0['source_parent_sha256']==MASTER and ar0['source_unchanged']and g['schema']=='anuxeve.sweetgum.v2-evaluated-bark-native-bounded-author-guard'and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','actual exact repaired native lineage')
  return c,ca,cg,ar0
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(x is None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual exact V41 source only')
   c=out/NAME;ca=out/ARN
   cmd=common+[str(A),'--','--master',str(src),'--root-author',str(ar),'--root-author-guard',str(ag),'--baseline-static',str(base_st),'--raw-diagnostic',str(RAW),'--native-diagnostic',str(nd),'--native-diagnostic-guard',str(ng),'--native-diagnostic-sha',a.native_diagnostic_sha,'--native-diagnostic-guard-sha',a.native_diagnostic_guard_sha,'--atlas-proof',str(ATLAS_PROOF),'--atlas-raw',str(atlas),'--output',str(c),'--receipt',str(ca)]
   native,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'exact fresh repaired author outputs')
   v=json.loads(ca.read_bytes());need(v['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author'and v['output_sha256']==sha(c)and v['source_parent_sha256']==MASTER and v['source_unchanged']and v['actual_native_driver_diagnostic_sha256']==a.native_diagnostic_sha and len(v['actual_post_repair_eval_geometry_and_age'])==4,'actual repaired age material candidate author')
   receipt={'schema':'anuxeve.sweetgum.v2-evaluated-bark-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'source_parent_sha256':MASTER,'actual_native_driver_diagnostic_sha256':a.native_diagnostic_sha,'original_actual_raw_null_driver_diagnostic_sha256':RAW_SHA,'source_author_sha256':A_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':native.guard,'scope':'Actual repaired material candidate author only; full independent material/age stock required before optics.'};path=work/'Native-Sweetgum-V2-Bark-Author-Guard.json'
  else:
   c,ca,cg,au=verify_candidate();q=out/'Native-V2-Full-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--baseline-static',str(base_st),'--out',str(q)]
   native,t,rss=hs['run'](cmd,'reopen',work);verify();verify_candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'actual fresh full independent stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-independent-full-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['source_unchanged']and v['all_actual_evaluated_material_age_vertices_match_scene']and v['actual_failed_old_null_driver_replaced_with_verified_shader_field']and v['actual_original_face_topology_and_roles_exact']and len(v['actual_native_shape_key_sha256s'])==20,'actual full independent repaired geometry/material/age stock')
   receipt={'schema':'anuxeve.sweetgum.v2-evaluated-bark-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'source_stock_sha256':S_SHA,'source_parent_sha256':MASTER,'actual_native_driver_diagnostic_sha256':a.native_diagnostic_sha,'original_actual_raw_null_driver_diagnostic_sha256':RAW_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':native.guard,'scope':'Actual independently repaired full native geometry/material/age stock; original baseline raw material defect preserved. Same-ray optics separate.'};path=work/'Native-Sweetgum-V2-Bark-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
