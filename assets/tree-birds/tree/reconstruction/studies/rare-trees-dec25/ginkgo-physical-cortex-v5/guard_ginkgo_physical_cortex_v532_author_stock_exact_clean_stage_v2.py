"""Root-only one bounded V532 actual physical cortex author OR independently
reopened full stock after exact actual fully stocked repaired V46 material.
Explicit optional artist stage; no render or unauthorised automatic launch.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo';T=R/'ginkgo-visible-root-taper-v4'
H=G/'guard_reconstructed_ginkgo_stock_no_bytecode_local.py';H_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
A=D/'apply_ginkgo_physical_cortex_native_v532.py';A_SHA='83b759003e2d11357bf7458bc94edd6b78f9910eefe1aabb986dc9a9c2c18a83'
S=D/'stock_ginkgo_physical_cortex_v532.py';S_SHA='35f3e9c87ed523bec58ed76e46d2532e2c94b547ad60714d6f390d2616c5bfe1'
PLAN=D/'Ginkgo-Physical-Cortex-V532-Rounded-Root-Filtered-Plan.json';PLAN_SHA='41e4964b8d30f0438ec993fe329e85b854607976234d89339440f92d1d73c9d5'
PROOF=D/'Ginkgo-Physical-Cortex-V532-Rounded-Root-Strict-Interiors-Proof.json';PROOF_SHA='51d932ad4f59a62cb9ba15680d7c505d26525d48818e7397fade831e254438f3'
CLEAN=T/'Ginkgo-V46-Optic-Stage-Roster-Hold-Distinct-Clean-Source-Proof.json';CLEAN_SHA='d7f93e30faf2b50d33a26628ecfeeea44da01e0def005853dd4ff65baebd9514'
DEPS={CLEAN:CLEAN_SHA,D/'ginkgo_physical_cortex_v51_prebirth.py':'a0f0d1d7f32ced9790738f2f4476681bfc50f5ab73c59d2ee0690bbe2684be49',T/'ginkgo_root_taper_v41_monotone.py':'025a02e2cb3581e5d18bc0f8d571a4525cf4613c3fbf2a58589145b012a5f276',R/'paired-native-source-reconstruction-basal-roots-v1/audit_exact_local_root_lifecycle.py':'3ee970df3049b6af5c55322d8c736005c55a71b07af53be3abf81a5e31e5a7b8',R/'paired-native-source-reconstruction-basal-roots-v1/audit_reconstructed_basal_roots.py':'2d01b0f93301d70e444dcbe33fcb176c88393ebf1c55e701290dcc2b7aafeed1'}
PERMIT='ROOT_GRANTED_GINKGO_V532_ONE_BOUNDED_PHYSICAL_CORTEX_AUTHOR_OR_FULL_STOCK_EXACT_CLEAN_STAGE_ONLY'
NAME='Autumn-Gold-Ginkgo-V532-Physical-Cortex.blend';ARN='Autumn-Gold-Ginkgo-V532-Physical-Cortex.author.json'
def need(x,msg):
 if not x:raise RuntimeError(msg)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable source '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 for n in ('candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 for n in ('parent-master-sha','parent-author-sha','parent-author-guard-sha','parent-stock-sha','parent-stock-guard-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args();MASTER,AUTHOR,AUTHOR_GUARD,STOCK,STOCK_GUARD=(a.parent_master_sha,a.parent_author_sha,a.parent_author_guard_sha,a.parent_stock_sha,a.parent_stock_guard_sha);need(sha(H)==H_SHA,'exact existing official native supervisor');hs={'__name__':'root_ginkgo_v532_bounded_helper','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs)
 need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'unchanged bounded official native caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);stage=hs['path_dir'](b/'ginkgo-native-source-stage-v3-exact-clean-optic-v46-no-bytecode');cache=hs['path_dir'](b/'ginkgo-source-cache-v3');bark=hs['path_dir'](b/'ginkgo-bark-source-cache-v3')
 dirs=(out,work,stage,cache,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint source and output')
 master=b/'ginkgo-v46-rounded-root-author/Autumn-Gold-Ginkgo-V46-Rounded-Root-Shoulder.blend';ar=master.with_name('Autumn-Gold-Ginkgo-V46-Rounded-Root-Shoulder.author.json');ag=b/'ginkgo-v46-rounded-root-author-state/Native-Ginkgo-V46-Rounded-Root-Author-Guard.json';st=b/'ginkgo-v46-rounded-root-stock/Native-V46-Rounded-Root-Full-Readback.json';sg=b/'ginkgo-v46-rounded-root-stock-state/Native-Ginkgo-V46-Rounded-Root-Full-Stock-Guard.json'
 sources={H:H_SHA,A:A_SHA,S:S_SHA,PLAN:PLAN_SHA,PROOF:PROOF_SHA,master:MASTER,ar:AUTHOR,ag:AUTHOR_GUARD,st:STOCK,sg:STOCK_GUARD,**DEPS}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'immutable source cannot be output')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'actual native original resource floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items())and sha(hs['S'])==hs['NATIVE_SHA'],'exact bounded dependencies and actual native V46 stock')
  cp=read(CLEAN,CLEAN_SHA);need(cp['actual_original_expected_files_all_exact'] and cp['actual_unmodified_official_verify_input_passed'],'actual independently recreated exact clean source stage');hs['verify_input'](stage,cache,bark);pr=read(PROOF,PROOF_SHA);need(pr['actual_source_plan_sha256']==PLAN_SHA and not pr['failures']and len(pr['samples'])==39,'actual filtered visible source cortex strict proof')
  a0=read(ar,AUTHOR);g0=read(ag,AUTHOR_GUARD);s0=read(st,STOCK);h=read(sg,STOCK_GUARD)
  need(a0['output_sha256']==g0['candidate_sha256']==s0['actual_master_sha256']==h['candidate_sha256']==MASTER and g0['result']=='success'and h['result']=='success'and h['actual_full_stock_sha256']==STOCK and s0['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-independent-full-stock'and s0['actual_source_root_proof_sha256']=='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'and s0['all_actual_evaluated_material_age_vertices_match_scene']and s0['actual_failed_old_null_driver_replaced_with_verified_shader_field'],'actual full repaired material V46 gate')
 def candidate():
  need(all(x is not None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual candidate and independent author guard')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(sha(c)==a.candidate_sha and c.name==NAME and ca.name==ARN and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'actual candidate input')
  v=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(v['schema']=='anuxeve.ginkgo.physical-cortex-v532-native-author'and v['output_sha256']==a.candidate_sha and v['source_parent_sha256']==MASTER and v['source_unchanged']and g['schema']=='anuxeve.ginkgo.v532-cortex-native-bounded-author-guard'and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','actual protected author-to-candidate lineage')
  return c,ca,cg
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(x is None for x in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'only exact V46 full stock parent')
   c=out/NAME;ca=out/ARN;cmd=common+[str(A),'--','--master',str(master),'--master-sha',MASTER,'--parent-author',str(ar),'--parent-author-sha',AUTHOR,'--parent-full-stock',str(st),'--parent-full-stock-sha',STOCK,'--plan',str(PLAN),'--interior-proof',str(PROOF),'--interior-proof-sha',PROOF_SHA,'--stage',str(stage),'--output',str(c),'--receipt',str(ca)]
   lg,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'actual one fresh bounded native cortex author')
   v=json.loads(ca.read_text());need(v['schema']=='anuxeve.ginkgo.physical-cortex-v532-native-author'and v['output_sha256']==sha(c)and v['source_parent_sha256']==MASTER and v['source_unchanged']and v['native_cork_vertices']==5124 and v['native_cork_faces']==4880 and len(v['native_evaluated_plate_material_age'])==4,'exact actual physical source native cortex author')
   receipt={'schema':'anuxeve.ginkgo.v532-cortex-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'candidate_bytes':c.stat().st_size,'actual_repaired_parent_sha256':MASTER,'actual_parent_full_stock_sha256':STOCK,'source_author_sha256':A_SHA,'source_plan_sha256':PLAN_SHA,'source_strict_proof_sha256':PROOF_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual native physical cortex author only, not independent stock or optics.'};path=work/'Native-Ginkgo-V532-Cortex-Author-Guard.json'
  else:
   c,ca,cg=candidate();q=out/'Native-V532-Full-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--parent-stock',str(st),'--parent-stock-sha',STOCK,'--parent-master-sha',MASTER,'--plan',str(PLAN),'--source-proof',str(PROOF),'--cache',str(cache),'--out',str(q)]
   lg,t,rss=hs['run'](cmd,'reopen',work);verify();candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'actual fresh independent full cortex stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.ginkgo.physical-cortex-v532-independent-full-native-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['actual_parent_v46_stock_sha256']==STOCK and v['source_unchanged']and v['actual_original_mother_bark_age_and_geometry_retained']and all(x['strict_plate_vs_actual_native_wood_crossing_count']==0 and x['strict_actual_native_plate_pair_crossing_count']==0 for x in v['actual_native_evaluated_frames']),'actual exact independent geometry age and native cortex crossing stock')
   receipt={'schema':'anuxeve.ginkgo.v532-cortex-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'actual_repaired_parent_sha256':MASTER,'actual_parent_full_stock_sha256':STOCK,'source_stock_sha256':S_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual independently stocked mother and physical cortex geometry/age plus visible native strict collision probes; optics distinct.'};path=work/'Native-Ginkgo-V532-Cortex-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
