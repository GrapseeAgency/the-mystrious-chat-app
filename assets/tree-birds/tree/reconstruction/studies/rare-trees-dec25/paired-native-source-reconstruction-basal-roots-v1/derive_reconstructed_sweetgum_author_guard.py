#!/usr/bin/env python3
"""Preserve original V4 native supervisor/caps and derive new author-only
binding to actual current root-coordinated exact official Blender runtime.
No native execution here."""
import argparse,hashlib
from pathlib import Path
OLD="47a241d21c7a787fae42c20b181927e33dce981403587a825b7aff8631937bb2"
RUNTIME="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
TAIL=r'''
STAGE_SHA="90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb"
CACHE_SHA="6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb"
BARK_SHA="608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240"
NAME="American-Sweetgum-Rooted-Reconstruction-v1.blend"
PERMIT="ROOT_GRANTED_SWEETGUM_RECONSTRUCTED_BASAL_ROOTS_V1_AUTHOR_ONLY"
def verify_input(stage,cache,bark):
    m=stage/"source-stage-manifest.json"
    _,j=seal(m,STAGE_SHA)
    need(j["schema"]=="anuxeve.sweetgum.rooted-reconstruction-v1.native-source-stage" and j["actual_source_adult_gate_sha256"]=="04c88419ed25c3d063aa9b8fa1b01dd0deba52bad0af1ad5c97a920a0bfcbeb9" and j["actual_source_lifecycle_gate_sha256"]=="b54e63198f4b21943db837cfee8efa762e951448f68c3281a08d4295f3073d72","actual previously verified source gates")
    need(set(x.name for x in stage.iterdir())==set(j["files"])|{m.name},"exact source stage roster")
    for n,v in j["files"].items():bite(stage/n,v["bytes"],v["sha256"])
    sys.path.insert(0,str(stage));sys.dont_write_bytecode=True
    try:
        from reconstructed_source_cache import manifest
        from reconstructed_bark_assembly import bark_manifest
        cm=manifest(cache,"sweetgum",CACHE_SHA);bm=bark_manifest(bark,"sweetgum",CACHE_SHA,BARK_SHA)
    finally:sys.path.pop(0)
    need(tuple(cm["expected_source_counts"])==(290461,308409,5865,49737,396) and bm["vertices"]==290461,"complete exact actual candidate geometry and physical bark source")
    return j
def main():
    if len(sys.argv)>=4 and sys.argv[1]=="--_guarded-child":
        child([int(v) for v in sys.argv[3].split(",")],sys.argv[2],sys.argv[4:],probe=False)
        return
    p=argparse.ArgumentParser(description="Sweetgum exact new reconstructed physical roots and source bark author; only root coordinated, no render.")
    p.add_argument("--permit",choices=(PERMIT,),required=True)
    for n in ("stage","cache","bark","out","state"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();stage=path_dir(a.stage);cache=path_dir(a.cache);bark=path_dir(a.bark);out=path_dir(a.out,True);work=path_dir(a.state,True)
    dirs=(stage,cache,bark,out,work)
    need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"all actual source/output/state directories disjoint")
    need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,"original native 6 GiB available host floor")
    need(shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(work).free>=100*1024**2 and sha(S)==NATIVE_SHA,"exact root-coordinated runtime and original disk floor")
    j=verify_input(stage,cache,bark)
    cmd=[str(S),"--background","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(stage/"author_rare_tree.py"),"--",
         "--species","sweetgum","--out",str(out/NAME),"--cache",str(cache),"--cache-manifest-sha",CACHE_SHA,"--bark",str(bark),"--bark-manifest-sha",BARK_SHA]
    fail=None
    try:lg,t,rss=run(cmd,"author",work)
    except BaseException as ex:fail=ex
    verify_input(stage,cache,bark);need(sha(S)==NATIVE_SHA,"runtime source immutable")
    if fail is not None:raise fail
    x=out/NAME;att=x.with_suffix(".author.json")
    need(set(q.name for q in out.iterdir())=={x.name,att.name} and lg.artist is not None and not lg.shots,"exact fresh master and author receipt")
    need(safe_file(x)==x and safe_file(att)==att and 1_000_000<x.stat().st_size<FILES["author"] and 200<att.stat().st_size<96*1024,"bounded newly authored result")
    h=sha(x);ar=json.loads(att.read_bytes());bp=ar["actual_rooted_bark_source"]
    need(lg.artist["native_master"]==NAME and lg.artist["native_master_sha256"]==h and lg.artist["native_master_bytes"]==x.stat().st_size and ar["native_master_sha256"]==h and
         ar["edition"]=="native-source-reconstruction-basal-roots-v1" and ar["exact_new_source_cache_sha256"]==CACHE_SHA and bp["source_bark_cache_sha256"]==BARK_SHA and
         bp["actual_native_atlas_packed"] is True and set(bp["actual_native_chart_attributes"])=={"cambial_bark_axis_flow","cambial_bark_birth_age","living_bark_radial_metres","living_bark_axial_metres"} and
         ar["source_script_sha256"]=={n:v["sha256"] for n,v in j["files"].items()} and ar["continuous_cambial_surface"]["total_wood_vertices"]==290461 and
         ar["continuous_cambial_surface"]["faces"]==308409 and ar["continuous_cambial_surface"]["welded_parent_sockets"]==5864 and ar["total_leaf_seats"]==49737,
         "actual newly authored root/ring and native chart provenance")
    receipt={"schema":"anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-guard","scope":"Actual local author only; lost R10C/R11 not restored, independent native reopen and art acceptance required.",
             "mode":"author","result":"success","species":"sweetgum","source_stage_sha256":STAGE_SHA,"source_cache_sha256":CACHE_SHA,"source_bark_cache_sha256":BARK_SHA,
             "blender_sha256":NATIVE_SHA,"wall_s":t,"sampled_peak_rss_kib":rss,"effective_guard":lg.guard,
             "outputs":{q.name:{"bytes":q.stat().st_size,"sha256":sha(q)} for q in (x,att)}}
    dst=work/"Sweetgum-Reconstructed-Native-Author-Guard.json"
    with dst.open("x") as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps({"actual_new_native_sha256":h,"actual_author_sha256":sha(att),"actual_guard_sha256":sha(dst),"wall_s":t},sort_keys=True),flush=True)
if __name__=="__main__":main()
'''
def main():
 p=argparse.ArgumentParser();p.add_argument("--stock-guard",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 b=a.stock_guard.read_bytes()
 if hashlib.sha256(b).hexdigest()!=OLD:raise RuntimeError("exact published V4 guard")
 s=b.decode();s=s[:s.index("def main():")]
 s=s.replace('"""Rare Tree pair: pinned bounded native author/reopen, never render or overwrite."""','"""New Sweetgum source reconstruction author guard; original bounded supervisor retained, no render/overwrite."""',1)
 for o,n in [('0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4',NATIVE),('S=Path("/usr/bin/blender")','S=Path('+repr(RUNTIME)+')'),('cmd[0]=="/usr/bin/blender"','cmd[0]==str(S)')]:
  if s.count(o)!=1:raise RuntimeError("unique stock guard source anchor "+o)
  s=s.replace(o,n)
 # Crucially preserve original AS, per-file, 210s author, sampled RSS,
 # 2 CPUs, no-network seccomp, and bounded raw log supervision.
 s+=TAIL
 compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(hashlib.sha256(a.out.read_bytes()).hexdigest())
if __name__=="__main__":main()
