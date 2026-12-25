#!/usr/bin/env python3
"""Fine-root garden r3 actual native author / independent reopen guard.
Exactly reuses previously checked isolated Blender runtime subprocess.
No render, no network, no transfer, no additional native scope.
"""
import argparse,hashlib,importlib.util,json,os,re,shutil,sys
from pathlib import Path
MANIFEST=(7297,"ebb872f8338d42bf8556d08e63968b38d136fe6859ea8059939fe3c017721e8e")
RUNTIME=(21833,"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40")
TOKEN="rare-fine-root-garden-r3-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.fine-root-garden-native-slot.v1"
SOURCE={"ginkgo":{"name":"Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend","peak":572,"nv":529964,"nf":572794,"sockets":19091},
 "sweetgum":{"name":"American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend","peak":566,"nv":290447,"nf":308379,"sockets":5864}}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def fileinfo(p):
 return {"bytes":p.stat().st_size,"sha256":sha(p)}
def checked(p,v):
 need(p.is_file() and not p.is_symlink() and fileinfo(p)==v,"Exact input mismatch "+p.name);return p.resolve(strict=True)
def tup(v):return {"bytes":v[0],"sha256":v[1]}
def directory(p,empty=False):
 need(p.is_dir() and not p.is_symlink() and (not empty or not list(p.iterdir())),"Required real fresh where indicated "+p.name)
 return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=tuple(SOURCE),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True);ap.add_argument("--authorization",required=True)
 for n in ("master","old-stage","grounded-stage","asymmetric-stage","meadow-stage","optional-ground-stage","new-stage","runtime-guard","cache","old-source-proof","prior-readback","prior-reopen-guard","out","state"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True)
 for n in ("author-receipt","author-guard"):ap.add_argument("--"+n,type=Path)
 for n in ("author-receipt-sha","author-guard-sha"):ap.add_argument("--"+n)
 a=ap.parse_args();k=a.species;cfg=SOURCE[k]
 need(a.authorization==TOKEN,"exact separately coordinated no-render native garden scope")
 out,state=directory(a.out,True),directory(a.state,True);need(out!=state and out not in state.parents and state not in out.parents,"disjoint fresh output/private state")
 old,ground,asym,meadow,opt,new,cache=map(directory,(a.old_stage,a.grounded_stage,a.asymmetric_stage,a.meadow_stage,a.optional_ground_stage,a.new_stage,a.cache))
 runtime=checked(a.runtime_guard,tup(RUNTIME));mf=checked(new/"source-manifest.json",tup(MANIFEST));m=json.loads(mf.read_bytes());p=m["native_parents"][k];base=m["exact_existing_source_closures"]
 need(base["existing_native_guard_runtime"]==tup(RUNTIME),"exact original native isolation helper pin")
 mod=importlib.util.spec_from_file_location("exact_previous_native_guard",runtime);rt=importlib.util.module_from_spec(mod);sys.dont_write_bytecode=True;mod.loader.exec_module(rt)
 rt.PREFIXES=(b"RARE_GUARD_EXEC",b"ROOT_GARDEN_NATIVE_AUTHOR",b"ROOT_GARDEN_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135} and rt.FILES=={"author":80_000_000,"reopen":1_000_000} and rt.AS=={"author":5*1024**3,"reopen":6*1024**3} and rt.RSS_EARLY_KIB==2368*1024,"same exact earlier native caps")
 need(int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2 and sha(rt.S)==rt.NATIVE_SHA,"same host/disk/runtime checks")
 pins={runtime:tup(RUNTIME),mf:tup(MANIFEST)}
 def with_files(folder,manifest_pin):
  r=checked(folder/"source-manifest.json",manifest_pin);pins[r]=manifest_pin
  for n,row in json.loads(r.read_bytes())["files"].items():
   q={i:row[i] for i in ("bytes","sha256")};pins[checked(folder/n,q)]=q
 with_files(old,tup(rt.CFG[k]["stage"]));with_files(asym,base["asymmetric_grounded"])
 with_files(meadow,base["grounded_meadow"]);with_files(opt,base["optional_ground"])
 # Exact previous grounded source implementation and all original topology
 # member pins; use previous checked closure, not externally guessed inputs.
 for n,v in rt.COMMON.items():pins[checked(ground/n,tup(v))]=tup(v)
 oldp=checked(a.old_source_proof,tup(rt.CFG[k]["proof"]));pins[oldp]=tup(rt.CFG[k]["proof"]);pr=json.loads(oldp.read_bytes())
 if k=="ginkgo":
  v=tup(rt.CFG[k]["cache_manifest"]);cm=checked(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",v);pins[cm]=v;members=json.loads(cm.read_bytes())["members"];need(len(members)==34,"exact previous original Ginkgo cache")
 else:members=pr["original_topology_members"];need(set(members)==set(rt.TOPO),"exact old Sweetgum topology cache")
 for n in rt.TOPO:
  q={i:members[n][i] for i in ("bytes","sha256")};pins[checked(cache/n,q)]=q
 # Actual new exact source and evidence closure.
 for n,v in m["files"].items():pins[checked(new/n,v)]=v
 rp=checked(new/p["root_proof"],m["files"][p["root_proof"]]);mp=checked(new/p["meadow_proof"],m["files"][p["meadow_proof"]])
 rj,mj=json.loads(rp.read_bytes()),json.loads(mp.read_bytes())
 need(rj["species"]==mj["species"]==k and rj["exact_original_exhaustive_gate_equivalent_adult"] and len(rj["all_saved_and_midpoint_witnesses"])==39 and not rj["failures"] and mj["original_actual_r2_master_sha256"]==p["master"]["sha256"] and len(mj["actual_root_contact"]["source_contact_samples"])==39,"all source-gated actual existing root rows and rooted meadow contact proof")
 rb=checked(a.prior_readback,p["reopen"]);rr=checked(a.prior_reopen_guard,p["reopen_guard"]);pins.update({rb:p["reopen"],rr:p["reopen_guard"]})
 r,g=json.loads(rb.read_bytes()),json.loads(rr.read_bytes());w=r["anatomy_in_editable"]
 need(g["schema"]=="anuxeve.rare-tree.asymmetric-root-bark-native-slot.v1" and g["mode"]=="reopen" and g["species"]==k and g["edition"]==p["edition"] and g["result"]=="success" and g["input_bytes_unchanged"] is True and g["outputs"][rb.name]==p["reopen"] and r["source_unchanged"] is True and r["master_sha256"]==p["master"]["sha256"] and len(r["native_key_positions"])==20 and w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==cfg["sockets"] and w["native_surface_vertices"]==cfg["nv"] and w["native_surface_faces"]==cfg["nf"],"exact actual earlier rooted native scene and stock proof")
 need(a.master.is_file() and not a.master.is_symlink() and sha(a.master)==a.master_sha,"actual exact supplied native master");master=a.master.resolve(strict=True)
 if a.mode=="author":
  need(master.name==cfg["name"] and fileinfo(master)==p["master"] and all(v is None for v in (a.author_receipt,a.author_guard,a.author_receipt_sha,a.author_guard_sha)),"exact actual original r2 native input")
  extra=[]
 else:
  ar,aj=rt.receipt(a.author_receipt,a.author_receipt_sha);ag,gj=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gj["schema"]==SCHEMA and gj["mode"]=="author" and gj["species"]==k and gj["edition"]==p["future_edition"] and gj["result"]=="success" and gj["source_manifest_sha256"]==MANIFEST[1] and gj["prior_readback_sha256"]==p["reopen"]["sha256"] and gj["outputs"][ar.name]==fileinfo(ar) and master.name==p["future_name"] and aj["new_master"]=={"name":master.name,**fileinfo(master)} and gj["outputs"][master.name]==fileinfo(master),"exact new actual r3 native author receipt and source")
  pins.update({ar:fileinfo(ar),ag:fileinfo(ag)});extra=["--author-receipt",str(ar),"--author-receipt-sha",a.author_receipt_sha]
 pins[master]=fileinfo(master)
 need(all(out not in q.parents and state not in q.parents for q in pins),"prior source/native masters immutable outside new output")
 for q,v in pins.items():checked(q,v)
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(new/"paired_root_r3_native_author_reopen.py"),"--","--species",k,"--mode",a.mode,"--old-stage",str(old),"--grounded-stage",str(ground),"--asymmetric-stage",str(asym),"--meadow-stage",str(meadow),"--optional-ground-stage",str(opt),"--new-stage",str(new),"--cache",str(cache),"--old-source-proof",str(oldp),"--root-proof",str(rp),"--root-proof-sha",sha(rp),"--meadow-proof",str(mp),"--meadow-proof-sha",sha(mp),"--prior-readback",str(rb),"--prior-reopen-guard",str(rr),"--master-sha",a.master_sha,"--out",str(out),*extra]
 fail=None
 try:lg,elapsed,rss=rt.run(cmd,a.mode,state)
 except BaseException as ex:fail=ex
 for q,v in pins.items():checked(q,v)
 need(sha(rt.S)==rt.NATIVE_SHA,"exact stock native runtime unchanged")
 if fail is not None:raise fail
 key_hashes=[q["new_sha"] for q in rj["all_saved_and_midpoint_witnesses"] if q["label"]=="saved_key"]
 if a.mode=="author":
  b=out/p["future_name"];j=out/p["future_name"].replace(".blend",".author.json")
  need({q.name for q in out.iterdir()}=={b.name,j.name} and lg.artist is not None and not lg.shots and 1_000_000<b.stat().st_size<rt.FILES["author"],"actual distinct no-render native author only")
  d=json.loads(j.read_bytes());need(d["species"]==k and d["edition"]==p["future_edition"] and d["original_r2_master_sha256"]==p["master"]["sha256"] and d["root_source_proof_sha256"]==sha(rp) and d["meadow_source_proof_sha256"]==sha(mp) and [q["sha256"] for q in d["actual_native_keys"]]==key_hashes and all(d["actual_meadow"][q]==mj["mesh_witness"][q] for q in d["actual_meadow"] if q in mj["mesh_witness"]) and d["new_master"]=={"name":b.name,**fileinfo(b)} and lg.artist["master"]==d["new_master"],"exact authored rooted key, source meadow mesh and actual saved output")
 else:
  b=out/"Native-Lifecycle-Readback.json";dates=[1,82,233,382,447,506,552,cfg["peak"],585,615,640]
  need({q.name for q in out.iterdir()}=={b.name} and lg.artist is None and lg.shots==dates,"actual original eleven-date stock native readback")
  d=json.loads(b.read_bytes());need(d["species"]==k and d["edition"]==p["future_edition"] and d["source_unchanged"] is True and d["master_sha256"]==a.master_sha and d["root_source_proof_sha256"]==sha(rp) and d["meadow_source_proof_sha256"]==sha(mp) and [q["sha256"] for q in d["native_key_positions"]]==key_hashes and [q["frame"] for q in d["frames"]]==dates and len(d["actual_grounded_meadow_evaluations"])==6 and d["anatomy_in_editable"]["native_boundary_edges"]==0,"actual persisted root and native garden fields independent stock reopen")
 result={"schema":SCHEMA,"species":k,"edition":p["future_edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST[1],"prior_master_sha256":p["master"]["sha256"],"prior_readback_sha256":p["reopen"]["sha256"],"prior_reopen_guard_sha256":p["reopen_guard"]["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":lg.guard,"native_wall_seconds":elapsed,"peak_sampled_descendant_rss_kib":rss,"outputs":{q.name:fileinfo(q) for q in out.iterdir()},"scope":"Same exact earlier native guard; additive fine root garden source author or stock independent reopen only. No render, binary transfer or earlier master replacement."}
 q=state/"Fine-Root-Garden-Native-Guard-Receipt.json"
 with q.open("x") as f:json.dump(result,f,indent=2,sort_keys=True)
 print(json.dumps({"receipt_sha256":sha(q),"outputs":result["outputs"],"wall_s":elapsed,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
