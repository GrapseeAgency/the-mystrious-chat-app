#!/usr/bin/env python3
"""One actual r3 root-lens native proof after exact new garden author/reopen.
Same verified official OIDN subprocess, raster/quality, time/memory/network
isolation and privacy scrub. No native .blend save, no transfer/publish.
"""
import argparse,hashlib,json,os,re,shutil
from pathlib import Path
HELPER=(25153,"ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643")
MANIFEST=(7297,"ebb872f8338d42bf8556d08e63968b38d136fe6859ea8059939fe3c017721e8e")
RENDER=(11257,"bd8f4492f761f0527addbbe614097c42074ec455ec57756821eecc0c597f0007")
STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
TOKEN="rare-fine-root-garden-r3-one-matched-optical-shot"
CFG={
 "ginkgo":{"plan":"ginkgo_cambial_close_review_plan_v51.json","pin":(15409,"f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd"),"old_stage":(3301,"ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d"),"shot":"adult-root-front-cropped","size":[522,416],"peak":572},
 "sweetgum":{"plan":"cambial_close_review_plan_v2.json","pin":(18809,"77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755"),"old_stage":(3051,"c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555"),"shot":"adult-root-front","size":[768,512],"peak":566}}
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def dig(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":dig(b)}
def file_info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def ensure_file(p):
 need(p.is_file() and not p.is_symlink(),"exact local immutable regular input");return p.resolve(strict=True)
def checked(p,v):
 z=ensure_file(p);need(file_info(z)==v,"input exact byte pin "+z.name);return z
def tup(v):return {"bytes":v[0],"sha256":v[1]}
def receipt(p,h):
 need(isinstance(h,str) and re.fullmatch("[a-f0-9]{64}",h),"actual receipt SHA pin")
 z=ensure_file(p);need(z.stat().st_size<96*1024 and sha(z)==h,"actual independently pinned receipt "+z.name);return z,json.loads(z.read_bytes())
def folder(p,empty=False):
 need(p.is_dir() and not p.is_symlink() and (not empty or not list(p.iterdir())),"expected real fresh where required directory");return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--root-approved-slot",choices=(TOKEN,),required=True);ap.add_argument("--species",choices=tuple(CFG),required=True);ap.add_argument("--shot",required=True)
 for n in ("source-stage","garden-stage","review-stage","runtime-guard","master","author-receipt","author-native-receipt","reopen-receipt","readback","previous-png","previous-receipt","out","state"):
  ap.add_argument("--"+n,type=Path,required=True)
 for n in ("master-sha","author-receipt-sha","author-native-receipt-sha","reopen-receipt-sha","readback-sha"):ap.add_argument("--"+n,required=True)
 a=ap.parse_args();k=a.species;c=CFG[k];need(k=="sweetgum" and a.shot==c["shot"],"only the distinct pending Sweetgum matched root optical; no Ginkgo retry")
 old,garden,review=map(folder,(a.source_stage,a.garden_stage,a.review_stage));out,state=folder(a.out,True),folder(a.state,True)
 dirs=(old,garden,review,out,state);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"distinct exact source/plan and fresh output/private state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"same official native memory and disk floors")
 hp=checked(a.runtime_guard,tup(HELPER));ns={"__file__":str(hp),"__name__":"exact_official_proof_guard_support"}
 exec(compile(hp.read_bytes(),hp.name,"exec"),ns);exe=ns["runtime"]()
 need(str(exe).endswith("/blender") and ns["NATIVE_SHA"]==NATIVE and ns["AS"]["proof"]==6*1024**3 and ns["WALL"]["proof"]==150 and ns["FILES"]["proof"]==4_000_000 and ns["RSS_EARLY_KIB"]==2368*1024,"same exact established two-CPU official OIDN guard")
 plan=checked(review/c["plan"],tup(c["pin"]));renderer=checked(review/"paired_root_r3_matched_native_writeout_corrected.py",tup(RENDER));mf=checked(garden/"source-manifest.json",tup(MANIFEST));base=checked(old/"source-manifest.json",tup(c["old_stage"]))
 m=json.loads(mf.read_bytes());p=m["native_parents"][k];cfg=json.loads(plan.read_bytes())["species"][k];shot=cfg["shots"]["adult-root-front"];src=json.loads(base.read_bytes());need(cfg["native_name"]==src["expected_native"] and shot["frame"]==506 and shot["resolution"]==[768,512],"unchanged exact original native source and optical camera plan")
 prevpng=ensure_file(a.previous_png);prevrec,previous=receipt(a.previous_receipt,p["actual_r2_optical_receipt_sha256"])
 need(sha(prevpng)==p["actual_r2_optical_png_sha256"] and previous["sanitized_png"]=={"file":prevpng.name,**file_info(prevpng)} and previous["source_sha256"]==p["master"]["sha256"] and previous["source_unchanged"] is True and previous["shot"]==a.shot and previous["frame"]==506 and [previous["width"],previous["height"]]==c["size"] and previous["plan_sha256"]==c["pin"][1],"actual prior art-rejected matched native r2 pixels and exact original camera receipt")
 pins={hp:tup(HELPER),plan:tup(c["pin"]),renderer:tup(RENDER),mf:tup(MANIFEST),base:tup(c["old_stage"]),prevpng:file_info(prevpng),prevrec:file_info(prevrec)}
 for n,v in m["files"].items():pins[checked(garden/n,v)]=v
 for n,v in src["files"].items():
  w={q:v[q] for q in ("bytes","sha256")};pins[checked(old/n,w)]=w
 rp=checked(garden/p["root_proof"],m["files"][p["root_proof"]]);mp=checked(garden/p["meadow_proof"],m["files"][p["meadow_proof"]]);rj=json.loads(rp.read_bytes());mj=json.loads(mp.read_bytes())
 ag,aa=receipt(a.author_receipt,a.author_receipt_sha);ar,na=receipt(a.author_native_receipt,a.author_native_receipt_sha);rg,rr=receipt(a.reopen_receipt,a.reopen_receipt_sha);rb,rd=receipt(a.readback,a.readback_sha)
 for j,mode in ((aa,"author"),(rr,"reopen")):
  need(j["schema"]=="anuxeve.rare-tree.fine-root-garden-native-slot.v1" and j["mode"]==mode and j["species"]==k and j["edition"]==p["future_edition"] and j["result"]=="success" and j["input_bytes_unchanged"] is True and j["source_manifest_sha256"]==MANIFEST[1] and j["prior_master_sha256"]==p["master"]["sha256"] and j["prior_readback_sha256"]==p["reopen"]["sha256"] and j["prior_reopen_guard_sha256"]==p["reopen_guard"]["sha256"] and j["native_binary_sha256"]==STOCK and j["guards"]["no_new_privileges"] is True and j["guards"]["socket_eperm_proofs"]==3 and len(j["guards"]["cpus"])==2 and j["peak_sampled_descendant_rss_kib"]<2368*1024,"actual new r3 author and stock reopen under same exact source identity/guards")
 master=ensure_file(a.master);v=file_info(master);need(master.name==p["future_name"] and v["sha256"]==a.master_sha and aa["outputs"][master.name]==v and aa["outputs"][ar.name]==file_info(ar) and rr["outputs"][rb.name]==file_info(rb) and na["new_master"]=={"name":master.name,**v} and rd["master_sha256"]==v["sha256"] and rd["source_unchanged"] is True and rd["author_receipt_sha256"]==a.author_native_receipt_sha,"exact actual new saved editable chain")
 key_hashes=[q["new_sha"] for q in rj["all_saved_and_midpoint_witnesses"] if q["label"]=="saved_key"]
 need(not rj["failures"] and na["root_source_proof_sha256"]==rd["root_source_proof_sha256"]==sha(rp) and na["meadow_source_proof_sha256"]==rd["meadow_source_proof_sha256"]==sha(mp) and na["actual_native_keys"]==rd["native_key_positions"] and [q["sha256"] for q in rd["native_key_positions"]]==key_hashes and na["actual_bark_graphs"]==rd["bark_graphs"] and na["actual_meadow"]==rd["actual_meadow"] and na["actual_loam"]==rd["actual_loam"] and [q["frame"] for q in rd["frames"]]==[1,82,233,382,447,506,552,c["peak"],585,615,640],"actual independent new rooted wood, bark, real meadow and exact original original ages")
 w=rd["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==cfg["native_welded_sockets"] and w["native_surface_vertices"]==cfg["native_surface_vertices"] and w["native_surface_faces"]==cfg["native_surface_faces"] and w["native_closed_edges"]==cfg["native_closed_edges"] and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual original welded growth structure and real buried roots")
 pins.update({master:v,ag:file_info(ag),ar:file_info(ar),rg:file_info(rg),rb:file_info(rb)})
 need(all(out not in f.parents and state not in f.parents for f in pins),"source inputs immutable outside fresh proof/state")
 for f,q in pins.items():checked(f,q)
 raw=state/"original-native-pngs";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(renderer),"--","--species",k,"--shot",a.shot,"--plan",str(plan),"--master-sha",a.master_sha,"--master-bytes",str(v["bytes"]),"--author-native-receipt",str(ar),"--author-native-receipt-sha",a.author_native_receipt_sha,"--native-readback",str(rb),"--native-readback-sha",a.readback_sha,"--raw",str(raw)]
 failure=None
 try:lg,wall,rss=ns["run"](cmd,"proof",state)
 except BaseException as exc:failure=exc
 for f,q in pins.items():checked(f,q)
 ns["runtime"]()
 if failure is not None:raise failure
 name=f"Cambial-{k}-{a.shot}-f0506.png";path=ensure_file(raw/name);wpath=ensure_file(raw/"Native-Cambial-Review-Witness.json")
 need({q.name for q in raw.iterdir()}=={name,wpath.name} and wpath.stat().st_size<64*1024,"exact single native image and witness")
 d=json.loads(wpath.read_bytes());W,H=c["size"]
 need(d["schema"]=="anuxeve.rare-tree.fine-root-garden-r3-matched-native-optics.v1" and d["species"]==k and d["edition"]==p["future_edition"] and d["shot"]==a.shot and d["frame"]==506 and d["view"]=="root" and d["source_sha256"]==a.master_sha and d["source_unchanged"] is True and d["plan_sha256"]==c["pin"][1] and d["root_source_proof_sha256"]==sha(rp) and d["meadow_source_proof_sha256"]==sha(mp) and d["previous_matched_native_png_sha256"]==p["actual_r2_optical_png_sha256"] and d["previous_matched_native_receipt_sha256"]==p["actual_r2_optical_receipt_sha256"] and (d["width"],d["height"],d["samples"],d["denoiser"])==(W,H,16,"OPENIMAGEDENOISE") and len(d["root_axes"])==7 and d["camera"]==previous["camera"],"actual same-lens real root garden witness, camera exactly identical to genuine previous r2 art")
 if k=="ginkgo":
  crop=d["crop"];need(crop["full_reference_resolution"]==[768,512] and crop["pixel_bounds_bottom_origin_exclusive"]==[96,32,618,448] and crop["output_resolution"]==[W,H] and min(crop["actual_projected_margins_pixels"])>=16. and d["projection"]["inside_fraction"]==1.,"unchanged full source projection and inherited crop")
 b=path.read_bytes();need(d["raw_png"]=={"file":name,**rec(b)} and lg.shots==[{"frame":506,"file":name,"sha256":dig(b)}],"exact unique native frame")
 ns["W"]=W;ns["H"]=H;clean,idat,scan,removed=ns["clean_png"](b);same,i2,s2,rm=ns["clean_png"](clean)
 need(same==clean and idat==i2 and scan==s2 and not rm,"verified same native pixels and safe retained PNG")
 with (out/name).open("xb") as f:f.write(clean)
 need((out/name).read_bytes()==clean,"actual sanitized file readback")
 d["sanitized_png"]={"file":name,**rec(clean)};d["original_idat_chunks_crc_sha256"]=idat;d["same_filtered_scanline_sha256"]=scan;d["removed_chunks"]=removed
 d["actual_native_guard"]={"schema":"anuxeve.rare-tree.fine-root-garden-r3-matched-optical-slot.v1","native_binary_sha256":NATIVE,"source_manifest_sha256":MANIFEST[1],"native_master_sha256":a.master_sha,"native_author_guard_sha256":a.author_receipt_sha,"native_author_receipt_sha256":a.author_native_receipt_sha,"native_reopen_guard_sha256":a.reopen_receipt_sha,"native_readback_sha256":a.readback_sha,"review_renderer_sha256":RENDER[1],"private_witness_sha256":sha(wpath),"guards":lg.guard,"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss}
 output=out/"Native-Cambial-Review-Receipt.json"
 with output.open("x") as f:json.dump(d,f,indent=2,sort_keys=True)
 need(sha(master)==a.master_sha and {q.name for q in out.iterdir()}=={name,output.name},"only one sanitized image and readable receipt, actual source unchanged")
 print(json.dumps({"shot":a.shot,"frame":506,"image":rec(clean),"receipt_sha256":sha(output),"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
