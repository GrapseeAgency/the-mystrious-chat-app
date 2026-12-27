"""Root-only one actual V4.1 geometry optic after independent native stock.
Same original Ginkgo V3 camera, pixel rays, ROI, render/cap supervisor;
global root-only native lock. No material edits or save.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,struct,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v1'
HELPER=R/'pair-v3-native-film-stage/rare_v3_film_guard.py';HELPER_SHA='ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643'
OLD_STOCK=G/'guard_reconstructed_sweetgum_stock_after_pure_postvalidation.py';OLD_STOCK_SHA='4420541aa9922d8ad9b32fc4b94cd4c34eb30567feeec89364e63d49c2ff98bb'
ROOT_WRAPPER=R/'sweetgum-visible-root-taper-v2/guard_sweetgum_v22_rounded_root_exact_clean_stage_author_stock.py';ROOT_WRAPPER_SHA='5093b1ade6493650d4675e0d83f532cf311b9a5ac52c2dd90f03990c82440104'
SCRIPT=D/'render_sweetgum_v22_rounded_root_same_rays.py';SCRIPT_SHA='e32193688429b9e4ceb7a0b4356139dfae7fd833da9d4396b90d19d36490daa6'
PLAN=R/'paired-native-r10C-decisive-root-bark-same-rays-source/sweetgum-R10C-Decisive-Root-Crest-Bark-Original-Ray-Plan.json';PLAN_SHA='e451d46e1ac1e14b6dc7798a7188ac57f8118950a867faea53913a6aa984ab4e'
REVIEW=R/'paired-r6-side-root-mantle-matched-optical-source/cambial_close_review_plan_v2.json';REVIEW_SHA='77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755'
BASE='71496ce1369d56bb9043e3affd0d8c6e17884f4698ffe9d2fd522ac3e447bd01'

CLEAN_PROOF=D/'Sweetgum-V2-Optic-PreNative-Roster-Hold-Distinct-Clean-Stage-V3-Proof.json';CLEAN_PROOF_SHA='345b0a7667392e8a7c7e5c44ba52d407dd25ce8e8c5a0c978ca1eb64f18226ab'
CLEAN_SRC=D/'prepare_sweetgum_v2_optic_exact_clean_source_stage_v3.py';CLEAN_SRC_SHA='4ff993dfc2fdb6fd688268536d7158f71edd991a0e7e54145a50fb76be142647'
PERMIT='ROOT_GRANTED_SWEETGUM_V22_ONE_FULL_STOCKED_ROUNDED_ROOT_SAME_RAY_OPTIC_EXACT_CLEAN_STAGE_ONLY'
def need(x,msg):
 if not x:raise RuntimeError(msg)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable source '+p.name);return json.loads(p.read_bytes())
def info(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser()
 p.add_argument('--permit',choices=(PERMIT,),required=True);p.add_argument('--mode',choices=('matched-root-bark','whole-young'),required=True)
 for n in ('base','out','state'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','author-guard-sha','stock-sha','stock-guard-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args();MASTER=a.master_sha;AUTHOR=a.author_sha;AUTHOR_GUARD=a.author_guard_sha;need(sha(HELPER)==HELPER_SHA and sha(OLD_STOCK)==OLD_STOCK_SHA and sha(ROOT_WRAPPER)==ROOT_WRAPPER_SHA,'exact official native supervisors')
 hs={'__name__':'root_sweetgum_v2_same_ray_optical_helper','__file__':str(HELPER)};exec(compile(HELPER.read_bytes(),str(HELPER),'exec'),hs)
 gs={'__name__':'sweetgum_v1_source_stock_helper','__file__':str(OLD_STOCK)};exec(compile(OLD_STOCK.read_bytes(),str(OLD_STOCK),'exec'),gs)
 exe=hs['runtime']();need(hs['NATIVE_SHA']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'and hs['AS']['proof']==6*1024**3 and hs['WALL']['proof']==150 and hs['FILES']['proof']==4_000_000 and hs['RSS_EARLY_KIB']==2368*1024,'unchanged official optical limits')
 b=gs['path_dir'](a.base);out=gs['path_dir'](a.out,True);work=gs['path_dir'](a.state,True);cache=gs['path_dir'](b/'source-cache-v1');stage=gs['path_dir'](b/'native-source-stage-v1-exact-clean-optic-v3');bark=gs['path_dir'](b/'bark-source-cache-v1')
 oldout=gs['path_dir'](b/'sweetgum-v2-bark-matched-root-optic');oldstate=gs['path_dir'](b/'sweetgum-v2-bark-matched-root-optic-state')
 need(not list(oldout.iterdir()) and not list(oldstate.iterdir()),'prior exact pre-native roster hold remains empty, no retry/overwrite')
 dirs=(out,work,cache,stage,bark,oldout,oldstate);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint output/state and source inputs')
 master=b/'sweetgum-v22-rounded-root-author-eligible-v2/American-Sweetgum-V22-Rounded-Root-Shoulder.blend';ar=master.with_name('American-Sweetgum-V22-Rounded-Root-Shoulder.author.json');ag=b/'sweetgum-v22-rounded-root-author-eligible-v2-state/Native-Sweetgum-V22-Rounded-Root-Author-Guard.json'
 st=b/'sweetgum-v22-rounded-root-stock/Native-V22-Rounded-Root-Full-Readback.json';sg=b/'sweetgum-v22-rounded-root-stock-state/Native-Sweetgum-V22-Rounded-Root-Full-Stock-Guard.json'
 need(all(out not in x.resolve().parents and work not in x.resolve().parents for x in (master,ar,ag,st,sg,HELPER,OLD_STOCK,ROOT_WRAPPER,SCRIPT,PLAN,REVIEW)),'source cannot be output')
 need(os.uname().machine=='x86_64' and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged optical floors')
 def verify():
  need(sha(HELPER)==HELPER_SHA and sha(OLD_STOCK)==OLD_STOCK_SHA and sha(ROOT_WRAPPER)==ROOT_WRAPPER_SHA and sha(SCRIPT)==SCRIPT_SHA and sha(PLAN)==PLAN_SHA and sha(REVIEW)==REVIEW_SHA and hs['runtime']()==exe and sha(CLEAN_SRC)==CLEAN_SRC_SHA and sha(CLEAN_PROOF)==CLEAN_PROOF_SHA,'exact pinned original ray/script/runtime and distinct clean stage source proof')
  cp=read(CLEAN_PROOF,CLEAN_PROOF_SHA);need(cp['original_expected_files_all_exact'] and cp['distinct_clean_stage_roster_manifest_sha256']=='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb' and cp['prior_pre_native_held_output_empty'] and cp['prior_pre_native_held_state_empty'] and not list(oldout.iterdir()) and not list(oldstate.iterdir()),'exact prior roster hold retained / distinct cold-reproduced stage')
  gs['verify_input'](stage,cache,bark);need(sha(master)==MASTER,'exact actual Sweetgum V2 native candidate')
  au=read(ar,AUTHOR);g=read(ag,AUTHOR_GUARD);s=read(st,a.stock_sha);h=read(sg,a.stock_guard_sha)
  need(au['schema']=='anuxeve.sweetgum.visible-root-taper-v22-after-repaired-age-bark-native-author'and au['output_sha256']==MASTER and au['source_parent_sha256']==BASE and g['schema']=='anuxeve.sweetgum.v22-rounded-root-native-bounded-author-guard'and g['candidate_sha256']==MASTER and g['candidate_author_sha256']==AUTHOR and g['result']=='success','exact actual bounded root author lineage')
  need(s['schema']=='anuxeve.sweetgum.v22.rounded-root-evaluated-age-independent-full-stock'and s['actual_master_sha256']==MASTER and s['actual_author_sha256']==AUTHOR and s['source_unchanged']and s['actual_original_face_topology_and_roles_exact']and s['actual_rounded_root_source_sha256']=='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b'and s['all_actual_evaluated_material_age_vertices_match_scene']and s['actual_failed_old_null_driver_replaced_with_verified_shader_field']and len(s['actual_native_shape_key_sha256s'])==20 and h['schema']=='anuxeve.sweetgum.v22-rounded-root-native-bounded-full-stock-guard'and h['result']=='success'and h['candidate_sha256']==MASTER and h['actual_full_stock_sha256']==a.stock_sha and h['candidate_author_guard_sha256']==AUTHOR_GUARD,'exact actual independently stocked Sweetgum V2 rooted geometry and repaired age material')
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();raw=work/'raw';raw.mkdir(mode=0o700)
  cmd=[str(exe),'--background','--factory-startup','--disable-autoexec','-t','2',str(master),'--python-exit-code','17','--python',str(SCRIPT),'--','--mode',a.mode,'--raw',str(raw),'--cache',str(cache),'--plan',str(PLAN),'--review',str(REVIEW),'--master-sha',MASTER,'--author',str(ar),'--author-sha',AUTHOR,'--stock',str(st),'--stock-sha',a.stock_sha]
  failure=None
  try:lg,t,rss=hs['run'](cmd,'proof',work)
  except BaseException as ex:failure=ex
  verify()
  if failure:raise failure
  w=raw/'Native-Optic-Witness.json';r=json.loads(w.read_text());name=r['raw_png']['name'];pic=raw/name;frame=506 if a.mode=='matched-root-bark'else 82;dims=[225,213]if a.mode=='matched-root-bark'else[384,682]
  need(set(q.name for q in raw.iterdir())=={w.name,name}and lg.shots==[{'frame':frame,'file':name,'sha256':sha(pic)}]and r['native_master_sha256']==MASTER and r['source_unchanged']and r['resolution']==dims and r['raw_png']=={'name':name,**info(pic)},'actual exact one native optic and witness')
  if a.mode=='matched-root-bark':
   j=json.loads(PLAN.read_text())
   need(r['camera']==j['old_native_camera'] and r['camera']['lens_mm']==40. and r['camera']['sensor_height_mm']==24. and r['original_full_integer_ray_lattice']==[768,512]and r['integer_bottom_origin_roi']==[274,129,499,342]and r['samples']==16,'exact Sweetgum original same-ray ROI')
  else:need(r['camera']['lens_mm']==43. and r['samples']==12,'actual original young portrait')
  hs['W'],hs['H']=dims;clean,idat,scan,removed=hs['clean_png'](pic.read_bytes());dst=out/name
  with dst.open('xb')as f:f.write(clean)
  receipt={'schema':'anuxeve.sweetgum.v22-rounded-root-one-matched-ray-exact-clean-stage-native-optic-guard','result':'success','mode':a.mode,'frame':frame,'actual_master_sha256':MASTER,'actual_author_sha256':AUTHOR,'actual_stock_sha256':a.stock_sha,'actual_stock_guard_sha256':a.stock_guard_sha,'original_ray_plan_sha256':PLAN_SHA,'actual_clean_png':{'name':name,**info(dst)},'actual_raw_witness_sha256':sha(w),'actual_filtered_scanline_sha256':scan,'actual_same_idat_sha256':idat,'removed_nonimage_ancillary':removed,'actual_source_projection':r['actual_source_projection'],'actual_camera':r['camera'],'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'exact_distinct_clean_stage_proof_sha256':CLEAN_PROOF_SHA,'scope':'Actual same-ray physical rounded root V22 geometry with repaired original V2 species-specific age material; artistic acceptance distinct.'}
  q=out/'Native-V22-Rounded-Root-Optic-Guard-Receipt.json'
  with q.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'actual_optic_png_sha256':sha(dst),'actual_optic_guard_sha256':sha(q),'wall_s':t},sort_keys=True),flush=True)
if __name__=='__main__':main()
