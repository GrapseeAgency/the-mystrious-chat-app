"""Root-only one actual V54 integrated physical cortex/soil optic after exact corrected explicit independent full native stock. Preserve first stock preflight hold; no fallback or fixed stale stock path.
Same original Ginkgo V3 camera, pixel rays, ROI, render/cap supervisor;
global root-only native lock. No material edits or save.
"""
import argparse,fcntl,hashlib,json,os,re,shutil,struct,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;G=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo'
HELPER=R/'pair-v3-native-film-stage/rare_v3_film_guard.py';HELPER_SHA='ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643'
OLD_STOCK=G/'guard_reconstructed_ginkgo_stock_no_bytecode_local.py';OLD_STOCK_SHA='e7a8a48adc6f716b81dcf5ebf9148b3ca4c6cf57bac4410b2ddda16489940936'
ROOT_WRAPPER=D/'guard_ginkgo_v54_integrated_cortex_soil_author_stock_exact_clean_stage_v2.py';ROOT_WRAPPER_SHA='e19ca9d5f2e8a169af68ecdd96e56bdb3e9a4056707e6a8b653f35dbfbfb983c'
SCRIPT=D/'render_ginkgo_v54_integrated_cortex_soil_same_rays.py';SCRIPT_SHA='ef968a6c40f6700872b6866e0452c50730b0e43556317f3c2eb3c3366a15c263'
PLAN=G/'Ginkgo-V3-Root-Bark-Original-Ray-Plan.json';PLAN_SHA='d536f305cd2533b9f0dc39fdca265a2b524198da09b995c189840e6d982f6ef5'
REVIEW=R/'ginkgo_cambial_close_review_plan_v51.json';REVIEW_SHA='f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd'
CLEAN=R/'ginkgo-visible-root-taper-v4/Ginkgo-V46-Optic-Stage-Roster-Hold-Distinct-Clean-Source-Proof.json';CLEAN_SHA='d7f93e30faf2b50d33a26628ecfeeea44da01e0def005853dd4ff65baebd9514'
BASE='c5210795f11ca216344755d96bfd94eae059799272d0363eaf3448f27d0c935c';BASE_STOCK='5c5c524f4242a3d6a2dd2c69b17d557f3a8ee4b04edd6dc0399660862fbc0b67'

PERMIT='ROOT_GRANTED_GINKGO_V54_ONE_NEW_FULL_STOCKED_EXPLICIT_CORRECTED_INTEGRATED_CORTEX_SOIL_EXACT_CLEAN_STAGE_SAME_RAY_OPTIC_ONLY'
def need(x,msg):
 if not x:raise RuntimeError(msg)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact immutable source '+p.name);return json.loads(p.read_bytes())
def info(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def main():
 sys.dont_write_bytecode=True;p=argparse.ArgumentParser()
 p.add_argument('--permit',choices=(PERMIT,),required=True);p.add_argument('--mode',choices=('matched-root-bark','whole-young'),required=True)
 for n in ('base','out','state','stock-path','stock-guard-path'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','author-guard-sha','stock-sha','stock-guard-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args();MASTER=a.master_sha;AUTHOR=a.author_sha;AUTHOR_GUARD=a.author_guard_sha;need(sha(HELPER)==HELPER_SHA and sha(OLD_STOCK)==OLD_STOCK_SHA and sha(ROOT_WRAPPER)==ROOT_WRAPPER_SHA and sha(CLEAN)==CLEAN_SHA,'exact official native supervisors and distinct clean source proof')
 hs={'__name__':'root_v41_same_ray_optical_helper','__file__':str(HELPER)};exec(compile(HELPER.read_bytes(),str(HELPER),'exec'),hs)
 gs={'__name__':'ginkgo_v3_source_stock_helper','__file__':str(OLD_STOCK)};exec(compile(OLD_STOCK.read_bytes(),str(OLD_STOCK),'exec'),gs)
 exe=hs['runtime']();need(hs['NATIVE_SHA']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'and hs['AS']['proof']==6*1024**3 and hs['WALL']['proof']==150 and hs['FILES']['proof']==4_000_000 and hs['RSS_EARLY_KIB']==2368*1024,'unchanged official optical limits')
 b=gs['path_dir'](a.base);out=gs['path_dir'](a.out,True);work=gs['path_dir'](a.state,True);cache=gs['path_dir'](b/'ginkgo-source-cache-v3');stage=gs['path_dir'](b/'ginkgo-native-source-stage-v3-exact-clean-optic-v46-no-bytecode');bark=gs['path_dir'](b/'ginkgo-bark-source-cache-v3')
 dirs=(out,work,cache,stage,bark);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs)for y in dirs[i+1:]),'fresh disjoint output/state and source inputs')
 master=b/'ginkgo-v54-integrated-cortex-soil-author/Autumn-Gold-Ginkgo-V54-Integrated-Cortex-Soil.blend';ar=master.with_name('Autumn-Gold-Ginkgo-V54-Integrated-Cortex-Soil.author.json');ag=b/'ginkgo-v54-integrated-cortex-soil-author-state/Native-Ginkgo-V54-Integrated-Cortex-Soil-Author-Guard.json'
 st=gs['safe_file'](a.stock_path);sg=gs['safe_file'](a.stock_guard_path);rs=b/'ginkgo-v46-rounded-root-stock/Native-V46-Rounded-Root-Full-Readback.json';need(st.name=='Native-V54-Full-Readback.json' and sg.name=='Native-Ginkgo-V54-Integrated-Cortex-Soil-Full-Stock-Guard.json' and st.parent!=b/'ginkgo-v54-integrated-cortex-soil-stock' and sg.parent!=b/'ginkgo-v54-integrated-cortex-soil-stock-state','actual distinct corrected stock paths; original held preflight paths cannot qualify')
 need(all(out not in x.resolve().parents and work not in x.resolve().parents for x in (master,ar,ag,st,sg,rs,HELPER,OLD_STOCK,ROOT_WRAPPER,SCRIPT,PLAN,REVIEW)),'source cannot be output')
 need(os.uname().machine=='x86_64' and int(re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(work).free>=100*1024**2,'unchanged optical floors')
 def verify():
  need(sha(HELPER)==HELPER_SHA and sha(OLD_STOCK)==OLD_STOCK_SHA and sha(ROOT_WRAPPER)==ROOT_WRAPPER_SHA and sha(SCRIPT)==SCRIPT_SHA and sha(PLAN)==PLAN_SHA and sha(REVIEW)==REVIEW_SHA and hs['runtime']()==exe,'exact pinned original ray/script and runtime sources')
  cp=read(CLEAN,CLEAN_SHA);need(cp['actual_original_expected_files_all_exact']and cp['actual_unmodified_official_verify_input_passed']and cp['actual_distinct_clean_no_bytecode_manifest_sha256']=='5097c42924ba67e92829f7cdb4a5298147c1c33821a0a88412d2310eabbbd24f','actual independently recreated exact clean source stage');gs['verify_input'](stage,cache,bark);need(sha(master)==MASTER,'exact actual Ginkgo V41 native candidate')
  au=read(ar,AUTHOR);g=read(ag,AUTHOR_GUARD);s=read(st,a.stock_sha);h=read(sg,a.stock_guard_sha)
  r=read(rs,BASE_STOCK);need(r['actual_master_sha256']==BASE and r['all_actual_evaluated_material_age_vertices_match_scene']and r['actual_failed_old_null_driver_replaced_with_verified_shader_field'],'actual exact full V46 age-field parent')
  need(au['schema']=='anuxeve.ginkgo.v54.integrated-cortex-soil-native-author'and au['output_sha256']==MASTER and au['source_parent_sha256']==BASE and au['source_unchanged']and g['schema']=='anuxeve.ginkgo.v54-integrated-cortex-soil-native-bounded-author-guard'and g['candidate_sha256']==MASTER and g['candidate_author_sha256']==AUTHOR and g['result']=='success','actual exact bounded integrated physical cortex+soil author lineage')
  need(s['schema']=='anuxeve.ginkgo.v54.integrated-cortex-soil-independent-full-native-stock'and s['actual_master_sha256']==MASTER and s['actual_author_sha256']==AUTHOR and s['actual_parent_v46_stock_sha256']==BASE_STOCK and s['actual_parent_v46_master_sha256']==BASE and s['source_unchanged']and s['actual_original_mother_bark_age_and_geometry_retained']and s['actual_original_native_soil_retained']and au['source_plan_sha256']=='41e4964b8d30f0438ec993fe329e85b854607976234d89339440f92d1d73c9d5'and au['actual_integrated_physical_soil_proof_sha256']==s['actual_integrated_physical_soil_proof_sha256']=='9fc9afe1f70bedee22107669f461c8725013116f2a5e7865f0e7416f9098e02d'and s['actual_native_cortex_verts']==5124 and s['actual_native_cortex_faces']==4880 and len(s['actual_native_cortex_shape_keys'])==20 and len(s['actual_integrated_soil_native_frames'])==4 and all(x['strict_plate_vs_actual_native_wood_crossing_count']==0 and x['strict_actual_native_plate_pair_crossing_count']==0 for x in s['actual_native_evaluated_frames']) and h['schema']=='anuxeve.ginkgo.v54-integrated-cortex-soil-native-bounded-full-stock-guard'and h['result']=='success'and h['candidate_sha256']==MASTER and h['actual_full_stock_sha256']==a.stock_sha and h['candidate_author_guard_sha256']==AUTHOR_GUARD,'exact actual independently stocked V54 integrated physical cortex, original mother age and physical soil')
 with Path('/tmp/anuxeve-native.lock').open('a')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);verify();raw=work/'raw';raw.mkdir(mode=0o700)
  cmd=[str(exe),'--background','--factory-startup','--disable-autoexec','-t','2',str(master),'--python-exit-code','17','--python',str(SCRIPT),'--','--mode',a.mode,'--raw',str(raw),'--cache',str(cache),'--plan',str(PLAN),'--review',str(REVIEW),'--master-sha',MASTER,'--author',str(ar),'--author-sha',AUTHOR,'--stock',str(st),'--stock-sha',a.stock_sha,'--rounded-stock',str(rs),'--rounded-stock-sha',BASE_STOCK]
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
  receipt={'schema':'anuxeve.ginkgo.v54-integrated-cortex-soil-explicit-corrected-stock-exact-clean-stage-one-new-matched-ray-native-optic-guard','result':'success','mode':a.mode,'frame':frame,'actual_master_sha256':MASTER,'actual_author_sha256':AUTHOR,'actual_stock_sha256':a.stock_sha,'actual_stock_guard_sha256':a.stock_guard_sha,'original_ray_plan_sha256':PLAN_SHA,'distinct_clean_stage_proof_sha256':CLEAN_SHA,'actual_clean_png':{'name':name,**info(dst)},'actual_raw_witness_sha256':sha(w),'actual_filtered_scanline_sha256':scan,'actual_same_idat_sha256':idat,'removed_nonimage_ancillary':removed,'actual_source_projection':r['actual_source_projection'],'actual_camera':r['camera'],'wall_s':t,'sampled_peak_rss_kib':rss,'effective_guard':lg.guard,'scope':'Actual same-ray V54 physical cortical relief geometry with actual variable root soil and original rounded mother; artistic acceptance distinct.'}
  q=out/'Native-V54-Integrated-Cortex-Soil-Optic-Guard-Receipt.json'
  with q.open('x')as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
  print(json.dumps({'actual_optic_png_sha256':sha(dst),'actual_optic_guard_sha256':sha(q),'wall_s':t},sort_keys=True),flush=True)
if __name__=='__main__':main()
