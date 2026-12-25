#!/usr/bin/env python3
"""One native Ginkgo true-spur author or separate stock reopen only.
Reuses exact prior isolated Blender subprocess with unchanged resource caps.
No visual render, original overwrite, transfer, push, or auto-retry.
"""
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST=(6038,"d057244a156551054eb3e79161e86ccc2ae04670df8e97e4cec3f91a210f5084")
RUNTIME=(21833,"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40")
TOKEN="rare-ginkgo-pachycaulous-spur-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.ginkgo-true-fan-spur-native-slot.v1"
ED="native-v5.2r3s1-fan-spurs"
NAME="Autumn-Gold-Ginkgo-Fan-Spurs-v5.2r3s1.blend"
DATES=[1,82,233,382,447,506,552,572,585,615,640]
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def pair(v):return {"bytes":v[0],"sha256":v[1]}
def checked(p,v):
 need(p.is_file() and not p.is_symlink() and info(p)==v,"exact verified source input differs "+p.name)
 return p.resolve(strict=True)
def directory(p,fresh=False):
 need(p.is_dir() and not p.is_symlink() and (not fresh or not list(p.iterdir())),"real directory and freshness required "+p.name)
 return p.resolve(strict=True)
def main():
 a=argparse.ArgumentParser();a.add_argument("--mode",choices=("author","reopen"),required=True);a.add_argument("--authorization",required=True)
 for n in ("master","old-stage","grounded-stage","asymmetric-stage","garden-stage","meadow-stage","optional-ground-stage","new-stage","cache","runtime-guard","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out","state"):
  a.add_argument("--"+n,type=Path,required=True)
 a.add_argument("--master-sha",required=True)
 for n in ("author-receipt","author-guard"):a.add_argument("--"+n,type=Path)
 for n in ("author-receipt-sha","author-guard-sha"):a.add_argument("--"+n)
 q=a.parse_args();need(q.authorization==TOKEN,"exact separately coordinated no-render native Ginkgo scope")
 old,ground,asym,garden,meadow,opt,new,cache=map(directory,(q.old_stage,q.grounded_stage,q.asymmetric_stage,q.garden_stage,q.meadow_stage,q.optional_ground_stage,q.new_stage,q.cache))
 out,state=directory(q.out,True),directory(q.state,True);need(out!=state and out not in state.parents and state not in out.parents,"fresh separate private output/state")
 runtime=checked(q.runtime_guard,pair(RUNTIME));manifest=checked(new/"source-manifest.json",pair(MANIFEST));m=json.loads(manifest.read_bytes());p=m["actual_parent"];closures=m["exact_prior_source_closures"]
 need(closures["guard_runtime"]==pair(RUNTIME),"earlier exact reviewed isolation helper")
 spec=importlib.util.spec_from_file_location("exact_guard",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt)
 rt.PREFIXES=(b"RARE_GUARD_EXEC",b"TRUE_SPUR_NATIVE_AUTHOR",b"TRUE_SPUR_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135} and rt.FILES=={"author":80_000_000,"reopen":1_000_000} and rt.AS=={"author":5*1024**3,"reopen":6*1024**3} and rt.RSS_EARLY_KIB==2368*1024,"exact unchanged previous author and stock independent reopen caps")
 need(sha(rt.S)==rt.NATIVE_SHA==m["exact_stock_runtime_sha256"] and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"same pinned stock runtime, host and storage gates")
 pins={runtime:pair(RUNTIME),manifest:pair(MANIFEST)}
 def pin(x,v):
  x=checked(x,v);pins[x]=v;return x
 def closure(x,v):
  f=pin(x/"source-manifest.json",v);d=json.loads(f.read_bytes())
  for n,row in d["files"].items():
   need(Path(n).name==n,"flat exact pre-existing source closure")
   pin(x/n,{k:row[k] for k in ("bytes","sha256")})
  return d
 closure(old,closures["original_v51"]);closure(asym,closures["asymmetric_roots"]);g=closure(garden,closures["root_garden_r3"]);b=g["exact_existing_source_closures"]
 closure(meadow,b["grounded_meadow"]);closure(opt,b["optional_ground"])
 for n,v in rt.COMMON.items():pin(ground/n,pair(v))
 oldp=pin(q.old_source_proof,pair(rt.CFG["ginkgo"]["proof"]))
 cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",pair(rt.CFG["ginkgo"]["cache_manifest"]));members=json.loads(cm.read_bytes())["members"]
 need(len(members)==34,"exact earlier independently reproduced all-source cache")
 for n in rt.TOPO:pin(cache/n,{k:members[n][k] for k in ("bytes","sha256")})
 for n,v in m["files"].items():need(Path(n).name==n,"flat exact additive source closure");pin(new/n,v)
 def st(n):return json.loads((new/n).read_bytes())
 proof=st("Ginkgo-Pachycaulous-Final-Source-Proof.json");accepted=st("Ginkgo-Pachycaulous-Accepted-Axis-IDs.json");strict=st("Ginkgo-Pachycaulous-All-Age-Strict-Gates.json");bark=st("Ginkgo-Pachycaulous-Native-Bark-Field-Stock-Proof.json");stock=st("Ginkgo-Pachycaulous-Stock-System-Preflight.json");plan=st("Ginkgo-Pachycaulous-Short-Shoot-Macro-Plan.json");litter=st("Ginkgo-Pachycaulous-Existing-Litter-Subsample-Proof.json")
 need(proof["actual_r3_parent_master_sha256"]==strict["actual_r3_parent_master_sha256"]==bark["actual_r3_master_sha256"]==plan["actual_parent_native_sha256"]==p["master"]["sha256"] and proof["actual_r3_stock_readback_sha256"]==strict["actual_r3_stock_readback_sha256"]==bark["actual_r3_stock_readback_sha256"]==plan["actual_parent_stock_readback_sha256"]==p["reopen"]["sha256"],"exact current source proof parent")
 need(len(accepted["axis_ids"])==len(set(accepted["axis_ids"]))==strict["final_accepted_count"]==proof["accepted_original_short_shoot_count"]==6276 and accepted["axis_ids_i32le_sha256"]==strict["final_accepted_axis_sha256"]==proof["accepted_axis_ids_sha256"] and len(proof["final_20_19_key_witnesses"])==39 and not stock["actual_20_source_key_mismatches"] and stock["exact_native_target_fan_mapping"] and stock["exact_spur_scar_source_fields"] and bark["prior_mismatch_count"]==0 and bark["checked_exact_vertices"]==112968,"actual existing all-age geometry, exact fan source and stock axial/age fields")
 need(proof["actual_fan_cap_seats"]["actual_original_fan_leaves"]==25069 and proof["actual_fan_cap_seats"]["new_radial_or_forward_apical_exit_gate"]==25069 and plan["original_existing_true_spur_axis"] in accepted["axis_ids"] and litter["actual_r3_parent_master_sha256"]==p["master"]["sha256"] and litter["actual_r3_stock_readback_sha256"]==p["reopen"]["sha256"] and litter["full_accepted_live_fans"]==25069 and litter["actual_existing_accepted_litter_sample_count"]==6262 and len(litter["actual_current_native_DATA_payload_match_counts"])==12 and litter["all_proposed_live_mapping_sha256"]==proof["actual_fan_cap_seats"]["fan_attachment_address_sha256"],"real original accepted live and actually sampled litter identities and chosen native macro")
 priorar=pin(q.prior_author,p["author"]);priorag=pin(q.prior_author_guard,p["author_guard"]);rb=pin(q.prior_readback,p["reopen"]);rg=pin(q.prior_reopen_guard,p["reopen_guard"])
 pa,pg,r,j=map(lambda x:json.loads(x.read_bytes()),(priorar,priorag,rb,rg))
 need(pg["schema"]==j["schema"]=="anuxeve.rare-tree.fine-root-garden-native-slot.v1" and pg["mode"]=="author" and j["mode"]=="reopen" and pg["result"]==j["result"]=="success" and pg["input_bytes_unchanged"] is True and j["input_bytes_unchanged"] is True and pg["outputs"][priorar.name]==p["author"] and pg["outputs"][p["name"]]==p["master"] and pa["new_master"]=={"name":p["name"],**p["master"]} and j["outputs"][rb.name]==p["reopen"] and r["source_unchanged"] is True and r["master_sha256"]==p["master"]["sha256"] and r["anatomy_in_editable"]["native_connected_components"]==1 and r["anatomy_in_editable"]["native_boundary_edges"]==0 and [x["frame"] for x in r["frames"]]==DATES,"actual exact independently reopened local garden and prior root proof")
 keys=[z["candidate_shape_key_sha256"] for z in proof["final_20_19_key_witnesses"] if z["kind"]=="saved_key"]
 need(len(keys)==20 and [z["exact_original_shape_key_sha256"] for z in proof["final_20_19_key_witnesses"] if z["kind"]=="saved_key"]==[z["sha256"] for z in r["native_key_positions"]],"actual exact original source for each future native key")
 need(q.master.is_file() and not q.master.is_symlink() and sha(q.master)==q.master_sha,"exact supplied native master")
 master=q.master.resolve(strict=True);pins[master]=info(master);need(master.stat().st_size<rt.FILES["author"],"same bounded source size")
 if q.mode=="author":
  need(master.name==p["name"] and info(master)==p["master"] and all(x is None for x in (q.author_receipt,q.author_guard,q.author_receipt_sha,q.author_guard_sha)),"exact actual previous master and source-only author")
  extra=[]
 else:
  ar,aj=rt.receipt(q.author_receipt,q.author_receipt_sha);ag,gj=rt.receipt(q.author_guard,q.author_guard_sha)
  need(gj["schema"]==SCHEMA and gj["mode"]=="author" and gj["species"]=="ginkgo" and gj["edition"]==ED and gj["result"]=="success" and gj["source_manifest_sha256"]==MANIFEST[1] and gj["actual_parent_master_sha256"]==p["master"]["sha256"] and gj["outputs"][ar.name]==info(ar) and master.name==NAME and aj["new_master"]=={"name":master.name,**info(master)} and gj["outputs"][master.name]==info(master),"exact new actual native author and independent reopen source")
  pins.update({ar:info(ar),ag:info(ag)});extra=["--author-receipt",str(ar),"--author-receipt-sha",q.author_receipt_sha]
 need(all(out not in f.parents and state not in f.parents for f in pins),"no earlier input can be overwritten by new state/output")
 for pth,v in pins.items():checked(pth,v)
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(new/"ginkgo_pachycaulous_native_author_reopen.py"),"--","--mode",q.mode,"--old-stage",str(old),"--grounded-stage",str(ground),"--asymmetric-stage",str(asym),"--garden-stage",str(garden),"--meadow-stage",str(meadow),"--optional-ground-stage",str(opt),"--new-stage",str(new),"--cache",str(cache),"--old-source-proof",str(oldp),"--prior-author",str(priorar),"--prior-author-guard",str(priorag),"--prior-readback",str(rb),"--prior-reopen-guard",str(rg),"--master-sha",q.master_sha,"--out",str(out),*extra]
 fail=None
 try:lg,wall,rss=rt.run(cmd,q.mode,state)
 except BaseException as e:fail=e
 for pth,v in pins.items():checked(pth,v)
 need(sha(rt.S)==rt.NATIVE_SHA,"exact stock input runtime unchanged")
 if fail is not None:raise fail
 if q.mode=="author":
  f=out/NAME;k=out/NAME.replace(".blend",".author.json")
  need({z.name for z in out.iterdir()}=={f.name,k.name} and lg.artist is not None and not lg.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"actual distinct no-render native candidate")
  d=json.loads(k.read_bytes());need(d["edition"]==ED and d["actual_r3_parent_master_sha256"]==p["master"]["sha256"] and d["actual_r3_stock_readback_sha256"]==p["reopen"]["sha256"] and [z["sha256"] for z in d["native_key_positions"]]==keys and d["actual_fan_source"]==proof["actual_fan_cap_seats"] and d["actual_native_fan_pairs"]["actual_live_fan_count"]==25069 and d["actual_native_fan_pairs"]["actual_sampled_litter_fan_count"]==6262 and d["actual_native_fan_pairs"]["actual_sampled_litter_effective_address_sha256"]==litter["accepted_litter_cap_mapping_i32le_sha256"] and d["actual_native_fan_pairs"]["actual_sampled_litter_angles_sha256"]==litter["accepted_litter_angles_f32le_sha256"] and all(d["actual_native_bark_local_fields"][t]==z for t,z in bark["new_candidate_hashes"].items()) and d["native_spur_scar_source_fields"]==proof["actual_spur_scar_field_hashes"] and d["new_master"]=={"name":f.name,**info(f)} and lg.artist["master"]==d["new_master"],"actual native authored geometry, new fan seats and true spur bark exact")
 else:
  f=out/"Native-Lifecycle-Readback.json";need({z.name for z in out.iterdir()}=={f.name} and lg.artist is None and lg.shots==DATES,"actual separate independent eleven-date native reopen")
  d=json.loads(f.read_bytes());need(d["edition"]==ED and d["master_sha256"]==q.master_sha and d["source_unchanged"] is True and d["actual_r3_parent_master_sha256"]==p["master"]["sha256"] and [z["sha256"] for z in d["native_key_positions"]]==keys and d["local_bark_fields"]==bark["new_candidate_hashes"] and d["native_spur_scar_source_fields"]==proof["actual_spur_scar_field_hashes"] and d["actual_native_fan_pairs"]["actual_live_fan_count"]==25069 and d["actual_native_fan_pairs"]["actual_sampled_litter_fan_count"]==6262 and d["actual_native_fan_pairs"]["actual_sampled_litter_effective_address_sha256"]==litter["accepted_litter_cap_mapping_i32le_sha256"] and d["actual_native_fan_pairs"]["actual_sampled_litter_angles_sha256"]==litter["accepted_litter_angles_f32le_sha256"] and d["actual_native_fan_pairs"]["actual_effective_address_sha256"]==proof["actual_fan_cap_seats"]["fan_attachment_address_sha256"] and [z["frame"] for z in d["actual_native_macro_fan_witness"]]==[506,615] and d["anatomy_in_editable"]["native_boundary_edges"]==0,"actual saved native fan+spur exact independent source and lifecycle fields")
 result={"schema":SCHEMA,"species":"ginkgo","edition":ED,"mode":q.mode,"result":"success","source_manifest_sha256":MANIFEST[1],"actual_parent_master_sha256":p["master"]["sha256"],"actual_parent_stock_readback_sha256":p["reopen"]["sha256"],"actual_parent_stock_guard_sha256":p["reopen_guard"]["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":lg.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{f.name:info(f) for f in out.iterdir()},"scope":"Earlier exact isolated native guard; one no-render author or separate stock independent reopen only. No transfer, publish or previous source replacement."}
 rpath=state/"Ginkgo-True-Spur-Native-Guard-Receipt.json"
 with rpath.open("x") as o:json.dump(result,o,indent=2,sort_keys=True)
 print(json.dumps({"receipt_sha256":sha(rpath),"outputs":result["outputs"],"wall_s":wall,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
