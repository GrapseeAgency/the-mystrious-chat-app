"""Root-only one actual V4.1 geometry optic after independent native stock.
Same original Ginkgo V3 camera, pixel rays, ROI, render/cap supervisor;
global root-only native lock. No material edits or save.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,struct,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo'
HELPER=R/'pair-v3-native-film-stage/rare_v3_film_guard.py';HELPER_SHA='ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643'
OLD_STOCK=G/'guard_reconstructed_ginkgo_stock_no_bytecode_local.py';OLD_STOCK_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
ROOT_WRAPPER=D/'guard_ginkgo_v46_rounded_root_author_stock.py';ROOT_WRAPPER_SHA='f31d461a5668dcfb8e25fb43505e281d77b496886ab5a8e5e083c448f392062d'
SCRIPT=D/'render_ginkgo_v46_rounded_root_same_rays.py';SCRIPT_SHA='c4b08ee7974f8ad6dffff395e18aa682721da0127b8b6e34a866d71bdb24dc0b'
PLAN=G/'Ginkgo-V3-Root-Bark-Original-Ray-Plan.json';PLAN_SHA='d536f305cd2533b9f0dc39fdca265a2b524198da09b995c189840e6d982f6ef5'
REVIEW=R/'ginkgo_cambial_close_review_plan_v51.json';REVIEW_SHA='f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd'
CLEAN=D/'Ginkgo-V46-Optic-Stage-Roster-Hold-Distinct-Clean-Source-Proof.json';CLEAN_SHA='d7f93e30faf2b50d33a26628ecfeeea44da01e0def005853dd4ff65baebd9514'
BASE='a7d4957a2940c0dc4d63a5b0b0a47b62dc4571d60ff3c119dd13b7527e4c61d1'

PERMIT='ROOT_GRANTED_GINKGO_V46_ONE_NEW_FULL_STOCKED_ROUNDED_ROOT_EXACT_CLEAN_STAGE_SAME_RAY_OPTIC_ONLY'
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
 a=p.parse_args();MASTER=a.master_sha;AUTHOR=a.author_sha;AUTHOR_GUARD=a.author_guard_sha;need(sha(HELPER)==HELPER_SHA and sha(OLD_STOCK)==OLD_STOCK_SHA and sha(ROOT_WRAPPER)==ROOT_WRAPPER_SHA and sha(CLEAN)==CLEAN_SHA,'exact official native supervisors and distinct clean source proof')
 hs={'__name__':'root_v41_same_ray_optical_helper','__file__':str(HELPER)};exec(compile(HELPER.read_bytes(),str(HELPER),'exec'),hs)
 gs={'__name__':'ginkgo_v3_source_stock_helper','__file__':str(OLD_STOCK)};exec(compile(OLD_STOCK.read_bytes(),str(OLD_STOCK),'exec'),gs)
 exe=hs['runtime']();need(hs['NATIVE_SHA']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'and hs['AS']['proof']==6*1024**3 and hs['WALL']['proof']==150 and hs['FILES']['proof']==4_000_000 and hs['RSS_EARLY_KIB']==2368*1024,'unchanged official optical limits')
 b=gs['path_dir'](a.base);out=gs['path_dir'](a.out,True);work=gs['path_dir'](a.state,True);cache=gs['path_dir'](b/'ginkgo-source-cache-v3');stage=gs['path_dir'](b/'ginkgo-native-source-stage-v3-exact-clean-optic-v46-no-bytecode');bark=gs['path_dir'](b/'ginkgo-bark-source-cache-v3')
 dirs=(out,work,cache,stage,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint output/state and source inputs')
 master=b/'ginkgo-v46-rounded-root-author/Autumn-Gold-Ginkgo-V46-Rounded-Root-Shoulder.blend';ar=master.with_name('Autumn-Gold-Ginkgo-V46-Rounded-Root-Shoulder.author.json');ag=b/'ginkgo-v46-rounded-root-author-state/Native-Ginkgo-V46-Rounded-Root-Author-Guard.json'
 st=b/'ginkgo-v46-rounded-root-stock/Native-V46-Rounded-Root-Full-Readback.json';sg=b/'ginkgo-v46-rounded-root-stock-state/Native-Ginkgo-V46-Rounded-Root-Full-Stock-Guard.json'
 need(all(out not in x.resolve().parents and work not in x.resolve().parents for x in (master,ar,ag,st,sg,HELPER,OLD_STOCK,ROOT_WRAPPER,SCRIPT,PLAN,REVIEW)),'source cannot be output')
 need(os.uname().machine=='x86_64' and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged optical floors')
 def verify():
  need(sha(HELPER)==HELPER_SHA and sha(OLD_STOCK)==OLD_STOCK_SHA and sha(ROOT_WRAPPER)==ROOT_WRAPPER_SHA and sha(SCRIPT)==SCRIPT_SHA and sha(PLAN)==PLAN_SHA and sha(REVIEW)==REVIEW_SHA and hs['runtime']()==exe,'exact pinned original ray/script and runtime sources')
  cp=read(CLEAN,CLEAN_SHA);need(cp['actual_original_expected_files_all_exact']and cp['actual_unmodified_official_verify_input_passed']and cp['actual_distinct_clean_no_bytecode_manifest_sha256']=='5097c42924ba67e92829f7cdb4a5298147c1c33821a0a88412d2310eabbbd24f','actual independently recreated exact clean source stage');gs['verify_input'](stage,cache,bark);need(sha(master)==MASTER,'exact actual Ginkgo V41 native candidate')
  au=read(ar,AUTHOR);g=read(ag,AUTHOR_GUARD);s=read(st,a.stock_sha);h=read(sg,a.stock_guard_sha)
  need(au['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-native-author'and au['output_sha256']==MASTER and au['source_parent_sha256']==BASE and g['schema']=='anuxeve.ginkgo.v46-rounded-root-native-bounded-author-guard'and g['candidate_sha256']==MASTER and g['candidate_author_sha256']==AUTHOR and g['result']=='success','exact actual bounded root author lineage')
  need(s['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-independent-full-stock'and s['actual_master_sha256']==MASTER and s['actual_author_sha256']==AUTHOR and s['source_unchanged']and s['actual_original_face_topology_and_roles_exact']and s['actual_source_root_proof_sha256']=='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'and s['all_actual_evaluated_material_age_vertices_match_scene']and s['actual_failed_old_null_driver_replaced_with_verified_shader_field']and len(s['actual_native_shape_key_sha256s'])==20 and h['schema']=='anuxeve.ginkgo.v46-rounded-root-native-bounded-full-stock-guard'and h['result']=='success'and h['candidate_sha256']==MASTER and h['actual_full_stock_sha256']==a.stock_sha and h['candidate_author_guard_sha256']==AUTHOR_GUARD,'exact actual independently stocked V41 root geometry')
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();raw=work/'raw';raw.mkdir(mode=0o700)
  cmd=[str(exe),'--background','--factory-startup','--disable-autoexec','-t','2',str(master),'--python-exit-code','17','--python',str(SCRIPT),'--','--mode',a.mode,'--raw',str(raw),'--cache',str(cache),'--plan',str(PLAN),'--review',str(REVIEW),'--master-sha',MASTER,'--author',str(ar),'--author-sha',AUTHOR,'--stock',str(st),'--stock-sha',a.stock_sha]
  failure=None
  try:lg,t,rss=hs['run'](cmd,'proof',work)
  except BaseException as ex:failure=ex
  verify()
  if failure:raise failure
  w=raw/'Native-Optic-Witness.json';r=json.loads(w.read_text());name=r['raw_png']['name'];pic=raw/name;frame=506 if a.mode=='matched-root-bark'else 82;dims=[288,252]if a.mode=='matched-root-bark'else[384,682]
  need(set(q.name for q in raw.iterdir())=={w.name,name}and lg.shots==[{'frame':frame,'file':name,'sha256':sha(pic)}]and r['native_master_sha256']==MASTER and r['source_unchanged']and r['resolution']==dims and r['raw_png']=={'name':name,**info(pic)},'actual exact one native optic and witness')
  if a.mode=='matched-root-bark':
   j=json.loads(PLAN.read_text());eye=list(struct.unpack('<3f',struct.pack('<3f',*j['source_original_shot']['eye'])))
   need(r['camera']['location']==eye and r['camera']['lens_mm']==42. and r['camera']['sensor_height_mm']==24. and r['original_full_integer_ray_lattice']==[768,512]and r['integer_bottom_origin_roi']==[250,66,538,318]and r['samples']==16,'exact Ginkgo original same-ray ROI')
  else:need(r['camera']['lens_mm']==43. and r['samples']==12,'actual original young portrait')
  hs['W'],hs['H']=dims;clean,idat,scan,removed=hs['clean_png'](pic.read_bytes());dst=out/name
  with dst.open('xb')as f:f.write(clean)
  receipt={'schema':'anuxeve.ginkgo.v46-rounded-root-exact-clean-stage-one-new-matched-ray-native-optic-guard','result':'success','mode':a.mode,'frame':frame,'actual_master_sha256':MASTER,'actual_author_sha256':AUTHOR,'actual_stock_sha256':a.stock_sha,'actual_stock_guard_sha256':a.stock_guard_sha,'original_ray_plan_sha256':PLAN_SHA,'distinct_clean_stage_proof_sha256':CLEAN_SHA,'actual_clean_png':{'name':name,**info(dst)},'actual_raw_witness_sha256':sha(w),'actual_filtered_scanline_sha256':scan,'actual_same_idat_sha256':idat,'removed_nonimage_ancillary':removed,'actual_source_projection':r['actual_source_projection'],'actual_camera':r['camera'],'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual same-ray physically rounded root V46 with same actual weathered V43 material; artistic acceptance distinct.'}
  q=out/'Native-V46-Rounded-Root-Optic-Guard-Receipt.json'
  with q.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'actual_optic_png_sha256':sha(dst),'actual_optic_guard_sha256':sha(q),'wall_s':t},sort_keys=True),flush=True)
if __name__=='__main__':main()
