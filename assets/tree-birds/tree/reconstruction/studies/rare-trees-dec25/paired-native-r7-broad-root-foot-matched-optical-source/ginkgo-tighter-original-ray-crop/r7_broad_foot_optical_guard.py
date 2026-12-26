#!/usr/bin/env python3
"""One root-coordinated actual R7 rooted-foot native optical review.

Same officially pinned Blender with existing 150s/6GiB AS/2368MiB sampled
RSS/2CPU guard and 16spp OIDN. Both crops use the exact original full camera
ray lattice. Ginkgo matched R6 crop; Sweetgum new bounded crop from actual
R5 full reference (R6 full timeout is not treated as optical evidence).
No native launch by the source author, no file/master overwrite or transfer.
"""
import argparse,hashlib,json,os,re,shutil
from pathlib import Path
HELPER=(25153,"ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643")
MANIFEST=(31198,"37343ff6ec7cfbc991135faa3ad54243bf5bb3f9ff69604846e2be24eb1114b1")
RENDER=(12963, '9e5de27236efa72c742161db3725a5e0195ad1095af9a477ca952303f1899779')
STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
TOKEN="rare-r7-broad-foot-tighter-root-crop-one-native-optical-shot"
CFG={'ginkgo': {'plan_rel': 'paired-r6-side-root-mantle-matched-optical-source/ginkgo_cambial_close_review_plan_v51.json', 'plan': (15409, 'f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd'), 'old_source_manifest_rel': 'autumn-gold-ginkgo-v51-cambial-crown/source-manifest.json', 'old_source_manifest': (3301, 'ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d'), 'projection_name': 'Ginkgo-R7-Tighter-Original-Ray-Root-Foot-Crop-Source.json', 'projection': (5762, '2ef84d2eadaea09ad5dd4ebce16416a0045d73350da4939ef698496f923bfcd4'), 'author_dir': 'autumn-gold-ginkgo-v52r7f-broad-root-foot-native-author-first', 'reopen_dir': 'autumn-gold-ginkgo-v52r7f-broad-root-foot-native-reopen-first', 'master': (72127693, 'c91c4270d5a0e12b6aa83246f3059fb8facd12cf289636510354fd47b578521e'), 'ar': (8147, 'd1f0af1cd69f5efae92b00d6a7e3349eb78e01dd5913412a5ad9ad2b726bd408'), 'ag': (1523, 'abcd934af6fba4712f6e20f4e3f1407c41ee1ed1b8d770a8682bb68591ae30e7'), 'rb': (24911, '310806af940d71b8c4c8d92bfaa07a51eda9c662c758414eb5725c7010a4388a'), 'rg': (1325, 'ca2628b82cab8a997848bae8dec02ebe90cced1ef21d2166c738c05543b87d3d'), 'previous_png_rel': 'ginkgo-v52r6-native-root-crop-f0506-first/Cambial-ginkgo-adult-root-front-cropped-f0506.png', 'previous_receipt_rel': 'ginkgo-v52r6-native-root-crop-f0506-first/Native-Cambial-Review-Receipt.json', 'prevpng': (281715, 'f56f98ba279c867a0972680597e39ba5f609bad9dd6a2eca9601fdf70f68c36f'), 'prevw': (4967, '9b55ecca9ef1946cf0c86a0aaf2f4db8a118a21bdbf76bc2e7a3858272836f04'), 'previous_schema': 'anuxeve.rare-tree.r6-matched-root-lens-native-optics.v1', 'previous_image_master': 'ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa', 'previous_shot': 'adult-root-front-cropped', 'previous_size': [522, 416], 'crop': [172, 78, 552, 442], 'size': [380, 364], 'min_crop_margin': 16.0}}
def need(ok,msg):
 if not bool(ok):raise RuntimeError(msg)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def dig(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":dig(b)}
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def tup(q):return {"bytes":q[0],"sha256":q[1]}
def checked(p,w):
 need(p.is_file()and not p.is_symlink()and info(p)==w,"exact immutable file "+p.name);return p.resolve(strict=True)
def fresh(p):
 need(p.is_dir()and not p.is_symlink()and not list(p.iterdir()),"fresh private native output or state");return p.resolve(strict=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=tuple(CFG),required=True);ap.add_argument("--authorization",choices=(TOKEN,),required=True)
 for n in ("base","stage","out","state"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();k=a.species;c=CFG[k];B=a.base.resolve(strict=True);V=a.stage.resolve(strict=True);out=fresh(a.out);state=fresh(a.state);need(B in V.parents and out!=state and out not in state.parents and state not in out.parents,"distinct original source and private optical dirs")
 need(os.uname().machine=="x86_64" and int(re.search(r"^MemAvailable:\s+(\d+)",Path("/proc/meminfo").read_text(),re.M).group(1))>=6*1024**2 and shutil.disk_usage(out).free>=450*1024**2 and shutil.disk_usage(state).free>=100*1024**2,"same official memory/disk floors")
 pins={}
 def pin(p,w):p=checked(p,w);pins[p]=w;return p
 hp=pin(B/"pair-v3-native-film-stage"/"rare_v3_film_guard.py",tup(HELPER));ns={"__file__":str(hp),"__name__":"exact_official_proof_guard_support"};exec(compile(hp.read_bytes(),hp.name,"exec"),ns);exe=ns["runtime"]()
 need(str(exe).endswith("/blender")and ns["NATIVE_SHA"]==NATIVE and ns["AS"]["proof"]==6*1024**3 and ns["WALL"]["proof"]==150 and ns["FILES"]["proof"]==4_000_000 and ns["RSS_EARLY_KIB"]==2368*1024,"same exact established official OIDN resource guard")
 R=B/"paired-native-r7-grounded-trunk-flare-source-study";mf=pin(R/"source-manifest.json",tup(MANIFEST));m=json.loads(mf.read_bytes());p=m["species"][k]
 for n,w in m["files"].items():pin(R/n,w)
 plan=pin(B/c["plan_rel"],tup(c["plan"]));renderer=pin(V/"r7_broad_foot_optical_renderer.py",tup(RENDER));proj=pin(V/c["projection_name"],tup(c["projection"]));projection=json.loads(proj.read_bytes());prior=pin(R/"ginkgo-Actual-R7-Broad-Rooted-Foot-Same-Lens-Projection-Plan.json",projection["prior_exact_original_projection"]);prior_failed=pin(V/projection["prior_exact_actual_failed_crop"],projection["prior_exact_failure_receipt"]);prior_doc=json.loads(prior.read_bytes());need(all(projection[k]["actual_source_pixel_min"]==prior_doc[k]["actual_source_pixel_min"] and projection[k]["actual_source_pixel_max"]==prior_doc[k]["actual_source_pixel_max"] for k in ("before_R6_saved_source","new_R7_saved_source")) and projection["new_crop_rays"]<projection["prior_failed_crop_rays"]*.65,"actual new narrower same-lens source cut, not same-scope retry");base=pin(B/c["old_source_manifest_rel"],tup(c["old_source_manifest"]));src=json.loads(base.read_bytes());cfg=json.loads(plan.read_bytes())["species"][k];shot=cfg["shots"]["adult-root-front"]
 need(cfg["native_name"]==src["expected_native"] and shot["frame"]==506 and shot["resolution"]==[768,512],"same exact existing original f506 native camera plan")
 prevpng=pin(B/c["previous_png_rel"],tup(c["prevpng"]));prevrec=pin(B/c["previous_receipt_rel"],tup(c["prevw"]));previous=json.loads(prevrec.read_bytes())
 need(previous["schema"]==c["previous_schema"] and previous["source_sha256"]==c["previous_image_master"] and previous["source_unchanged"] is True and previous["shot"]==c["previous_shot"] and previous["frame"]==506 and [previous["width"],previous["height"]]==c["previous_size"] and previous["plan_sha256"]==c["plan"][1]and previous["samples"]==16 and previous["denoiser"]=="OPENIMAGEDENOISE","actual prior art-rejected native reference pixels, not assumed R6 Sweetgum output")
 ns["W"],ns["H"]=c["previous_size"];pb=prevpng.read_bytes();ps,pi,pr,pm=ns["clean_png"](pb)
 need(previous["sanitized_png"]=={"file":prevpng.name,**rec(pb)}and ps==pb and not pm and pi==previous["original_idat_chunks_crc_sha256"]and pr==previous["same_filtered_scanline_sha256"]and previous["actual_native_guard"]["native_master_sha256"]==c["previous_image_master"],"exact guarded prior original sanitized pixels")
 sp=projection["new_R7_saved_source"];need(projection["actual_current_R6_master_sha256"]==p["master"]["sha256"] and projection["actual_current_R6_native_stock_readback_sha256"]==p["prior_readback"]["sha256"] and projection["actual_existing_native_camera"]==previous["camera"] and projection["actual_existing_native_optical_camera_receipt_sha256"]==c["prevw"][1] and projection["distinct_same_lens_crop_bottom_origin_exclusive"]==c["crop"] and projection["exact_full_native_reference_pixels"]==[768,512]and projection["actual_crop_output_pixels"]==c["size"] and len(sp["actual_visible_native_source_root_counts"])==7 and min(sp["actual_visible_native_source_root_counts"].values())>10 and min(sp["same_lens_crop_margins_pixels"])>=c["min_crop_margin"],"source-proven all seven actual root shoulders and crop margin in same native full ray lattice")
 A=B/c["author_dir"];Q=B/c["reopen_dir"];rn="R7-Broad-Rooted-Foot-Native-Guard-Receipt.json"
 master=pin(A/p["new_master_name"],tup(c["master"]));ar=pin(A/p["new_master_name"].replace(".blend",".author.json"),tup(c["ar"]));ag=pin(Path(str(A)+"-state")/rn,tup(c["ag"]));rb=pin(Q/"Native-Lifecycle-Readback.json",tup(c["rb"]));rg=pin(Path(str(Q)+"-state")/rn,tup(c["rg"]));na,ga,rd,gr=map(lambda z:json.loads(z.read_bytes()),(ar,ag,rb,rg))
 for j,mode in ((ga,"author"),(gr,"reopen")):
  need(j["schema"]=="anuxeve.rare-tree.r7-broad-rooted-foot-native-slot.v1" and j["mode"]==mode and j["species"]==k and j["edition"]==p["edition"]and j["result"]=="success" and j["input_bytes_unchanged"] is True and j["source_manifest_sha256"]==MANIFEST[1] and j["prior_native_sha256"]==p["master"]["sha256"]and j["prior_native_readback_sha256"]==p["prior_readback"]["sha256"] and j["native_binary_sha256"]==STOCK and j["guards"]["no_new_privileges"] is True and j["guards"]["socket_eperm_proofs"]==3 and len(j["guards"]["cpus"])==2 and j["peak_sampled_descendant_rss_kib"]<2368*1024,"actual exact R7 author/stock original native chain and guards")
 need(ga["outputs"][master.name]==info(master)and ga["outputs"][ar.name]==info(ar)and gr["outputs"][rb.name]==info(rb) and na["new_master"]=={"name":master.name,**info(master)}and rd["master_sha256"]==c["master"][1]and rd["source_unchanged"] is True and rd["author_receipt_sha256"]==c["ar"][1],"actual exact original current R7 editable/stock chain")
 # Prior current R6 geometry is authenticated in the R7 native guard
 # receipts. Bind exact source proof and all native stored new key bytes.
 fields={"geometry_proof_sha256":"geometry_proof","chart_proof_sha256":"chart_proof","turf_proof_sha256":"turf_proof"}
 need(all(na[n]==m["files"][p[v]]["sha256"]for n,v in fields.items()),"exact geometry/chart/real turf source proof")
 geom=json.loads((R/p["geometry_proof"]).read_bytes());rows=geom["actual_all_age_rows"];keys=[q["candidate_sha256"]for q in rows if q["kind"]=="saved_key"];need(len(rows)==39 and len(keys)==20 and not geom["failures"] and projection["actual_new_source_adult_key_sha256"]==keys[-1] and [q["sha256"]for q in na["actual_new_native_keys"]]==keys and all(na[n]==rd[n]for n in ("actual_new_native_keys","actual_native_bark_fields","actual_native_curvilinear_chart","actual_native_grass","original_exact_scene_state")) and [q["frame"]for q in rd["frames"]]==[1,82,233,382,447,506,552,p["peak"],585,615,640],"actual all original same body new key/stock and biological date proof")
 w=rd["anatomy_in_editable"];need(w["native_connected_components"]==1 and w["native_boundary_edges"]==0 and w["native_welded_parent_sockets"]==cfg["native_welded_sockets"] and w["native_surface_vertices"]==cfg["native_surface_vertices"] and w["native_surface_faces"]==cfg["native_surface_faces"]and w["native_closed_edges"]==cfg["native_closed_edges"]and len(w["native_root_burial_f506"])==len(w["native_root_burial_f615"])==7,"actual independently verified same original welded closed root/wood body")
 need(all(out not in f.parents and state not in f.parents for f in pins),"all immutable inputs outside fresh image/state")
 for f,q in pins.items():checked(f,q)
 raw=state/"original-native-pngs";raw.mkdir(mode=0o700)
 cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","-t","2",str(master),"--python-exit-code","17","--python",str(renderer),"--","--species",k,"--shot","adult-root-front-cropped","--plan",str(plan),"--master-sha",c["master"][1],"--master-bytes",str(c["master"][0]),"--author-native-receipt",str(ar),"--author-native-receipt-sha",c["ar"][1],"--native-readback",str(rb),"--native-readback-sha",c["rb"][1],"--previous-witness",str(prevrec),"--previous-witness-sha",c["prevw"][1],"--raw",str(raw)]
 failure=None
 try:lg,wall,rss=ns["run"](cmd,"proof",state)
 except BaseException as exc:failure=exc
 for f,q in pins.items():checked(f,q)
 ns["runtime"]()
 if failure is not None:raise failure
 name=f"Cambial-{k}-adult-root-front-cropped-f0506.png";path=raw/name;wpath=raw/"Native-Cambial-Review-Witness.json";need(path.is_file()and not path.is_symlink()and wpath.is_file()and not wpath.is_symlink()and {q.name for q in raw.iterdir()}=={name,wpath.name}and wpath.stat().st_size<64*1024,"exact single native PNG and witness")
 d=json.loads(wpath.read_bytes());W,H=c["size"]
 need(d["schema"]=="anuxeve.rare-tree.r7-broad-foot-matched-root-lens-native-optics.v1"and d["species"]==k and d["edition"]==p["edition"]and d["shot"]=="adult-root-front-cropped"and d["frame"]==506 and d["view"]=="root"and d["source_sha256"]==c["master"][1]and d["source_unchanged"]is True and d["plan_sha256"]==c["plan"][1]and all(d[n]==na[n]for n in fields)and d["native_author_receipt_sha256"]==c["ar"][1]and d["native_readback_sha256"]==c["rb"][1]and d["previous_native_png_sha256"]==c["prevpng"][1]and d["previous_native_witness_sha256"]==c["prevw"][1]and (d["width"],d["height"],d["samples"],d["denoiser"])==(W,H,16,"OPENIMAGEDENOISE")and len(d["root_axes"])==7 and min(d["root_axes"].values())>10 and d["camera"]==previous["camera"]and d["growth_age"]==previous["growth_age"]and d["season_clock"]==previous["season_clock"],"actual one matched f506 root lens, original clocks, unchanged exact native source")
 crop=d["crop"];need(crop["full_reference_resolution"]==[768,512]and crop["pixel_bounds_bottom_origin_exclusive"]==c["crop"]and crop["output_resolution"]==[W,H]and min(crop["actual_projected_margins_pixels"])>=c["min_crop_margin"]and d["projection"]["inside_fraction"]==1.,"actual integer full raster crop/all original visible root shoulders")
 b=path.read_bytes();need(d["raw_png"]=={"file":name,**rec(b)}and lg.shots==[{"frame":506,"file":name,"sha256":dig(b)}],"actual unique native sample")
 ns["W"],ns["H"]=W,H;clean,idat,scan,removed=ns["clean_png"](b);same,i2,s2,rm=ns["clean_png"](clean);need(same==clean and idat==i2 and scan==s2 and not rm,"same native PNG filtered pixels and removed only secret metadata chunks")
 with (out/name).open("xb")as f:f.write(clean)
 need((out/name).read_bytes()==clean,"actual sanitized image readback")
 d["sanitized_png"]={"file":name,**rec(clean)};d["original_idat_chunks_crc_sha256"]=idat;d["same_filtered_scanline_sha256"]=scan;d["removed_chunks"]=removed
 d["actual_native_guard"]={"schema":"anuxeve.rare-tree.r7-broad-rooted-foot-matched-optical-slot.v1","native_binary_sha256":NATIVE,"source_manifest_sha256":MANIFEST[1],"native_master_sha256":c["master"][1],"native_author_guard_sha256":c["ag"][1],"native_author_receipt_sha256":c["ar"][1],"native_reopen_guard_sha256":c["rg"][1],"native_readback_sha256":c["rb"][1],"review_renderer_sha256":RENDER[1],"private_witness_sha256":sha(wpath),"guards":lg.guard,"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss}
 z=out/"Native-Cambial-Review-Receipt.json"
 with z.open("x")as f:json.dump(d,f,sort_keys=True,indent=2);f.write("\n")
 need(sha(master)==c["master"][1]and {q.name for q in out.iterdir()}=={name,z.name},"only one actual clean native PNG and readable witness; original master exact")
 print(json.dumps({"shot":d["shot"],"frame":506,"image":rec(clean),"receipt_sha256":sha(z),"wall_seconds":wall,"peak_sampled_descendant_rss_kib":rss},sort_keys=True),flush=True)
if __name__=="__main__":main()
