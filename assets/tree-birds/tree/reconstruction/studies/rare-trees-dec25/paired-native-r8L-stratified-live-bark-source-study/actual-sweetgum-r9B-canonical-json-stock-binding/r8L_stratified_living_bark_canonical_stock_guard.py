#!/usr/bin/env python3
"""Root-only exact native bark author/reopen, existing bounded runtime.
No network, render, external data, old master write, binary transfer or retry."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST={'bytes': 35226, 'sha256': '5d53bfad1e158c39e00fbbe4a62435fd38f4184f8b53131ad1d51e46d93645af'}
RT={"bytes":21833,"sha256":"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40"}
TOKEN="rare-sweetgum-r8L-stratified-bark-canonical-reopen-only-v2"
SCHEMA="anuxeve.rare-tree.r8L-stratified-living-bark-native-canonical-stock-v2"
PRIOR_AUTH_SCHEMA="anuxeve.rare-tree.r8L-stratified-living-bark-native-slot.v1"
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def checked(p,w):
 need(p.is_file()and not p.is_symlink()and info(p)==w,"exact immutable input "+p.name);return p.resolve(strict=True)
def fresh(p):need(p.is_dir()and not p.is_symlink()and not list(p.iterdir()),"distinct new output and state");return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("sweetgum",),required=True);ap.add_argument("--mode",choices=("reopen",),required=True);ap.add_argument("--authorization",required=True)
 for n in ("base","stage","out","state"):ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master",type=Path);ap.add_argument("--author",type=Path);ap.add_argument("--author-guard",type=Path);ap.add_argument("--author-sha");ap.add_argument("--author-guard-sha")
 a=ap.parse_args();need(a.authorization==TOKEN,"one root-coordinated native bark slot only");k=a.species;B=a.base.resolve(strict=True);P=a.stage.resolve(strict=True);out=fresh(a.out);state=fresh(a.state);need(B in P.parents and out!=state and out not in state.parents and state not in out.parents,"distinct private source/output/state")
 pins={}
 def pin(p,w):p=checked(p,w);pins[p]=w;return p
 mf=pin(P/"source-manifest.json",MANIFEST);m=json.loads(mf.read_bytes());p=m["species"][k]
 for n,w in m["files"].items():need(Path(n).name==n,"flat new original readable source");pin(P/n,w)
 for n,w in m["exact_import_file_dependencies"].items():
  q=(B/n).resolve();need(B in q.parents,"existing known source dependency local only");pin(q,w)
 runtime=pin(B/m["exact_existing_runtime_guard"],RT)
 spec=importlib.util.spec_from_file_location("original_exact_guard_runtime",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt);rt.PREFIXES=(b"RARE_GUARD_EXEC",b"R8L_BARK_NATIVE_AUTHOR",b"R8L_BARK_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135}and rt.FILES=={"author":80_000_000,"reopen":1_000_000}and rt.AS=={"author":5*1024**3,"reopen":6*1024**3}and rt.RSS_EARLY_KIB==2368*1024 and info(rt.S)==m["exact_stock_runtime"] and sha(rt.S)==rt.NATIVE_SHA,"same prior native caps/runtimes exactly")
 need(int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"original host/disk floors")
 prior_master=pin(B/p["master_relative_path"],p["master"]);prior_author=pin(B/p["prior_author_relative"],p["prior_author"]);prior_guard=pin(B/p["prior_guard_relative"],p["prior_guard"]);prior_rb=pin(B/p["prior_readback_relative"],p["prior_readback"]);prior_rg=pin(B/p["prior_reopen_guard_relative"],p["prior_reopen_guard"])
 pa,pg,rb,rg=[json.loads(q.read_bytes())for q in (prior_author,prior_guard,prior_rb,prior_rg)]
 need(pg["schema"]==rg["schema"]=="anuxeve.rare-tree.direct-native-lateral-root-slot.v1" and pg["mode"]=="author" and rg["mode"]=="reopen" and pg["result"]==rg["result"]=="success" and pg["input_bytes_unchanged"] and rg["input_bytes_unchanged"] and pg["outputs"][p["master_name"]]==p["master"] and pg["outputs"][prior_author.name]==p["prior_author"]and rg["outputs"][prior_rb.name]==p["prior_readback"]and pa["new_master"]=={"name":p["master_name"],**p["master"]}and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"],"actual original R8L authored and stock-native independent exact")
 deps=m["exact_import_file_dependencies"];proof=json.loads((B/p["atlas_proof_relative"]).read_bytes());geom=json.loads((B/p["r8L_geometry_relative"]).read_bytes());fld=json.loads((B/p["r8L_field_relative"]).read_bytes());an=rb["anatomy_in_editable"];need(rb["actual_new_native_topology_sha256"]==geom["actual_source_topology_sha256"]and pa["actual_direct_root_geometry_proof_sha256"]==deps[p["r8L_geometry_relative"]]["sha256"]and pa["actual_new_physical_field_proof_sha256"]==deps[p["r8L_field_relative"]]["sha256"]and an["native_new_direct_lateral_root_welds"]==2 and an["native_surface_vertices"]==p["wood_vertices"]+96 and an["native_closed_edges"]==fld["actual_new_complete_edge_count"]and all(pa[n]==rb[n]for n in ("actual_new_native_keys","actual_native_bark_fields","actual_native_curvilinear_chart","actual_native_grass","original_exact_scene_state")),"actual new rooted R8L material physical chart and original mesh fields exact");need(proof["numpy"]=="2.2.4" and proof["species"]==k and proof["dimensions_px"]==[640,1152] and len(proof["actual_overlapping_weathered_raised_lamellae"])>100 and proof["actual_primary_overlap_fraction"]<.01,"exact physical authored logarithmic plate source")
 dts=[q["frame"]for q in rb["frames"]];need(dts==[1,82,233,382,447,506,552,p["peak"],585,615,640],"same 11 native life dates")
 if a.mode=="author":
  need(all(q is None for q in (a.master,a.author,a.author_guard,a.author_sha,a.author_guard_sha)),"distinct source author exact prior input automatically");master=prior_master;master_sha=p["master"]["sha256"];extra=[]
 else:
  need(a.master and a.author and a.author_guard and a.author_sha and a.author_guard_sha,"exact actual resulting master, author and guard receipts")
  au,ad=rt.receipt(a.author,a.author_sha);gu,gd=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gd["schema"]==PRIOR_AUTH_SCHEMA and gd["species"]==k and gd["mode"]=="author" and gd["edition"]==p["edition"]and gd["result"]=="success"and gd["source_manifest_sha256"]==m["prior_exact_native_author_source_manifest_sha256"]and gd["prior_native_sha256"]==p["master"]["sha256"]and gd["outputs"][au.name]==info(au)and a.master.name==p["new_master_name"]and ad["new_master"]=={"name":a.master.name,**info(a.master)}and gd["outputs"][a.master.name]==info(a.master),"actual native additive author first")
  master=pin(a.master,gd["outputs"][a.master.name]);pin(au,info(au));pin(gu,info(gu));master_sha=sha(master);extra=["--author",str(au),"--author-sha",a.author_sha]
 need(master.stat().st_size<rt.FILES["author"]and all(out not in q.parents and state not in q.parents for q in pins),"old inputs outside fresh native outputs")
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(P/"r8L_stratified_living_bark_native_author_reopen.py"),"--","--species",k,"--mode",a.mode,"--base",str(B),"--stage",str(P),"--out",str(out),"--prior-author",str(prior_author),"--prior-guard",str(prior_guard),"--prior-readback",str(prior_rb),"--prior-reopen-guard",str(prior_rg),"--master-sha",master_sha,*extra]
 err=None
 try:log,wall,rss=rt.run(cmd,a.mode,state)
 except BaseException as e:err=e
 for q,w in pins.items():checked(q,w)
 need(sha(rt.S)==rt.NATIVE_SHA,"unchanged original stock native")
 if err is not None:raise err
 if a.mode=="author":
  f=out/p["new_master_name"];z=out/f.name.replace(".blend",".author.json");need({q.name for q in out.iterdir()}=={f.name,z.name}and log.artist is not None and not log.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"one actual distinct saved native bark scene")
  d=json.loads(z.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r8L-stratified-living-bark-native-author.v1" and d["species"]==k and d["edition"]==p["edition"]and d["prior_native_sha256"]==p["master"]["sha256"]and d["actual_packed_physical_atlas"]["actual_native_packed_pixels_sha256"]==proof["packed_nonlinear_color_channels_sha256"]and d["new_master"]=={"name":f.name,**info(f)}and log.artist["master"]==d["new_master"],"actual physical native atlas exact output")
 else:
  f=out/"Native-Lifecycle-Readback.json";need({q.name for q in out.iterdir()}=={f.name}and log.artist is None and log.shots==dts,"actual independent 11 native life dates")
  d=json.loads(f.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r8L-stratified-living-bark-native-reopen.v1"and d["species"]==k and d["edition"]==p["edition"]and d["master_sha256"]==master_sha and d["source_unchanged"]and d["prior_native_sha256"]==p["master"]["sha256"]and d["actual_packed_physical_atlas"]["actual_native_packed_pixels_sha256"]==proof["packed_nonlinear_color_channels_sha256"]and [q["frame"]for q in d["frames"]]==dts,"actual independently reopened same exact authored atlas and earlier tree")
 need(d["original_exact_scene_state"]["actual_original_native_keys"]==[q["sha256"]for q in rb["actual_new_native_keys"]] and d["original_exact_scene_state"]["bark_fields"]==rb["actual_native_bark_fields"] and d["original_exact_scene_state"]["chart"]==rb["actual_native_curvilinear_chart"]and d["original_exact_scene_state"]["old_grass"]==rb["actual_native_grass"] and d["original_exact_scene_state"]["protected_scene"]==rb["original_exact_scene_state"]["protected_scene"]and all(d["actual_native_material_graphs"][q]["graph"]==v for q,v in rb["original_exact_scene_state"]["actual_original_bark_graphs"].items()if int(q)>1),"actual old original key bank, all old rooted geometry/organ data and fine branch materials exact")
 need(all(d["actual_native_material_graphs"][str(i)]["actual_native_chart_image_references"]==3 and d["actual_native_material_graphs"][str(i)]["graph"]!=rb["original_exact_scene_state"]["actual_original_bark_graphs"][str(i)] for i in (0,1)),"actual only target root/trunk material roles use new original physical atlas")
 if a.mode=="author":need(d["physical_atlas_source_sha256"]==deps[p["atlas_proof_relative"]]["sha256"],"native actual original authored physical atlas source pinned")
 need(set(d["actual_live_native_bark_driver_bindings"])=={"0","1"}and all(x["actual_scene_driver_id_is_original_scene"]and x["actual_age_driver_path"]=='["Growth age"]'and x["actual_age_driver_expression"]=="v" for x in d["actual_live_native_bark_driver_bindings"].values()),"actual native target growth age driver points to original scene ID, no omitted target")
 if a.mode=="author":ages=[d["actual_native_bark_age_sample_f506"]];need(ages[0]["frame"]==506,"actual native mature existing age sample")
 else:ages=d["actual_native_bark_age_samples"];need([q["frame"]for q in ages]==[1,506,640]and d["anatomy_in_editable"]==an and d["actual_live_native_bark_driver_bindings"]==ad["actual_live_native_bark_driver_bindings"]and next(q for q in ages if q["frame"]==506)==ad["actual_native_bark_age_sample_f506"]and d["actual_native_material_graphs"]==ad["actual_native_material_graphs"],"actual independent same rooted biology and native birth-to-mature shader driven by original age property")
 frame_age={q["frame"]:q["growth_age"]for q in rb["frames"]};need(all(q["actual_original_scene_age"]==frame_age[q["frame"]]and set(q["actual_native_material_driver_roles"])=={"0","1"}and all(v["absolute_age_error"]<=2e-6 and abs(v["evaluated_original_growth_age"]-q["actual_original_scene_age"])<=2e-6 for v in q["actual_native_material_driver_roles"].values())for q in ages),"actual native material drivers numerically evaluated the actual original growth clock")

 result={"schema":SCHEMA,"species":k,"edition":p["edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST["sha256"],"prior_native_sha256":p["master"]["sha256"],"prior_native_readback_sha256":p["prior_readback"]["sha256"],"runtime_guard_sha256":RT["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(q)for q in out.iterdir()},"scope":"Actual independently reopened source only; same exact prior author and unchanged original 135s no-network guard, canonical tuple/list JSON representation only, no visual acceptance."}
 z=state/"R8L-Stratified-Living-Bark-Native-Guard-Receipt.json"
 with z.open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({"native_receipt_sha256":sha(z),**result},sort_keys=True),flush=True)
if __name__=="__main__":main()
