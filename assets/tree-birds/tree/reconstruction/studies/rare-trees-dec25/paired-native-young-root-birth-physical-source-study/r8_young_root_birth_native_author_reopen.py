#!/usr/bin/env python3
"""Exact actual Ginkgo R7 broader rooted foot plus source-proven physical
early root birth. All original topology, adult root/crown, living organ
addresses, current physical bark chart, soil/grass and clock retained.
One root-coordinated guarded author or independent native stock, no render.
"""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="08 | Roots before the crown, physical young emergence"
PRIOR="07 | Broad rooted cambial foot and living shoulders"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def data(p,w):need(info(p)==w,"exact immutable original input "+p.name);return json.loads(p.read_bytes())
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo",),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard","cache","old-source-proof"):ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;m=json.loads((P/"source-manifest.json").read_bytes());p=m["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2)and np.__version__=="2.2.4"and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24)and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"exact current original native runtime and fresh separate output")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in m["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 from grounded_root_relief import source_arrays
 from ginkgo_young_root_birth_physical_geometry_v2 import reshape
 from r5_existing_turf_contact_source import inputs,witness,apply_records
 pa=data(a.prior_author,p["prior_author"]);g0=data(a.prior_guard,p["prior_guard"]);rb=data(a.prior_readback,p["prior_readback"]);g1=data(a.prior_reopen_guard,p["prior_reopen_guard"])
 need(g0["result"]==g1["result"]=="success"and g0["mode"]=="author"and g1["mode"]=="reopen"and g0["outputs"][a.prior_author.name]==p["prior_author"]and g1["outputs"][a.prior_readback.name]==p["prior_readback"]and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"]and pa["new_master"]=={"name":p["master_name"],**p["master"]},"actual original R7 broader rooted foot author and independent native stock")
 oldnote=bpy.data.texts[PRIOR].as_string();need(all(pa[q]==v for q,v in json.loads(oldnote).items()),"actual exact existing broader original root foot note retained")
 geom=data(P/p["geometry_proof"],m["files"][p["geometry_proof"]]);stock_proof=data(P/p["stock_key_proof"],m["files"][p["stock_key_proof"]]);reference=data(P/p["reference"],m["files"][p["reference"]]);turf=data(P/p["turf_proof"],m["files"][p["turf_proof"]]);turf_stock=data(P/p["turf_stock_proof"],m["files"][p["turf_stock_proof"]])
 saved=[q for q in geom["actual_full_39_source_rows"]if q["kind"]=="saved"];need(len(geom["actual_full_39_source_rows"])==39 and len(saved)==20 and not geom["failures"]and stock_proof["actual_native_source_full_age_strict_proof_sha256"]==m["files"][p["geometry_proof"]]["sha256"]and stock_proof["actual_exact_original_reference_sha256"]==m["files"][p["reference"]]["sha256"]and turf["actual_new_young_root_geometry_proof_sha256"]==m["files"][p["geometry_proof"]]["sha256"]and turf_stock["actual_new_young_root_turf_proof_sha256"]==m["files"][p["turf_proof"]]["sha256"],"actual exact original early root physical source, stock reference and grounded existing turf")
 refs=reference["original_exact_native_root_direction_reference"];need(len(refs)==7,"actual seven original source adult reference root directions")
 oldstage=B/p["old_species_stage"];_,meta,dense,off,flat,roles,hosts=base.source_inputs(k,oldstage,a.cache,a.old_source_proof,p["old_source_proof_sha"]);spec=runpy.run_path(str(oldstage/"botanical_presets.py"))["SPEC"][k];roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 wood=s.objects[base.TREE];nv=len(wood.data.vertices);keys=wood.data.shape_keys.key_blocks;need(nv==p["wood_vertices"]and len(keys)==20,"actual unchanged original original welded root and wood addresses");base.verify_topology(wood.data,off,flat,roles);meadow=s.objects[garden.OBJ]
 R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study";R7=B/"paired-native-r7-grounded-trunk-flare-source-study";rows,ends4,fine=inputs(k,spec,G,R4)
 z5=json.loads((R5/f"{k}-r5-actual-existing-turf-contact-proof.json").read_bytes());z6=json.loads((R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json").read_bytes());z7=json.loads((R7/f"{k}-Actual-R7-Broad-Rooted-Foot-Existing-Turf-Contact-Proof.json").read_bytes())
 ends5=apply_records(rows,ends4,z5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,z6["updated_earlier_root_contact_only_records"]);ends7=apply_records(rows,ends6,z7["actual_earlier_original_blade_contact_rows"]);fade7,w7=witness(spec,rows,ends7);ends8=apply_records(rows,ends7,turf["actual_new_earlier_original_blade_contact_rows"]);fade8,w8=witness(spec,rows,ends8)
 need(w7==turf["actual_old_R7_native_meadow_source_witness"]and w8==turf["actual_new_native_meadow_source_witness"]==turf_stock["actual_new_native_meadow_source_witness"]and digest(ends8)==turf["actual_new_contact_end_sha256"] and all(w8[q]==v for q,v in w7.items()if q!="fade_sha256")and np.all(fade8<=fade7),"actual all original old rooted turf geometry and source rows preserved, only genuinely earlier physical root contact fade possible")
 init=s.frame_current;s.frame_set(init);bpy.context.view_layer.update()
 def state():return {"protected_scene":r4.protected(s,wood,base,garden),"actual_original_bark_graphs":garden.actual_bark_graphs(wood),"old_meadow_fixed":r4.grass_fixed_actor(meadow,base,garden),"prior_note_sha256":hashlib.sha256(oldnote.encode()).hexdigest(),"original_topology":[digest(q)for q in base.topology(wood.data)]}
 before=state();need(before["protected_scene"]==rb["original_exact_scene_state"]["protected_scene"] and before["actual_original_bark_graphs"]==rb["original_exact_scene_state"]["actual_original_bark_graphs"] and before["original_topology"]==rb["original_exact_scene_state"]["original_topology"] and garden.bark_fields(wood)==rb["actual_native_bark_fields"]and r4.actual_chart(wood,garden,grain)==rb["actual_native_curvilinear_chart"],"exact prior R7 native material chart, topology, full protected source")
 if a.mode=="author":
  need(src.name==p["master_name"]and a.master_sha==p["master"]["sha256"]and s.name==p["stored_scene_name"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"one exact distinct current R7 young root source author")
  need(garden.meadow_witness(meadow)==rb["actual_native_grass"]and np.array_equal(garden.get_attr(meadow.data,garden.END,"FLOAT"),fade7),"actual prior original old native rooted grass exact")
  keyout=[]
  for i,z in enumerate(saved):
   q=base.key_coords(keys[i],nv);need(digest(q)==z["actual_old_R7_key_sha256"]==rb["actual_new_native_keys"][i]["sha256"],"actual same exact R7 native original age key")
   x,detail=reshape(q,refs,roots,trunk,hosts,z["age"]);ch=np.flatnonzero(np.any(q!=x,axis=1));need(digest(x)==z["actual_new_native_candidate_key_sha256"]==stock_proof["actual_20_original_stock_replay_rows"][i]["actual_stock_candidate_sha256"]and len(ch)==z["actual_changed_original_root_vertices"]and np.all(np.isin(ch,rids))and not np.any(np.isin(ch,hosts)),"actual proven native original root body correction, no crown or stable organs")
   if len(ch):keys[i].data.foreach_set("co",x.reshape(-1))
   need(np.array_equal(base.key_coords(keys[i],nv),x),"actual newly authored exact source key bytes")
   keyout.append({"index":i,"age":z["age"],"sha256":digest(x),"actual_changed_original_vertices":len(ch)})
  if not np.array_equal(fade8,fade7):meadow.data.attributes[garden.END].data.foreach_set("value",fade8)
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();gnew=garden.meadow_witness(meadow)
  need(state()==before and garden.bark_fields(wood)==rb["actual_native_bark_fields"]and r4.actual_chart(wood,garden,grain)==rb["actual_native_curvilinear_chart"]and all(gnew[q]==v for q,v in w8.items()if q in gnew),"actual adult R7 broader roots and original chart/source all exact, earlier ground clear changes only")
  d={"schema":"anuxeve.rare-tree.r8-ginkgo-physical-young-root-birth-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"original_exact_scene_state":before,"actual_new_native_keys":keyout,"actual_native_bark_fields":garden.bark_fields(wood),"actual_native_curvilinear_chart":r4.actual_chart(wood,garden,grain),"actual_native_grass":gnew,"actual_full_age_geometry_proof_sha256":m["files"][p["geometry_proof"]]["sha256"],"actual_stock_reference_proof_sha256":m["files"][p["stock_key_proof"]]["sha256"],"actual_turf_source_proof_sha256":m["files"][p["turf_proof"]]["sha256"],"scope":"Actual same Ginkgo native original young root body advance/collar, exact current mature R7 broad root foot and material chart, original biology/organ IDs and whole tree prior source. Native close optic required."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dest=a.out/p["new_master_name"];need(not dest.exists(),"fresh additive actual native source");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"old native parent preserved")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("YOUNG_ROOT_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"actual independent exact new native R8 young roots")
  ar=json.loads(a.author.read_bytes());note=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in note.items())and ar["new_master"]=={"name":src.name,**info(src)}and before==ar["original_exact_scene_state"],"actual independently reopened source and original native scene")
  need([digest(base.key_coords(q,nv))for q in keys]==[z["actual_new_native_candidate_key_sha256"]for z in saved]==[q["sha256"]for q in ar["actual_new_native_keys"]]and garden.bark_fields(wood)==ar["actual_native_bark_fields"]==rb["actual_native_bark_fields"]and r4.actual_chart(wood,garden,grain)==ar["actual_native_curvilinear_chart"]==rb["actual_native_curvilinear_chart"]and garden.meadow_witness(meadow)==ar["actual_native_grass"],"actual independent exact 20 original young/root source, unchanged adult physical chart and grounded previous meadow")
  stock=runpy.run_path(str(B/p["stock_script"]),run_name="exact_native_stock")["check"];frames,anatomy=stock(s,k,nv);prev={q["frame"]:q for q in rb["frames"]};need([q["frame"]for q in frames]==list(prev)and all(all(q[x]==prev[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m"))for q in frames),"actual same original 11 whole native life and biological organ source dates")
  probes=r4.evaluated_grass(s,base,garden,meadow);s.frame_set(init);bpy.context.view_layer.update();need(state()==before and sha(src)==a.master_sha,"actual independent read-only native tree and protected original source")
  save(a.out/"Native-Lifecycle-Readback.json",{"schema":"anuxeve.rare-tree.r8-ginkgo-physical-young-root-birth-native-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_new_native_keys":ar["actual_new_native_keys"],"actual_native_bark_fields":ar["actual_native_bark_fields"],"actual_native_curvilinear_chart":ar["actual_native_curvilinear_chart"],"actual_native_grass":ar["actual_native_grass"],"actual_grass_contact_motion":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independently reopened exact physically corrected original root growth and unchanged mature R7 source. New young root optics still required."})
  print("YOUNG_ROOT_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
