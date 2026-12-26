#!/usr/bin/env python3
"""Root-only exact actual current native R8L physical living petiole and original flight return author/reopen, existing bounded runtime.
No network, render, external data, old master write, binary transfer or retry."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST={'bytes': 40765, 'sha256': '1fcf34fcf74b377c75a27d8a99111616203a2f1b326031189e964db083282f5f'}
RT={"bytes":21833,"sha256":"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40"}
TOKEN="rare-r8L-physical-living-petiole-convergence-no-render-v1"
SCHEMA="anuxeve.rare-tree.r8L-live-supported-petiole-handoff-native-slot.v1"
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
 a=ap.parse_args();need(a.authorization==TOKEN,"one root-coordinated native physical living petiole slot only");k=a.species;B=a.base.resolve(strict=True);P=a.stage.resolve(strict=True);out=fresh(a.out);state=fresh(a.state);need(B in P.parents and out!=state and out not in state.parents and state not in out.parents,"distinct private source/output/state")
 pins={}
 def pin(p,w):p=checked(p,w);pins[p]=w;return p
 mf=pin(P/"source-manifest.json",MANIFEST);m=json.loads(mf.read_bytes());p=m["species"][k]
 for n,w in m["files"].items():need(Path(n).name==n,"flat new original readable source");pin(P/n,w)
 for n,w in m["exact_import_file_dependencies"].items():
  q=(B/n).resolve();need(B in q.parents,"existing known source dependency local only");pin(q,w)
 runtime=pin(B/m["exact_existing_runtime_guard"],RT)
 spec=importlib.util.spec_from_file_location("original_exact_guard_runtime",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt);rt.PREFIXES=(b"RARE_GUARD_EXEC",b"LIVE_PETIOLE_NATIVE_AUTHOR",b"LIVE_PETIOLE_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135}and rt.FILES=={"author":80_000_000,"reopen":1_000_000}and rt.AS=={"author":5*1024**3,"reopen":6*1024**3}and rt.RSS_EARLY_KIB==2368*1024 and info(rt.S)==m["exact_stock_runtime"] and sha(rt.S)==rt.NATIVE_SHA,"same prior native caps/runtimes exactly")
 need(int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"original host/disk floors")
 prior_master=pin(B/p["master_relative_path"],p["master"]);prior_author=pin(B/p["prior_author_relative"],p["prior_author"]);prior_guard=pin(B/p["prior_guard_relative"],p["prior_guard"]);prior_rb=pin(B/p["prior_readback_relative"],p["prior_readback"]);prior_rg=pin(B/p["prior_reopen_guard_relative"],p["prior_reopen_guard"])
 pa,pg,rb,rg=[json.loads(q.read_bytes())for q in (prior_author,prior_guard,prior_rb,prior_rg)]
 need(pg["schema"]==rg["schema"]=="anuxeve.rare-tree.direct-native-lateral-root-slot.v1" and pg["mode"]=="author" and rg["mode"]=="reopen" and pg["result"]==rg["result"]=="success" and pg["input_bytes_unchanged"] and rg["input_bytes_unchanged"] and pg["outputs"][p["master_name"]]==p["master"] and pg["outputs"][prior_author.name]==p["prior_author"]and rg["outputs"][prior_rb.name]==p["prior_readback"]and pa["new_master"]=={"name":p["master_name"],**p["master"]}and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"],"actual original R8L authored and stock-native independent exact")
 rebind=json.loads((P/p["rebind_proof"]).read_bytes());deps=m["exact_import_file_dependencies"];earlier=json.loads((B/p["original_r7_rebind_relative"]).read_bytes());handoff=json.loads((B/p["original_r7_handoff_relative"]).read_bytes());whole=json.loads((B/p["old_whole_proof_relative"]).read_bytes());local=json.loads((B/p["old_local_proof_relative"]).read_bytes());geom=json.loads((B/p["r8L_geometry_relative"]).read_bytes());fld=json.loads((B/p["r8L_field_relative"]).read_bytes());an=rb["anatomy_in_editable"]
 need(not rebind["held"]and len(rebind["all_39_actual_saved_and_midpoint_source_rows"])==39 and all(q["all_live_current_donors_foreign_root_disjoint"]for q in rebind["all_39_actual_saved_and_midpoint_source_rows"]) and rebind["actual_current_R8L_native_source"]["actual_R8L_native_master_sha256"]==p["master"]["sha256"]and rebind["actual_current_R8L_native_source"]["actual_R8L_native_readback_sha256"]==p["prior_readback"]["sha256"]and rebind["actual_original_row_cache_sha256"]==p["original_organ_records"]["sha256"]and rebind["actual_earlier_R7_original_petiole_full_disjoint_source_proof_sha256"]==deps[p["original_r7_rebind_relative"]]["sha256"]and rebind["actual_R8L_direct_topology_and_root_motion_source_proof_sha256"]==deps[p["r8L_geometry_relative"]]["sha256"]==pa["actual_direct_root_geometry_proof_sha256"]and earlier["actual_previous_whole_wood_petioles_source_sha256"]==deps[p["old_whole_proof_relative"]]["sha256"]and whole["actual_previous_strict_local_source_proof"]==deps[p["old_local_proof_relative"]]and whole["remaining_known_strict_candidate_intersection_in_accepted_samples"]==0 and local["all_accepted_strict_local_crossing_rows"]==0 and handoff["actual_current_R7_live_root_disjoint_rebind_sha256"]==deps[p["original_r7_rebind_relative"]]["sha256"]and handoff["actual_return_to_exact_original_flight_at_normalized_fall_fraction"]==.64 and handoff["actual_original_selected_rows"]==whole["accepted_after_local_and_whole_source_gate"]==rebind["actual_original_accepted_live_rows"]==p["expected_rows"],"actual original R8L physical roots, original protected whole canopy donor seat source and exact old flight endpoints")
 for n,w in whole["accepted_exact_new_native_actor_rest_fields"].items():need(deps[p["old_petiole_stage"]+"/"+n]==w,"every old exact physical living donor checked")
 need(rebind["actual_current_R8L_native_source"]["actual_exact_R8L_key_sha256"]==[q["sha256"]for q in rb["actual_new_native_keys"]]and rb["actual_new_native_topology_sha256"]==geom["actual_source_topology_sha256"] and an["native_new_direct_lateral_root_welds"]==2 and an["native_surface_vertices"]==p["wood_vertices"]+96 and an["native_closed_edges"]==fld["actual_new_complete_edge_count"]and an["native_connected_components"]==1 and an["native_boundary_edges"]==0,"actual original current R8L full 20 keys and both native graft roots exact")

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
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(P/"native_r8L_live_petioles_combined_author_reopen.py"),"--","--species",k,"--mode",a.mode,"--base",str(B),"--stage",str(P),"--out",str(out),"--prior-author",str(prior_author),"--prior-guard",str(prior_guard),"--prior-readback",str(prior_rb),"--prior-reopen-guard",str(prior_rg),"--master-sha",master_sha,"--cache",str(cache),"--old-source-proof",str(oldp),*extra]
 err=None
 try:log,wall,rss=rt.run(cmd,a.mode,state)
 except BaseException as e:err=e
 for q,w in pins.items():checked(q,w)
 need(sha(rt.S)==rt.NATIVE_SHA,"unchanged original stock native")
 if err is not None:raise err
 expectedroot={"bark":rb["actual_native_bark_fields"],"chart":rb["actual_native_curvilinear_chart"],"grass":rb["actual_native_grass"],"wood_keys":[q["sha256"]for q in rb["actual_new_native_keys"]]}
 if a.mode=="author":
  f=out/p["new_master_name"];z=out/f.name.replace(".blend",".author.json");need({q.name for q in out.iterdir()}=={f.name,z.name}and log.artist is not None and not log.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"one actual distinct saved native current living leaf edit")
  d=json.loads(z.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r8L-live-supported-petiole-handoff-native-author.v1"and d["new_master"]=={"name":f.name,**info(f)}and log.artist["master"]==d["new_master"]and d["actual_exact_live_root_disjoint_rebind_sha256"]==m["files"][p["rebind_proof"]]["sha256"]and d["actual_exact_original_flight_return_source_sha256"]==deps[p["original_r7_handoff_relative"]]["sha256"],"actual new native corrected live actor only")
 else:
  f=out/"Native-Lifecycle-Readback.json";need({q.name for q in out.iterdir()}=={f.name}and log.artist is None and log.shots==dts,"actual independent original 11 native lifecycle dates")
  d=json.loads(f.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r8L-live-supported-petiole-handoff-native-reopen.v1"and d["master_sha256"]==master_sha and d["source_unchanged"]and d["author_receipt_sha256"]==a.author_sha and d["actual_protected_original_scene_sha256"]==ad["actual_protected_original_scene_sha256"]and d["actual_native_live_petiole_actor_witnesses"]==ad["actual_native_live_petiole_actor_witnesses"]and [q["frame"]for q in d["frames"]]==dts,"actual independent same source all original native leaf actor fields and new live/old flight handoff graph")
  prev={q["frame"]:q for q in rb["frames"]};need(all(all(q[n]==prev[q["frame"]][n]for n in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m","wood_bounds_m"))for q in d["frames"]),"actual independent original lifetime age/season clocks and original organ populations/point trajectories retained")
  need(d["anatomy_in_editable"]==rb["anatomy_in_editable"],"actual independently verified same complete R8L root anatomy retained"); samples=d["actual_sampled_native_live_and_old_flight_pose_witness"];need([q["frame"]for q in samples]==[506,585],"actual sampled native instances at existing stock times only")
  for i,q in enumerate(samples):
   need(set(q["actual_native_actor_witnesses"])==set(d["actual_native_live_petiole_actor_witnesses"]),"actual all target native leaf actor independent witness")
   for row in q["actual_native_actor_witnesses"].values():
    n=row["actual_original_eligible_source_rows"];w=row["actual_native_samples"];need(len(w)==min(n,3)and (n>=3 if i==0 else n>=0)and all(x["actual_native_position_error_m"]<=.0007 and x["actual_native_scale_error"]<=.001 and x["actual_native_rotation_matrix_max_error"]<.006 for x in w),"actual real sampled new native attached pose and return to eligible original flight orientation")
 need(d["species"]==k and d["edition"]==p["edition"]and d["prior_native_sha256"]==p["master"]["sha256"]and d["actual_original_selected_living_rows"]==p["expected_rows"]and d["actual_original_root_and_wood_source"]==expectedroot and len(d["actual_protected_original_scene_sha256"])==64,"actual native current R8L original whole root/body/bark/chart/grass and physical living source exact")
 actors=d["actual_native_live_petiole_actor_witnesses"];need(sum(x["accepted_original_changed_live_pose_rows"]for x in actors.values())==p["expected_rows"]and len(actors)==(1 if k=="ginkgo"else 4),"actual exact originally source-proved native living pose actor count")
 for name,x in actors.items():
  v=int(name.rsplit(" ",1)[-1]);need(x["actual_original_group"]=="Live seat, season and wind | "+name and x["actual_new_group"]=="Living original petiole | "+name and x["source_records"]==deps[p["old_petiole_stage"]+"/"+f"{k}-Final-Native-Cohort-{v}-Living-Seated-Rest-Angles.json"]and len(x["actual_original_group_graph_sha256"])==len(x["actual_new_live_and_flight_group_graph_sha256"])==len(x["actual_new_living_rest_sha256"])==64 and x["actual_new_live_and_flight_group_graph_sha256"]!=x["actual_original_group_graph_sha256"],"actual distinct living source preserves original exact old graph and rest fields")

 result={"schema":SCHEMA,"species":k,"edition":p["edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST["sha256"],"prior_native_sha256":p["master"]["sha256"],"prior_native_readback_sha256":p["prior_readback"]["sha256"],"runtime_guard_sha256":RT["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(q)for q in out.iterdir()},"scope":"Actual one root-coordinated author or independent native stock; same bounded no-network guard. No visual acceptance."}
 z=state/"R8L-Live-Petiole-Convergence-Native-Guard-Receipt.json"
 with z.open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({"native_receipt_sha256":sha(z),**result},sort_keys=True),flush=True)
if __name__=="__main__":main()
