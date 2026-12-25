#!/usr/bin/env python3
"""Strict separate paired r4 native author / independent stock reopen only.
The exact earlier review isolation subprocess and resource caps are reused.
No rendering, native retries, previous file edits, transfer or push.
"""
import argparse,hashlib,importlib.util,json,re,shutil,sys
from pathlib import Path
MANIFEST=(7891,"a895b94165e82a22a53639844a392d14ae746642068184ced065cf7b4616e1b1")
RUNTIME=(21833,"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40")
TOKEN="rare-paired-r4-root-grain-turf-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.paired-r4-root-grain-turf-native-slot.v1"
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
 for n in ("master","old-stage","grounded-stage","asymmetric-stage","garden-stage","meadow-stage","optional-ground-stage","new-stage","cache","runtime-guard","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out","state"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True)
 for n in ("author-receipt","author-guard"):ap.add_argument("--"+n,type=Path)
 for n in ("author-receipt-sha","author-guard-sha"):ap.add_argument("--"+n)
 a=ap.parse_args();k=a.species;need(a.authorization==TOKEN,"exact separately coordinated one-species author or independent readback")
 old,ground,asym,garden,meadow,opt,new,cache=map(directory,(a.old_stage,a.grounded_stage,a.asymmetric_stage,a.garden_stage,a.meadow_stage,a.optional_ground_stage,a.new_stage,a.cache))
 out,state=directory(a.out,True),directory(a.state,True);need(out!=state and out not in state.parents and state not in out.parents,"fresh disjoint private output and state")
 runtime=checked(a.runtime_guard,pair(RUNTIME));manifest=checked(new/"source-manifest.json",pair(MANIFEST));m=json.loads(manifest.read_bytes());p=m["actual_parents"][k];base=m["exact_prior_source_closures"]
 need(base["guard_runtime"]==pair(RUNTIME),"exact previous reviewed isolated native helper")
 spec=importlib.util.spec_from_file_location("actual_prior_guard",runtime);rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt)
 rt.PREFIXES=(b"RARE_GUARD_EXEC",b"R4_NATIVE_AUTHOR",b"R4_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135} and rt.FILES=={"author":80_000_000,"reopen":1_000_000} and rt.AS=={"author":5*1024**3,"reopen":6*1024**3} and rt.RSS_EARLY_KIB==2368*1024,"same existing stock isolated subprocess caps")
 need(sha(rt.S)==rt.NATIVE_SHA==m["exact_stock_runtime_sha256"] and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"same exact earlier runtime, host and disk floors")
 pins={runtime:pair(RUNTIME),manifest:pair(MANIFEST)}
 def pin(q,v):
  q=checked(q,v);pins[q]=v;return q
 def closure(f,v):
  q=pin(f/"source-manifest.json",v);d=json.loads(q.read_bytes())
  for n,w in d["files"].items():
   need(Path(n).name==n,"flat exact earlier source closure member")
   pin(f/n,{i:w[i] for i in ("bytes","sha256")})
  return d
 closure(old,base["ginkgo_original_v51" if k=="ginkgo" else "sweetgum_original_v4"]);closure(asym,base["asymmetric_roots"]);gm=closure(garden,base["root_garden_r3"]);b=gm["exact_existing_source_closures"]
 closure(meadow,b["grounded_meadow"]);closure(opt,b["optional_ground"])
 for n,v in rt.COMMON.items():pin(ground/n,pair(v))
 oldp=pin(a.old_source_proof,pair(rt.CFG[k]["proof"]));pr=json.loads(oldp.read_bytes())
 need(sha(oldp)==p["old_source_proof_sha256"],"exact approved previously reproduced original topology")
 if k=="ginkgo":
  cm=pin(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",pair(rt.CFG[k]["cache_manifest"]));members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"exact original Ginkgo source cache")
 else:members=pr["original_topology_members"];need(set(members)==set(rt.TOPO),"exact prior Sweetgum topology cache")
 for n in rt.TOPO:pin(cache/n,{i:members[n][i] for i in ("bytes","sha256")})
 for n,v in m["files"].items():need(Path(n).name==n,"flat new readable source closure");pin(new/n,v)
 def pf(n):return json.loads((new/n).read_bytes())
 root=pf(p["geometry_proof"]);bark=pf("Paired-R4-Curvilinear-Bark-Stock-Proof.json")[k];contact=pf(p["existing_meadow_proof"]);turf=pf(p["fine_grass_proof"])
 keys=root["all_age"]["keys"];r=[q for q in keys if q["kind"]=="saved_key"]
 need(root["actual_parent_master_sha256"]==bark["actual_r3_parent_sha256"]==contact["actual_r3_parent_master_sha256"]==turf["actual_r3_parent_master_sha256"]==p["master"]["sha256"] and len(keys)==39 and len(r)==20 and sum(z["changed"]>0 for z in keys)==8 and all(z["strict_gate"] is not None and z["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 and z["strict_gate"]["strict_above_grade_cross_pairs"]==0 for z in keys if z["changed"]) and not root["stock"]["mismatches"],"exact physical original source all-age root crest and stock proof")
 need(bark["numpy"]=="2.2.4" and bark["actual_r4_future_native_original_fields"]["rest"]["sha256"]==r[-1]["candidate_sha256"] and len(bark["new_curvilinear_chart"]["radial"]["sha256"])==64 and turf["stock_native_source_replay"]["actual_source_patch_exact"] and turf["stock_native_source_replay"]["future_full_contact_exact"] and turf["stock_native_source_replay"]["mesh_witness"]==turf["mesh_witness"] and turf["existing_r4_grass_fade_sha256"]==contact["future_native_meadow_fade_sha256"] and turf["mesh_witness"]["vertices"]<220000 and turf["mesh_witness"]["faces"]<150000,"actual original source metric bark and root-contact/dense same meadow proof")
 priorar=pin(a.prior_author,p["author"]);priorag=pin(a.prior_author_guard,p["author_guard"]);rb=pin(a.prior_readback,p["reopen"]);rg=pin(a.prior_reopen_guard,p["reopen_guard"])
 ar0,ag0,oldrb,oldrg=map(lambda z:json.loads(z.read_bytes()),(priorar,priorag,rb,rg))
 dts=[1,82,233,382,447,506,552,p["peak"],585,615,640]
 need(ag0["schema"]==oldrg["schema"]=="anuxeve.rare-tree.fine-root-garden-native-slot.v1" and ag0["mode"]=="author" and oldrg["mode"]=="reopen" and ag0["result"]==oldrg["result"]=="success" and ag0["input_bytes_unchanged"] and oldrg["input_bytes_unchanged"] and ag0["outputs"][priorar.name]==p["author"] and ag0["outputs"][p["name"]]==p["master"] and ar0["new_master"]=={"name":p["name"],**p["master"]} and oldrg["outputs"][rb.name]==p["reopen"] and oldrb["master_sha256"]==p["master"]["sha256"] and oldrb["source_unchanged"] is True and oldrb["bark_fields"]==bark["actual_old_native_fields"] and [x["frame"] for x in oldrb["frames"]]==dts and [z["old_sha256"] for z in r]==[z["sha256"] for z in oldrb["native_key_positions"]],"actual exact r3 earlier master and independent native source geometry, clock and bark witness")
 w=oldrb["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==p["welded_sockets"] and w["native_surface_vertices"]==p["wood_vertices"] and w["native_surface_faces"]==p["wood_faces"],"actual prior original true continuous native topology")
 need(a.master.is_file() and not a.master.is_symlink() and sha(a.master)==a.master_sha,"actual supplied native source pin");master=a.master.resolve(strict=True);pins[master]=info(master);need(master.stat().st_size<rt.FILES["author"],"bounded exact previous source")
 if a.mode=="author":
  need(master.name==p["name"] and info(master)==p["master"] and all(x is None for x in (a.author_receipt,a.author_guard,a.author_receipt_sha,a.author_guard_sha)),"actual previous source and distinct additive native author")
  extra=[]
 else:
  q,ad=rt.receipt(a.author_receipt,a.author_receipt_sha);v,gd=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gd["schema"]==SCHEMA and gd["species"]==k and gd["mode"]=="author" and gd["edition"]==p["future_edition"] and gd["result"]=="success" and gd["source_manifest_sha256"]==MANIFEST[1] and gd["actual_r3_parent_sha256"]==p["master"]["sha256"] and gd["outputs"][q.name]==info(q) and master.name==p["future_name"] and ad["new_master"]=={"name":master.name,**info(master)} and gd["outputs"][master.name]==info(master),"exact actual new guarded author before independent stock reopen")
  pins.update({q:info(q),v:info(v)});extra=["--author-receipt",str(q),"--author-receipt-sha",a.author_receipt_sha]
 need(all(out not in q.parents and state not in q.parents for q in pins),"all actual previous native input sources outside output and state")
 for q,v in pins.items():checked(q,v)
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(new/"paired_root_r4_native_author_reopen.py"),"--","--species",k,"--mode",a.mode,"--old-stage",str(old),"--grounded-stage",str(ground),"--asymmetric-stage",str(asym),"--garden-stage",str(garden),"--meadow-stage",str(meadow),"--optional-ground-stage",str(opt),"--new-stage",str(new),"--cache",str(cache),"--old-source-proof",str(oldp),"--prior-author",str(priorar),"--prior-author-guard",str(priorag),"--prior-readback",str(rb),"--prior-reopen-guard",str(rg),"--master-sha",a.master_sha,"--out",str(out),*extra]
 err=None
 try:log,wall,rss=rt.run(cmd,a.mode,state)
 except BaseException as e:err=e
 for q,v in pins.items():checked(q,v)
 need(sha(rt.S)==rt.NATIVE_SHA,"pinned native stock binary unchanged")
 if err is not None:raise err
 kh=[q["candidate_sha256"] for q in r]
 if a.mode=="author":
  f=out/p["future_name"];ar=out/f.name.replace(".blend",".author.json");need({z.name for z in out.iterdir()}=={f.name,ar.name} and log.artist is not None and not log.shots and 1_000_000<f.stat().st_size<rt.FILES["author"],"actual distinct no-render native author only")
  d=json.loads(ar.read_bytes());need(d["species"]==k and d["edition"]==p["future_edition"] and d["actual_r3_parent_sha256"]==p["master"]["sha256"] and [q["sha256"] for q in d["actual_native_keys"]]==kh and d["bark_fields"]==bark["actual_r4_future_native_original_fields"] and d["curvilinear_chart"]=={q:bark["new_curvilinear_chart"][q] for q in ("radial","axial")} and all(d["actual_grass"][q]==v for q,v in turf["mesh_witness"].items() if q in d["actual_grass"]) and d["new_master"]=={"name":f.name,**info(f)} and log.artist["master"]==d["new_master"],"actual exact new native editable root/chart/groundcover physical fields")
 else:
  f=out/"Native-Lifecycle-Readback.json";need({z.name for z in out.iterdir()}=={f.name} and log.artist is None and log.shots==dts,"independent actual eleven-date native reopen")
  d=json.loads(f.read_bytes());need(d["species"]==k and d["edition"]==p["future_edition"] and d["source_unchanged"] is True and d["master_sha256"]==a.master_sha and d["actual_r3_parent_sha256"]==p["master"]["sha256"] and [q["sha256"] for q in d["native_key_positions"]]==kh and d["bark_fields"]==bark["actual_r4_future_native_original_fields"] and d["curvilinear_chart"]=={q:bark["new_curvilinear_chart"][q] for q in ("radial","axial")} and all(d["actual_grass"][q]==v for q,v in turf["mesh_witness"].items() if q in d["actual_grass"]) and [x["frame"] for x in d["frames"]]==dts and len(d["actual_grass_contact_motion"])==6 and d["anatomy_in_editable"]["native_boundary_edges"]==0,"actual saved source field and topology, rooted new turf and original lifecycle independently reopened")
 result={"schema":SCHEMA,"species":k,"edition":p["future_edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST[1],"actual_r3_parent_sha256":p["master"]["sha256"],"actual_r3_parent_stock_readback_sha256":p["reopen"]["sha256"],"actual_r3_parent_stock_guard_sha256":p["reopen_guard"]["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:info(q) for q in out.iterdir()},"scope":"Same exact established native isolated subprocess, distinct author or separate stock reopen only. No render, transfer, publish or original source replacement."}
 q=state/"R4-Root-Grain-Turf-Native-Guard-Receipt.json"
 with q.open("x") as o:json.dump(result,o,indent=2,sort_keys=True)
 print(json.dumps({"receipt_sha256":sha(q),"outputs":result["outputs"],"wall_s":wall,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
