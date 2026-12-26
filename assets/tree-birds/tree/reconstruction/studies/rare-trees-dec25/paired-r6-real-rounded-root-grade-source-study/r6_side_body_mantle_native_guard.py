#!/usr/bin/env python3
"""One coordinated exact current R5 -> R6 native author or independent stock.
Reuse exact existing 2CPU isolated stock Blender subprocess, no render/transfer.
"""
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST=(10462,"212d348e4106bee5e1b3954a2c9151636245fc97b61d4253ad498df78847b7d2")
RUNTIME=(21833,"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40")
TOKEN="rare-paired-r6-rounded-side-root-mantle-bark-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.r6-rounded-side-root-mantle-native-slot.v1"
PRIOR="anuxeve.rare-tree.r5-rounded-original-root-bark-native-slot.v1"
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def pair(v):return {"bytes":v[0],"sha256":v[1]}
def checked(p,v):
 need(p.is_file()and not p.is_symlink()and info(p)==v,"exact immutable input pin "+p.name);return p.resolve(strict=True)
def directory(p,fresh=False):
 need(p.is_dir()and not p.is_symlink()and (not fresh or not list(p.iterdir())),"actual distinct directory "+p.name);return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True);ap.add_argument("--authorization",required=True)
 for n in ("master","old-stage","grounded-stage","asymmetric-stage","garden-stage","r4-stage","r5-stage","r5-review-stage","pure-read-stage","meadow-stage","optional-ground-stage","new-stage","cache","runtime-guard","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","prior-optical-receipt","prior-optical-png","out","state"):ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True)
 for n in ("author-receipt","author-guard"):ap.add_argument("--"+n,type=Path)
 for n in ("author-receipt-sha","author-guard-sha"):ap.add_argument("--"+n)
 a=ap.parse_args();k=a.species;need(a.authorization==TOKEN,"exact single coordinated native author or independent stock readback")
 old,ground,asym,garden,r4,r5,r5review,pure,meadow,opt,new,cache=map(directory,(a.old_stage,a.grounded_stage,a.asymmetric_stage,a.garden_stage,a.r4_stage,a.r5_stage,a.r5_review_stage,a.pure_read_stage,a.meadow_stage,a.optional_ground_stage,a.new_stage,a.cache));out,state=directory(a.out,True),directory(a.state,True)
 need(out!=state and out not in state.parents and state not in out.parents,"fresh private output and state")
 runtime=checked(a.runtime_guard,pair(RUNTIME));mf=checked(new/"source-manifest.json",pair(MANIFEST));m=json.loads(mf.read_bytes());p=m["actual_parents"][k];pc=m["exact_prior_source_closures"];need(pc["guard_runtime"]==pair(RUNTIME),"exact same existing reviewed subprocess")
 spec=importlib.util.spec_from_file_location("exact_existing_guard_runtime",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt)
 rt.PREFIXES=(b"RARE_GUARD_EXEC",b"R6_NATIVE_AUTHOR",b"R6_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135} and rt.FILES=={"author":80_000_000,"reopen":1_000_000}and rt.AS=={"author":5*1024**3,"reopen":6*1024**3} and rt.RSS_EARLY_KIB==2368*1024,"exact earlier stock caps unchanged")
 need(sha(rt.S)==rt.NATIVE_SHA==m["exact_stock_runtime_sha256"] and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"exact original runtime and same host/disk floors")
 pins={runtime:pair(RUNTIME),mf:pair(MANIFEST)}
 def pin(q,v):
  q=checked(q,v);pins[q]=v;return q
 def closure(f,v):
  q=pin(f/"source-manifest.json",v);j=json.loads(q.read_bytes())
  for n,w in j["files"].items():need(Path(n).name==n,"flat exact earlier readable source closure");pin(f/n,{i:w[i]for i in ("bytes","sha256")})
  return j
 closure(old,pc["ginkgo_original_v51"if k=="ginkgo"else"sweetgum_original_v4"]);closure(asym,pc["asymmetric_roots"]);gm=closure(garden,pc["root_garden_r3"]);q=gm["exact_existing_source_closures"];closure(meadow,q["grounded_meadow"]);closure(opt,q["optional_ground"]);closure(r4,pc["root_r4"]);old5=closure(r5,pc["root_r5"]);review5=closure(r5review,m["exact_r5_prior_actual_stock_source_identity_closure"]);dep=m["exact_pure_source_read_dependency"];need(pure.name==dep["relative_species_stage"],"same exact independent pure evidence source binding");pin(pure/dep["file"],{n:dep[n]for n in ("bytes","sha256")})
 for n,v in rt.COMMON.items():pin(ground/n,pair(v))
 oldp=pin(a.old_source_proof,pair(rt.CFG[k]["proof"]));pr=json.loads(oldp.read_bytes());need(sha(oldp)==p["old_source_proof_sha256"],"exact proven original topology source")
 if k=="ginkgo":
  cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",pair(rt.CFG[k]["cache_manifest"]));members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"actual same original native Ginkgo cache")
 else:members=pr["original_topology_members"];need(set(members)==set(rt.TOPO),"same exact Sweetgum topology source")
 for n in rt.TOPO:pin(cache/n,{i:members[n][i]for i in ("bytes","sha256")})
 for n,v in m["files"].items():need(Path(n).name==n,"flat actual new source closure");pin(new/n,v)
 pf=lambda n:json.loads((new/n).read_bytes());root=pf(p["geometry_proof"]);bark=pf(p["bark_proof"]);turf=pf(p["turf_proof"]);pp5=old5["actual_parents"][k];oldt=json.loads((r5/pp5["turf_proof"]).read_bytes())
 keys=root["all_age_witnesses"];saved=[q for q in keys if q["kind"]=="saved_key"]
 need(root["actual_r5_parent_master_sha256"]==bark["actual_r5_parent_sha256"]==turf["actual_r5_parent_master_sha256"]==p["master"]["sha256"] and root["actual_r5_parent_stock_readback_sha256"]==p["reopen"]["sha256"] and len(keys)==39 and len(saved)==20 and not root["failures"] and all(q["strict_gate"] is None or (q["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 and q["whole_actual_changed_face_gate"]["strict_cross_pairs"]==0)for q in keys) and root["actual_adult_key_sha256"]==saved[-1]["candidate_sha256"] and saved[-1]["changed_root_vertices"]>500 and saved[-1]["changed_original_coarse_basal_trunk_vertices"]>100,"actual whole original side root/mantle native all-age source strict contact proof")
 need(bark["numpy"]=="2.2.4" and bark["actual_r6_future_native_fields"]["rest"]["sha256"]==saved[-1]["candidate_sha256"]and bark["actual_r6_future_native_fields"]["birth"]==bark["actual_old_native_fields"]["birth"] and bark["max_actual_radial_chart_change_outside_root_trunk_m"]==0. and bark["max_actual_attached_axial_arc_shift_outside_root_trunk_m"]<3e-6 and bark["actual_r6_root_and_mantle_geometry_proof_sha256"]==m["files"][p["geometry_proof"]]["sha256"] and turf["actual_r6_geometry_proof_sha256"]==m["files"][p["geometry_proof"]]["sha256"] and turf["actual_exact_r5_raw_contact_replayed"]==oldt["actual_new_rounded_root_source_contact"] and turf["actual_same_prior_basal_ring_count"]==10 and turf["all_existing_source_grass_except_earlier_contact_exact"] is True and all(turf["actual_future_native_mesh_witness"][q]==v for q,v in turf["actual_old_native_mesh_witness"].items()if q!="fade_sha256"),"actual exact new native dependent physical chart, retained tiny arc continuity and only earlier existing root-contact source turf")
 prevpic=pin(a.prior_optical_png,{q:p["actual_prior_optical_png"][q]for q in ("bytes","sha256")});prevopt=pin(a.prior_optical_receipt,p["actual_prior_optical_receipt"]);pic=json.loads(prevopt.read_bytes());need(prevpic.name==p["actual_prior_optical_png"]["name"] and pic["source_sha256"]==p["master"]["sha256"]and pic["sanitized_png"]=={"file":prevpic.name,**info(prevpic)}and pic["frame"]==506 and pic["actual_native_guard"]["native_master_sha256"]==p["master"]["sha256"],"actual previously matched R5 art evidence and same previous editable")
 priorar=pin(a.prior_author,p["author"]);priorag=pin(a.prior_author_guard,p["author_guard"]);rb=pin(a.prior_readback,p["reopen"]);rg=pin(a.prior_reopen_guard,p["reopen_guard"])
 ar0,ag0,rd0,rg0=[json.loads(f.read_bytes())for f in (priorar,priorag,rb,rg)]
 dts=[1,82,233,382,447,506,552,p["peak"],585,615,640]
 need(ag0["schema"]==rg0["schema"]==PRIOR and ag0["mode"]=="author"and rg0["mode"]=="reopen"and ag0["result"]==rg0["result"]=="success"and ag0["input_bytes_unchanged"]and rg0["input_bytes_unchanged"]and ag0["outputs"][priorar.name]==p["author"]and ag0["outputs"][p["name"]]==p["master"]and ar0["new_master"]=={"name":p["name"],**p["master"]}and rg0["outputs"][rb.name]==p["reopen"]and rd0["master_sha256"]==p["master"]["sha256"]and rd0["source_unchanged"]is True and rd0["bark_fields"]==bark["actual_old_native_fields"]and rd0["curvilinear_chart"]=={q:bark["actual_old_chart_exact_replay"][q]for q in ("radial","axial")}and rg0["source_manifest_sha256"]==pc["root_r5"]["sha256"]and ag0["source_manifest_sha256"]==pc["root_r5"]["sha256"]and rg0["exact_actual_scene_id_proof_sha256"]==review5["files"]["R5-Actual-Scene-ID-Readback.json"]["sha256"]and rg0["actual_saved_scene_id_name"]==p["stored_title"]and [x["frame"]for x in rd0["frames"]]==dts and [q["old_sha256"]for q in saved]==[q["sha256"]for q in rd0["native_key_positions"]],"actual exact R5 authored and independently reopened all previous native source geometry and clock/field continuity")
 w=rd0["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==p["welded_sockets"]and w["native_surface_vertices"]==p["wood_vertices"]and w["native_surface_faces"]==p["wood_faces"],"actual original native welded anatomical topology")
 need(a.master.is_file()and not a.master.is_symlink()and sha(a.master)==a.master_sha,"exact actual prior native master supplied");master=a.master.resolve(strict=True);pins[master]=info(master);need(master.stat().st_size<rt.FILES["author"],"same guarded source upper bound")
 if a.mode=="author":
  need(master.name==p["name"]and info(master)==p["master"]and all(x is None for x in (a.author_receipt,a.author_guard,a.author_receipt_sha,a.author_guard_sha)),"actual current R5 distinct additive author only");extra=[]
 else:
  z,ad=rt.receipt(a.author_receipt,a.author_receipt_sha);q,gd=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gd["schema"]==SCHEMA and gd["species"]==k and gd["mode"]=="author"and gd["edition"]==p["future_edition"]and gd["result"]=="success"and gd["source_manifest_sha256"]==MANIFEST[1]and gd["actual_r5_parent_sha256"]==p["master"]["sha256"]and gd["outputs"][z.name]==info(z)and master.name==p["future_name"]and ad["new_master"]=={"name":master.name,**info(master)}and gd["outputs"][master.name]==info(master),"actual new R6 author independently read back")
  pins.update({z:info(z),q:info(q)});extra=["--author-receipt",str(z),"--author-receipt-sha",a.author_receipt_sha]
 need(all(out not in q.parents and state not in q.parents for q in pins),"all old native inputs unchanged outside new output")
 for q,v in pins.items():checked(q,v)
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(new/"r6_side_body_mantle_native_author_reopen.py"),"--","--species",k,"--mode",a.mode,"--old-stage",str(old),"--grounded-stage",str(ground),"--asymmetric-stage",str(asym),"--garden-stage",str(garden),"--r4-stage",str(r4),"--r5-stage",str(r5),"--meadow-stage",str(meadow),"--optional-ground-stage",str(opt),"--new-stage",str(new),"--cache",str(cache),"--old-source-proof",str(oldp),"--prior-author",str(priorar),"--prior-author-guard",str(priorag),"--prior-readback",str(rb),"--prior-reopen-guard",str(rg),"--master-sha",a.master_sha,"--out",str(out),*extra]
 err=None
 try:log,wall,rss=rt.run(cmd,a.mode,state)
 except BaseException as e:err=e
 for q,v in pins.items():checked(q,v)
 need(sha(rt.S)==rt.NATIVE_SHA,"stock runtime unchanged")
 if err is not None:raise err
 kh=[q["candidate_sha256"]for q in saved]
 if a.mode=="author":
  f=out/p["future_name"];ar=out/f.name.replace(".blend",".author.json");need({z.name for z in out.iterdir()}=={f.name,ar.name} and log.artist is not None and not log.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"one actual distinct no-render saved editable")
  d=json.loads(ar.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r6-rounded-side-root-mantle-native-author.v1"and d["species"]==k and d["edition"]==p["future_edition"]and d["actual_r5_parent_sha256"]==p["master"]["sha256"]and [q["sha256"]for q in d["actual_native_keys"]]==kh and d["bark_fields"]==bark["actual_r6_future_native_fields"]and d["curvilinear_chart"]=={q:bark["actual_new_curvilinear_chart"][q]for q in ("radial","axial")}and all(d["actual_grass"][q]==v for q,v in turf["actual_future_native_mesh_witness"].items()if q in d["actual_grass"])and all(d["bark_graphs"][q]==v for q,v in rd0["bark_graphs"].items()if int(q)>1)and len(d["physical_fracture_graph"])==2 and d["new_master"]=={"name":f.name,**info(f)}and log.artist["master"]==d["new_master"],"actual new native real physical rounded geometry and true bark fracture, existing grounded material source")
 else:
  f=out/"Native-Lifecycle-Readback.json";need({z.name for z in out.iterdir()}=={f.name}and log.artist is None and log.shots==dts,"actual independent 11 evaluated native dates")
  d=json.loads(f.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r6-rounded-side-root-mantle-native-reopen.v1"and d["species"]==k and d["edition"]==p["future_edition"]and d["source_unchanged"]is True and d["master_sha256"]==a.master_sha and d["actual_r5_parent_sha256"]==p["master"]["sha256"]and [q["sha256"]for q in d["native_key_positions"]]==kh and d["bark_fields"]==bark["actual_r6_future_native_fields"]and d["curvilinear_chart"]=={q:bark["actual_new_curvilinear_chart"][q]for q in ("radial","axial")}and all(d["actual_grass"][q]==v for q,v in turf["actual_future_native_mesh_witness"].items()if q in d["actual_grass"])and [x["frame"]for x in d["frames"]]==dts and len(d["actual_grass_contact_motion"])==6 and d["anatomy_in_editable"]["native_boundary_edges"]==0 and len(d["physical_fracture_graph"])==2,"actual R6 independent stock original connected rooted lifecycle, physical bark graph and actual prior clock")
 result={"schema":SCHEMA,"species":k,"edition":p["future_edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST[1],"actual_r5_parent_sha256":p["master"]["sha256"],"actual_r5_parent_stock_readback_sha256":p["reopen"]["sha256"],"actual_r5_parent_stock_guard_sha256":p["reopen_guard"]["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(q)for q in out.iterdir()},"scope":"Original exact isolated stock subprocess; one distinct additive actual native author or independent source readback. No native render or old source replacement."}
 q=state/"R6-Side-Root-Mantle-Native-Guard-Receipt.json"
 with q.open("x")as o:json.dump(result,o,indent=2,sort_keys=True)
 print(json.dumps({"receipt_sha256":sha(q),"outputs":result["outputs"],"wall_s":wall,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
