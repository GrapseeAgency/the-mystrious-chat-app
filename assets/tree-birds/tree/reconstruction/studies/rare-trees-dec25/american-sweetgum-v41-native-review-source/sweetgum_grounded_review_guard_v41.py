#!/usr/bin/env python3
"""One future separately coordinated exact Grounded Cambial V4.1 review shot.

Delegates process isolation to the exact previously proven official OIDN proof
guard, unchanged. This wrapper validates the new author/reopen chain and exact
source camera plan, independently sanitizes one actual rendered PNG, and never
writes a .blend or publishes a file.
"""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
HELPER=(25153,"ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643")
PLAN=(18809,"77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755")
RENDER=(10709,"9aa2814b6b76f7f2cde4d4b2d15804f71c3f6f9ebb9558a2685cee042413f750")
STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
TOKEN="rare-sweetgum-grounded-native-v41-one-review-shot"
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
 p.add_argument("--species",choices=("sweetgum",),required=True);p.add_argument("--shot",required=True)
 p.add_argument("--source-kind",choices=("authored-private",),required=True);p.add_argument("--author-native-receipt",type=Path,required=True);p.add_argument("--revision-stage",type=Path,required=True)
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
 plan=pin(rev/"cambial_close_review_plan_v2.json",*PLAN);renderer=pin(rev/"sweetgum_grounded_review_native_v41.py",*RENDER)
 cfg=json.loads(plan.read_bytes())["species"][a.species];shot=cfg["shots"][a.shot];ed="4.1";k=a.species
 base=pin(stage/"source-manifest.json",3051,"c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555")
 source=json.loads(base.read_bytes());need(source["edition"]=="native-v4" and source["expected_native"]==cfg["native_name"],"exact old source manifest and unchanged optical plan")
 ground=folder(a.revision_stage)
 need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate((*dirs,ground)) for y in (*dirs,ground)[i+1:]),"separate sealed grounded revision source")
 proof=pin(ground/"Sweetgum-V41-Source-Proof.json",35179,"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca")
 pp=json.loads(proof.read_bytes())
 pins={hp:HELPER,plan:PLAN,renderer:RENDER,base:(3051,sha(base)),proof:(35179,sha(proof))}
 for n,x in source["files"].items():
  q=pin(stage/n,x["bytes"],x["sha256"]);pins[q]=(x["bytes"],x["sha256"])
 ground_pins={"author_grounded_cambial.py":(13813,"18050f775c89739cbf81554f6805d085a1ebd156c310e99d97842ba96089e999"),"grounded_bark.py":(9867,"3165cb306535a35afc29c6e187a5b6a5f30b97caf7527ca63d391de99efdf3bc"),"grounded_root_relief.py":(10653,"7dae240604da880ae041bf734400be7e90e8c427ec8c59afcb54a16d8361bf21"),"reopen_grounded_cambial.py":(5690,"baa9f9adcc10a217df1969af4244da4cacaba71e867bcee962018b3c797144d1")}
 for n,x in ground_pins.items():pins[pin(ground/n,*x)]=x
 expected={n:x[1] for n,x in ground_pins.items()}
 ar=pin(a.author_receipt,1827,"b90f163ad1df5d6ffb8def82e743d081f6a2f976a0b0abdc24fdac5b0560b10f")
 an=pin(a.author_native_receipt,5195,"1636469be28ab5d071f74f3ea7129fbcd22048360e78e4a81d208846e53100de")
 rp=pin(a.reopen_receipt,1626,"af1fd57c06d0fb5b9530ccfab9051efbb14829bde5fabd4259a62881af622531")
 rb=pin(a.readback,25394,"cd27bdb71acc8cd58a91114721bd5dd2a51b566076d73a9d7e1bc3cf8d71e137")
 need(sha(ar)==a.author_receipt_sha and sha(rp)==a.reopen_receipt_sha and sha(rb)==a.readback_sha,"exact actual witnessed receipt pins")
 aa,na,rr,rd=[json.loads(q.read_bytes()) for q in (ar,an,rp,rb)]
 for j,mode in ((aa,"author"),(rr,"reopen")):
  need(j["schema"]=="anuxeve.rare-tree.grounded-cambial-native-slot.v1" and j["species"]==k and j["edition"]=="native-v4.1" and j["mode"]==mode and j["result"]=="success" and j["input_bytes_unchanged"] is True and j["source_pins"]==expected and j["native_binary_sha256"]==STOCK and j["source_proof_sha256"]==sha(proof) and j["prior_source_manifest_sha256"]==sha(base) and j["prior_clean_master_sha256"]==pp["old_master_sha256"],"exact witnessed independent grounded native chain")
  need(j["guards"]["no_new_privileges"] is True and j["guards"]["socket_eperm_proofs"]==3 and len(j["guards"]["cpus"])==2 and j["peak_sampled_descendant_rss_kib"]<2368*1024,"previous native gates intact")
 master_name="American-Sweetgum-Grounded-Cambial-Crown-v4.1.blend"
 m={"bytes":38007516,"sha256":"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac"}
 need(aa["outputs"][master_name]==m and aa["outputs"][an.name]==record(an.read_bytes()) and rr["outputs"][rb.name]==record(rb.read_bytes()) and m["sha256"]==a.master_sha,"actual author/reopen exact master and artifacts")
 master=pin(a.master,m["bytes"],m["sha256"]);need(master.name==master_name,"only actual new V4.1 native")
 need(na["native_master_sha256"]==m["sha256"] and na["native_master"]==master_name and na["native_master_bytes"]==m["bytes"] and na["source_proof_sha256"]==sha(proof) and rd["master_sha256"]==m["sha256"] and rd["source_unchanged"] is True and rd["species"]==k and rd["edition"]=="native-v4.1" and rd["source_proof_sha256"]==sha(proof) and na["protected_scene_sha256"]==rd["protected_scene_sha256"]=="b2b9158f038107ea5a401751b135589ded0df2553a02aec6bd86b02de0cfbeb1" and
  [{"key":q["key"],"sha256":q["sha256"]} for q in na["key_positions"]]==rd["native_key_positions"] and len(rd["native_key_positions"])==20 and [q["frame"] for q in rd["frames"]]==[1,82,233,382,447,506,552,566,585,615,640],"actual saved same age/season rig and all new wood keys")
 w=rd["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_welded_parent_sockets"]==cfg["native_welded_sockets"] and w["native_boundary_edges"]==0 and w["native_surface_vertices"]==cfg["native_surface_vertices"] and w["native_surface_faces"]==cfg["native_surface_faces"] and w["native_closed_edges"]==cfg["native_closed_edges"] and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual reopened same individual weld, original organs and roots")
 pins.update({master:(m["bytes"],m["sha256"]),ar:(ar.stat().st_size,sha(ar)),an:(an.stat().st_size,sha(an)),rp:(rp.stat().st_size,sha(rp)),rb:(rb.stat().st_size,sha(rb))})
 need(all(out not in q.parents and state not in q.parents for q in pins),"immutable inputs outside output and state")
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
 need(data["schema"]=="anuxeve.rare-tree.cambial-review-native-witness.sweetgum.v4.1" and data["species"]==k and data["edition"]==ed and data["shot"]==a.shot and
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
 data["actual_native_guard"]={"schema":"anuxeve.rare-tree.cambial-review-guard.sweetgum.v4.1","native_binary_sha256":NATIVE,"author_receipt_sha256":a.author_receipt_sha,
   "reopen_receipt_sha256":a.reopen_receipt_sha,"readback_sha256":a.readback_sha,"source_manifest_sha256":cfg["source_manifest_sha256"],
   "review_renderer_sha256":RENDER[1],"native_source_kind":a.source_kind,"grounded_source_proof_sha256":sha(proof),"author_native_receipt_sha256":sha(an),"private_witness_sha256":sha(wpath),"guards":lg.guard,"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss}
 data["scope"]="One actual native visual proof from the exact local independently reopened grounded V4.1 master. Same original optical plan; no save, source modification, final film, or binary publication."
 with readback.open("x") as f:json.dump(data,f,sort_keys=True,indent=2)
 need(sha(master)==a.master_sha and {q.name for q in out.iterdir()}=={fn,readback.name},"only public sanitized image and receipt; original source unchanged")
 print(json.dumps({"shot":a.shot,"frame":shot["frame"],"image":record(clean),"receipt_sha256":sha(readback),"wall_seconds":wall,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
