#!/usr/bin/env python3
"""Derive independent static/lifecycle readback supervisor from exact new
author guard; same original 6GiB/135s/2CPU/RSS/no-network reopen limits.
No native launch."""
import argparse,hashlib
from pathlib import Path
AUTHOR="91fe84d58bd52eefd2f5ff593d36ab7ae2807567be5e2e3adc9a8aec1ff0b6e1"
TAIL=r'''
STOCK_SOURCE_SHA="9486d5cb84b4efad76a93200bf9799bf91269695d14eb63b2a6ac74726d3ae06"
STOCK_SRC=Path(__file__).resolve().parent/"native_reconstructed_sweetgum_stock.py"
STOCK_PERMIT="ROOT_GRANTED_SWEETGUM_RECONSTRUCTED_BASAL_ROOTS_V1_INDEPENDENT_STOCK_ONLY"
def check_author(src,ar,ag,master_sha,author_sha,guard_sha):
    need(src.name==NAME and sha(src)==master_sha,"actual local authored reconstruction master exact")
    ar,r=seal(ar,author_sha);ag,g=seal(ag,guard_sha)
    need(r["native_master_sha256"]==master_sha and r["edition"]=="native-source-reconstruction-basal-roots-v1" and r["exact_new_source_cache_sha256"]==CACHE_SHA and
         r["actual_rooted_bark_source"]["source_bark_cache_sha256"]==BARK_SHA and g["schema"]=="anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-guard" and
         g["result"]=="success" and g["source_stage_sha256"]==STAGE_SHA and g["source_cache_sha256"]==CACHE_SHA and g["source_bark_cache_sha256"]==BARK_SHA and
         g["blender_sha256"]==NATIVE_SHA and g["outputs"][src.name]=={"bytes":src.stat().st_size,"sha256":master_sha} and
         g["outputs"][ar.name]=={"bytes":ar.stat().st_size,"sha256":author_sha},"actual local author/guard/master binding")
def main():
    if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
        child([int(v)for v in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False);return
    p=argparse.ArgumentParser()
    p.add_argument("--permit",choices=(STOCK_PERMIT,),required=True);p.add_argument("--scope",choices=("static","lifecycle"),required=True)
    for n in ("stage","cache","bark","out","state","master","author","author-guard"):p.add_argument("--"+n,type=Path,required=True)
    for n in ("master-sha","author-sha","author-guard-sha"):p.add_argument("--"+n,required=True)
    p.add_argument("--static",type=Path);p.add_argument("--static-sha");p.add_argument("--static-guard",type=Path);p.add_argument("--static-guard-sha")
    a=p.parse_args();stage=path_dir(a.stage);cache=path_dir(a.cache);bark=path_dir(a.bark);out=path_dir(a.out,True);work=path_dir(a.state,True);src=safe_file(a.master);ar=safe_file(a.author);ag=safe_file(a.author_guard)
    dirs=(stage,cache,bark,out,work)
    need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]) and all(out not in q.parents and work not in q.parents for q in (src,ar,ag)),"disjoint immutable stock inputs/output/state")
    need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2 and sha(S)==NATIVE_SHA and sha(STOCK_SRC)==STOCK_SOURCE_SHA,"actual official pinned runtime, source and original floors")
    j=verify_input(stage,cache,bark);check_author(src,ar,ag,a.master_sha,a.author_sha,a.author_guard_sha)
    if a.scope=="static":
        need(all(x is None for x in (a.static,a.static_sha,a.static_guard,a.static_guard_sha)),"fresh independent static scope")
        expected=[0];name="Native-Static-Readback.json";static_binding=None
    else:
        sp,sr=seal(a.static,a.static_sha);sg,gr=seal(a.static_guard,a.static_guard_sha)
        need(sr["scope"]=="static" and sr["master_sha256"]==a.master_sha and sr["source_unchanged"] is True and
             gr["schema"]=="anuxeve.sweetgum.reconstructed-basal-roots-v1.native-stock-guard" and gr["scope"]=="static" and gr["master_sha256"]==a.master_sha and
             gr["actual_stock_sha256"]==a.static_sha and gr["source_stage_sha256"]==STAGE_SHA and gr["source_cache_sha256"]==CACHE_SHA and gr["source_bark_cache_sha256"]==BARK_SHA and gr["result"]=="success",
             "prior actual independent static success on exactly same new native")
        static_binding=(sp,sg);expected=[1,82,233,382,447,506,552,566,585,615,640];name="Native-Lifecycle-Readback.json"
    cmd=[str(S),"--background","--factory-startup","--disable-autoexec","-t","2",str(src),"--python-exit-code","17","--python",str(STOCK_SRC),"--","--scope",a.scope,
         "--species","sweetgum","--master-sha",a.master_sha,"--cache",str(cache),"--bark",str(bark),"--out",str(out)]
    failure=None
    try:lg,t,rss=run(cmd,"reopen",work)
    except BaseException as ex:failure=ex
    verify_input(stage,cache,bark);check_author(src,ar,ag,a.master_sha,a.author_sha,a.author_guard_sha)
    need(sha(S)==NATIVE_SHA and sha(STOCK_SRC)==STOCK_SOURCE_SHA,"exact immutable native stock source")
    if static_binding is not None:need(sha(static_binding[0])==a.static_sha and sha(static_binding[1])==a.static_guard_sha,"prior actual static evidence unchanged")
    if failure is not None:raise failure
    x=out/name;need({q.name for q in out.iterdir()}=={name} and lg.art ist is None and lg.shots==expected,"actual fresh stock scope declaration")
    need(safe_file(x)==x and 500<x.stat().st_size<120*1024,"bounded actual native stock receipt")
    r=json.loads(x.read_bytes())
    need(r["scope"]==a.scope and r["master_sha256"]==a.master_sha and r["source_unchanged"] is True and r["actual_source_cache_sha256"]==CACHE_SHA and r["actual_source_bark_cache_sha256"]==BARK_SHA,"actual exact stock binding")
    if a.scope=="static":
        sr=r["actual_static_source_stock"];need(len(sr["actual_20_native_shape_keys"])==20 and len(sr["actual_native_metric_bark_fields"])==4 and sr["native_topology"]["native_surface_vertices"]==290461 and sr["native_topology"]["native_closed_edges"]==598868 and sr["actual_native_role_materials_preserved"] is True,"whole actual static source/texture/geometry stock")
    else:
        need([q["frame"] for q in r["frames"]]==expected and r["anatomy_in_editable"]["native_connected_components"]==1 and len(r["anatomy_in_editable"]["native_root_burial_f506"])==7 and len(r["anatomy_in_editable"]["native_root_burial_f615"])==7,"all actual native lifecycle and physical root evidence")
    j={"schema":"anuxeve.sweetgum.reconstructed-basal-roots-v1.native-stock-guard","result":"success","scope":a.scope,"species":"sweetgum","master_sha256":a.master_sha,
       "source_stage_sha256":STAGE_SHA,"source_cache_sha256":CACHE_SHA,"source_bark_cache_sha256":BARK_SHA,"actual_stock_sha256":sha(x),"native_source_sha256":STOCK_SOURCE_SHA,"blender_sha256":NATIVE_SHA,
       "actual_prior_static_sha256":a.static_sha,"wall_s":t,"sampled_peak_rss_kib":rss,"effective_guard":lg.guard,"no_render_or_app_claim":True}
    dst=work/("Sweetgum-Reconstructed-Native-"+a.scope.capitalize()+"-Stock-Guard.json")
    with dst.open("x") as f:json.dump(j,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps({"scope":a.scope,"actual_stock_sha256":sha(x),"actual_stock_guard_sha256":sha(dst),"wall_s":t},sort_keys=True),flush=True)
if __name__=="__main__":main()
'''
def main():
 p=argparse.ArgumentParser();p.add_argument("--author-guard",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();b=a.author_guard.read_bytes()
 if hashlib.sha256(b).hexdigest()!=AUTHOR:raise RuntimeError("exact actual new author guard")
 s=b.decode();s=s[:s.index("def main():")]+TAIL.replace("lg.art ist","lg.artist")
 compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(hashlib.sha256(a.out.read_bytes()).hexdigest())
if __name__=="__main__":main()
