"""Root-only one distinct Sweetgum physically tapered root author OR full
independent stock, exact already full-stocked V2 repaired material parent.
No render/save of parent and unchanged official bounded native regime.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
H=R/'paired-native-source-reconstruction-basal-roots-v1/guard_reconstructed_sweetgum_stock_after_pure_postvalidation.py';H_SHA='4420541aa9922d8ad9b32fc4b94cd4c34eb30567feeec89364e63d49c2ff98bb'
A=D/'apply_sweetgum_root_taper_native_v21_after_repaired_age_bark.py';A_SHA='5a67de993fc93f3a02e9a822ae47b56aa4c957524f5f652feddf251f6e9e67a7'
S=D/'stock_sweetgum_root_taper_v21_repaired_age.py';S_SHA='425c23e4c1d9c1500112efc92ab675b688d6be53a3127ba62137bf6950b04b44'
AUDIT=D/'Sweetgum-Root-Taper-Source-Audit.json';AUDIT_SHA='21576fa2a5ff5d6cbef6de9aac5ca1a05ecb44fe533a064a631908e6e12c6091'
CHART=D/'Sweetgum-Root-Taper-Recomputed-Chart-Proof.json';CHART_SHA='8042f19eb29de96c552578d2855617fabfe064700ed2d24a3dd241d5cf028529'
DEPS={D/'root_taper_source.py':'6657b1bd079049a32989adee303f80d097707777b886b9a9016ba8cc6b131851',D/'root_taper_recomputed_chart.py':'06376804b4e237e1d2edb2db8fa7219e75bee023c411f225ac40c2b991bd86f0',R/'paired-native-source-reconstruction-basal-roots-v1/audit_exact_local_root_lifecycle.py':'3ee970df3049b6af5c55322d8c736005c55a71b07af53be3abf81a5e31e5a7b8',R/'paired-native-source-reconstruction-basal-roots-v1/audit_reconstructed_basal_roots.py':'2d01b0f93301d70e444dcbe33fcb176c88393ebf1c55e701290dcc2b7aafeed1'}
MASTER='71496ce1369d56bb9043e3affd0d8c6e17884f4698ffe9d2fd522ac3e447bd01';AUTHOR='66bcfd482f1c76b0c6f76050765bab1c2ffc70adb692508f885ff4bbb3c023e6';AG='def6dfa0ca9a0d233fee76a4d653fafe9d6a7a9cd635ce403287cc553ba094e7';STOCK='ccb12a5cfd6ba49222e211a5cb97e3ccc56fe83514c1910bd5db76cf72ee707e';SG='6ffeb1cfe4743230d58e2a77d31dfca3b067660d65a59a95987520cc86a319e4';BASE_STATIC='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1'
CLEAN=R/'sweetgum-f506-visible-bark-material-v2/Sweetgum-V2-Optic-PreNative-Roster-Hold-Distinct-Clean-Stage-V3-Proof.json';CLEAN_SHA='345b0a7667392e8a7c7e5c44ba52d407dd25ce8e8c5a0c978ca1eb64f18226ab'
PERMIT='ROOT_GRANTED_SWEETGUM_V21_ONE_BOUNDED_REPAIRED_AGE_ROOT_TAPER_EXACT_CLEAN_STAGE_AUTHOR_OR_FULL_STOCK_ONLY'
NAME='American-Sweetgum-V21-Physical-Root-Taper.blend';ARN='American-Sweetgum-V21-Physical-Root-Taper.author.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable source '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 for n in ('candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 a=p.parse_args();need(sha(H)==H_SHA,'exact original native guard helper');hs={'__name__':'root_sweetgum_v21_taper_helper','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs)
 need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'unchanged official author/reopen caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);stage=hs['path_dir'](b/'native-source-stage-v1-exact-clean-optic-v3');cache=hs['path_dir'](b/'source-cache-v1');bark=hs['path_dir'](b/'bark-source-cache-v1')
 dirs=(out,work,stage,cache,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint output and immutable source')
 m=b/'sweetgum-v2-bark-author/American-Sweetgum-V2-Evaluated-Age-Bark.blend';ar=m.with_name('American-Sweetgum-V2-Evaluated-Age-Bark.author.json');ag=b/'sweetgum-v2-bark-author-state/Native-Sweetgum-V2-Bark-Author-Guard.json';st=b/'sweetgum-v2-bark-stock/Native-V2-Full-Readback.json';sg=b/'sweetgum-v2-bark-stock-state/Native-Sweetgum-V2-Bark-Full-Stock-Guard.json';bs=b/'native-rooted-reconstruction-static-v1/Native-Static-Readback.json'
 sources={H:H_SHA,A:A_SHA,S:S_SHA,CLEAN:CLEAN_SHA,AUDIT:AUDIT_SHA,CHART:CHART_SHA,m:MASTER,ar:AUTHOR,ag:AG,st:STOCK,sg:SG,bs:BASE_STATIC,**DEPS}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'source inputs cannot be output')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged resource floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items())and sha(hs['S'])==hs['NATIVE_SHA'],'all exact actual source and official runtime dependencies');hs['verify_input'](stage,cache,bark)
  au=read(ar,AUTHOR);g=read(ag,AG);s=read(st,STOCK);h=read(sg,SG);need(au['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author'and s['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-independent-full-stock'and au['output_sha256']==g['candidate_sha256']==s['actual_master_sha256']==h['candidate_sha256']==MASTER and h['actual_full_stock_sha256']==STOCK and g['result']==h['result']=='success'and s['source_unchanged']and s['actual_failed_old_null_driver_replaced_with_verified_shader_field']and s['all_actual_evaluated_material_age_vertices_match_scene'],'actual V2 independently full-stocked repaired material gate')
  cp=read(CLEAN,CLEAN_SHA);need(cp['original_expected_files_all_exact']and cp['distinct_clean_stage_roster_manifest_sha256']=='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb','exact distinct independently reproduced clean stage source')
 def candidate():
  need(all(q is not None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'explicit actual candidate author guard')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact actual new candidate')
  au=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(au['schema']=='anuxeve.sweetgum.visible-root-taper-v21-after-repaired-age-bark-native-author'and au['source_parent_sha256']==MASTER and au['source_repaired_material_full_stock_sha256']==STOCK and au['output_sha256']==a.candidate_sha and au['source_unchanged']and g['schema']=='anuxeve.sweetgum.v21-root-taper-native-bounded-author-guard'and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','exact actual V21 native root taper lineage')
  return c,ca,cg,au
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(all(q is None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'new author from exact full repaired V2 only')
   c=out/NAME;ca=out/ARN;cmd=common+[str(A),'--','--master',str(m),'--master-sha',MASTER,'--cache',str(cache),'--bark',str(bark),'--stage',str(stage),'--audit',str(AUDIT),'--chart-proof',str(CHART),'--chart-proof-sha',CHART_SHA,'--material-author',str(ar),'--material-author-sha',AUTHOR,'--material-full-stock',str(st),'--material-full-stock-sha',STOCK,'--output',str(c),'--receipt',str(ca)]
   lg,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'one actual fresh native taper author')
   v=json.loads(ca.read_bytes());src=json.loads(AUDIT.read_bytes());need(v['schema']=='anuxeve.sweetgum.visible-root-taper-v21-after-repaired-age-bark-native-author'and v['source_parent_sha256']==MASTER and v['source_repaired_material_full_stock_sha256']==STOCK and v['output_sha256']==sha(c)and v['source_unchanged']and [q['sha256']for q in v['actual_native_shape_keys']]==[q['new_full_sha256']for q in src['changed_rows']],'actual all20 reauthored native root keys and fully stocked source')
   r={'schema':'anuxeve.sweetgum.v21-root-taper-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'source_parent_sha256':MASTER,'actual_parent_full_stock_sha256':STOCK,'source_audit_sha256':AUDIT_SHA,'source_chart_sha256':CHART_SHA,'source_author_sha256':A_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'One actual distinct physically tapered root candidate author; full independent stock and optical required.'};path=work/'Native-Sweetgum-V21-Root-Taper-Author-Guard.json'
  else:
   c,ca,cg,au=candidate();q=out/'Native-V21-Root-Taper-Full-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--baseline-static',str(bs),'--out',str(q)]
   lg,t,rss=hs['run'](cmd,'reopen',work);verify();candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'fresh independent full native taper stock')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.sweetgum.v21.root-taper-evaluated-age-independent-full-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['actual_repaired_material_parent_sha256']==MASTER and v['source_unchanged']and v['actual_original_face_topology_and_roles_exact']and v['all_actual_evaluated_material_age_vertices_match_scene']and v['actual_failed_old_null_driver_replaced_with_verified_shader_field']and v['actual_native_shape_key_sha256s']==[x['sha256']for x in au['actual_native_shape_keys']],'actual independent native root geometry + material evaluated age full stock')
   r={'schema':'anuxeve.sweetgum.v21-root-taper-native-bounded-full-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_full_stock_sha256':sha(q),'source_parent_sha256':MASTER,'source_stock_sha256':S_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual independent full native taper geometry plus corrected material age; optical/artist acceptance separate.'};path=work/'Native-Sweetgum-V21-Root-Taper-Full-Stock-Guard.json'
  with path.open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in r.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
