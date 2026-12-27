"""Root-only bounded Ginkgo V42 evaluated-age material repair author OR
independently reopened full stock following actual preserved V41 stock
hold and actual saved/runtime driver diagnostic. Same official limits.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo';B=R/'sweetgum-f506-visible-bark-material-v2'
H=G/'guard_reconstructed_ginkgo_stock_no_bytecode_local.py';H_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
A=D/'apply_ginkgo_v42_evaluated_wood_age_bark_socket_safe.py';A_SHA='bac8098705d09db0cb89ae14a439d3ba185071438e61497d6e2e9f0fc4f5a268'
S=D/'stock_ginkgo_v42_evaluated_wood_age_bark.py';S_SHA='5c0ed63f3ed3f222267aea4466ec894137bb25cda32cc5d803151be70340225a'
RAW=D/'Ginkgo-Actual-Saved-Shader-Age-Driver-SDNA-Target-Diagnostic-v2.json';RAW_SHA='e3b1f024754f51d07cab1c4489bf373712c99b3b270569c1992d6d247b9cb390'
RAW_SRC=D/'read_actual_saved_shader_age_driver_sdna_target_v2.py';RAW_SRC_SHA='b1670eafe00efbd0ca2482fa9b042f8497f0c0f07a9a003b94e2da2db81a7b4f'
NATIVE_DIAG_SRC=D/'diagnose_ginkgo_shader_age_native.py';NATIVE_DIAG_SRC_SHA='806abcb1416a5ff5f854a10554a6ee23d250e5625c3dbeab5a8ee518358d4579'
NATIVE_DIAG_GUARD=D/'guard_ginkgo_shader_age_driver_diagnostic.py';NATIVE_DIAG_GUARD_SHA='25eaf0b772c91cb5415c4dbd0f8677f7a7fc7356ac74e08d22bd17aa540f8a3c'
ATLAS_SRC=B/'age_specific_visible_bark_atlas.py';ATLAS_SRC_SHA='1a537da3bd8c58fcef7c80f7c89f6908dd776597e4d79f80dda078cef044245f'
ATLAS_PROOF=B/'Ginkgo-Visible-Physical-Bark-Atlas-Source.json';ATLAS_PROOF_SHA='431747c04bc2643e69bef2139e8f4d01e63f26afcda677ef5d27b8f784e8c79a'
ATLAS_RAW_SHA='5ece9a3d0d28f63987f32c7591b942cc08c8f61006527cac531060604ab32ece'
MASTER='fcb8cf276cd48ea659dd2414b65479e8b55bb3b79ada74dba274bbffe627cc14'
AUTHOR='d897e2d1e0b3ff8d443f8edc91e8c753111c5ca4c624327dd9d25c622cfb04e2'
AUTHOR_GUARD='e78ec4b8cd7faa04be46bc082b41a537074a32fc302e06905c94b2861c1b7941'
BASE_STATIC='5d8403f8a303bab91758508d0c6c4fcc4146136f736669aa9fea0a0ec79f3a5b'
FAIL='befea4709aa777d633fc17efae9b4223075be37a8f215de5c4a967027c1504c2'
PERMIT='ROOT_GRANTED_GINKGO_V42_ONE_BOUNDED_REPAIRED_MATERIAL_AUTHOR_OR_FULL_STOCK_ONLY'
NAME='Autumn-Gold-Ginkgo-V42-Evaluated-Age-Bark.blend';ARN='Autumn-Gold-Ginkgo-V42-Evaluated-Age-Bark.author.json'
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
 src=b/'ginkgo-root-taper-v41-author/Autumn-Gold-Ginkgo-Root-Taper-v41.blend';ar=src.with_name('Autumn-Gold-Ginkgo-Root-Taper-v41.author.json');ag=b/'ginkgo-root-taper-v41-author-state/Native-Ginkgo-V41-Author-Guard.json'
 nd=b/'ginkgo-v41-age-diagnostic/Ginkgo-Actual-Shader-Age-Diagnostic.json';ng=b/'ginkgo-v41-age-diagnostic-state/Native-Ginkgo-Shader-Age-Diagnostic-Guard.json'
 atlas=b/'ginkgo-v42-material-derived-atlas/Ginkgo-Visible-Physical-Bark-Atlas.rgba.u8';failed=b/'ginkgo-root-taper-v41-stock-state/native-bounded-private.log';base_st=b/'ginkgo-native-rooted-reconstruction-static-v3/Native-Static-Readback.json'
 sources={H:H_SHA,A:A_SHA,S:S_SHA,RAW:RAW_SHA,RAW_SRC:RAW_SRC_SHA,NATIVE_DIAG_SRC:NATIVE_DIAG_SRC_SHA,NATIVE_DIAG_GUARD:NATIVE_DIAG_GUARD_SHA,ATLAS_SRC:ATLAS_SRC_SHA,ATLAS_PROOF:ATLAS_PROOF_SHA,atlas:ATLAS_RAW_SHA,src:MASTER,ar:AUTHOR,ag:AUTHOR_GUARD,failed:FAIL,base_st:BASE_STATIC,nd:a.native_diagnostic_sha,ng:a.native_diagnostic_guard_sha}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'actual immutable source outside output/state')
 need(os.uname().machine=='x86_64' and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'original resource floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items()) and sha(hs['S'])==hs['NATIVE_SHA'],'exact native parent, preserved stock hold, actual diagnostic and physical atlas dependencies')
  d=json.loads(nd.read_bytes());g=json.loads(ng.read_bytes());need(d['candidate']=='v41'and d['native_master_sha256']==MASTER and d['source_unchanged']and g['actual_native_diagnostic_sha256']==a.native_diagnostic_sha and g['source_stock_hold_log_sha256']==FAIL,'exact actual readonly native driver diagnostic')
 def verify_candidate():
  need(all(x is not None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual repaired V42 author+guard required')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact actual repaired native candidate')
  ar0=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(ar0['schema']=='anuxeve.ginkgo.v42.evaluated-material-age-bark-native-author'and ar0['output_sha256']==a.candidate_sha and ar0['source_parent_sha256']==MASTER and ar0['source_unchanged']and g['schema']=='anuxeve.ginkgo.v42-evaluated-bark-native-bounded-author-guard'and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','actual exact repaired native lineage')
  return c,ca,cg,ar0
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(x is None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual exact V41 source only')
   c=out/NAME;ca=out/ARN
   cmd=common+[str(A),'--','--master',str(src),'--root-author',str(ar),'--root-author-guard',str(ag),'--raw-diagnostic',str(RAW),'--native-diagnostic',str(nd),'--native-diagnostic-guard',str(ng),'--native-diagnostic-sha',a.native_diagnostic_sha,'--native-diagnostic-guard-sha',a.native_diagnostic_guard_sha,'--atlas-proof',str(ATLAS_PROOF),'--atlas-raw',str(atlas),'--output',str(c),'--receipt',str(ca)]
   native,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'exact fresh repaired author outputs')
   v=json.loads(ca.read_bytes());need(v['schema']=='anuxeve.ginkgo.v42.evaluated-material-age-bark-native-author'and v['output_sha256']==sha(c)and v['source_parent_sha256']==MASTER and v['source_unchanged']and v['actual_native_driver_diagnostic_sha256']==a.native_diagnostic_sha and len(v['actual_post_repair_eval_geometry_and_age'])==4,'actual repaired age material candidate author')
   receipt={'schema':'anuxeve.ginkgo.v42-evaluated-bark-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'source_parent_sha256':MASTER,'actual_native_driver_diagnostic_sha256':a.native_diagnostic_sha,'prior_full_stock_hold_log_sha256':FAIL,'source_author_sha256':A_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':native.guard,'scope':'Actual repaired material candidate author only; full independent material/age stock required before optics.'};path=work/'Native-Ginkgo-V42-Bark-Author-Guard.json'
  else:
   c,ca,cg,au=verify_candidate();q=out/'Native-V42-Full-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--baseline-static',str(base_st),'--out',str(q)]
   native,t,rss=hs['run'](cmd,'reopen',work);verify();verify_candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'actual fresh full independent stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.ginkgo.v42.evaluated-material-age-bark-independent-full-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['source_unchanged']and v['all_actual_evaluated_material_age_vertices_match_scene']and v['actual_failed_old_null_driver_replaced_with_verified_shader_field']and v['actual_original_face_topology_and_roles_exact']and len(v['actual_native_shape_key_sha256s'])==20,'actual full independent repaired geometry/material/age stock')
   receipt={'schema':'anuxeve.ginkgo.v42-evaluated-bark-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'source_stock_sha256':S_SHA,'source_parent_sha256':MASTER,'actual_native_driver_diagnostic_sha256':a.native_diagnostic_sha,'prior_full_stock_hold_log_sha256':FAIL,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':native.guard,'scope':'Actual independently repaired full native geometry/material/age stock; prior V41 remains held. Same-ray optics separate.'};path=work/'Native-Ginkgo-V42-Bark-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
