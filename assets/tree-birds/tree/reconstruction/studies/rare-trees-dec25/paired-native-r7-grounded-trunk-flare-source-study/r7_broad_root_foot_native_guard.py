#!/usr/bin/env python3
"""Root-only exact native broad rooted trunk foot author/reopen, existing bounded runtime.
No network, render, external data, old master write, binary transfer or retry."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST={"bytes":31198,"sha256":"37343ff6ec7cfbc991135faa3ad54243bf5bb3f9ff69604846e2be24eb1114b1"}
RT={"bytes":21833,"sha256":"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40"}
TOKEN="rare-paired-r7-broad-rooted-foot-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.r7-broad-rooted-foot-native-slot.v1"
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def checked(p,w):
 need(p.is_file()and not p.is_symlink()and info(p)==w,"exact immutable input "+p.name);return p.resolve(strict=True)
def fresh(p):need(p.is_dir()and not p.is_symlink()and not list(p.iterdir()),"distinct new output and state");return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True);ap.add_argument("--authorization",required=True)
 for n in ("base","stage","out","state"):ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master",type=Path);ap.add_argument("--author",type=Path);ap.add_argument("--author-guard",type=Path);ap.add_argument("--author-sha");ap.add_argument("--author-guard-sha")
 a=ap.parse_args();need(a.authorization==TOKEN,"one root-coordinated native rooted foot slot only");k=a.species;B=a.base.resolve(strict=True);P=a.stage.resolve(strict=True);out=fresh(a.out);state=fresh(a.state);need(B in P.parents and out!=state and out not in state.parents and state not in out.parents,"distinct private source/output/state")
 pins={}
 def pin(p,w):p=checked(p,w);pins[p]=w;return p
 mf=pin(P/"source-manifest.json",MANIFEST);m=json.loads(mf.read_bytes());p=m["species"][k]
 for n,w in m["files"].items():need(Path(n).name==n,"flat new original readable source");pin(P/n,w)
 for n,w in m["exact_import_file_dependencies"].items():
  q=(B/n).resolve();need(B in q.parents,"existing known source dependency local only");pin(q,w)
 runtime=pin(B/m["exact_existing_runtime_guard"],RT)
 spec=importlib.util.spec_from_file_location("original_exact_guard_runtime",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt);rt.PREFIXES=(b"RARE_GUARD_EXEC",b"R7_FOOT_NATIVE_AUTHOR",b"R7_FOOT_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135}and rt.FILES=={"author":80_000_000,"reopen":1_000_000}and rt.AS=={"author":5*1024**3,"reopen":6*1024**3}and rt.RSS_EARLY_KIB==2368*1024 and info(rt.S)==m["exact_stock_runtime"] and sha(rt.S)==rt.NATIVE_SHA,"same prior native caps/runtimes exactly")
 need(int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"original host/disk floors")
 prior_master=pin(B/p["master_relative_path"],p["master"]);prior_author=pin(B/p["prior_author_relative"],p["prior_author"]);prior_guard=pin(B/p["prior_guard_relative"],p["prior_guard"]);prior_rb=pin(B/p["prior_readback_relative"],p["prior_readback"]);prior_rg=pin(B/p["prior_reopen_guard_relative"],p["prior_reopen_guard"])
 pa,pg,rb,rg=[json.loads(q.read_bytes())for q in (prior_author,prior_guard,prior_rb,prior_rg)]
 need(pg["schema"]==rg["schema"]=="anuxeve.rare-tree.r6-rounded-side-root-mantle-native-slot.v1" and pg["mode"]=="author" and rg["mode"]=="reopen" and pg["result"]==rg["result"]=="success" and pg["input_bytes_unchanged"] and rg["input_bytes_unchanged"] and pg["outputs"][p["master_name"]]==p["master"] and pg["outputs"][prior_author.name]==p["prior_author"]and rg["outputs"][prior_rb.name]==p["prior_readback"]and pa["new_master"]=={"name":p["master_name"],**p["master"]}and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"],"actual original R6 authored and stock-native independent exact")
 geom=json.loads((P/p["geometry_proof"]).read_bytes());chart=json.loads((P/p["chart_proof"]).read_bytes());turf=json.loads((P/p["turf_proof"]).read_bytes());stock=json.loads((P/p["turf_stock"]).read_bytes());saved=[q for q in geom["actual_all_age_rows"]if q["kind"]=="saved_key"]
 need(geom["numpy"]==chart["numpy"]==stock["numpy"]=="2.2.4"and len(geom["actual_all_age_rows"])==39 and len(saved)==20 and not geom["failures"]and all(q["local_strict"] is None or(q["local_strict"]["strict_nonadjacent_cross_pairs"]==0 and q["whole_strict"]["strict_cross_pairs"]==0)for q in geom["actual_all_age_rows"])and geom["actual_stock_adult_matches_prior_double_pilot"] and geom["actual_stock_adult_physical_root_foot"]["actual_max_flare_radial_m"]>.045,"actual original R6 source zero strict all ages and meaningful actual rooted cambial broadening")
 need(chart["actual_r6_master_sha256"]==turf["actual_current_R6_master_sha256"]==p["master"]["sha256"]and chart["actual_root_geometry_proof_sha256"]==turf["actual_new_broad_root_geometry_sha256"]==m["files"][p["geometry_proof"]]["sha256"]and chart["actual_new_native_fields"]["rest"]["sha256"]==saved[-1]["candidate_sha256"]and chart["actual_new_native_fields"]["birth"]==chart["actual_old_native_fields"]["birth"]and chart["actual_max_radial_outside_root_trunk_m"]==0. and chart["actual_max_attached_axial_arc_shift_m"]<.001 and stock["actual_true_floor_contact_source_sha256"]==m["files"][p["turf_proof"]]["sha256"]and stock["actual_new_native_grass"]==turf["actual_new_native_grass_witness"] and all(turf["actual_new_native_grass_witness"][q]==v for q,v in turf["actual_old_native_grass_witness"].items()if q!="fade_sha256"),"actual true new metric charts and same prior original turf except proved earlier physical contact")
 cache=(B/p["cache"]).resolve(strict=True);need(cache.is_dir()and B in cache.parents,"same existing original topology cache")
 oldp=pin(B/p["old_source_proof"],{"bytes":rt.CFG[k]["proof"][0],"sha256":rt.CFG[k]["proof"][1]});need(sha(oldp)==p["old_source_proof_sha"],"actual exact original topology source proof")
 oldproof=json.loads(oldp.read_bytes())
 if k=="ginkgo":
  cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",{"bytes":rt.CFG[k]["cache_manifest"][0],"sha256":rt.CFG[k]["cache_manifest"][1]});members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"actual original native Ginkgo topology cache")
 else:members=oldproof["original_topology_members"];need(set(members)==set(rt.TOPO),"actual exact original native Sweetgum topology cache")
 for n in rt.TOPO:pin(cache/n,{q:members[n][q]for q in ("bytes","sha256")})
 dts=[q["frame"]for q in rb["frames"]];need(dts==[1,82,233,382,447,506,552,p["peak"],585,615,640],"same 11 native life dates")
 if a.mode=="author":
  need(all(q is None for q in (a.master,a.author,a.author_guard,a.author_sha,a.author_guard_sha)),"distinct source author exact prior input automatically");master=prior_master;master_sha=p["master"]["sha256"];extra=[]
 else:
  need(a.master and a.author and a.author_guard and a.author_sha and a.author_guard_sha,"exact actual resulting master, author and guard receipts")
  au,ad=rt.receipt(a.author,a.author_sha);gu,gd=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gd["schema"]==SCHEMA and gd["species"]==k and gd["mode"]=="author" and gd["edition"]==p["edition"]and gd["result"]=="success"and gd["source_manifest_sha256"]==MANIFEST["sha256"]and gd["prior_native_sha256"]==p["master"]["sha256"]and gd["outputs"][au.name]==info(au)and a.master.name==p["new_master_name"]and ad["new_master"]=={"name":a.master.name,**info(a.master)}and gd["outputs"][a.master.name]==info(a.master),"actual native additive author first")
  master=pin(a.master,gd["outputs"][a.master.name]);pin(au,info(au));pin(gu,info(gu));master_sha=sha(master);extra=["--author",str(au),"--author-sha",a.author_sha]
 need(master.stat().st_size<rt.FILES["author"]and all(out not in q.parents and state not in q.parents for q in pins),"old inputs outside fresh native outputs")
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(P/"r7_broad_root_foot_native_author_reopen.py"),"--","--species",k,"--mode",a.mode,"--base",str(B),"--stage",str(P),"--out",str(out),"--prior-author",str(prior_author),"--prior-guard",str(prior_guard),"--prior-readback",str(prior_rb),"--prior-reopen-guard",str(prior_rg),"--master-sha",master_sha,"--cache",str(cache),"--old-source-proof",str(oldp),*extra]
 err=None
 try:log,wall,rss=rt.run(cmd,a.mode,state)
 except BaseException as e:err=e
 for q,w in pins.items():checked(q,w)
 need(sha(rt.S)==rt.NATIVE_SHA,"unchanged original stock native")
 if err is not None:raise err
 if a.mode=="author":
  f=out/p["new_master_name"];z=out/f.name.replace(".blend",".author.json");need({q.name for q in out.iterdir()}=={f.name,z.name}and log.artist is not None and not log.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"one actual distinct saved native broad rooted foot scene")
  d=json.loads(z.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r7-broad-rooted-foot-native-author.v1" and d["species"]==k and d["edition"]==p["edition"]and d["prior_native_sha256"]==p["master"]["sha256"]and [q["sha256"]for q in d["actual_new_native_keys"]]==[q["candidate_sha256"]for q in saved]and d["actual_native_bark_fields"]==chart["actual_new_native_fields"]and d["actual_native_curvilinear_chart"]=={q:chart["actual_new_chart"][q]for q in ("radial","axial")}and all(d["actual_native_grass"][q]==v for q,v in turf["actual_new_native_grass_witness"].items()if q in d["actual_native_grass"])and d["new_master"]=={"name":f.name,**info(f)}and log.artist["master"]==d["new_master"],"actual root broadening exact native authored output")
 else:
  f=out/"Native-Lifecycle-Readback.json";need({q.name for q in out.iterdir()}=={f.name}and log.artist is None and log.shots==dts,"actual independent 11 native life dates")
  d=json.loads(f.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r7-broad-rooted-foot-native-reopen.v1"and d["species"]==k and d["edition"]==p["edition"]and d["master_sha256"]==master_sha and d["source_unchanged"]and d["prior_native_sha256"]==p["master"]["sha256"]and [q["sha256"]for q in d["actual_new_native_keys"]]==[q["candidate_sha256"]for q in saved]and d["actual_native_bark_fields"]==chart["actual_new_native_fields"]and d["actual_native_curvilinear_chart"]=={q:chart["actual_new_chart"][q]for q in ("radial","axial")}and all(d["actual_native_grass"][q]==v for q,v in turf["actual_new_native_grass_witness"].items()if q in d["actual_native_grass"])and [q["frame"]for q in d["frames"]]==dts,"actual independent native broad foot same original tree")
 need([q["old_sha256"]for q in saved]==[q["sha256"]for q in rb["native_key_positions"]]and d["original_exact_scene_state"]["protected_scene"]==rb["protected_scene_sha256"]and d["original_exact_scene_state"]["actual_original_bark_graphs"]==rb["bark_graphs"]and (a.mode=="author"or d["anatomy_in_editable"]["native_boundary_edges"]==0),"actual exact old original topology, all preexisting solid source, donor and material graphs retained")
 result={"schema":SCHEMA,"species":k,"edition":p["edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST["sha256"],"prior_native_sha256":p["master"]["sha256"],"prior_native_readback_sha256":p["prior_readback"]["sha256"],"runtime_guard_sha256":RT["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(q)for q in out.iterdir()},"scope":"Actual one root-coordinated author or independent native stock; same bounded no-network guard. No visual acceptance."}
 z=state/"R7-Broad-Rooted-Foot-Native-Guard-Receipt.json"
 with z.open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({"native_receipt_sha256":sha(z),**result},sort_keys=True),flush=True)
if __name__=="__main__":main()
