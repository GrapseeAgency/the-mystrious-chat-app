"""One bounded actual annual Ginkgo long-shoot author or independent stock.
Only exact previously full-stocked supported native parent and actual
source cohort plan. No run without explicit root permit."""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo'
H=G/'guard_reconstructed_ginkgo_stock_no_bytecode_local.py';H_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
A=D/'apply_ginkgo_annual_long_shoot_cohort_native_v21_no_bytecode.py';A_SHA='02aacb23a7a1239452a4705655fe8ce0d3fb631f7be08afcfe4c64bb72e90fa2'
S=D/'stock_ginkgo_annual_long_shoot_cohort_native_v21_no_bytecode.py';S_SHA='17054857292cb557e0e396302bc656625fa8e71ab77d7ee40fb00e7cddf9a374'
PLAN=D/'Ginkgo-Annual-Long-Shoot-Leaf-Cohort-V2-Source-Plan.json';PLAN_SHA='34184d104be7fb7902503ccf2ecdb01ec04b049ddb9fc8c8200511683e76a307'
PROOF=D/'Ginkgo-Annual-Long-Shoot-Leaf-Cohort-V2-Source-Proof.json';PROOF_SHA='bc7cbeb1a354c1cd2cb91a22e0ae6ebf1f5db94d6dc58c6abd6b1f6a2be6fdaa'
CLEAN=R/'ginkgo-visible-root-taper-v4/Ginkgo-V46-Optic-Stage-Roster-Hold-Distinct-Clean-Source-Proof.json';CLEAN_SHA='d7f93e30faf2b50d33a26628ecfeeea44da01e0def005853dd4ff65baebd9514'
PERMIT='ROOT_GRANTED_GINKGO_ANNUAL_LONG_SHOOT_V2_ONE_BOUNDED_AUTHOR_OR_FULL_STOCK_EXACT_CLEAN_STAGE_ONLY'
NAME='Autumn-Gold-Ginkgo-Annual-Long-Shoot-V2.blend';ARN='Autumn-Gold-Ginkgo-Annual-Long-Shoot-V2.author.json'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def read(p,h):
 need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact actual source file '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state','parent-master','parent-author','parent-author-guard','parent-stock','parent-stock-guard'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('parent-master-sha','parent-author-sha','parent-author-guard-sha','parent-stock-sha','parent-stock-guard-sha'):p.add_argument('--'+n,required=True)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 for n in ('candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 a=p.parse_args();need(sha(H)==H_SHA,'exact official native helper');hs={'__name__':'ginkgo_annual_long_shoot_native_guard_helper','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs)
 need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'unchanged actual author/reopen caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);stage=hs['path_dir'](b/'ginkgo-native-source-stage-v3-exact-clean-optic-v46-no-bytecode');cache=hs['path_dir'](b/'ginkgo-source-cache-v3');bark=hs['path_dir'](b/'ginkgo-bark-source-cache-v3')
 m,ar,ag,st,sg=[hs['safe_file'](q)for q in (a.parent_master,a.parent_author,a.parent_author_guard,a.parent_stock,a.parent_stock_guard)]
 dirs=(out,work,stage,cache,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint output/states')
 source={CLEAN:CLEAN_SHA,H:H_SHA,A:A_SHA,S:S_SHA,PLAN:PLAN_SHA,PROOF:PROOF_SHA,m:a.parent_master_sha,ar:a.parent_author_sha,ag:a.parent_author_guard_sha,st:a.parent_stock_sha,sg:a.parent_stock_guard_sha}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in source),'immutable parent and source cannot be outputs')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged actual host memory/storage floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in source.items())and sha(hs['S'])==hs['NATIVE_SHA'],'exact actual source and official runtime');cp=read(CLEAN,CLEAN_SHA);need(cp['actual_original_expected_files_all_exact']and cp['actual_unmodified_official_verify_input_passed'],'actual independently recreated exact clean source stage');hs['verify_input'](stage,cache,bark)
  av=read(ar,a.parent_author_sha);g=read(ag,a.parent_author_guard_sha);v=read(st,a.parent_stock_sha);h=read(sg,a.parent_stock_guard_sha)
  need(av['output_sha256']==g['candidate_sha256']==v['actual_master_sha256']==h['candidate_sha256']==a.parent_master_sha and v['actual_author_sha256']==g['candidate_author_sha256']==h['candidate_author_sha256']==a.parent_author_sha and h['candidate_author_guard_sha256']==a.parent_author_guard_sha and h['actual_full_stock_sha256']==a.parent_stock_sha and v['source_unchanged']and g['result']==h['result']=='success','exact actual independent parent stock chain')
  kind=v['schema'];allowed={'anuxeve.ginkgo.v43.weathered-lamellar-bark-independent-full-stock':'all_actual_evaluated_material_age_vertices_match_scene','anuxeve.ginkgo.v46.rounded-root-shoulder-independent-full-stock':'all_actual_evaluated_material_age_vertices_match_scene','anuxeve.ginkgo.v24.combined-branch-emergence-independent-full-native-stock':'actual_original_bark_atlas_age_field_exact','anuxeve.ginkgo.v54.integrated-cortex-soil-independent-full-native-stock':'actual_original_mother_bark_age_and_geometry_retained'}
  need(kind in allowed and v[allowed[kind]],'exact fully stocked supported parent repaired material age field')
  q=read(PROOF,PROOF_SHA);need(q['actual_plan_sha256']==PLAN_SHA and q['actual_source_long_leaf_rows']==11789 and q['actual_new_repeated_old_long_shoot_attached_leaf_frame_count']==0,'exact actual annual source positive proof')
 def candidate():
  need(all(x is not None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'exact candidate source guard required')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact actual annual native candidate')
  v=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(v['schema']=='anuxeve.ginkgo.annual-long-shoot-cohort-v2-native-author' and v['source_parent_sha256']==a.parent_master_sha and v['source_parent_stock_sha256']==a.parent_stock_sha and v['output_sha256']==a.candidate_sha and v['source_unchanged']and g['schema']=='anuxeve.ginkgo.annual-long-shoot-v2-native-bounded-author-guard' and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','actual authored annual cohort source lineage')
  return c,ca,cg
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();cmd=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(x is None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'one fresh candidate author only')
   c=out/NAME;ca=out/ARN;cmd+=[str(A),'--','--master',str(m),'--master-sha',a.parent_master_sha,'--parent-stock',str(st),'--parent-stock-sha',a.parent_stock_sha,'--plan',str(PLAN),'--proof',str(PROOF),'--stage',str(stage),'--output',str(c),'--receipt',str(ca)]
   lg,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'actual one bounded annual native author')
   v=json.loads(ca.read_bytes());need(v['schema']=='anuxeve.ginkgo.annual-long-shoot-cohort-v2-native-author' and v['output_sha256']==sha(c)and v['source_parent_sha256']==a.parent_master_sha and v['source_unchanged']and v['actual_original_long_leaf_count']==11789 and len(v['actual_native_actors'])==9,'actual all stable native annual leaf/litter/bud actor gate')
   receipt={'schema':'anuxeve.ginkgo.annual-long-shoot-v2-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'actual_parent_full_stock_sha256':a.parent_stock_sha,'source_author_sha256':A_SHA,'source_plan_sha256':PLAN_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual one bounded annual cohort native author; independent native field stock and visuals separate.'};path=work/'Native-Ginkgo-Annual-Long-Shoot-V2-Author-Guard.json'
  else:
   c,ca,cg=candidate();q=out/'Native-Annual-Long-Shoot-V2-Full-Readback.json';cmd+=[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--parent-stock',str(st),'--parent-stock-sha',a.parent_stock_sha,'--plan',str(PLAN),'--proof',str(PROOF),'--stage',str(stage),'--out',str(q)]
   lg,t,rss=hs['run'](cmd,'reopen',work);verify();candidate();need(set(z.name for z in out.iterdir())=={q.name} and q.stat().st_size<1_000_000,'actual fresh bounded independent annual source stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.ginkgo.annual-long-shoot-cohort-v2-independent-full-native-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['source_unchanged']and v['actual_nonlong_native_field_exact']and v['actual_original_wood_material_age_exact']and len(v['actual_evaluated_native_frames'])==13,'actual independently evaluated native leaf/litter/bud annual cohort and original other rows exact')
   receipt={'schema':'anuxeve.ginkgo.annual-long-shoot-v2-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'actual_parent_full_stock_sha256':a.parent_stock_sha,'source_stock_sha256':S_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual independent full annual GN point fields stock. Not optical acceptance.'};path=work/'Native-Ginkgo-Annual-Long-Shoot-V2-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
