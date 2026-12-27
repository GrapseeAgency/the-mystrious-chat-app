"""Root-only one bounded actual V47 first-autumn native author OR one
independently reopened actual frame stock. True physical V451 soil/root
parent full stock, source nursery growth and 478 donor/trajectory lineage.
No uncontrolled native process, rendering, overwrite or waived frame.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent;R=P.parent
H=R/'paired-native-source-reconstruction-basal-roots-v1/guard_reconstructed_sweetgum_stock_after_pure_postvalidation.py';H_SHA='4420541aa9922d8ad9b32fc4b94cd4c34eb30567feeec89364e63d49c2ff98bb'
A=D/'apply_sweetgum_first_autumn_native_gn_v451_physical_soil_nursery.py';A_SHA='ba352b56ccf16f7134cadfcbd66e7392393c93eb37d7adc2ecb039096d8c4d8d'
S=D/'stock_sweetgum_first_autumn_native_gn_v451_physical_soil_nursery.py';S_SHA='5d0a79cfffd75b01886659af3bfedc1b5ad66a5d4b26896c372fec9970ac8c65'
PLAN=D/'Sweetgum-First-Autumn-Native-GN-Plan-v451-Rounded-Root-True-Soil-Correct-Nursery-Seating.json';PLAN_SHA='d9faaa4d36c1aac93aff39b2123602f7e5892b564fd5380f36342d16c50828b4'
CONT=D/'Sweetgum-Early-Descent-V451-Rounded-Root-Physical-Soil-Continuous-Source-Proof.json';CONT_SHA='a92ea2b2febfb8e6ad534b0a1dede873684b6b900e5b447c3672536ae68ebf88'
CLOCK=P/'sweetgum-Actual-Reconstructed-Saved-Clock-And-Donors.json';CLOCK_SHA='16ad06a22e877daec7e5b749456211c4e1430c54a2577a08490fe742d2cb686e'
NURSERY=R/'paired-nursery-live-growth-source-v1/Sweetgum-Actual-Nursery-Birth-Unfolding-V11-Source-Proof.json';NURSERY_SHA='571be4a75b82358da2f7f204da684eccb052c605cdb13a15ca711d4dfd735e90'
NS=R/'paired-nursery-live-growth-source-v1/apply_actual_pair_nursery_birth_unfolding_native.py';NS_SHA='51d5f033475212b5bcc77ef0a49cfc13b9d28a7678dbec3409ae539fa6f60718'
SOIL=R/'sweetgum-visible-root-taper-v2/Sweetgum-V221-Rounded-Root-Variable-Contact-Soil-Source-Proof.json';SOIL_SHA='034461b88c9283d28b9b46c02130cf58adc8631a97d876ca7025e6cecb7fd4ee'
PERMIT='ROOT_GRANTED_SWEETGUM_V451_ONE_BOUNDED_PHYSICAL_SOIL_FIRST_AUTUMN_AUTHOR_OR_FRAME_STOCK_ONLY'
NAME='American-Sweetgum-V451-Physical-Soil-Nursery-First-Autumn.blend';ARN='American-Sweetgum-V451-Physical-Soil-Nursery-First-Autumn.author.json'
FRAMES=(1,48,56,145,164,175,200,226,382)
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable source '+p.name);return json.loads(p.read_bytes())
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser();p.add_argument('--scope',choices=('author','stock'),required=True);p.add_argument('--permit',choices=(PERMIT,),required=True);p.add_argument('--frame',type=int,choices=FRAMES)
 for n in ('base','out','state','parent-master','parent-author','parent-author-guard','parent-stock','parent-stock-guard'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('parent-master-sha','parent-author-sha','parent-author-guard-sha','parent-stock-sha','parent-stock-guard-sha'):p.add_argument('--'+n,required=True)
 for n in ('candidate','candidate-author','candidate-author-guard'):p.add_argument('--'+n,type=Path)
 for n in ('candidate-sha','candidate-author-sha','candidate-author-guard-sha'):p.add_argument('--'+n)
 a=p.parse_args();need(sha(H)==H_SHA,'exact original root native helper');hs={'__name__':'root_ginkgo_v47_physical_autumn_helper','__file__':str(H)};exec(compile(H.read_bytes(),str(H),'exec'),hs)
 need(hs['AS']=={'author':5*1024**3,'reopen':6*1024**3}and hs['FILES']=={'author':80_000_000,'reopen':1_000_000}and hs['WALL']=={'author':210,'reopen':135}and hs['RSS_EARLY_KIB']==2368*1024,'unchanged official native caps')
 b=hs['path_dir'](a.base);out=hs['path_dir'](a.out,True);work=hs['path_dir'](a.state,True);stage=hs['path_dir'](b/'native-source-stage-v1-exact-clean-optic-v3');cache=hs['path_dir'](b/'source-cache-v1');bark=hs['path_dir'](b/'bark-source-cache-v1');dirs=(out,work,stage,cache,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint source and output')
 m=hs['safe_file'](a.parent_master);ar=hs['safe_file'](a.parent_author);ag=hs['safe_file'](a.parent_author_guard);st=hs['safe_file'](a.parent_stock);sg=hs['safe_file'](a.parent_stock_guard)
 sources={H:H_SHA,A:A_SHA,S:S_SHA,PLAN:PLAN_SHA,CONT:CONT_SHA,CLOCK:CLOCK_SHA,NURSERY:NURSERY_SHA,NS:NS_SHA,SOIL:SOIL_SHA,m:a.parent_master_sha,ar:a.parent_author_sha,ag:a.parent_author_guard_sha,st:a.parent_stock_sha,sg:a.parent_stock_guard_sha}
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in sources),'immutable previous source outside output')
 need(os.uname().machine=='x86_64'and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged native resource floors')
 def verify():
  need(all(q.is_file()and not q.is_symlink()and sha(q)==h for q,h in sources.items())and sha(hs['S'])==hs['NATIVE_SHA'],'all exact original source, actual physical soil parent and runtime');hs['verify_input'](stage,cache,bark)
  a0=read(ar,a.parent_author_sha);g=read(ag,a.parent_author_guard_sha);v=read(st,a.parent_stock_sha);h=read(sg,a.parent_stock_guard_sha)
  kind=v['schema'];ok=(kind=='anuxeve.sweetgum.v34.integrated-cork-soil-independent-full-native-stock' and a0['schema']=='anuxeve.sweetgum.v34.integrated-cork-soil-native-author' and g['schema']=='anuxeve.sweetgum.v34-integrated-cork-soil-native-bounded-author-guard' and h['schema']=='anuxeve.sweetgum.v34-integrated-cork-soil-native-bounded-full-stock-guard' and v['actual_integrated_physical_soil_proof_sha256']==SOIL_SHA and v['actual_original_mother_bark_age_and_geometry_retained']) or (kind=='anuxeve.sweetgum.v221.actual-physical-root-soil-microterrain-independent-full-stock' and a0['schema']=='anuxeve.sweetgum.v221.actual-physical-root-soil-microterrain-native-author' and g['schema']=='anuxeve.sweetgum.v221-physical-soil-native-bounded-author-guard' and h['schema']=='anuxeve.sweetgum.v221-physical-soil-native-bounded-full-stock-guard' and v['actual_new_source_grade_proof_sha256']==SOIL_SHA and v['actual_original_mother_geometry_preserved'] and v['actual_evaluated_soil_age_field_matches_scene']);need(ok and a0['output_sha256']==g['candidate_sha256']==v['actual_master_sha256']==h['candidate_sha256']==a.parent_master_sha and v['actual_author_sha256']==a.parent_author_sha and h['actual_full_stock_sha256']==a.parent_stock_sha and g['result']==h['result']=='success'and v['source_unchanged'],'actual full physical integrated/bare soil parent source gate')
  c=read(CONT,CONT_SHA);n=read(NURSERY,NURSERY_SHA);need(c['source_plan_sha256']==PLAN_SHA and c['actual_rows']==478 and c['all_continuous_early_root_terrain_clear']and not c['held_rows']and c['actual_new_physical_soil_source_proof_sha256']==SOIL_SHA and n['actual_original_release_scale_preserved_all']and n['actual_new_before_birth_visible_leaf_frames']==0,'actual full physical terrain early path and biological nursery source proof')
 def candidate():
  need(all(q is not None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual exact candidate author guard pins')
  c=hs['safe_file'](a.candidate);ca=hs['safe_file'](a.candidate_author);cg=hs['safe_file'](a.candidate_author_guard);need(c.name==NAME and ca.name==ARN and sha(c)==a.candidate_sha and all(out not in q.parents and work not in q.parents for q in (c,ca,cg)),'exact actual new candidate')
  au=read(ca,a.candidate_author_sha);g=read(cg,a.candidate_author_guard_sha);need(au['schema']=='anuxeve.sweetgum.native.first-autumn-v451-physical-soil-nursery-birth-author'and au['source_actual_physical_parent_sha256']==a.parent_master_sha and au['source_actual_physical_parent_stock_sha256']==a.parent_stock_sha and au['output_sha256']==a.candidate_sha and au['plan_sha256']==PLAN_SHA and g['schema']=='anuxeve.sweetgum.v451-first-autumn-native-bounded-author-guard'and g['candidate_sha256']==a.candidate_sha and g['candidate_author_sha256']==a.candidate_author_sha and g['result']=='success','actual new first autumn author exact lineage')
  return c,ca,cg
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();common=[str(hs['S']),'--background','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
  if a.scope=='author':
   need(a.frame is None and all(q is None for q in (a.candidate,a.candidate_sha,a.candidate_author,a.candidate_author_sha,a.candidate_author_guard,a.candidate_author_guard_sha)),'actual new author only')
   c=out/NAME;ca=out/ARN;cmd=common+[str(A),'--','--master',str(m),'--master-sha',a.parent_master_sha,'--plan',str(PLAN),'--continuous-proof',str(CONT),'--clock-proof',str(CLOCK),'--root-author',str(ar),'--root-author-sha',a.parent_author_sha,'--root-stock',str(st),'--root-stock-sha',a.parent_stock_sha,'--nursery-proof',str(NURSERY),'--stage',str(stage),'--output',str(c),'--receipt',str(ca)]
   lg,t,rss=hs['run'](cmd,'author',work);verify();need(set(q.name for q in out.iterdir())=={NAME,ARN}and 1024<c.stat().st_size<80_000_000,'one actual fresh first autumn native author')
   v=json.loads(ca.read_bytes());need(v['schema']=='anuxeve.sweetgum.native.first-autumn-v451-physical-soil-nursery-birth-author'and v['source_actual_physical_parent_sha256']==a.parent_master_sha and v['source_actual_physical_parent_stock_sha256']==a.parent_stock_sha and v['output_sha256']==sha(c)and v['plan_sha256']==PLAN_SHA and sum(x['first_autumn_rows']for x in v['actors'])==478 and [x['actual_nursery_count']for x in v['actual_native_early_nursery_frames']]==[0,5,10],'actual V47 new native source author exact donor count and early growth')
   r={'schema':'anuxeve.sweetgum.v451-first-autumn-native-bounded-author-guard','result':'success','candidate_sha256':sha(c),'candidate_author_sha256':sha(ca),'actual_parent_sha256':a.parent_master_sha,'actual_parent_full_stock_sha256':a.parent_stock_sha,'source_plan_sha256':PLAN_SHA,'source_continuous_proof_sha256':CONT_SHA,'source_nursery_proof_sha256':NURSERY_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual one author only; every independent frame and visual acceptance separate.'};path=work/'Native-Sweetgum-V451-First-Autumn-Author-Guard.json'
  else:
   need(a.frame is not None,'one actual independent frame required');c,ca,cg=candidate();q=out/f'Native-V451-First-Autumn-f{a.frame:04d}-Readback.json';cmd=common+[str(S),'--','--master',str(c),'--master-sha',a.candidate_sha,'--author',str(ca),'--author-sha',a.candidate_author_sha,'--plan',str(PLAN),'--parent-stock',str(st),'--parent-stock-sha',a.parent_stock_sha,'--nursery-proof',str(NURSERY),'--frame',str(a.frame),'--out',str(q)]
   lg,t,rss=hs['run'](cmd,'reopen',work);verify();candidate();need(set(x.name for x in out.iterdir())=={q.name}and q.stat().st_size<1_000_000,'one actual cold native frame output')
   v=json.loads(q.read_bytes());need(v['schema']=='anuxeve.sweetgum.native-first-autumn-v451-physical-soil-nursery-independent-frame-stock'and v['actual_master_sha256']==a.candidate_sha and v['actual_author_sha256']==a.candidate_author_sha and v['actual_parent_full_stock_sha256']==a.parent_stock_sha and v['actual_frame']==a.frame and v['source_unchanged'] and v['actual_native_source_ground_position_max_error_m']<.000035 and len(v['actual_native_current_ground_geometry_sha256'])==64 and len(v['actual_native_current_ground_age_sha256'])==64,'actual one exact independent native frame matrix source')
   r={'schema':'anuxeve.sweetgum.v451-first-autumn-native-bounded-frame-stock-guard','result':'success','candidate_sha256':a.candidate_sha,'candidate_author_sha256':a.candidate_author_sha,'candidate_author_guard_sha256':a.candidate_author_guard_sha,'actual_frame_stock_sha256':sha(q),'actual_frame':a.frame,'source_stock_sha256':S_SHA,'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'One actual independently reopened physical first autumn frame only; composed all nine source frames and optics separate.'};path=work/f'Native-Sweetgum-V451-First-Autumn-f{a.frame:04d}-Guard.json'
  with path.open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'scope':a.scope,'native_guard_sha256':sha(path),**{k:v for k,v in r.items()if k.endswith('sha256')or k=='wall_s'}},sort_keys=True),flush=True)
if __name__=='__main__':main()
