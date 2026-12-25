#!/usr/bin/env python3
"""One exact current asymmetric rooted wood optical proof, unchanged original lens.

Delegates process isolation to the exact previously proven official OIDN proof
guard, unchanged. This wrapper validates the new author/reopen chain and exact
source camera plan, independently sanitizes one actual rendered PNG, and never
writes a .blend or publishes a file.
"""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
HELPER=(25153,"ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643")
CFG={
 "ginkgo":{"edition":"5.2r2","shot":"adult-root-front-cropped","plan":"ginkgo_cambial_close_review_plan_v51.json","plan_pin":(15409,"f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd"),"renderer":"ginkgo_asymmetric_root_crop_native_v52r2_lineage_corrected.py","render_pin":(18607,"0e31105982d0ec7a49844aa9d8054c4814190e6b7bdb0c493dba621a35eb3b5f"),"stage":(3301,"ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d"),"old_edition":"native-v5.1","prior_master":"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0","old_proof":"Ginkgo-V52-Source-Proof.json","old_proof_pin":(37809,"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109"),"new_proof":"Ginkgo-Asymmetric-Root-Bark-Source-Proof.json","new_proof_pin":(19459,"05bef6ec9e8e4401a2552f9e890c6dfcb0021f68ad8795b3cdc978696617639f"),"prior_readback_sha":"149d8338a16c3f781997af42ab4041a3c849b141a343c161d88beefb8f8c3e45","prior_reopen_sha":"dc1b16240fe17616f7c81c1deb8515f5399eade2d8f8707972d7aa2606aaf35a","name":"Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend","master":(61778890,"52144e8ce9ed117a9af3d5933e66634064a26b3fc2fc84b3cd42dbbf993965f9"),"author":(4696,"1e116340ccb6710354697a238acef4f250178819af750a45fdc3aef627199a86"),"author_guard":(1479,"c763cebbbebbf31f46889e077255147cc1d138c81da20d78afc309e8e59be059"),"reopen":(19679,"9ff8ad1b1051bdc69723548236edfb83480a8d9d5eaca4d529c1c3d8ca6dc842"),"reopen_guard":(1264,"9985261242ce2c75c19147052c49acaa88e0b3cdaa7e5f91f6138f5b1a9d908e"),"scene":"f8cd8872d5bd7380ef2b7d26d2bf4bb8dddcc5a26100afab3fa423f9f7a2043d","bark":"29b70b64aa673fa1a6e7fde11391631b5fb4126700a296261c62f0e084683c81","peak":572,"resolution":[522,416],"native_schema":"anuxeve.rare-tree.asymmetric-review-native-root-crop.ginkgo.v5.2r2"},
 "sweetgum":{"edition":"4.1r2","shot":"adult-root-front","plan":"cambial_close_review_plan_v2.json","plan_pin":(18809,"77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755"),"renderer":"sweetgum_asymmetric_root_native_v41r2.py","render_pin":(11595,"18142ecba2786b7a6b9210b6d6685ee565f6f60c59db337a3780d7f56af6d789"),"stage":(3051,"c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555"),"old_edition":"native-v4","prior_master":"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac","old_proof":"Sweetgum-V41-Source-Proof.json","old_proof_pin":(35179,"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca"),"new_proof":"Sweetgum-Asymmetric-Root-Bark-Source-Proof.json","new_proof_pin":(19260,"98b234bfe687fc0c3949908b46d2e0b4eae44ebf8cbaebd7ea9130fe9ee2cda2"),"prior_readback_sha":"cd27bdb71acc8cd58a91114721bd5dd2a51b566076d73a9d7e1bc3cf8d71e137","prior_reopen_sha":"af1fd57c06d0fb5b9530ccfab9051efbb14829bde5fabd4259a62881af622531","name":"American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend","master":(38016656,"138769f31816ac302cf11a188a713d5459dd159b7524ad92fbef7e046af8cf01"),"author":(4697,"735d50aa0c8ef568a61c0cad26940c1b625ffeb96b952efa930c4ceb7eb9f598"),"author_guard":(1479,"be9c2ee319d9af4ed3916ed0d0a46705518ee95037c150849bc6f9e388d4c112"),"reopen":(25468,"8c791f14b3be0df81edb5071c06dcb347a0417aba35ed21e97db8c1c92cdd6d0"),"reopen_guard":(1266,"32a9aa05a4c8eb9069936ab8742b5c3c3689668193aecbd6de58c3ef952e0f46"),"scene":"b2b9158f038107ea5a401751b135589ded0df2553a02aec6bd86b02de0cfbeb1","bark":"192cdbd77758960ca9c2ccb57dc4e9fc748bc0517c0db82c0fd55155fb95f399","peak":566,"resolution":[768,512],"native_schema":"anuxeve.rare-tree.asymmetric-review-native-root.sweetgum.v4.1r2"}}
ASYMMETRIC=(4266,"f2fd9a8decbb491c838cbadcd6b500d5cf923c86ffa1100c653583a7994ea1e8")
STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
TOKEN="rare-asymmetric-root-bark-one-review-shot"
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
 p.add_argument("--species",choices=tuple(CFG),required=True);p.add_argument("--shot",choices=("adult-root-front-cropped","adult-root-front"),required=True)
 p.add_argument("--source-kind",choices=("authored-private",),required=True);p.add_argument("--author-native-receipt",type=Path,required=True);p.add_argument("--revision-stage",type=Path,required=True);p.add_argument("--asymmetric-stage",type=Path,required=True)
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
 c=CFG[a.species];need(a.shot==c["shot"],"exact assigned same-lens species proof only")
 PLAN=c["plan_pin"];RENDER=c["render_pin"]
 plan=pin(rev/c["plan"],*PLAN);renderer=pin(rev/c["renderer"],*RENDER)
 cfg=json.loads(plan.read_bytes())["species"][a.species];shot=cfg["shots"]["adult-root-front"];ed=c["edition"];k=a.species
 base=pin(stage/"source-manifest.json",*c["stage"]);source=json.loads(base.read_bytes());need(source["edition"]==c["old_edition"] and source["expected_native"]==cfg["native_name"],"exact old source manifest and unchanged optical plan")
 ground=folder(a.revision_stage);asym=folder(a.asymmetric_stage);all_dirs=(*dirs,ground,asym)
 need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(all_dirs) for y in all_dirs[i+1:]),"separate exact prior/revision/current source and output")
 proof=pin(ground/c["old_proof"],*c["old_proof_pin"]);newproof=pin(asym/c["new_proof"],*c["new_proof_pin"]);mfest=pin(asym/"source-manifest.json",*ASYMMETRIC)
 pp=json.loads(newproof.read_bytes());bank=pp["final_key_and_midpoint_replay"];exact_bank=bank["keys"]
 need(pp["actual_prior_master_sha256"]==c["prior_master"] and pp["species"]==k and len(exact_bank)==20,"exact new grounded source proof")
 pins={hp:HELPER,plan:PLAN,renderer:RENDER,base:c["stage"],proof:c["old_proof_pin"],newproof:c["new_proof_pin"],mfest:ASYMMETRIC}
 for n,v in source["files"].items():pins[pin(stage/n,v["bytes"],v["sha256"])]=(v["bytes"],v["sha256"])
 ground_pins={"author_grounded_cambial.py":(13813,"18050f775c89739cbf81554f6805d085a1ebd156c310e99d97842ba96089e999"),"grounded_bark.py":(9867,"3165cb306535a35afc29c6e187a5b6a5f30b97caf7527ca63d391de99efdf3bc"),"grounded_root_relief.py":(10653,"7dae240604da880ae041bf734400be7e90e8c427ec8c59afcb54a16d8361bf21"),"reopen_grounded_cambial.py":(5690,"baa9f9adcc10a217df1969af4244da4cacaba71e867bcee962018b3c797144d1")}
 for n,v in ground_pins.items():pins[pin(ground/n,*v)]=v
 for n,v in json.loads(mfest.read_bytes())["files"].items():pins[pin(asym/n,v["bytes"],v["sha256"])]=(v["bytes"],v["sha256"])
 ar=pin(a.author_receipt,*c["author_guard"]);an=pin(a.author_native_receipt,*c["author"]);rp=pin(a.reopen_receipt,*c["reopen_guard"]);rb=pin(a.readback,*c["reopen"])
 need(sha(ar)==a.author_receipt_sha and sha(rp)==a.reopen_receipt_sha and sha(rb)==a.readback_sha,"exact actual new author and independent reopen receipts")
 aa,na,rr,rd=[json.loads(q.read_bytes()) for q in (ar,an,rp,rb)]
 for j,mode in ((aa,"author"),(rr,"reopen")):
  need(j["schema"]=="anuxeve.rare-tree.asymmetric-root-bark-native-slot.v1" and j["species"]==k and j["edition"]=="native-v"+ed and j["mode"]==mode and j["result"]=="success" and j["input_bytes_unchanged"] is True and j["source_manifest_sha256"]==ASYMMETRIC[1] and j["native_binary_sha256"]==STOCK and j["prior_master_sha256"]==c["prior_master"] and j["prior_readback_sha256"]==c["prior_readback_sha"] and j["prior_reopen_guard_sha256"]==c["prior_reopen_sha"],"exact positive asymmetric native author/reopen chain")
  need(j["guards"]["no_new_privileges"] is True and j["guards"]["socket_eperm_proofs"]==3 and len(j["guards"]["cpus"])==2 and j["peak_sampled_descendant_rss_kib"]<2368*1024,"original native guards intact")
 m={"bytes":c["master"][0],"sha256":c["master"][1]};master=pin(a.master,*c["master"])
 need(master.name==c["name"] and a.master_sha==m["sha256"] and aa["outputs"][master.name]==m and aa["outputs"][an.name]==record(an.read_bytes()) and rr["outputs"][rb.name]==record(rb.read_bytes()),"exact actual new authored/reopened source")
 need(na["new_master"]=={"name":master.name,**m} and na["edition"]=="native-v"+ed and na["source_proof_sha256"]==sha(newproof) and rd["source_proof_sha256"]==sha(newproof) and rd["master_sha256"]==m["sha256"] and rd["source_unchanged"] is True and rd["species"]==k and na["bark_graph_sha256"]==rd["bark_graph_sha256"]==c["bark"] and na["protected_scene_sha256"]==rd["protected_scene_sha256"]==c["scene"] and
  na["keys"]==rd["native_key_positions"] and [q["sha256"] for q in rd["native_key_positions"]]==[q["new_sha"] for q in exact_bank] and rd["bark_fields"]=={n:q["new"] for n,q in bank["bark_fields"].items()} and [q["frame"] for q in rd["frames"]]==[1,82,233,382,447,506,552,c["peak"],585,615,640],"actual original age/season rig, exact new keys and bark graph")
 w=rd["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_welded_parent_sockets"]==cfg["native_welded_sockets"] and w["native_boundary_edges"]==0 and w["native_surface_vertices"]==cfg["native_surface_vertices"] and w["native_surface_faces"]==cfg["native_surface_faces"] and w["native_closed_edges"]==cfg["native_closed_edges"] and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual original continuous mesh and all underground roots")
 if k=="ginkgo":need(w["male_only"] is True and w["short_shoot_axes"]==14440,"original Ginkgo identity")
 pins.update({master:c["master"],ar:c["author_guard"],an:c["author"],rp:c["reopen_guard"],rb:c["reopen"]})
 need(all(out not in q.parents and state not in q.parents for q in pins),"immutable source inputs outside fresh output/state")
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
 data=json.loads(wpath.read_bytes());need(shot["resolution"]==[768,512],"only exact authored full source lens");W,H=c["resolution"]
 need(data["schema"]==c["native_schema"] and data["species"]==k and data["edition"]==ed and data["shot"]==a.shot and
   data["frame"]==shot["frame"] and data["view"]==shot["view"] and data["source_sha256"]==a.master_sha and data["source_unchanged"] is True and
   data["plan_sha256"]==PLAN[1] and (data["width"],data["height"],data["samples"],data["denoiser"])==(W,H,16,"OPENIMAGEDENOISE"),"actual source-derived single camera witness")
 if k=="ginkgo":
  crop=data["crop"];need(crop["full_reference_resolution"]==[768,512] and crop["pixel_bounds_bottom_origin_exclusive"]==[96,32,618,448] and crop["output_resolution"]==[W,H] and
   min(crop["actual_projected_margins_pixels"])>=16. and data["projection"]["inside_fraction"]==1. and len(data["anatomy"]["root_axes"])==7 and crop["native_full_frame_previous_failure"]["raw_png_produced"] is False and
   crop["native_full_frame_previous_failure"]["native_log_sha256"]=="103ecff404ab390f6bff8195fa1bdb7461a3bb5c50131699c51e26f2de568357" and crop["prior_same_crop_png_sha256"]=="44eba26fad7ca7ac24e4ad00a037f0f94290dabb13266d9025de907e86450656","exact bounded root-region provenance and actual inclusion")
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
 data["actual_native_guard"]={"schema":"anuxeve.rare-tree.asymmetric-root-bark-review-guard.v1","native_binary_sha256":NATIVE,"author_receipt_sha256":a.author_receipt_sha,
   "reopen_receipt_sha256":a.reopen_receipt_sha,"readback_sha256":a.readback_sha,"source_manifest_sha256":cfg["source_manifest_sha256"],
   "review_renderer_sha256":RENDER[1],"native_source_kind":a.source_kind,"grounded_source_proof_sha256":sha(proof),"asymmetric_source_proof_sha256":sha(newproof),"asymmetric_source_manifest_sha256":ASYMMETRIC[1],"author_native_receipt_sha256":sha(an),"private_witness_sha256":sha(wpath),"guards":lg.guard,"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss}
 data["scope"]="One actual native root proof at original same lens. Ginkgo uses exactly the previous 522×416 crop at original 768×512 camera and ray density; OIDN crop context differs from full frame and earlier V5.2 crop art was rejected. Sweetgum uses the exact full original 768×512 source lens, no earlier matching pixels claimed. No new master, final film, or transfer."
 with readback.open("x") as f:json.dump(data,f,sort_keys=True,indent=2)
 need(sha(master)==a.master_sha and {q.name for q in out.iterdir()}=={fn,readback.name},"only public sanitized image and receipt; original source unchanged")
 print(json.dumps({"shot":a.shot,"frame":shot["frame"],"image":record(clean),"receipt_sha256":sha(readback),"wall_seconds":wall,"peak_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
