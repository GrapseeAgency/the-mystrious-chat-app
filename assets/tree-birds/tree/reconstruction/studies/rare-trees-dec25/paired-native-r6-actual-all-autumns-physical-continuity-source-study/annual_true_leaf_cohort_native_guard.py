#!/usr/bin/env python3
"""Root-only exact native all-year actual physical cohort author/reopen, existing bounded runtime.
No network, render, external data, old master write, binary transfer or retry."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST={"bytes":39738,"sha256":"7f9bb134db97ecb0c96bc9f5951bb912c5f785f0ea4bd6e907d61f75214e4114"}
RT={"bytes":21833,"sha256":"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40"}
TOKEN="rare-paired-r6-all-annual-physical-continuity-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.r6-actual-all-annual-native-slot.v1"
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
 a=ap.parse_args();need(a.authorization==TOKEN,"one root-coordinated native all-annual physical continuity slot only");k=a.species;B=a.base.resolve(strict=True);P=a.stage.resolve(strict=True);out=fresh(a.out);state=fresh(a.state);need(B in P.parents and out!=state and out not in state.parents and state not in out.parents,"distinct private source/output/state")
 pins={}
 def pin(p,w):p=checked(p,w);pins[p]=w;return p
 mf=pin(P/"source-manifest.json",MANIFEST);m=json.loads(mf.read_bytes());p=m["species"][k]
 for n,w in m["files"].items():need(Path(n).name==n,"flat new original readable source");pin(P/n,w)
 for n,w in m["exact_import_file_dependencies"].items():
  q=(B/n).resolve();need(B in q.parents,"existing known source dependency local only");pin(q,w)
 runtime=pin(B/m["exact_existing_runtime_guard"],RT)
 spec=importlib.util.spec_from_file_location("original_exact_guard_runtime",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt);rt.PREFIXES=(b"RARE_GUARD_EXEC",b"ANNUAL_NATIVE_AUTHOR",b"ANNUAL_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135}and rt.FILES=={"author":80_000_000,"reopen":1_000_000}and rt.AS=={"author":5*1024**3,"reopen":6*1024**3}and rt.RSS_EARLY_KIB==2368*1024 and info(rt.S)==m["exact_stock_runtime"] and sha(rt.S)==rt.NATIVE_SHA,"same prior native caps/runtimes exactly")
 need(int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"original host/disk floors")
 prior_master=pin(B/p["master_relative_path"],p["master"]);prior_author=pin(B/p["prior_author_relative"],p["prior_author"]);prior_guard=pin(B/p["prior_guard_relative"],p["prior_guard"]);prior_rb=pin(B/p["prior_readback_relative"],p["prior_readback"]);prior_rg=pin(B/p["prior_reopen_guard_relative"],p["prior_reopen_guard"])
 pa,pg,rb,rg=[json.loads(q.read_bytes())for q in (prior_author,prior_guard,prior_rb,prior_rg)]
 need(pg["schema"]==rg["schema"]=="anuxeve.rare-tree.r6-rounded-side-root-mantle-native-slot.v1" and pg["mode"]=="author" and rg["mode"]=="reopen" and pg["result"]==rg["result"]=="success" and pg["input_bytes_unchanged"] and rg["input_bytes_unchanged"] and pg["outputs"][p["master_name"]]==p["master"] and pg["outputs"][prior_author.name]==p["prior_author"]and rg["outputs"][prior_rb.name]==p["prior_readback"]and pa["new_master"]=={"name":p["master_name"],**p["master"]}and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"],"actual original R6 authored and stock-native independent exact")
 audit=json.loads((P/p["census_proof"]).read_bytes())
 need(audit["actual_current_native_stock_readback_sha256"]==p["prior_readback"]["sha256"]and audit["source_linear_first_year_old_actual_eligible_rows"]>400 and audit["source_linear_retroactive_litter_rows"]>900 and audit["actual_original_adult_vs_first_year_landing_target_distance_m"]["first_year_eligible_landing_target_shift_gt1m"]>300,"actual original exact R6 organ rows and native key source-ground target defects evidenced")
 contact=json.loads((B/p["mature_contact_manifest_relative"]).read_bytes());need(contact["actual_current_R6_master_sha256"]==p["master"]["sha256"]and contact["actual_current_R6_stock_sha256"]==p["prior_readback"]["sha256"] and len(contact["actual_original_actor_tables"])==4,"actual exact native mature physical source contact table lineage")
 mature=json.loads((B/p["mature_contact_proof_relative"]).read_bytes());budget=json.loads((B/p["mature_budget_relative"]).read_bytes());need(mature["actual_mature_released_eligible_rows"]==mature["actual_mature_existing_native_alive_f506"]==p["exact_mature_visible_rows"] and budget["actual_old_native_full_mature_leaf_count"]==p["exact_mature_visible_rows"] and budget["actual_peak_ratio_to_original_mature_canopy"]<1.26,"actual same native mature donor/ground lineage and bounded annual carry source count")
 for n,record in zip(p["mature_contact_table_relatives"],contact["actual_original_actor_tables"]):need(Path(n).name==record["file"]and m["exact_import_file_dependencies"][n]=={"bytes":record["bytes"],"sha256":record["sha256"]},"actual exact readable physical original actor field records")
 cache=(B/p["cache"]).resolve(strict=True);need(cache.is_dir()and B in cache.parents,"same existing original topology cache")
 oldp=pin(B/p["old_source_proof"],{"bytes":rt.CFG[k]["proof"][0],"sha256":rt.CFG[k]["proof"][1]});need(sha(oldp)==p["old_source_proof_sha"],"actual exact original topology source proof")
 oldproof=json.loads(oldp.read_bytes())
 if k=="ginkgo":
  cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",{"bytes":rt.CFG[k]["cache_manifest"][0],"sha256":rt.CFG[k]["cache_manifest"][1]});members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"actual original native Ginkgo topology cache")
 else:members=oldproof["original_topology_members"];need(set(members)==set(rt.TOPO),"actual exact original native Sweetgum topology cache")
 for n in rt.TOPO:pin(cache/n,{q:members[n][q]for q in ("bytes","sha256")})
 dts=[82,175,196,233,382,414,506,585,615,626,640];need([q["frame"]for q in rb["frames"]]==[1,82,233,382,447,506,552,p["peak"],585,615,640],"same original prior full native life dates; new first-cycle source evaluation includes actual attachment and release")
 if a.mode=="author":
  need(all(q is None for q in (a.master,a.author,a.author_guard,a.author_sha,a.author_guard_sha)),"distinct source author exact prior input automatically");master=prior_master;master_sha=p["master"]["sha256"];extra=[]
 else:
  need(a.master and a.author and a.author_guard and a.author_sha and a.author_guard_sha,"exact actual resulting master, author and guard receipts")
  au,ad=rt.receipt(a.author,a.author_sha);gu,gd=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gd["schema"]==SCHEMA and gd["species"]==k and gd["mode"]=="author" and gd["edition"]==p["edition"]and gd["result"]=="success"and gd["source_manifest_sha256"]==MANIFEST["sha256"] and ad["actual_native_first_autumn_operation"]["actual_native_release_source_witness"]["actual_root_clear_landing_rows"]==ad["actual_native_first_autumn_operation"]["actual_native_release_source_witness"]["actual_first_year_eligible_rows"]and gd["prior_native_sha256"]==p["master"]["sha256"]and gd["outputs"][au.name]==info(au)and a.master.name==p["new_master_name"]and ad["new_master"]=={"name":a.master.name,**info(a.master)}and gd["outputs"][a.master.name]==info(a.master),"actual native additive author first")
  master=pin(a.master,gd["outputs"][a.master.name]);pin(au,info(au));pin(gu,info(gu));master_sha=sha(master);extra=["--author",str(au),"--author-sha",a.author_sha]
 need(master.stat().st_size<rt.FILES["author"]and all(out not in q.parents and state not in q.parents for q in pins),"old inputs outside fresh native outputs")
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(P/"annual_true_leaf_cohort_author_reopen.py"),"--","--species",k,"--mode",a.mode,"--base",str(B),"--stage",str(P),"--out",str(out),"--prior-author",str(prior_author),"--prior-guard",str(prior_guard),"--prior-readback",str(prior_rb),"--prior-reopen-guard",str(prior_rg),"--master-sha",master_sha,"--cache",str(cache),"--old-source-proof",str(oldp),*extra]
 err=None
 try:log,wall,rss=rt.run(cmd,a.mode,state)
 except BaseException as e:err=e
 for q,w in pins.items():checked(q,w)
 need(sha(rt.S)==rt.NATIVE_SHA,"unchanged original stock native")
 if err is not None:raise err
 if a.mode=="author":
  f=out/p["new_master_name"];z=out/f.name.replace(".blend",".author.json");need({q.name for q in out.iterdir()}=={f.name,z.name}and log.artist is not None and not log.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"one actual distinct saved native all-annual living leaf scene")
  d=json.loads(z.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r6-actual-all-annual-native-author.v1" and d["species"]==k and d["edition"]==p["edition"]and d["prior_native_sha256"]==p["master"]["sha256"]and d["actual_native_first_autumn_operation"]["actual_original_adult_landing_recipe_error_m"]<4e-6 and 100<=d["actual_native_first_autumn_operation"]["actual_native_release_source_witness"]["actual_first_year_eligible_rows"]<=3500 and all(q["actual_donor_min_upper_floor_gap_m"]>=.00029 and q["root_clear"] for q in d["actual_native_first_autumn_operation"]["actual_native_release_source_witness"]["actual_grounded_living_first_year_rows"])and d["new_master"]=={"name":f.name,**info(f)}and log.artist["master"]==d["new_master"],"actual exact native first-release original source eligibility and physical donor soil contact")
 else:
  f=out/"Native-All-Annual-Readback.json";need({q.name for q in out.iterdir()}=={f.name}and log.artist is None and log.shots==dts,"actual independent 11 native life dates")
  d=json.loads(f.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r6-actual-all-annual-native-reopen.v1"and d["species"]==k and d["edition"]==p["edition"]and d["master_sha256"]==master_sha and d["source_unchanged"]and d["prior_native_sha256"]==p["master"]["sha256"]and len(d["actual_native_all_annual_dates"])==len(dts)and all(q["actual_sample_settled_physical_floor_gap_min_m"]is None or q["actual_sample_settled_physical_floor_gap_min_m"]>=-.0010 for q in d["actual_native_all_annual_dates"])and [q["frame"]for q in d["actual_native_all_annual_dates"]]==dts,"actual independent native all-annual same stable source and physical ground cohort")
 need(d["original_exact_scene_state"]["actual_original_native_keys"]==[q["sha256"]for q in rb["native_key_positions"]]and d["original_exact_scene_state"]["actual_original_bark_fields"]==rb["bark_fields"]and d["original_exact_scene_state"]["actual_original_bark_chart"]==rb["curvilinear_chart"]and d["original_exact_scene_state"]["actual_original_bark_graphs"]==rb["bark_graphs"]and d["original_exact_scene_state"]["actual_original_meadow"]==rb["actual_grass"],"actual original current R6 root, crown, bark, old meadow and original native keys exact")
 if a.mode=="author":
  w=d["actual_native_first_autumn_operation"]["actual_native_release_source_witness"];need(w["actual_mature_eligible_rows"]==p["exact_mature_visible_rows"] and len(w["actual_mature_physical_source_witnesses"])==6 and w["actual_root_clear_landing_rows"]==w["actual_first_year_eligible_rows"],"actual exact first and mature physical all-year soil seats and release lineage")
 if a.mode=="reopen":
  q={x["frame"]:x for x in d["actual_native_all_annual_dates"]};prev={z["frame"]:z["native_organ_counts"]for z in rb["frames"]};need(d["actual_mature_eligible_rows"]==p["exact_mature_visible_rows"] and q[196]["actual_original_previous_year_settled"]==d["actual_first_year_eligible_rows"]and q[615]["actual_original_current_settled"]==p["exact_mature_visible_rows"] and q[615]["actual_original_current_attached"]==0 and q[615]["actual_original_current_falling"]==0 and all(x["actual_legacy_sampled_duplicate_count"]==0 and x["actual_all_native_position_match_max_m"]<.00065 and x["actual_all_native_scale_match_max"]<.001 for x in q.values()) and all(q[f]["actual_original_current_attached"]==prev[f].get("leaf",0)for f in (82,233,506,640)),"actual full independently matched all-year source identities, true winter ground and original attached canopy")

 result={"schema":SCHEMA,"species":k,"edition":p["edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST["sha256"],"prior_native_sha256":p["master"]["sha256"],"prior_native_readback_sha256":p["prior_readback"]["sha256"],"runtime_guard_sha256":RT["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(q)for q in out.iterdir()},"scope":"Actual one root-coordinated author or independent native stock; same bounded no-network guard. No visual acceptance."}
 z=state/"R6-Actual-All-Annual-Physical-Continuity-Native-Guard-Receipt.json"
 with z.open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({"native_receipt_sha256":sha(z),**result},sort_keys=True),flush=True)
if __name__=="__main__":main()
