#!/usr/bin/env python3
"""One future separately coordinated, read-only native cambial review shot.

Delegates process isolation to the exact previously proven official OIDN proof
guard, unchanged. This wrapper validates the new author/reopen chain and exact
source camera plan, independently sanitizes one actual rendered PNG, and never
writes a .blend or publishes a file.
"""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
HELPER=(25153,"ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643")
PLAN=(14999,"e18579c87b609a3c1fe82ed524b4439c46a8f9b7c0aa03df14579e6f52377272")
RENDER=(8947,"32d6613cb09573b118065a72adf415ddef7eed2bbadc8b69fa08f22cdec0d449")
STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
TOKEN="rare-cambial-native-one-review-shot"
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def dig(b):return hashlib.sha256(b).hexdigest()
def record(b):return {"bytes":len(b),"sha256":dig(b)}
def hd(x):return isinstance(x,str) and re.fullmatch(r"[0-9a-f]{64}",x) is not None
def file(p):
 need(p.is_file() and not p.is_symlink(),"real immutable file: "+p.name)
 return p.resolve(strict=True)
def pin(p,sz,h):
 p=file(p);need(type(sz)==int and p.stat().st_size==sz and hd(h) and sha(p)==h,"independent exact byte pin: "+p.name);return p
def receipt(p,h):
 p=file(p);need(0<p.stat().st_size<96*1024 and hd(h) and sha(p)==h,"exact independent receipt SHA");return p,json.loads(p.read_bytes())
def folder(p,empty=False):
 need(p.is_dir() and not p.is_symlink() and (not empty or not list(p.iterdir())),"real fresh directory required")
 return p.resolve(strict=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--root-approved-slot",choices=[TOKEN],required=True)
 p.add_argument("--species",choices=("sweetgum","ginkgo"),required=True);p.add_argument("--shot",required=True)
 for k in ("source-stage","review-stage","runtime-guard","master","author-receipt","reopen-receipt","readback","out","state"):
  p.add_argument("--"+k,type=Path,required=True)
 for k in ("master-sha","author-receipt-sha","reopen-receipt-sha","readback-sha"):p.add_argument("--"+k,required=True)
 a=p.parse_args();stage=folder(a.source_stage);rev=folder(a.review_stage);out=folder(a.out,True);state=folder(a.state,True)
 dirs=(stage,rev,out,state);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"disjoint source, plan, output and private state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2,
      "same six-GiB available memory floor");need(shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"same native disk floors")
 hp=pin(a.runtime_guard,*HELPER);ns={"__file__":str(hp),"__name__":"exact_official_proof_guard_support"}
 exec(compile(hp.read_bytes(),hp.name,"exec"),ns);exe=ns["runtime"]()
 need(str(exe).endswith("/blender") and ns["NATIVE_SHA"]==NATIVE and ns["AS"]["proof"]==6*1024**3 and ns["WALL"]["proof"]==150 and ns["FILES"]["proof"]==4_000_000 and ns["RSS_EARLY_KIB"]==2368*1024,
      "unchanged proven 2CPU proof memory/time/network guards")
 plan=pin(rev/"cambial_close_review_plan.json",*PLAN);renderer=pin(rev/"cambial_review_native.py",*RENDER)
 cfg=json.loads(plan.read_bytes())["species"][a.species];shot=cfg["shots"][a.shot];ed=cfg["edition"];k=a.species
 base=stage/"source-manifest.json";need(sha(file(base))==cfg["source_manifest_sha256"],"exact published cambial source closure")
 source=json.loads(base.read_bytes());need(source["edition"]==f"native-v{ed}" and source["expected_native"]==cfg["native_name"],"correct source manifest")
 pins={hp:HELPER,plan:PLAN,renderer:RENDER,base:(base.stat().st_size,cfg["source_manifest_sha256"])}
 for n,x in source["files"].items():
  z=pin(stage/n,x["bytes"],x["sha256"]);pins[z]=(x["bytes"],x["sha256"])
 need(source["files"]["rare_tree_native_guard.py"]["sha256"]==cfg["source_guard_sha256"],"exact original author/reopen guard")
 expected={n:source["files"][n]["sha256"] for n in ("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","cambial_geometry.py","author_rare_tree.py","reopen_rare_tree.py")}
 ar,aa=receipt(a.author_receipt,a.author_receipt_sha);rp,rr=receipt(a.reopen_receipt,a.reopen_receipt_sha);rb,rd=receipt(a.readback,a.readback_sha)
 schema=f"anuxeve.rare-tree-cambial-author-native-slot.{k}.v{ed}"
 for q,mode in ((aa,"author"),(rr,"reopen")):
  need(q["schema"]==schema and q["species"]==k and q["mode"]==mode and q["result"]=="success" and q["input_bytes_unchanged"] is True and q["source_pins"]==expected and q["blender_sha256"]==STOCK,"exact actual original author/reopen positive chain")
 m=aa["outputs"][cfg["native_name"]];need(set(m)=={"bytes","sha256"} and 1_000_000<m["bytes"]<80_000_000 and m["sha256"]==a.master_sha,"exact raw authored master identity")
 master=pin(a.master,m["bytes"],m["sha256"]);need(master.name==cfg["native_name"],"only correct new authored master")
 need(rb.name=="Native-Lifecycle-Readback.json" and rr["outputs"][rb.name]=={"bytes":rb.stat().st_size,"sha256":a.readback_sha} and
  rd["master_sha256"]==a.master_sha and rd["source_unchanged"] is True and rd["species"]==k and rd["edition"]==f"native-v{ed}","actual new native evaluated readback")
 w=rd["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_welded_parent_sockets"]==cfg["native_welded_sockets"] and
  w["native_boundary_edges"]==0 and w["native_surface_vertices"]==cfg["native_surface_vertices"] and w["native_surface_faces"]==cfg["native_surface_faces"] and
  w["native_closed_edges"]==cfg["native_closed_edges"] and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual native full weld and individual root proof")
 pins.update({master:(m["bytes"],m["sha256"]),ar:(ar.stat().st_size,a.author_receipt_sha),rp:(rp.stat().st_size,a.reopen_receipt_sha),rb:(rb.stat().st_size,a.readback_sha)})
 need(all(out not in q.parents and state not in q.parents for q in pins),"immutable inputs outside output and native state")
 for q,(b,h) in pins.items():pin(q,b,h)
 raw=state/"original-native-pngs";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(renderer),"--",
      "--species",k,"--shot",a.shot,"--plan",str(plan),"--master-sha",a.master_sha,"--master-bytes",str(m["bytes"]),"--raw",str(raw)]
 failure=None
 try:lg,wall,rss=ns["run"](cmd,"proof",state)
 except BaseException as ex:failure=ex
 for q,(b,h) in pins.items():pin(q,b,h)
 ns["runtime"]()
 if failure is not None:raise failure
 fn=f"Cambial-{k}-{a.shot}-f{shot['frame']:04d}.png"
 wpath=file(raw/"Native-Cambial-Review-Witness.json");png=file(raw/fn)
 need({x.name for x in raw.iterdir()}=={wpath.name,fn} and wpath.stat().st_size<64*1024,"exact one private raw image and native witness")
 data=json.loads(wpath.read_bytes());W,H=shot["resolution"]
 need(data["schema"]=="anuxeve.rare-tree.cambial-review-native-witness.v1" and data["species"]==k and data["edition"]==ed and data["shot"]==a.shot and
   data["frame"]==shot["frame"] and data["view"]==shot["view"] and data["source_sha256"]==a.master_sha and data["source_unchanged"] is True and
   data["plan_sha256"]==PLAN[1] and (data["width"],data["height"],data["samples"],data["denoiser"])==(W,H,16,"OPENIMAGEDENOISE"),"actual source-derived single camera witness")
 b=png.read_bytes();need(data["raw_png"]=={"file":fn,**record(b)} and lg.shots==[{"frame":shot["frame"],"file":fn,"sha256":dig(b)}],"actual unique native frame seal")
 # Exact unchanged privacy parser operates at the prescribed fixed raster. Neither
 # RGBA/iCCP/unknown chunks nor appended data can enter the public proof folder.
 ns["W"]=W;ns["H"]=H
 clean,idat,scan,removed=ns["clean_png"](b);check,id2,sc2,rm2=ns["clean_png"](clean)
 need(clean==check and idat==id2 and scan==sc2 and not rm2,"independent exact raster + retained IDAT privacy readback")
 with (out/fn).open("xb") as f:f.write(clean)
 clean_file=out/fn;need(clean_file.read_bytes()==clean,"public exact sanitized PNG readback")
 data["sanitized_png"]={"file":fn,**record(clean)};data["original_idat_chunks_crc_sha256"]=idat;data["same_filtered_scanline_sha256"]=scan;data["removed_chunks"]=removed
 readback=out/"Native-Cambial-Review-Receipt.json"
 data["actual_native_guard"]={"schema":"anuxeve.rare-tree.cambial-review-guard.v1","native_binary_sha256":NATIVE,"author_receipt_sha256":a.author_receipt_sha,
   "reopen_receipt_sha256":a.reopen_receipt_sha,"readback_sha256":a.readback_sha,"source_manifest_sha256":cfg["source_manifest_sha256"],
   "review_renderer_sha256":RENDER[1],"private_witness_sha256":sha(wpath),"guards":lg.guard,"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss}
 data["scope"]="One actual native visual proof from exact raw authored new tree; no save, source modification, final film or publication."
 with readback.open("x") as f:json.dump(data,f,sort_keys=True,indent=2)
 need(sha(master)==a.master_sha and {q.name for q in out.iterdir()}=={fn,readback.name},"only public sanitized image and receipt; original source unchanged")
 print(json.dumps({"shot":a.shot,"frame":shot["frame"],"image":record(clean),"receipt_sha256":sha(readback),"wall_seconds":wall,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
