#!/usr/bin/env python3
"""Only one actual new R6 root optics frame per coordinated species slot.
Exact actual authored and stock-reopened native parent; matched earlier rejected
camera/raster/density. The prior R5 reference is an actual guarded technical pass,
art-rejected. No change to native camera/quality/guard. Preserve both exact original masters.
"""
import argparse,hashlib,json,os,re,shutil
from pathlib import Path
HELPER=(25153,"ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643")
MANIFEST=(10462, '212d348e4106bee5e1b3954a2c9151636245fc97b61d4253ad498df78847b7d2')
RENDER=(12840, '648439a5499320818d1923b39c1f86ce2ef27affda2bf98f7d839d22f53ea607')
STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
TOKEN="rare-r6-rounded-side-root-mantle-one-matched-optical-shot"
SCENE_ID=(2023, 'c517ce9415a8df12b0170a61c22047a8c530d19657b037c99a438561c8aa4013')
CFG={'ginkgo': {'plan': 'ginkgo_cambial_close_review_plan_v51.json', 'pin': (15409, 'f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd'), 'old_stage': (3301, 'ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d'), 'shot': 'adult-root-front-cropped', 'size': [522, 416], 'peak': 572, 'master': (72125720, 'ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa'), 'ag': (1636, 'b7a518c0034b7d8464796d0110c6f703d2678ea85c76799227041e96395c0ae8'), 'ar': (8969, '2f03d425b7347a5bc8ae9f8f984d6b6513d590a71d1c26179ca17b7723919131'), 'rg': (1419, 'd6769781c1374089db0c4d0126c83e00921399b7a5c48c736927074a0b33aa09'), 'rb': (23797, '06bec8f921959bb8550489ef2225f7ddc9dc146e1a9d82d80ef276357f9307ec'), 'prevpng': (288375, '1297d8082e0581fad60a4d55a3ce5af5c248ac28d255a09bf8788798f2325545'), 'prevw': (4922, 'ee3f26cddb0be8671d60bf1325e3031db302a2654c780e772d6b4618a386df97'), 'projection': (1795, 'b6c27c0a025c2f92147e60a4b2f3ce78f871a720b447a4ef32e59b2b49eab895')}, 'sweetgum': {'plan': 'cambial_close_review_plan_v2.json', 'pin': (18809, '77fac29fc899614d66c0ace2cd4b4396197dc9640886787787680a81571f4755'), 'old_stage': (3051, 'c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555'), 'shot': 'adult-root-front', 'size': [768, 512], 'peak': 566, 'master': (47826659, '52f6203dbdf174651d756acb8946e7a0d5a1878ac6bb0e7e67caa8b243c65064'), 'ag': (1636, '5a50edecf1ebd14ca12d3e41357a045c3a7fdf1456c7d4e21b34e0593f82e7ac'), 'ar': (8815, '7097433fa80ec06fe4e02fc4f1d5c9813de8db05bb997cf04e455c9f9146dd44'), 'rg': (1421, '6c41d34b4a3c322a87739e98f9ded78c75d12cf3aa2659a118e755e0fed5fa9a'), 'rb': (29510, '6ab037fdd1edf648247c374b281b74039f0c71715fe6623e0cb309b303e961fa'), 'prevpng': (502023, 'f4b8e391239dd04aae47b0d2e01e80e9d594b9544bce0ee94896f6febf562faa'), 'prevw': (4331, '4be96835621a7926f8071260c5825ec4962aa600967db25d644900eccc417c6e'), 'projection': (1805, '8b542163af9df6b8f343277be45556b5d61f73325330b6b8586b2446bc715655')}}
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
 for n in ("source-stage","r4-stage","review-stage","runtime-guard","master","author-receipt","author-native-receipt","reopen-receipt","readback","previous-png","previous-witness","out","state"):
  ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();k=a.species;c=CFG[k];need(a.shot==c["shot"],"one distinct matched new R6 optics")
 old,garden,review=map(folder,(a.source_stage,a.r4_stage,a.review_stage));out,state=folder(a.out,True),folder(a.state,True)
 dirs=(old,garden,review,out,state);need(all(x!=y and x not in y.parents and y not in x.parents for i,x in enumerate(dirs) for y in dirs[i+1:]),"distinct exact source/plan and fresh output/private state")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"same official native memory and disk floors")
 hp=checked(a.runtime_guard,tup(HELPER));ns={"__file__":str(hp),"__name__":"exact_official_proof_guard_support"}
 exec(compile(hp.read_bytes(),hp.name,"exec"),ns);exe=ns["runtime"]()
 need(str(exe).endswith("/blender") and ns["NATIVE_SHA"]==NATIVE and ns["AS"]["proof"]==6*1024**3 and ns["WALL"]["proof"]==150 and ns["FILES"]["proof"]==4_000_000 and ns["RSS_EARLY_KIB"]==2368*1024,"same exact established two-CPU official OIDN guard")
 plan=checked(review/c["plan"],tup(c["pin"]));renderer=checked(review/"paired_root_r6_matched_native.py",tup(RENDER));mf=checked(garden/"source-manifest.json",tup(MANIFEST));base=checked(old/"source-manifest.json",tup(c["old_stage"]))
 m=json.loads(mf.read_bytes());p=m["actual_parents"][k];cfg=json.loads(plan.read_bytes())["species"][k];shot=cfg["shots"]["adult-root-front"];src=json.loads(base.read_bytes());need(cfg["native_name"]==src["expected_native"] and shot["frame"]==506 and shot["resolution"]==[768,512],"unchanged exact original native source and optical camera plan")
 prevpng=checked(a.previous_png,tup(c["prevpng"]));prevrec=checked(a.previous_witness,tup(c["prevw"]));previous=json.loads(prevrec.read_bytes())
 need(previous["schema"]=="anuxeve.rare-tree.r5-matched-root-lens-native-optics.v1" and previous["source_sha256"]==p["master"]["sha256"] and previous["source_unchanged"] is True and previous["shot"]==a.shot and previous["frame"]==506 and [previous["width"],previous["height"]]==c["size"] and previous["plan_sha256"]==c["pin"][1] and previous["samples"]==16 and previous["denoiser"]=="OPENIMAGEDENOISE","actual prior art-rejected matched native r5 pixels and exact original camera witness")
 pins={hp:tup(HELPER),plan:tup(c["pin"]),renderer:tup(RENDER),mf:tup(MANIFEST),base:tup(c["old_stage"]),prevpng:tup(c["prevpng"]),prevrec:tup(c["prevw"])}
 ns["W"],ns["H"]=c["size"]
 pb=prevpng.read_bytes();ps,pi,pr,pm=ns["clean_png"](pb)
 need(previous["sanitized_png"]=={"file":prevpng.name,**rec(pb)} and ps==pb and not pm and pi==previous["original_idat_chunks_crc_sha256"] and pr==previous["same_filtered_scanline_sha256"] and p["actual_prior_optical_receipt"]==file_info(prevrec) and previous["actual_native_guard"]["native_master_sha256"]==p["master"]["sha256"],"true earlier guarded R5 source and exact metadata-safe original pixels")
 side=checked(review/"R6-Actual-Scene-ID-Readback.json",tup(SCENE_ID));pins[side]=tup(SCENE_ID);sj=json.loads(side.read_bytes())[k]
 pj=checked(review/f"{k}-R6-Exact-Root-Saved-Source-Same-Lens-Projection.json",tup(c["projection"]));pins[pj]=tup(c["projection"]);projection_source=json.loads(pj.read_bytes())
 sp=projection_source["candidate_saved_r6"]
 need(sj["master_sha256"]==c["master"][1] and sj["actual_saved_scene_id"]["actual_name_bytes"]<63 and sj["actual_saved_scene_id"]["actual_name"]==p["future_title"] and projection_source["actual_previous_R5_optical_receipt"]==c["prevw"][1] and projection_source["actual_prior_same_camera"]==previous["camera"] and sp["inside_fraction"]==1. and len(sp["actual_visible_root_source_counts"])==7 and min(sp["actual_visible_root_source_counts"].values())>10 and min(sp["original_same_crop_margins_pixels"])>=16.,"actual same-lens original saved-source R5 crop and all seven true rooted shoulders preflight")
 for n,v in m["files"].items():pins[checked(garden/n,v)]=v
 for n,v in src["files"].items():
  w={q:v[q] for q in ("bytes","sha256")};pins[checked(old/n,w)]=w
 proof_names={"root":p["geometry_proof"],"bark":p["bark_proof"],"turf":p["turf_proof"]}
 pp={q:checked(garden/n,m["files"][n]) for q,n in proof_names.items()};rj=json.loads(pp["root"].read_bytes())
 ag=checked(a.author_receipt,tup(c["ag"]));ar=checked(a.author_native_receipt,tup(c["ar"]));rg=checked(a.reopen_receipt,tup(c["rg"]));rb=checked(a.readback,tup(c["rb"]));aa,na,rr,rd=(json.loads(f.read_bytes()) for f in (ag,ar,rg,rb))
 for j,mode in ((aa,"author"),(rr,"reopen")):
  need(j["schema"]=="anuxeve.rare-tree.r6-rounded-side-root-mantle-native-slot.v1" and j["mode"]==mode and j["species"]==k and j["edition"]==p["future_edition"] and j["result"]=="success" and j["input_bytes_unchanged"] is True and j["source_manifest_sha256"]==MANIFEST[1] and j["actual_r5_parent_sha256"]==p["master"]["sha256"] and j["actual_r5_parent_stock_readback_sha256"]==p["reopen"]["sha256"] and j["actual_r5_parent_stock_guard_sha256"]==p["reopen_guard"]["sha256"] and j["native_binary_sha256"]==STOCK and j["guards"]["no_new_privileges"] is True and j["guards"]["socket_eperm_proofs"]==3 and len(j["guards"]["cpus"])==2 and j["peak_sampled_descendant_rss_kib"]<2368*1024,"actual new R6 author and stock reopen under same exact native source identity/guards")
 master=checked(a.master,tup(c["master"]));v=file_info(master);need(master.name==p["future_name"] and aa["outputs"][master.name]==v and aa["outputs"][ar.name]==file_info(ar) and rr["outputs"][rb.name]==file_info(rb) and na["new_master"]=={"name":master.name,**v} and rd["master_sha256"]==v["sha256"] and rd["source_unchanged"] is True and rd["author_receipt_sha256"]==sha(ar),"exact actual newly saved R6 editable chain")
 keys=rj["all_age_witnesses"];key_hashes=[q["candidate_sha256"] for q in keys if q["kind"]=="saved_key"];need(len(keys)==39 and len(key_hashes)==20 and not rj["failures"] and all(q["strict_gate"] is None or (q["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 and q["whole_actual_changed_face_gate"]["strict_cross_pairs"]==0) for q in keys) and projection_source["candidate_r6_exact_adult_key_sha256"]==key_hashes[-1],"actual R6 local original root source shape keys and midpoints strict gate")
 fields={"root":"geometry_source_proof_sha256","bark":"bark_source_proof_sha256","turf":"turf_source_proof_sha256"}
 need(sj["actual_saved_scene_id"]["actual_name"]==p["future_title"] and all(na[n]==sha(pp[q]) for q,n in fields.items()) and na["actual_native_keys"]==rd["native_key_positions"] and [q["sha256"] for q in rd["native_key_positions"]]==key_hashes and all(na[q]==rd[q] for q in ("bark_fields","bark_graphs","physical_fracture_graph","curvilinear_chart","actual_grass","protected_scene_sha256")) and na["actual_r5_parent_sha256"]==rd["actual_r5_parent_sha256"]==p["master"]["sha256"] and [q["frame"] for q in rd["frames"]]==[1,82,233,382,447,506,552,c["peak"],585,615,640],"actual independent R6 root and grain, independent fine grass, exact original age and biological dates")
 w=rd["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==cfg["native_welded_sockets"] and w["native_surface_vertices"]==cfg["native_surface_vertices"] and w["native_surface_faces"]==cfg["native_surface_faces"] and w["native_closed_edges"]==cfg["native_closed_edges"] and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual original welded growth structure and real buried roots")
 pins.update({master:v,ag:tup(c["ag"]),ar:tup(c["ar"]),rg:tup(c["rg"]),rb:tup(c["rb"])})
 need(all(out not in f.parents and state not in f.parents for f in pins),"source inputs immutable outside fresh proof/state")
 for f,q in pins.items():checked(f,q)
 raw=state/"original-native-pngs";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(renderer),"--","--species",k,"--shot",a.shot,"--plan",str(plan),"--master-sha",c["master"][1],"--master-bytes",str(v["bytes"]),"--author-native-receipt",str(ar),"--author-native-receipt-sha",c["ar"][1],"--native-readback",str(rb),"--native-readback-sha",c["rb"][1],"--previous-witness",str(prevrec),"--previous-witness-sha",c["prevw"][1],"--raw",str(raw)]
 failure=None
 try:lg,wall,rss=ns["run"](cmd,"proof",state)
 except BaseException as exc:failure=exc
 for f,q in pins.items():checked(f,q)
 ns["runtime"]()
 if failure is not None:raise failure
 name=f"Cambial-{k}-{a.shot}-f0506.png";path=ensure_file(raw/name);wpath=ensure_file(raw/"Native-Cambial-Review-Witness.json")
 need({q.name for q in raw.iterdir()}=={name,wpath.name} and wpath.stat().st_size<64*1024,"exact single native image and witness")
 d=json.loads(wpath.read_bytes());W,H=c["size"]
 need(d["schema"]=="anuxeve.rare-tree.r6-matched-root-lens-native-optics.v1" and d["species"]==k and d["edition"]==p["future_edition"] and d["shot"]==a.shot and d["frame"]==506 and d["view"]=="root" and d["source_sha256"]==c["master"][1] and d["source_unchanged"] is True and d["plan_sha256"]==c["pin"][1] and all(d[n]==na[n] for n in fields.values()) and d["native_author_receipt_sha256"]==c["ar"][1] and d["native_readback_sha256"]==c["rb"][1] and d["previous_native_png_sha256"]==c["prevpng"][1] and d["previous_native_witness_sha256"]==c["prevw"][1] and (d["width"],d["height"],d["samples"],d["denoiser"])==(W,H,16,"OPENIMAGEDENOISE") and len(d["root_axes"])==7 and min(d["root_axes"].values())>10 and d["camera"]==previous["camera"] and d["growth_age"]==previous["growth_age"] and d["season_clock"]==previous["season_clock"],"actual real same-lens R6 source on same dates; exact genuine previous r5 camera")
 if k=="ginkgo":
  crop=d["crop"];need(crop["full_reference_resolution"]==[768,512] and crop["pixel_bounds_bottom_origin_exclusive"]==[96,32,618,448] and crop["output_resolution"]==[W,H] and min(crop["actual_projected_margins_pixels"])>=16. and d["projection"]["inside_fraction"]==1.,"unchanged full source projection and inherited crop")
 b=path.read_bytes();need(d["raw_png"]=={"file":name,**rec(b)} and lg.shots==[{"frame":506,"file":name,"sha256":dig(b)}],"exact unique native frame")
 ns["W"]=W;ns["H"]=H;clean,idat,scan,removed=ns["clean_png"](b);same,i2,s2,rm=ns["clean_png"](clean)
 need(same==clean and idat==i2 and scan==s2 and not rm,"verified same native pixels and safe retained PNG")
 with (out/name).open("xb") as f:f.write(clean)
 need((out/name).read_bytes()==clean,"actual sanitized file readback")
 d["sanitized_png"]={"file":name,**rec(clean)};d["original_idat_chunks_crc_sha256"]=idat;d["same_filtered_scanline_sha256"]=scan;d["removed_chunks"]=removed
 d["actual_native_guard"]={"schema":"anuxeve.rare-tree.r6-rounded-side-root-mantle-matched-optical-slot.v1","native_binary_sha256":NATIVE,"source_manifest_sha256":MANIFEST[1],"native_master_sha256":c["master"][1],"native_author_guard_sha256":c["ag"][1],"native_author_receipt_sha256":c["ar"][1],"native_reopen_guard_sha256":c["rg"][1],"native_readback_sha256":c["rb"][1],"review_renderer_sha256":RENDER[1],"private_witness_sha256":sha(wpath),"guards":lg.guard,"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss}
 output=out/"Native-Cambial-Review-Receipt.json"
 with output.open("x") as f:json.dump(d,f,indent=2,sort_keys=True)
 need(sha(master)==c["master"][1] and {q.name for q in out.iterdir()}=={name,output.name},"only one sanitized image and readable receipt, actual source unchanged")
 print(json.dumps({"shot":a.shot,"frame":506,"image":rec(clean),"receipt_sha256":sha(output),"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss},sort_keys=True))
if __name__=="__main__":main()
