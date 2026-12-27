"""Root-only distinct bounded actual branch emergence geometry author OR independently
reopened full stock, from actual fully stocked weathered V43 material only.
Original roots, nonbranch geometry and corrected bark retained.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v1'
H=G/'guard_reconstructed_sweetgum_stock_after_pure_postvalidation.py';H_SHA='4420541aa9922d8ad9b32fc4b94cd4c34eb30567feeec89364e63d49c2ff98bb'
A=D/'apply_sweetgum_v27_combined_branch_emergence_native.py';A_SHA='ed2c61c83cbb768a2e36f66dbd06ca642c686a18dabb2d32d3ccc7715e74d25e'
S=D/'stock_sweetgum_v27_combined_branch_emergence_topology.py';S_SHA='8cbf2690073228096db71f4e76f8c4d0bbe72b369fba47c3e891840fc448c553'
BASE_STATIC_SHA='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1'
PROOF=D/'Sweetgum-V27-Actual-Cold-Replay-All28-Branch-Source-Proof.json';PROOF_SHA='d6216fb7903840a3e7c6c532a3b62c3955530e5eb11124f1f4455aa1cbe0f6f5'
PLAN=D/'Sweetgum-Actual-Developmental-Upper-Collar-Path-V27-Source-Proof.json';PLAN_SHA='4f63838bf1c2e75afae6c6dedbb808ec6e89a0ddc8a85da2a3540c95ef3d9aad'
REPAIR=D/'Sweetgum-Actual-Seven-Branch-Collar-Intersection-Repair-V25-Path-Source-Proof.json';REPAIR_SHA='601468fa4cb0018bcab01bfa4047630ffa2ffd326e33a7978b428d4da3a38b96'
CLEAN=R/'sweetgum-f506-visible-bark-material-v2/Sweetgum-V2-Optic-PreNative-Roster-Hold-Distinct-Clean-Stage-V3-Proof.json';CLEAN_SHA='345b0a7667392e8a7c7e5c44ba52d407dd25ce8e8c5a0c978ca1eb64f18226ab'
DEPS={D/'actual_asymmetric_branch_collar_source.py':'fa424e4edc8cda0d3a1f20e6c60c3b5baf29c2c5762dc6dbf4fb1bd11e3adfc4',D/'actual_asymmetric_branch_collar_source_v12.py':'559ed8b22c6e120b79e5589c0ceaac08027ece221b0c563c4054675dcf1985c2',D/'actual_sweetgum_branch_collar_intersection_repair_v24.py':'1aa68371d2ff6bcecc9155bda9e850d4ddfb6d1b90cf74b891b2d71562d38a31',D/'actual_sweetgum_branch_collar_intersection_repair_v25_path.py':'c33348c415722abf2d75502574baaf51b5d8b65f849048a910e86806279c36d3',D/'replay_sweetgum_combined_branch_emergence_v26.py':'f94f471631bb7afa3b7224ee30515ae5b0798a543de90773a22e5c9d343ae862',D/'optimize_sweetgum_developmental_upper_collar_path_v27.py':'6d007ed3ec970b3e7a1f1d8e5482c61baabfe8bb7c821a5d4cdc7921d8eda83e',D/'replay_sweetgum_developmental_branch_v27_all28.py':'b25f98c3200f456c28451640cfb659a7720dedf674646978a68f04fdfa639e9b',D/'diagnose_ginkgo_upper_collar_axial_folds_v4.py':'0f522ba62015b635a8a43cf336f1ed507e4194c78988e5262e8f1c05b640ec13',R/'paired-native-source-reconstruction-basal-roots-v1/audit_exact_local_root_lifecycle.py':'3ee970df3049b6af5c55322d8c736005c55a71b07af53be3abf81a5e31e5a7b8',R/'paired-native-source-reconstruction-basal-roots-v1/audit_reconstructed_basal_roots.py':'2d01b0f93301d70e444dcbe33fcb176c88393ebf1c55e701290dcc2b7aafeed1'}
V42={'master':'f9599aa118c9b3b1c010841bd5ed3116d3790e0ec5ecec9edce48c3a773201c7','author':'2f7b5b1e2bd22d24b3d3fae8f60fdf4e1261546e4c9b1cc2827f97261b1a2c04','author_guard':'e1816bd7a97eaaf58c9359c99dcfffbafffbd696a3ca82ec9363b4b0e3db4b98','stock':'d5f554fd6cda72587d006bb944e00f50ee8831dfd857b84c85bbdc7a9537e316','stock_guard':'9698a76c0c1fd87706adb569776c9e720494fc9b9e7e7050205b7a1a2e28347e'}
PERMIT='ROOT_GRANTED_SWEETGUM_V27_ONE_BOUNDED_BRANCH_EMERGENCE_AUTHOR_OR_FULL_STOCK_ONLY';NAME='American-Sweetgum-V27-Combined-Branch-Emergence.blend';ARN='American-Sweetgum-V27-Combined-Branch-Emergence.author.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable input '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser()
 p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--parent',choices=('v2-repaired',),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('parent-master-sha','parent-author-sha','parent-author-guard-sha','parent-stock-sha','parent-stock-guard-sha','candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 a=p.parse_args();need(sha(H)==H_SHA,'exact official native supervisor')
 hs={'__name__':'root_sweetgum_v43_soil_helper','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs);need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'original unchanged native caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);stage=hs['path_dir'](b/'native-source-stage-v1-exact-clean-optic-v3');cache=hs['path_dir'](b/'source-cache-v1');bark=hs['path_dir'](b/'bark-source-cache-v1')
 dirs=(out,work,stage,cache,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint source and outputs')
 parentpins={'master':a.parent_master_sha,'author':a.parent_author_sha,'author_guard':a.parent_author_guard_sha,'stock':a.parent_stock_sha,'stock_guard':a.parent_stock_guard_sha}
 need(all(v is not None for v in parentpins.values()),'explicit actual V43 weathered parent pins')
 master=b/'sweetgum-v2-bark-author/American-Sweetgum-V2-Evaluated-Age-Bark.blend';ar=master.with_name('American-Sweetgum-V2-Evaluated-Age-Bark.author.json');ag=b/'sweetgum-v2-bark-author-state/Native-Sweetgum-V2-Bark-Author-Guard.json';st=b/'sweetgum-v2-bark-stock/Native-V2-Full-Readback.json';sg=b/'sweetgum-v2-bark-stock-state/Native-Sweetgum-V2-Bark-Full-Stock-Guard.json'
 bs=b/'native-rooted-reconstruction-static-v1/Native-Static-Readback.json'
 sources={H:H_SHA,A:A_SHA,S:S_SHA,bs:BASE_STATIC_SHA,PROOF:PROOF_SHA,PLAN:PLAN_SHA,REPAIR:REPAIR_SHA,CLEAN:CLEAN_SHA,master:parentpins['master'],ar:parentpins['author'],ag:parentpins['author_guard'],st:parentpins['stock'],sg:parentpins['stock_guard'],**DEPS}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'inputs cannot be output')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged native host floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items())and sha(hs['S'])==hs['NATIVE_SHA'],'all exact actual source, parent, official runtime dependencies')
  hs['verify_input'](stage,cache,bark);au=read(ar,parentpins['author']);g=read(ag,parentpins['author_guard']);stock=read(st,parentpins['stock']);sg0=read(sg,parentpins['stock_guard'])
  need(au['output_sha256']==g['candidate_sha256']==stock['actual_master_sha256']==sg0['candidate_sha256']==parentpins['master']and sg0['actual_full_stock_sha256']==parentpins['stock']and g['result']==sg0['result']=='success'and stock['source_unchanged'],'exact actual full parent stock lineage')
  need(stock['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-independent-full-stock'and stock['all_actual_evaluated_material_age_vertices_match_scene']and stock['actual_failed_old_null_driver_replaced_with_verified_shader_field']and au['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author'and g['schema']=='anuxeve.sweetgum.v2-evaluated-bark-native-bounded-author-guard'and sg0['schema']=='anuxeve.sweetgum.v2-evaluated-bark-native-bounded-full-stock-guard','actual distinct weathered full material gate')
 def candidate():
  need(all(q is not None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual candidate author and guard pins required')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact fresh soil contact candidate input')
  au=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(au['schema']=='anuxeve.sweetgum.v27.combined-branch-emergence-native-author'and au['source_parent_sha256']==parentpins['master']and au['output_sha256']==a.candidate_sha and au['source_unchanged']and g['schema']=='anuxeve.sweetgum.v27-branch-native-bounded-author-guard'and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','exact actual soil candidate author receipt')
  return c,ca,cg
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(q is None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'new soil contact only from actual full-stocked allowed parent')
   c=out/NAME;ca=out/ARN;cmd=common+[str(A),'--','--master',str(master),'--master-sha',parentpins['master'],'--author',str(ar),'--author-sha',parentpins['author'],'--stock',str(st),'--stock-sha',parentpins['stock'],'--cache',str(cache),'--proof',str(PROOF),'--plan',str(PLAN),'--repair-proof',str(REPAIR),'--output',str(c),'--receipt',str(ca)]
   lg,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'one fresh bounded soil material author')
   v=json.loads(ca.read_bytes());need(v['schema']=='anuxeve.sweetgum.v27.combined-branch-emergence-native-author'and v['output_sha256']==sha(c)and v['source_parent_sha256']==parentpins['master']and v['source_unchanged']and len(v['actual_candidate_eval_frames_after'])==4 and v['actual_changed_branch_source_vertices']==1540,'actual soil contact material author with evaluated field')
   receipt={'schema':'anuxeve.sweetgum.v27-branch-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'actual_full_parent_sha256':parentpins['master'],'actual_full_parent_stock_sha256':parentpins['stock'],'source_author_sha256':A_SHA,'source_original_native_static_sha256':BASE_STATIC_SHA,'source_contact_proof_sha256':PROOF_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual one native soil material author only; independent full stock and optics required.'};path=work/'Native-Sweetgum-V27-Branch-Author-Guard.json'
  else:
   c,ca,cg=candidate();q=out/'Native-V27-Branch-Full-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--parent-stock',str(st),'--parent-stock-sha',parentpins['stock'],'--baseline-static',str(bs),'--cache',str(cache),'--proof',str(PROOF),'--plan',str(PLAN),'--repair-proof',str(REPAIR),'--out',str(q)]
   lg,t,rss=hs['run'](cmd,'reopen',work);verify();candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'actual fresh independent full soil stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.sweetgum.v27.combined-branch-emergence-independent-full-native-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['actual_parent_full_stock_sha256']==parentpins['stock']and v['source_unchanged']and v['actual_original_root_nonbranch_geometry_exact']and v['actual_original_face_topology_and_roles_exact']and v['actual_original_bark_atlas_age_field_exact'],'actual independent full evaluated soil/parent source stock')
   receipt={'schema':'anuxeve.sweetgum.v27-branch-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'actual_full_parent_sha256':parentpins['master'],'actual_full_parent_stock_sha256':parentpins['stock'],'source_stock_sha256':S_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual full independent evaluated soil contact material/parent geometry stock. Optical/artist acceptance separate.'};path=work/'Native-Sweetgum-V27-Branch-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in receipt.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
