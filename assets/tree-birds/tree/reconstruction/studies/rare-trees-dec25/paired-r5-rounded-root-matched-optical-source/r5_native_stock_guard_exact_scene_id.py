#!/usr/bin/env python3
"""Strict separate paired R5 original round root bodies / independent stock reopen only.
The exact earlier review isolation subprocess and resource caps are reused.
No rendering, native retries, previous file edits, transfer or push.
"""
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST=(12090,"78a30579702b1cfab14cb0d644932ec25f7814949229d637bf80aff6148813bf")
RUNTIME=(21833,"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40")
TOKEN="rare-paired-r5-rounded-root-body-stock-exact-scene-id-v1"
CHECKED_NATIVE=(15755, 'ef576d0b3a17f619dabec8d631cf2881ccd94dfea8aca5835d6ee47cea11fd8f')
SCENE_ID_PROOF=(2036, 'c216f836e29e8e3da826ac1c9e8b367d475f2101df58b979522ee843e936e183')
SCHEMA="anuxeve.rare-tree.r5-rounded-original-root-bark-native-slot.v1"
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def pair(v):return {"bytes":v[0],"sha256":v[1]}
def checked(p,v):
 need(p.is_file() and not p.is_symlink() and info(p)==v,"exact file input mismatch "+p.name)
 return p.resolve(strict=True)
def directory(p,fresh=False):
 need(p.is_dir() and not p.is_symlink() and (not fresh or not list(p.iterdir())),"expected actual directory/fresh where indicated "+p.name)
 return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True);ap.add_argument("--authorization",required=True)
 for n in ("master","old-stage","grounded-stage","asymmetric-stage","garden-stage","r4-stage","meadow-stage","optional-ground-stage","new-stage","cache","runtime-guard","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","prior-optical-receipt","prior-optical-png","out","state"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True)
 for n in ("author-receipt","author-guard"):ap.add_argument("--"+n,type=Path)
 for n in ("author-receipt-sha","author-guard-sha"):ap.add_argument("--"+n)
 a=ap.parse_args();k=a.species;need(a.authorization==TOKEN and a.mode=="reopen","exact separately coordinated one-species stock readback of saved Scene ID")
 old,ground,asym,garden,r4stage,meadow,opt,new,cache=map(directory,(a.old_stage,a.grounded_stage,a.asymmetric_stage,a.garden_stage,a.r4_stage,a.meadow_stage,a.optional_ground_stage,a.new_stage,a.cache))
 out,state=directory(a.out,True),directory(a.state,True);need(out!=state and out not in state.parents and state not in out.parents,"fresh disjoint private output and state")
 runtime=checked(a.runtime_guard,pair(RUNTIME));manifest=checked(new/"source-manifest.json",pair(MANIFEST));m=json.loads(manifest.read_bytes());p=m["actual_parents"][k];base=m["exact_prior_source_closures"]
 need(base["guard_runtime"]==pair(RUNTIME),"exact previous reviewed isolated native helper")
 spec=importlib.util.spec_from_file_location("actual_prior_guard",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt)
 rt.PREFIXES=(b"RARE_GUARD_EXEC",b"R5_NATIVE_AUTHOR",b"R5_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135} and rt.FILES=={"author":80_000_000,"reopen":1_000_000} and rt.AS=={"author":5*1024**3,"reopen":6*1024**3} and rt.RSS_EARLY_KIB==2368*1024,"same existing stock isolated subprocess caps")
 need(sha(rt.S)==rt.NATIVE_SHA==m["exact_stock_runtime_sha256"] and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"same exact earlier runtime, host and disk floors")
 pins={runtime:pair(RUNTIME),manifest:pair(MANIFEST)}
 verification=Path(__file__).resolve().parent
 native=checked(verification/"r5_native_stock_reopen_exact_scene_id.py",pair(CHECKED_NATIVE))
 sid=checked(verification/"R5-Actual-Scene-ID-Readback.json",pair(SCENE_ID_PROOF))
 pins[native]=pair(CHECKED_NATIVE);pins[sid]=pair(SCENE_ID_PROOF)
 s=json.loads(sid.read_bytes())[k]
 need(s["master_sha256"]==a.master_sha and s["exact_author_receipt_sha256"]==a.author_receipt_sha and s["actual_master_filename"]==p["future_name"] and s["requested_scene_title"]==p["future_title"] and s["actual_saved_scene_id"]["actual_name"]==p["future_title"].encode()[:63].decode() and s["actual_saved_scene_id"]["actual_name_bytes"]==63 and s["actual_saved_scene_id"]["exact_null_terminated"] is True,"actual exact independently decoded Blender Scene ID metadata")
 def pin(q,v):
  q=checked(q,v);pins[q]=v;return q
 def closure(f,v):
  q=pin(f/"source-manifest.json",v);d=json.loads(q.read_bytes())
  for n,w in d["files"].items():
   need(Path(n).name==n,"flat exact earlier source closure member")
   pin(f/n,{i:w[i] for i in ("bytes","sha256")})
  return d
 closure(old,base["ginkgo_original_v51" if k=="ginkgo" else "sweetgum_original_v4"]);closure(asym,base["asymmetric_roots"]);gm=closure(garden,base["root_garden_r3"]);b=gm["exact_existing_source_closures"]
 closure(meadow,b["grounded_meadow"]);closure(opt,b["optional_ground"]);closure(r4stage,base["root_r4"])
 for n,v in rt.COMMON.items():pin(ground/n,pair(v))
 oldp=pin(a.old_source_proof,pair(rt.CFG[k]["proof"]));pr=json.loads(oldp.read_bytes())
 need(sha(oldp)==p["old_source_proof_sha256"],"exact approved previously reproduced original topology")
 if k=="ginkgo":
  cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",pair(rt.CFG[k]["cache_manifest"]));members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"exact original Ginkgo source cache")
 else:members=pr["original_topology_members"];need(set(members)==set(rt.TOPO),"exact prior Sweetgum topology cache")
 for n in rt.TOPO:pin(cache/n,{i:members[n][i] for i in ("bytes","sha256")})
 for n,v in m["files"].items():need(Path(n).name==n,"flat new readable source closure");pin(new/n,v)
 def pf(n):return json.loads((new/n).read_bytes())
 root=pf(p["geometry_proof"]);bark=pf(p["bark_proof"]);turf=pf(p["turf_proof"]);body=pf(p["original_body_record_manifest"])
 keys=root["all_age_witnesses"];r=[q for q in keys if q["kind"]=="saved_key"]
 need(root["actual_r4_parent_master_sha256"]==bark["actual_r4_parent_sha256"]==turf["actual_r4_parent_master_sha256"]==body["actual_r4_parent_master_sha256"]==p["master"]["sha256"] and root["actual_r4_parent_stock_readback_sha256"]==p["reopen"]["sha256"] and len(keys)==39 and len(r)==20 and not root["failures"] and sum(q["changed"]>0 for q in r)==7 and all(q["strict_gate"] is None or (q["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 and q["whole_actual_changed_face_gate"]["strict_cross_pairs"]==0) for q in keys),"actual true original rounded native root body from exact physical source, all changed original key and midpoint crossings zero")
 need(bark["numpy"]=="2.2.4" and bark["actual_r5_future_native_original_fields"]["rest"]["sha256"]==r[-1]["candidate_sha256"] and bark["actual_r5_future_native_original_fields"]["birth"]==bark["actual_old_native_fields"]["birth"] and turf["actual_exact_old_r4_raw_contact_replayed"]["actual_prior_exact_basal_ring_count"]==10 and turf["actual_exact_old_r4_raw_contact_replayed"]["actual_prior_raw_contact_proof_exact"] is True and turf["all_old_rooted_grass_coordinates_origins_faces_roles_and_far_exact"] is True and all(turf["future_native_mesh_witness"][q]==v for q,v in turf["actual_old_native_mesh_witness"].items() if q!="fade_sha256") and len(body["records"])==7 and all(q["candidate_stock_current_native_key_sha256"]==r[int(i)]["candidate_sha256"] for i,q in body["records"].items()),"actual true native body source records, old/new physical chart and exact retained original live turf only earlier root contact")
 prevpic=pin(a.prior_optical_png,{q:p["actual_prior_optical_png"][q] for q in ("bytes","sha256")});prevopt=pin(a.prior_optical_receipt,p["actual_prior_optical_receipt"]);pic=json.loads(prevopt.read_bytes())
 need(prevpic.name==p["actual_prior_optical_png"]["name"] and pic["source_sha256"]==p["master"]["sha256"] and pic["sanitized_png"]=={"file":prevpic.name,**info(prevpic)} and pic["frame"]==506 and pic["actual_native_guard"]["native_master_sha256"]==p["master"]["sha256"],"actual prior same R4 matched art-rejected root native optical evidence and exact source")
 priorar=pin(a.prior_author,p["author"]);priorag=pin(a.prior_author_guard,p["author_guard"]);rb=pin(a.prior_readback,p["reopen"]);rg=pin(a.prior_reopen_guard,p["reopen_guard"])
 ar0,ag0,oldrb,oldrg=map(lambda z:json.loads(z.read_bytes()),(priorar,priorag,rb,rg))
 dts=[1,82,233,382,447,506,552,p["peak"],585,615,640]
 need(ag0["schema"]==oldrg["schema"]=="anuxeve.rare-tree.paired-r4-root-grain-turf-native-slot.v1" and ag0["mode"]=="author" and oldrg["mode"]=="reopen" and ag0["result"]==oldrg["result"]=="success" and ag0["input_bytes_unchanged"] and oldrg["input_bytes_unchanged"] and ag0["outputs"][priorar.name]==p["author"] and ag0["outputs"][p["name"]]==p["master"] and ar0["new_master"]=={"name":p["name"],**p["master"]} and oldrg["outputs"][rb.name]==p["reopen"] and oldrb["master_sha256"]==p["master"]["sha256"] and oldrb["source_unchanged"] is True and oldrb["bark_fields"]==bark["actual_old_native_fields"] and oldrb["curvilinear_chart"]=={q:bark["old_chart_exact_replay"][q] for q in ("radial","axial")} and oldrg["source_manifest_sha256"]==base["root_r4"]["sha256"] and ag0["source_manifest_sha256"]==base["root_r4"]["sha256"] and [x["frame"] for x in oldrb["frames"]]==dts and [z["old_sha256"] for z in r]==[z["sha256"] for z in oldrb["native_key_positions"]],"actual exact R4 earlier master and independent native source geometry, clock and bark witness")
 w=oldrb["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==p["welded_sockets"] and w["native_surface_vertices"]==p["wood_vertices"] and w["native_surface_faces"]==p["wood_faces"],"actual prior original true continuous native topology")
 need(a.master.is_file() and not a.master.is_symlink() and sha(a.master)==a.master_sha,"actual supplied native source pin");master=a.master.resolve(strict=True);pins[master]=info(master);need(master.stat().st_size<rt.FILES["author"],"bounded exact previous source")
 if a.mode=="author":
  need(master.name==p["name"] and info(master)==p["master"] and all(x is None for x in (a.author_receipt,a.author_guard,a.author_receipt_sha,a.author_guard_sha)),"actual previous source and distinct additive native author")
  extra=[]
 else:
  q,ad=rt.receipt(a.author_receipt,a.author_receipt_sha);v,gd=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gd["schema"]==SCHEMA and gd["species"]==k and gd["mode"]=="author" and gd["edition"]==p["future_edition"] and gd["result"]=="success" and gd["source_manifest_sha256"]==MANIFEST[1] and gd["actual_r4_parent_sha256"]==p["master"]["sha256"] and gd["outputs"][q.name]==info(q) and master.name==p["future_name"] and ad["new_master"]=={"name":master.name,**info(master)} and gd["outputs"][master.name]==info(master),"exact actual new guarded author before independent stock reopen")
  pins.update({q:info(q),v:info(v)});extra=["--author-receipt",str(q),"--author-receipt-sha",a.author_receipt_sha]
 need(all(out not in q.parents and state not in q.parents for q in pins),"all actual previous native input sources outside output and state")
 for q,v in pins.items():checked(q,v)
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(native),"--","--species",k,"--mode",a.mode,"--old-stage",str(old),"--grounded-stage",str(ground),"--asymmetric-stage",str(asym),"--garden-stage",str(garden),"--r4-stage",str(r4stage),"--meadow-stage",str(meadow),"--optional-ground-stage",str(opt),"--new-stage",str(new),"--cache",str(cache),"--old-source-proof",str(oldp),"--prior-author",str(priorar),"--prior-author-guard",str(priorag),"--prior-readback",str(rb),"--prior-reopen-guard",str(rg),"--master-sha",a.master_sha,"--out",str(out),*extra]
 err=None
 try:log,wall,rss=rt.run(cmd,a.mode,state)
 except BaseException as e:err=e
 for q,v in pins.items():checked(q,v)
 need(sha(rt.S)==rt.NATIVE_SHA,"pinned native stock binary unchanged")
 if err is not None:raise err
 kh=[q["candidate_sha256"] for q in r]
 if a.mode=="author":
  f=out/p["future_name"];ar=out/f.name.replace(".blend",".author.json");need({z.name for z in out.iterdir()}=={f.name,ar.name} and log.artist is not None and not log.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"actual distinct no-render native author only")
  d=json.loads(ar.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r5-rounded-original-root-bark-native-author.v1" and d["species"]==k and d["edition"]==p["future_edition"] and d["actual_r4_parent_sha256"]==p["master"]["sha256"] and [q["sha256"] for q in d["actual_native_keys"]]==kh and d["bark_fields"]==bark["actual_r5_future_native_original_fields"] and d["curvilinear_chart"]=={q:bark["new_curvilinear_chart"][q] for q in ("radial","axial")} and all(d["actual_grass"][q]==v for q,v in turf["future_native_mesh_witness"].items() if q in d["actual_grass"]) and all(d["bark_graphs"][q]==v for q,v in oldrb["bark_graphs"].items() if int(q)>1) and d["new_master"]=={"name":f.name,**info(f)} and log.artist["master"]==d["new_master"],"actual exact new native editable true round root and physical fissure charts, same existing turf")
 else:
  f=out/"Native-Lifecycle-Readback.json";need({z.name for z in out.iterdir()}=={f.name} and log.artist is None and log.shots==dts,"independent actual eleven-date native reopen")
  d=json.loads(f.read_bytes());need(d["schema"]=="anuxeve.rare-tree.r5-rounded-original-root-bark-native-reopen.v1" and d["species"]==k and d["edition"]==p["future_edition"] and d["source_unchanged"] is True and d["master_sha256"]==a.master_sha and d["actual_r4_parent_sha256"]==p["master"]["sha256"] and [q["sha256"] for q in d["native_key_positions"]]==kh and d["bark_fields"]==bark["actual_r5_future_native_original_fields"] and d["curvilinear_chart"]=={q:bark["new_curvilinear_chart"][q] for q in ("radial","axial")} and all(d["actual_grass"][q]==v for q,v in turf["future_native_mesh_witness"].items() if q in d["actual_grass"]) and [x["frame"] for x in d["frames"]]==dts and len(d["actual_grass_contact_motion"])==6 and d["anatomy_in_editable"]["native_boundary_edges"]==0,"actual saved source true same root body and original connected topology, previous turf and actual old clock independently reopened")
 result={"schema":SCHEMA,"species":k,"edition":p["future_edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST[1],"exact_actual_scene_id_proof_sha256":SCENE_ID_PROOF[1],"corrected_stock_native_script_sha256":CHECKED_NATIVE[1],"actual_saved_scene_id_name":s["actual_saved_scene_id"]["actual_name"],"actual_r4_parent_sha256":p["master"]["sha256"],"actual_r4_parent_stock_readback_sha256":p["reopen"]["sha256"],"actual_r4_parent_stock_guard_sha256":p["reopen_guard"]["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(q) for q in out.iterdir()},"scope":"Same exact established native isolated subprocess, distinct author or separate stock reopen only. No render, transfer, publish or original source replacement."}
 q=state/"R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json"
 with q.open("x") as o:json.dump(result,o,indent=2,sort_keys=True)
 print(json.dumps({"receipt_sha256":sha(q),"outputs":result["outputs"],"wall_s":wall,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
