#!/usr/bin/env python3
"""Read-only recovery evidence for one actual Ginkgo r3 native render whose
post-render progress-print wrapper failed. It does not invent guard success,
launch Blender, write an image, transfer any binary or mutate prior files.
"""
import argparse,hashlib,json,re
from pathlib import Path
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def record(p):
 need(p.is_file() and not p.is_symlink(),"exact regular source input")
 return {"bytes":p.stat().st_size,"sha256":sha(p)}
def pin(p,n,h):
 need(record(p)=={"bytes":n,"sha256":h},"exact observed file changed: "+p.name);return p
def read(p,n,h):return json.loads(pin(p,n,h).read_bytes())
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--root",type=Path,required=True);a=ap.parse_args();b=a.root.resolve(strict=True)
 stage=b/"paired-fine-root-garden-r3-optical-source";state=b/"ginkgo-v52r3-native-root-crop-f0506-first-state";raw=state/"original-native-pngs";out=b/"ginkgo-v52r3-native-root-crop-f0506-first"
 name="Cambial-ginkgo-adult-root-front-cropped-f0506.png";p=raw/name;w=raw/"Native-Cambial-Review-Witness.json"
 need({q.name for q in raw.iterdir()}=={name,w.name} and not list(out.iterdir()),"exact two private raw native artifacts; outer guarded publication output still empty")
 d=read(w,2716,"b857bdb3c12b81245bd594b417e7c529a63afc6f3814eca45d892a4c43fe61a5")
 png=pin(p,269244,"3758f2b82f0af81450eab07f2dca0335865a2a904a5385b7ebb240c738711eb3")
 l=pin(state/"native-bounded-private.log",17860,"4f0ad8e4c81cf4d5a218c123a290d839e23d95a3a0191564b6b0c4d9520409fa")
 renderer=pin(stage/"paired_root_r3_matched_native.py",11235,"7116ade9cdf7c15d35138958cad6d2d2f6955a212cd5ec5563934424aa1c6de9")
 guard=pin(stage/"paired_root_r3_matched_native_guard.py",12514,"520e331ab397bce761b79c65144a7f77efa9e726b4ef2cda7a78e7ce96e57a4b")
 plan=pin(stage/"ginkgo_cambial_close_review_plan_v51.json",15409,"f82a1f69406fba75f15ce83f3275755296903f7060d74a4e8263c9e0a63d09cd")
 ms=b/"autumn-gold-ginkgo-v52r3-garden-native-author-first";mn="Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3.blend";master=pin(ms/mn,64488917,"58a5302b56d16a2502281ccec23a930b5e3fdd624ffc2f3f45ae008c2a663201")
 ar=read(ms/mn.replace(".blend",".author.json"),8700,"9e391fada3f6bf9718afe76a05a6fdce759831400da0a0aa046d22085171c992")
 ag=read(b/"autumn-gold-ginkgo-v52r3-garden-native-author-first-state/Fine-Root-Garden-Native-Guard-Receipt.json",1551,"4efaf21cfb67313286ec8aeece993466bd902d129128107c8db8782312e6a9dc")
 rb=read(b/"autumn-gold-ginkgo-v52r3-garden-native-reopen-first/Native-Lifecycle-Readback.json",24603,"3ff5e10d6cbcb3f09de87cfa8a9eb1e3a399dc22b33b728a9104b7c9549a0c06")
 rg=read(b/"autumn-gold-ginkgo-v52r3-garden-native-reopen-first-state/Fine-Root-Garden-Native-Guard-Receipt.json",1355,"7902e2805a68eeebc6583a0c77a5851fbd77cf67920056ba6eb7d42cfc129da5")
 m=record(master);need(ar["new_master"]=={"name":mn,**m} and ag["mode"]=="author" and rg["mode"]=="reopen" and ag["result"]==rg["result"]=="success" and ag["outputs"][mn]==m and rb["source_unchanged"] is True and rb["master_sha256"]==m["sha256"] and rb["author_receipt_sha256"]==d["author_native_receipt_sha256"],"previous actual successful author and independent reopen unchanged")
 garden=b/"paired-fine-root-garden-r3-source-study";g=read(garden/"source-manifest.json",7297,"ebb872f8338d42bf8556d08e63968b38d136fe6859ea8059939fe3c017721e8e")
 for n in ("Ginkgo-Fine-Root-All-Age-Source-Proof.json","Ginkgo-Root-Garden-Tuft-Source-Proof.json"):
  q=g["files"][n];pin(garden/n,q["bytes"],q["sha256"])
 need(d["root_source_proof_sha256"]==ar["root_source_proof_sha256"]==rb["root_source_proof_sha256"]==g["files"]["Ginkgo-Fine-Root-All-Age-Source-Proof.json"]["sha256"] and d["meadow_source_proof_sha256"]==ar["meadow_source_proof_sha256"]==rb["meadow_source_proof_sha256"]==g["files"]["Ginkgo-Root-Garden-Tuft-Source-Proof.json"]["sha256"],"actual current physical roots/loam/grass source proof")
 prev=b/"ginkgo-v52r2-native-root-crop-f0506-lineage-corrected";previous=read(prev/"Native-Cambial-Review-Receipt.json",6044,"bcd694c0d68b0351173d5aab990c73bc5f26656e6045b441dd73144c70830bef")
 pp=pin(prev/name,275252,"482d84f64a1f74bfa149e8cba41559d956acc4a43940a8c8e018ca052fefdcaf");cfg=json.loads(plan.read_bytes())["species"]["ginkgo"];shot=cfg["shots"]["adult-root-front"]
 k=[q for q in rb["frames"] if q["frame"]==506][0]
 need(d["schema"]=="anuxeve.rare-tree.fine-root-garden-r3-matched-native-optics.v1" and d["species"]=="ginkgo" and d["edition"]=="native-v5.2r3-garden" and d["frame"]==506 and d["growth_age"]==k["growth_age"] and d["season_clock"]==k["season_clock"] and d["source_sha256"]==m["sha256"] and d["source_unchanged"] is True and d["plan_sha256"]==sha(plan) and d["native_readback_sha256"]==rg["outputs"]["Native-Lifecycle-Readback.json"]["sha256"] and d["previous_matched_native_png_sha256"]==sha(pp) and d["previous_matched_native_receipt_sha256"]==sha(prev/"Native-Cambial-Review-Receipt.json"),"exact native evaluated date, source and prior genuine matched lens")
 need(d["camera"]==previous["camera"] and d["camera"]["lens_mm"]==shot["lens_mm"] and d["camera"]["sensor_height_mm"]==24. and (d["width"],d["height"],d["samples"],d["denoiser"])==(522,416,16,"OPENIMAGEDENOISE") and d["crop"]["full_reference_resolution"]==[768,512] and d["crop"]["pixel_bounds_bottom_origin_exclusive"]==[96,32,618,448] and d["crop"]["output_resolution"]==[522,416] and d["projection"]["inside_fraction"]==1. and min(d["crop"]["actual_projected_margins_pixels"])>=16. and len(d["root_axes"])==7 and min(d["root_axes"].values())>10,"actual same lens/raster/crop and existing seven original rooted source shoulders")
 need(d["raw_png"]=={"file":name,**record(png)},"actual saved native PNG exact bytes match prior completed native witness")
 s=l.read_text();lines=s.splitlines();source=renderer.read_text().splitlines()
 gs=[x.split(" ",1)[1] for x in lines if x.startswith("RARE_GUARD_EXEC ")]
 need(len(gs)==1,"one actual native isolated exec preamble");pre=json.loads(gs[0])
 need(pre=={"cpus":[0,1],"mode":"proof","address_space_bytes":6442450944,"per_file_bytes":4000000,"network_seccomp_deny_rules":21,"socket_eperm_proofs":3,"no_new_privileges":True},"actual guarded runtime preamble")
 need(sum("Fra:506" in z and "Sample 16/16" in z for z in lines)==1 and sum("Fra:506" in z and "| Finished" in z for z in lines)==1 and sum(z.startswith("Saved: '") and z.endswith("/"+name+"'") for z in lines)==1 and len([z for z in lines if z.startswith("RARE_NATIVE_FILM_SAMPLE ")])==0 and any("Time: 01:08.04 (Saving: 00:00.46)" in z for z in lines),"actual complete native image, one save and no valid final wrapper progress declaration")
 need('as f:json.dump(data,f' in source[79] and '"frame":f' in source[80] and "line 81, in main" in s and "TypeError: Object of type TextIOWrapper is not JSON serializable" in s and "Error: script failed" in s,"actual precise post-save wrapper-failure cause")
 helper=pin(b/"pair-v3-native-film-stage/rare_v3_film_guard.py",25153,"ac7442c6c2bf32f0c1d5740eca2581da638942125d8854afd74686e8c24d2643")
 ns={"__file__":str(helper),"__name__":"existing_png_proof_only"};exec(compile(helper.read_bytes(),helper.name,"exec"),ns);ns["W"]=522;ns["H"]=416
 clean,idat,scan,removed=ns["clean_png"](png.read_bytes());again,i2,s2,rm=ns["clean_png"](clean)
 need(clean==again and idat==i2 and scan==s2 and not rm,"actual PNG CRC, exact retained IDAT and filtered scanlines, repeat privacy cleanup")
 result={"schema":"anuxeve.rare-tree.ginkgo-r3-rendered-image-postsave-wrapper-failure-readonly-recovery.v1","status":"Native render and private file/witness observed; outer wrapper failed after save. Not a completed native guard receipt. No optical acceptance.","native_master":m,"source_unchanged_at_independent_readback":True,"failed_renderer_sha256":sha(renderer),"failed_guard_sha256":sha(guard),"bounded_private_log_sha256":sha(l),"private_render_witness":record(w),"source_guard_exec_preamble":pre,"native_samples_completed":16,"native_render_and_save_reported_seconds":68.04,"full_guard_wall_seconds":None,"full_guard_peak_sampled_descendant_rss_kib":None,"process_exit":"failure after saved PNG and complete JSON witness; progress logger shadowed numeric frame f with TextIOWrapper","actual_png":record(png),"actual_prior_same_lens_png":record(pp),"actual_same_camera":d["camera"],"actual_date":506,"actual_crop":d["crop"],"actual_root_axes":d["root_axes"],"actual_projection":d["projection"],"privacy_safe_in_memory_candidate":{"bytes":len(clean),"sha256":hashlib.sha256(clean).hexdigest(),"original_idat_chunks_crc_sha256":idat,"same_filtered_scanline_sha256":scan,"removed_chunks":removed,"not_written_or_transferred":True},"scope":"Exact read-only checks on already saved native artifact, independently pinned master/author/reopen and previous real lens. Post-render wrapper process failed; no success receipt reconstructed, no new native process, no PNG written, no rendering retry."}
 print(json.dumps(result,sort_keys=True,indent=2))
if __name__=="__main__":main()
