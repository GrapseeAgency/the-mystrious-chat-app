"""Root-only distinct bounded physical refined soil grade author OR independently
reopened full stock, from actual fully stocked V44 contact material only.
Original physical soil datablock and mother geometry retained, evaluated soil age no null driver.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo'
H=G/'guard_reconstructed_ginkgo_stock_no_bytecode_local.py';H_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
A=D/'apply_ginkgo_v461_rounded_root_variable_soil_native.py';A_SHA='3386f11deeaf0081e51377bafe5b65031989e61351ccb72ecaf55b0bcf94d289'
S=D/'stock_ginkgo_v461_rounded_root_variable_soil.py';S_SHA='23d075b70062bed142fef35c0e2e5d987e31608de888850a297e43ad06576ec8'
AUDIT=D/'Ginkgo-Root-Taper-v41-Monotone-Source-Audit.json';AUDIT_SHA='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
PROOF=D/'Ginkgo-V461-Rounded-Root-Variable-Contact-Soil-Source-Proof.json';PROOF_SHA='9fc9afe1f70bedee22107669f461c8725013116f2a5e7865f0e7416f9098e02d'
CLEAN=D/'Ginkgo-V46-Optic-Stage-Roster-Hold-Distinct-Clean-Source-Proof.json';CLEAN_SHA='d7f93e30faf2b50d33a26628ecfeeea44da01e0def005853dd4ff65baebd9514'
DEPS={CLEAN:CLEAN_SHA,D/'ginkgo_v461_rounded_root_variable_contact_soil_source.py':'b33a05d978f7b037a1498a374d59719e3b41b7d992373027030c0653af986088',D/'ginkgo_v46_rounded_root_shoulder_source.py':'e3092fc04c004a42e91b59336248df8f7cfac7fa533da8bd4c05de8f166cf77a',D/'ginkgo_v451_physical_root_soil_microterrain_source.py':'8ac60edeb587c0ee05bbd395386483f8f6a3c48ca83d31ebaa3782375075a57b',D/'ginkgo_root_taper_v41_monotone.py':'025a02e2cb3581e5d18bc0f8d571a4525cf4613c3fbf2a58589145b012a5f276',R/'paired-native-source-reconstruction-basal-roots-v1/audit_exact_local_root_lifecycle.py':'3ee970df3049b6af5c55322d8c736005c55a71b07af53be3abf81a5e31e5a7b8',R/'paired-native-source-reconstruction-basal-roots-v1/audit_reconstructed_basal_roots.py':'2d01b0f93301d70e444dcbe33fcb176c88393ebf1c55e701290dcc2b7aafeed1'}
PERMIT='ROOT_GRANTED_GINKGO_V461_ONE_BOUNDED_PHYSICAL_ROOT_SOIL_AUTHOR_OR_FULL_STOCK_EXACT_CLEAN_STAGE_ONLY';NAME='Autumn-Gold-Ginkgo-V461-Physical-Root-Soil-Microterrain.blend';ARN='Autumn-Gold-Ginkgo-V461-Physical-Root-Soil-Microterrain.author.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable input '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser()
 p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--parent',choices=('v46-rounded-root',),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('parent-master-sha','parent-author-sha','parent-author-guard-sha','parent-stock-sha','parent-stock-guard-sha','candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 a=p.parse_args();need(sha(H)==H_SHA,'exact official native supervisor')
 hs={'__name__':'root_ginkgo_v43_soil_helper','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs);need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'original unchanged native caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);stage=hs['path_dir'](b/'ginkgo-native-source-stage-v3-exact-clean-optic-v46-no-bytecode');cache=hs['path_dir'](b/'ginkgo-source-cache-v3');bark=hs['path_dir'](b/'ginkgo-bark-source-cache-v3')
 dirs=(out,work,stage,cache,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint source and outputs')
 parentpins={'master':a.parent_master_sha,'author':a.parent_author_sha,'author_guard':a.parent_author_guard_sha,'stock':a.parent_stock_sha,'stock_guard':a.parent_stock_guard_sha}
 need(all(v is not None for v in parentpins.values()),'explicit actual V43 weathered parent pins')
 master=b/'ginkgo-v46-rounded-root-author/Autumn-Gold-Ginkgo-V46-Rounded-Root-Shoulder.blend';ar=master.with_name('Autumn-Gold-Ginkgo-V46-Rounded-Root-Shoulder.author.json');ag=b/'ginkgo-v46-rounded-root-author-state/Native-Ginkgo-V46-Rounded-Root-Author-Guard.json';st=b/'ginkgo-v46-rounded-root-stock/Native-V46-Rounded-Root-Full-Readback.json';sg=b/'ginkgo-v46-rounded-root-stock-state/Native-Ginkgo-V46-Rounded-Root-Full-Stock-Guard.json'
 sources={H:H_SHA,A:A_SHA,S:S_SHA,AUDIT:AUDIT_SHA,PROOF:PROOF_SHA,master:parentpins['master'],ar:parentpins['author'],ag:parentpins['author_guard'],st:parentpins['stock'],sg:parentpins['stock_guard'],**DEPS}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'inputs cannot be output')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged native host floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items())and sha(hs['S'])==hs['NATIVE_SHA'],'all exact actual source, parent, official runtime dependencies')
  cp=read(CLEAN,CLEAN_SHA);need(cp['actual_original_expected_files_all_exact'] and cp['actual_unmodified_official_verify_input_passed'],'actual independently recreated exact clean stage source');hs['verify_input'](stage,cache,bark);au=read(ar,parentpins['author']);g=read(ag,parentpins['author_guard']);stock=read(st,parentpins['stock']);sg0=read(sg,parentpins['stock_guard'])
  need(au['output_sha256']==g['candidate_sha256']==stock['actual_master_sha256']==sg0['candidate_sha256']==parentpins['master']and sg0['actual_full_stock_sha256']==parentpins['stock']and g['result']==sg0['result']=='success'and stock['source_unchanged'],'exact actual full parent stock lineage')
  need(stock['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-independent-full-stock'and stock['actual_original_face_topology_and_roles_exact']and stock['all_actual_evaluated_material_age_vertices_match_scene']and stock['actual_source_root_proof_sha256']=='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'and au['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-native-author'and g['schema']=='anuxeve.ginkgo.v46-rounded-root-native-bounded-author-guard'and sg0['schema']=='anuxeve.ginkgo.v46-rounded-root-native-bounded-full-stock-guard','actual distinct weathered full material gate')
 def candidate():
  need(all(q is not None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual candidate author and guard pins required')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact fresh soil contact candidate input')
  au=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(au['schema']=='anuxeve.ginkgo.v461.actual-physical-root-soil-microterrain-native-author'and au['source_parent_sha256']==parentpins['master']and au['output_sha256']==a.candidate_sha and au['source_unchanged']and g['schema']=='anuxeve.ginkgo.v461-physical-soil-native-bounded-author-guard'and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','exact actual soil candidate author receipt')
  return c,ca,cg
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(q is None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'new soil contact only from actual full-stocked allowed parent')
   c=out/NAME;ca=out/ARN;cmd=common+[str(A),'--','--master',str(master),'--master-sha',parentpins['master'],'--author',str(ar),'--author-sha',parentpins['author'],'--stock',str(st),'--stock-sha',parentpins['stock'],'--cache',str(cache),'--stage',str(stage),'--audit',str(AUDIT),'--proof',str(PROOF),'--output',str(c),'--receipt',str(ca)]
   lg,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'one fresh bounded soil material author')
   v=json.loads(ca.read_bytes());need(v['schema']=='anuxeve.ginkgo.v461.actual-physical-root-soil-microterrain-native-author'and v['output_sha256']==sha(c)and v['source_parent_sha256']==parentpins['master']and v['source_unchanged']and len(v['actual_native_evaluated_soil_wood_age_frames'])==4 and v['actual_new_soil_vertices']==73441,'actual soil contact material author with evaluated field')
   receipt={'schema':'anuxeve.ginkgo.v461-physical-soil-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'actual_full_parent_sha256':parentpins['master'],'actual_full_parent_stock_sha256':parentpins['stock'],'source_author_sha256':A_SHA,'source_geometry_audit_sha256':AUDIT_SHA,'source_contact_proof_sha256':PROOF_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual one native soil material author only; independent full stock and optics required.'};path=work/'Native-Ginkgo-V461-Physical-Soil-Author-Guard.json'
  else:
   c,ca,cg=candidate();q=out/'Native-V461-Physical-Soil-Full-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--parent-stock',str(st),'--parent-stock-sha',parentpins['stock'],'--cache',str(cache),'--audit',str(AUDIT),'--proof',str(PROOF),'--out',str(q)]
   lg,t,rss=hs['run'](cmd,'reopen',work);verify();candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'actual fresh independent full soil stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.ginkgo.v461.actual-physical-root-soil-microterrain-independent-full-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['actual_parent_full_stock_sha256']==parentpins['stock']and v['source_unchanged']and v['actual_original_physical_soil_retained']and v['actual_original_mother_geometry_preserved']and v['actual_evaluated_soil_age_field_matches_scene'],'actual independent full evaluated soil/parent source stock')
   receipt={'schema':'anuxeve.ginkgo.v461-physical-soil-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'actual_full_parent_sha256':parentpins['master'],'actual_full_parent_stock_sha256':parentpins['stock'],'source_stock_sha256':S_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual full independent evaluated soil contact material/parent geometry stock. Optical/artist acceptance separate.'};path=work/'Native-Ginkgo-V461-Physical-Soil-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
