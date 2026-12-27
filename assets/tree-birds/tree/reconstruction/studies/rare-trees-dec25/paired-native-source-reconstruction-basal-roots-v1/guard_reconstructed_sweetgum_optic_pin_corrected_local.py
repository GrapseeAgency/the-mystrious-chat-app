#!/usr/bin/env python3
"""One actual local Sweetgum proof after exact new native author and both
independent stock scopes. Reuses exact official prior optical supervisor:
6GiB AS/150s/2CPU/2368MiB RSS/4MB, seccomp no-network and OIDN CPU. Root
coordination only. Historical source optics restored from ordinary text;
no old PNG is reconstructed or falsely compared."""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
D=Path(__file__).resolve().parent;B=D.parent
STOCK_GUARD="4420541aa9922d8ad9b32fc4b94cd4c34eb30567feeec89364e63d49c2ff98bb"
MASTER="d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8"
AUTHOR="5824ebd7a9b159461315838c6d832ed2422782c9577a9d1958a0db13f84bf13f"
POST="d8e3b6e219b503ac9fc18a33e13dd5ff09440f50fc2b89528fc6b8e5dc2ac219"
STAGE="90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb"
CACHE="6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb"
BARK="608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240"
PLAN=B/"paired-native-r10C-decisive-root-bark-same-rays-source/sweetgum-R10C-Decisive-Root-Crest-Bark-Original-Ray-Plan.json"
REVIEW=B/"paired-r6-side-root-mantle-matched-optical-source/cambial_close_review_plan_v2.json"
PLAN_SHA="e451d46e1ac1e14b6dc7798a7188ac57f8118950a867faea53913a6aa984ab4e"
REVIEW_SHA="77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755"
HELPER=B/"pair-v3-native-film-stage/rare_v3_film_guard.py"
HELPER_SHA="ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643"
RENDERER=D/"native_reconstructed_sweetgum_optic_pin_corrected.py";RENDERER_SHA="da00bcea1c3daf6e6a550342f63ae153ba63866d9242a9be9a7c08cea0d35325"
PERMIT="ROOT_GRANTED_SWEETGUM_RECONSTRUCTED_V1_ONE_STOCKED_OPTIC_ONLY"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def stock_receipt(p,h,scope,g,gh):
 need(p.is_file() and not p.is_symlink() and sha(p)==h and g.is_file() and not g.is_symlink() and sha(g)==gh,"exact actual stock receipt and supervisor")
 r=json.loads(p.read_bytes());s=json.loads(g.read_bytes())
 need(r["scope"]==scope and r["master_sha256"]==MASTER and r["source_unchanged"] and r["actual_source_cache_sha256"]==CACHE and r["actual_source_bark_cache_sha256"]==BARK and
 s["schema"]=="anuxeve.sweetgum.reconstructed-basal-roots-v1.native-stock-guard" and s["result"]=="success" and s["scope"]==scope and s["master_sha256"]==MASTER and s["actual_stock_sha256"]==h and s["source_stage_sha256"]==STAGE and s["source_cache_sha256"]==CACHE and s["source_bark_cache_sha256"]==BARK,
 "actual independently reopened same native candidate")
 return r,s
def main():
 p=argparse.ArgumentParser();p.add_argument("--permit",choices=(PERMIT,),required=True);p.add_argument("--mode",choices=("matched-root-bark","whole-young"),required=True)
 for n in ("stage","cache","bark","master","author","author-postvalidation","static","static-guard","lifecycle","lifecycle-guard","out","state"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("static-sha","static-guard-sha","lifecycle-sha","lifecycle-guard-sha"):p.add_argument("--"+n,required=True)
 a=p.parse_args();sys.dont_write_bytecode=True
 gp=D/"guard_reconstructed_sweetgum_stock_after_pure_postvalidation.py";need(sha(gp)==STOCK_GUARD and sha(HELPER)==HELPER_SHA and sha(RENDERER)==RENDERER_SHA and sha(PLAN)==PLAN_SHA and sha(REVIEW)==REVIEW_SHA,"exact ordinary proof source")
 gs={"__name__":"root_stock_binding","__file__":str(gp)};exec(compile(gp.read_bytes(),str(gp),"exec"),gs)
 hs={"__name__":"exact_official_optical_supervisor","__file__":str(HELPER)};exec(compile(HELPER.read_bytes(),str(HELPER),"exec"),hs)
 exe=hs["runtime"]();need(hs["NATIVE_SHA"]=="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4" and hs["AS"]["proof"]==6*1024**3 and hs["WALL"]["proof"]==150 and hs["FILES"]["proof"]==4_000_000 and hs["RSS_EARLY_KIB"]==2368*1024,"unchanged exact native optical guard caps")
 stage=gs["path_dir"](a.stage);cache=gs["path_dir"](a.cache);bark=gs["path_dir"](a.bark);out=gs["path_dir"](a.out,True);work=gs["path_dir"](a.state,True)
 dirs=(stage,cache,bark,out,work)
 need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"fresh disjoint actual source and optical output/state")
 src=gs["safe_file"](a.master);ar=gs["safe_file"](a.author);ag=gs["safe_file"](a.author_postvalidation)
 inputs=(src,ar,ag,a.static,a.static_guard,a.lifecycle,a.lifecycle_guard,RENDERER,HELPER,PLAN,REVIEW,gp)
 need(all(out not in q.resolve().parents and work not in q.resolve().parents for q in inputs),"no output mounted as input")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(work).free>=100*1024**2,"same native optical host resource floors")
 def verify():
  gs["verify_input"](stage,cache,bark);gs["check_author"](src,ar,ag,MASTER,AUTHOR,POST)
  s,sg=stock_receipt(a.static,a.static_sha,"static",a.static_guard,a.static_guard_sha)
  l,lg=stock_receipt(a.lifecycle,a.lifecycle_sha,"lifecycle",a.lifecycle_guard,a.lifecycle_guard_sha)
  need(lg["actual_prior_static_sha256"]==a.static_sha and len(s["actual_static_source_stock"]["actual_20_native_shape_keys"])==20 and [x["frame"] for x in l["frames"]]==[1,82,233,382,447,506,552,566,585,615,640],"both actual source-static and original full lifecycle stock")
  need(hs["runtime"]()==exe and sha(gp)==STOCK_GUARD and sha(HELPER)==HELPER_SHA and sha(RENDERER)==RENDERER_SHA and sha(PLAN)==PLAN_SHA and sha(REVIEW)==REVIEW_SHA,"all source optics and runtime unchanged")
 verify();raw=work/"raw";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(src),"--python-exit-code","17","--python",str(RENDERER),"--",
      "--mode",a.mode,"--raw",str(raw),"--cache",str(cache),"--plan",str(PLAN),"--review",str(REVIEW)]
 fail=None
 try:lg,t,rss=hs["run"](cmd,"proof",work)
 except BaseException as e:fail=e
 verify()
 if fail is not None:raise fail
 w=raw/"Native-Optic-Witness.json";r=json.loads(w.read_bytes());name=r["raw_png"]["name"];pic=raw/name
 frame=506 if a.mode=="matched-root-bark" else 82;dims=[225,213] if a.mode=="matched-root-bark" else [384,682]
 need(set(q.name for q in raw.iterdir())=={name,w.name} and lg.shots==[{"frame":frame,"file":name,"sha256":sha(pic)}] and r["frame"]==frame and r["mode"]==a.mode and r["native_master_sha256"]==MASTER and r["source_unchanged"] is True and r["resolution"]==dims and r["raw_png"]=={"name":name,**info(pic)},"one exact actual native optic and witness")
 if a.mode=="matched-root-bark":
  plan=json.loads(PLAN.read_bytes());need(r["camera"]==plan["old_native_camera"] and r["original_full_integer_ray_lattice"]==[768,512] and r["integer_bottom_origin_roi"]==[274,129,499,342] and r["samples"]==16 and r["matched_historical_root_camera_and_rays"] is True,"exact actual historical root camera and integer rays")
 else:need(r["camera"]["lens_mm"]==43 and r["original_full_integer_ray_lattice"]==[384,682] and r["samples"]==12,"actual whole young authored portrait")
 hs["W"],hs["H"]=dims;clean,idat,scan,removed=hs["clean_png"](pic.read_bytes())
 dst=out/name
 with dst.open("xb") as f:f.write(clean)
 final={"schema":"anuxeve.sweetgum.reconstructed-basal-roots-v1.native-one-optic-guard","result":"success","mode":a.mode,"frame":frame,"native_master_sha256":MASTER,
        "actual_static_stock_sha256":a.static_sha,"actual_lifecycle_stock_sha256":a.lifecycle_sha,"historical_root_plan_sha256":PLAN_SHA,"source_optic_sha256":RENDERER_SHA,
        "actual_raw_witness_sha256":sha(w),"actual_clean_png":{"name":name,**info(dst)},"actual_same_idat_sha256":idat,"actual_filtered_scanline_sha256":scan,"removed_nonimage_ancillary":removed,
        "actual_source_projection":r["actual_source_projection"],"actual_camera":r["camera"],"actual_matched_historical_root_camera_and_rays":r["matched_historical_root_camera_and_rays"],
        "historical_png_pixels_unavailable":True,"wall_s":t,"sampled_peak_rss_kib":rss,"effective_guard":lg.guard,"scope":"Actual one local native optical candidate; independent matched camera evidence, not old PNG recovery, production/art acceptance or app proof."}
 rr=out/"Native-Optic-Guard-Receipt.json"
 with rr.open("x") as f:json.dump(final,f,indent=2,sort_keys=True);f.write("\n")
 print(json.dumps({"actual_optic_png_sha256":sha(dst),"actual_optic_receipt_sha256":sha(rr),"mode":a.mode,"wall_s":t},sort_keys=True),flush=True)
if __name__=="__main__":main()
