#!/usr/bin/env python3
"""Guarded, no-render leaf release author or native independent reopen.
Reuses exact previous approved native subprocess/isolator, fixing only log
markers, inputs and outputs. Same wall, memory, disk, CPU and network limits.
No action unless caller specifies exact new scope and entirely fresh output.
"""
import argparse,hashlib,importlib.util,json,os,re,shutil,sys
from pathlib import Path
MANIFEST=(4455,"ad285bf2df9af26cc71f0a60591d5aa3f7b307b80716286940fa3e5a83f311d3")
RUNTIME=(21833,"88ded8f2e948c646766bf6f93abb47562781987d4948d66601e0c8b968ee5e40")
TOKEN="rare-grounded-leaf-release-native-no-render-v1"
SCHEMA="anuxeve.rare-tree.grounded-leaf-release-native-slot.v1"
SOURCE={
 "ginkgo":{"edition":"native-v5.2r2-fall1","old":"Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend","new":"Autumn-Gold-Ginkgo-Leaf-Release-v5.2r2-fall1.blend","peak":572,"nv":529964,"nf":572794,"sockets":19091,"old_edition":"native-v5.2r2"},
 "sweetgum":{"edition":"native-v4.1r2-fall1","old":"American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend","new":"American-Sweetgum-Leaf-Release-v4.1r2-fall1.blend","peak":566,"nv":290447,"nf":308379,"sockets":5864,"old_edition":"native-v4.1r2"}}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def fileinfo(p):
 return {"bytes":p.stat().st_size,"sha256":sha(p)}
def checked_file(p,info):
 need(p.is_file() and not p.is_symlink() and fileinfo(p)==info,"Exact input mismatch "+p.name);return p.resolve(strict=True)
def tup(v):return {"bytes":v[0],"sha256":v[1]}
def directory(p,empty=False):
 need(p.is_dir() and not p.is_symlink() and (not empty or not list(p.iterdir())),"Required real, fresh where indicated: "+p.name)
 return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=tuple(SOURCE),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True);ap.add_argument("--authorization",required=True)
 for q in ("master","old-stage","grounded-stage","fall-stage","runtime-guard","cache","prior-readback","prior-reopen-guard","out","state"):
  ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True)
 for q in ("author-receipt","author-guard"):ap.add_argument("--"+q,type=Path)
 for q in ("author-receipt-sha","author-guard-sha"):ap.add_argument("--"+q)
 a=ap.parse_args();k=a.species;c=SOURCE[k];need(a.authorization==TOKEN,"exact separately authorized new no-render source")
 out,state=directory(a.out,True),directory(a.state,True);need(out!=state and out not in state.parents and state not in out.parents,"distinct empty output and private execution state")
 old,ground,stage,cache=map(directory,(a.old_stage,a.grounded_stage,a.fall_stage,a.cache))
 runfile=checked_file(a.runtime_guard,tup(RUNTIME));mf=checked_file(stage/"source-manifest.json",tup(MANIFEST))
 m=json.loads(mf.read_bytes());parent=m["actual_native_parents"][k];need(parent["future_name"]==c["new"] and m["exact_existing_guard_runtime"]==tup(RUNTIME),"actual pinned new closure")
 spec=importlib.util.spec_from_file_location("exact_prior_native_guard",runfile)
 rt=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(rt)
 # Runtime subprocess implementation and its child are the exact earlier
 # checked file. Only log recognition differs for this source's two outputs.
 rt.PREFIXES=(b"RARE_GUARD_EXEC",b"FALL_NATIVE_AUTHOR",b"FALL_NATIVE_REOPEN")
 need(rt.WALL=={"author":210,"reopen":135} and rt.FILES=={"author":80_000_000,"reopen":1_000_000} and rt.AS=={"author":5*1024**3,"reopen":6*1024**3} and rt.RSS_EARLY_KIB==2368*1024,"identical established no-render resource limits")
 need(int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=400*1024**2 and shutil.disk_usage(state).free>=100*1024**2 and sha(rt.S)==rt.NATIVE_SHA,"same memory, disk and stock runtime floors")
 pins={runfile:tup(RUNTIME),mf:tup(MANIFEST)}
 for n,v in m["files"].items():pins[checked_file(stage/n,v)]=v
 sm=checked_file(old/"source-manifest.json",parent["source_stage_manifest"]);pins[sm]=parent["source_stage_manifest"]
 for n,v in json.loads(sm.read_bytes())["files"].items():
  vv={i:v[i] for i in ("bytes","sha256")};pins[checked_file(old/n,vv)]=vv
 for n,v in rt.COMMON.items():pins[checked_file(ground/n,tup(v))]=tup(v)
 rows=checked_file(cache/"Original-Organ-Rows.json",parent["original_organ_rows"]);pins[rows]=parent["original_organ_rows"]
 rb=checked_file(a.prior_readback,parent["reopen"]);rr=checked_file(a.prior_reopen_guard,parent["reopen_guard"]);pins.update({rb:parent["reopen"],rr:parent["reopen_guard"]})
 r,g=json.loads(rb.read_bytes()),json.loads(rr.read_bytes());w=r["anatomy_in_editable"]
 need(g["schema"]=="anuxeve.rare-tree.asymmetric-root-bark-native-slot.v1" and g["species"]==k and g["edition"]==c["old_edition"] and g["mode"]=="reopen" and g["result"]=="success" and g["input_bytes_unchanged"] is True and g["outputs"][rb.name]==parent["reopen"] and r["source_unchanged"] is True and r["master_sha256"]==parent["master"]["sha256"] and len(r["native_key_positions"])==20 and w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==c["sockets"] and w["native_surface_vertices"]==c["nv"] and w["native_surface_faces"]==c["nf"],"actual previous local native r2 source, closed rooted wood and original stage")
 master=a.master;need(master.is_file() and not master.is_symlink() and sha(master)==a.master_sha,"exact input native master");master=master.resolve(strict=True)
 if a.mode=="author":
  need(master.name==c["old"] and fileinfo(master)==parent["master"] and all(v is None for v in (a.author_receipt,a.author_receipt_sha,a.author_guard,a.author_guard_sha)),"actual preserved source author only")
  extra=[]
 else:
  ar,aj=rt.receipt(a.author_receipt,a.author_receipt_sha);ag,gj=rt.receipt(a.author_guard,a.author_guard_sha)
  need(gj["schema"]==SCHEMA and gj["result"]=="success" and gj["mode"]=="author" and gj["species"]==k and gj["edition"]==c["edition"] and gj["source_manifest_sha256"]==MANIFEST[1] and gj["prior_readback_sha256"]==parent["reopen"]["sha256"] and gj["outputs"][ar.name]==fileinfo(ar) and aj["edition"]==c["edition"] and aj["original_master_sha256"]==parent["master"]["sha256"] and master.name==c["new"] and aj["new_master"]=={"name":master.name,**fileinfo(master)} and gj["outputs"][master.name]==fileinfo(master),"actual new native author receipt and exact member")
  pins.update({ar:fileinfo(ar),ag:fileinfo(ag)});extra=["--author-receipt",str(ar),"--author-receipt-sha",a.author_receipt_sha]
 pins[master]=fileinfo(master)
 need(all(out not in q.parents and state not in q.parents for q in pins),"all existing input masters and source outside new output/state")
 for q,v in pins.items():checked_file(q,v)
 cmd=[str(rt.S),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(stage/"seasonal_detachment_native_author_reopen.py"),"--","--mode",a.mode,"--species",k,"--old-stage",str(old),"--grounded-stage",str(ground),"--fall-stage",str(stage),"--cache",str(cache),"--prior-readback",str(rb),"--prior-reopen-guard",str(rr),"--master-sha",a.master_sha,"--out",str(out),*extra]
 failure=None
 try:log,elapsed,rss=rt.run(cmd,a.mode,state)
 except BaseException as exc:failure=exc
 for q,v in pins.items():checked_file(q,v)
 need(sha(rt.S)==rt.NATIVE_SHA,"exact stock Blender runtime unchanged")
 if failure is not None:raise failure
 if a.mode=="author":
  b=out/c["new"];j=out/c["new"].replace(".blend",".author.json")
  need({p.name for p in out.iterdir()}=={b.name,j.name} and log.artist is not None and not log.shots and 1_000_000<b.stat().st_size<rt.FILES["author"],"actual distinct new native author files")
  d=json.loads(j.read_bytes());need(d["species"]==k and d["edition"]==c["edition"] and d["original_master_sha256"]==parent["master"]["sha256"] and d["original_readback_sha256"]==parent["reopen"]["sha256"] and d["native_key_hashes"]==[q["sha256"] for q in r["native_key_positions"]] and d["unchanged_bark_fields"]==r["bark_fields"] and d["new_master"]=={"name":b.name,**fileinfo(b)} and log.artist["master"]==d["new_master"] and len(d["actor_witness"])==8 and all(len(x["new_fields"])==9 for x in d["actor_witness"].values()),"actual authored physical leaf fall fields and unchanged exact current geometry")
 else:
  b=out/"Native-Lifecycle-Readback.json";dates=[1,82,233,382,447,506,552,c["peak"],585,615,640]
  need({p.name for p in out.iterdir()}=={b.name} and log.artist is None and log.shots==dates,"stock native eleven-date result only")
  d=json.loads(b.read_bytes());need(d["source_unchanged"] is True and d["species"]==k and d["edition"]==c["edition"] and d["master_sha256"]==a.master_sha and d["original_master_sha256"]==parent["master"]["sha256"] and d["original_readback_sha256"]==parent["reopen"]["sha256"] and d["author_receipt_sha256"]==a.author_receipt_sha and d["native_key_hashes"]==[q["sha256"] for q in r["native_key_positions"]] and d["unchanged_bark_fields"]==r["bark_fields"] and [q["frame"] for q in d["frames"]]==dates and len(d["actual_fall_occurrence_readback"])==7 and d["anatomy_in_editable"]["native_boundary_edges"]==0,"genuine stock saved fields and additional seasonal source occurrence readback")
 result={"schema":SCHEMA,"species":k,"edition":c["edition"],"mode":a.mode,"result":"success","source_manifest_sha256":MANIFEST[1],"prior_master_sha256":parent["master"]["sha256"],"prior_readback_sha256":parent["reopen"]["sha256"],"prior_reopen_guard_sha256":parent["reopen_guard"]["sha256"],"native_binary_sha256":rt.NATIVE_SHA,"input_bytes_unchanged":True,"guards":log.guard,"native_wall_seconds":elapsed,"peak_sampled_descendant_rss_kib":rss,"outputs":{p.name:fileinfo(p) for p in out.iterdir()},"scope":"Exact earlier native resource and network isolation; no render, transfer or replacement. New local falling leaf and own litter source only. Global native realism remains an artistic gate."}
 receipt=state/"Grounded-Leaf-Release-Native-Guard-Receipt.json"
 with receipt.open("x") as f:json.dump(result,f,indent=2,sort_keys=True)
 print(json.dumps({"receipt_sha256":sha(receipt),"outputs":result["outputs"],"wall_s":elapsed,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
