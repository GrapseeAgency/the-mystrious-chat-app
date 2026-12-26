#!/usr/bin/env python3
"""True actual R6 original basal trunk and root-collar physical broadening.
Same 20 key names/clocks, original closed mesh, exact original all organ
host IDs, actual parent material graph and soil/grass, only earlier true
root contact fade and dependent physical bark coordinates updated.
No native render, old file overwrite or transfer."""
from __future__ import annotations
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="07 | Broad rooted cambial foot and living shoulders"
PRIOR="06 | Living rounded root crests and fine fissures"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def data(p,w):need(info(p)==w,"exact original actual source "+p.name);return json.loads(p.read_bytes())
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard","cache","old-source-proof"):ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;m=json.loads((P/"source-manifest.json").read_bytes());p=m["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2) and np.__version__=="2.2.4" and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24)and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"exact stock native runtime and old source distinct from fresh outputs")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in m["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 from grounded_root_relief import source_arrays
 from asymmetric_bark_fields import local_fields
 from r7_rooted_trunk_foot_buttress import reshape
 from r5_existing_turf_contact_source import inputs,witness,apply_records
 prior=data(a.prior_author,p["prior_author"]);g0=data(a.prior_guard,p["prior_guard"]);rb=data(a.prior_readback,p["prior_readback"]);g1=data(a.prior_reopen_guard,p["prior_reopen_guard"])
 need(g0["result"]==g1["result"]=="success"and g0["mode"]=="author"and g1["mode"]=="reopen"and g0["outputs"][a.prior_author.name]==p["prior_author"]and g1["outputs"][a.prior_readback.name]==p["prior_readback"]and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"]and g0["outputs"][p["master_name"]]==p["master"]and prior["new_master"]=={"name":p["master_name"],**p["master"]},"actual independently reopened R6 rooted source")
 nt0=bpy.data.texts[PRIOR].as_string();need(all(prior[q]==v for q,v in json.loads(nt0).items()),"older actual native source note retained")
 geom=data(P/p["geometry_proof"],m["files"][p["geometry_proof"]]);chart=data(P/p["chart_proof"],m["files"][p["chart_proof"]]);turf=data(P/p["turf_proof"],m["files"][p["turf_proof"]]);saved=[q for q in geom["actual_all_age_rows"]if q["kind"]=="saved_key"];ages=[q["age"]for q in saved];need(not geom["failures"]and len(geom["actual_all_age_rows"])==39 and len(saved)==20 and chart["actual_root_geometry_proof_sha256"]==turf["actual_new_broad_root_geometry_sha256"]==m["files"][p["geometry_proof"]]["sha256"],"actual 39 exact original source geometry and dependent physical chart/turf proof")
 oldstage=B/p["old_species_stage"];_,meta,dense,off,flat,roles,hosts=base.source_inputs(k,oldstage,a.cache,a.old_source_proof,p["old_source_proof_sha"])
 roots,rids,trunk,_=source_arrays(meta,dense,off,flat);wood=s.objects[base.TREE];nv=len(wood.data.vertices);keys=wood.data.shape_keys.key_blocks
 need(len(keys)==20 and nv==p["wood_vertices"],"same actual native connected living tree topology and source keys")
 base.verify_topology(wood.data,off,flat,roles)
 oldmeadow=s.objects[garden.OBJ];spec=runpy.run_path(str(oldstage/"botanical_presets.py"))["SPEC"][k]
 R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study"
 rows,ends4,fine=inputs(k,spec,G,R4)
 z5=json.loads((R5/f"{k}-r5-actual-existing-turf-contact-proof.json").read_bytes());z6=json.loads((R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json").read_bytes());ends5=apply_records(rows,ends4,z5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,z6["updated_earlier_root_contact_only_records"]);fade0,w0=witness(spec,rows,ends6);ends7=apply_records(rows,ends6,turf["actual_earlier_original_blade_contact_rows"]);fade7,w7=witness(spec,rows,ends7)
 need(w0==turf["actual_old_native_grass_witness"]==z6["actual_future_native_mesh_witness"]and w7==turf["actual_new_native_grass_witness"]and digest(ends7)==turf["actual_new_contact_end_sha256"]and all(w7[q]==v for q,v in w0.items()if q!="fade_sha256")and np.all(fade7<=fade0),"actual same old turf and earlier physical root contact only")
 init=s.frame_current;s.frame_set(init);bpy.context.view_layer.update()
 def state():
  return {"protected_scene":r4.protected(s,wood,base,garden),"actual_original_bark_graphs":garden.actual_bark_graphs(wood),"old_meadow_fixed":r4.grass_fixed_actor(oldmeadow,base,garden),"prior_note_sha256":hashlib.sha256(nt0.encode()).hexdigest(),"original_topology":[digest(q)for q in base.topology(wood.data)]}
 before=state();need(before["protected_scene"]==rb["protected_scene_sha256"] and before["actual_original_bark_graphs"]==rb["bark_graphs"],"actual old whole scene, original all material graphs retained")
 if a.mode=="author":
  need(src.name==p["master_name"]and s.name==p["stored_scene_name"]and a.master_sha==p["master"]["sha256"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"one distinct exact current R6 actual broad foot author")
  need(garden.bark_fields(wood)==rb["bark_fields"]==chart["actual_old_native_fields"]and r4.actual_chart(wood,garden,grain)==rb["curvilinear_chart"] and garden.meadow_witness(oldmeadow)==rb["actual_grass"]and np.array_equal(garden.get_attr(oldmeadow.data,garden.END,"FLOAT"),fade0),"actual exact old R6 dependent material field and old meadow")
  arr=[garden.get_attr(wood.data,n,t)for n,t in ((base.P,"FLOAT_VECTOR"),(base.D,"FLOAT_VECTOR"),(base.A,"FLOAT"))]
  keyout=[];oldadult=None;newadult=None
  for i,age in enumerate(ages):
   q=base.key_coords(keys[i],nv);w=saved[i];need(digest(q)==w["old_sha256"]==rb["native_key_positions"][i]["sha256"],"actual old exact native source key")
   z,rec=reshape(q,roots,trunk,hosts,age,k);need(digest(z)==w["candidate_sha256"]and len(np.flatnonzero(np.any(q!=z,axis=1)))==w["actual_changed_original_vertices"]and np.array_equal(q[hosts],z[hosts]),"actual broad cambial foot and old stable organ hosts")
   if w["actual_changed_original_vertices"]:keys[i].data.foreach_set("co",z.reshape(-1))
   need(np.array_equal(base.key_coords(keys[i],nv),z),"actual saved native source key values");keyout.append({"index":i,"age":age,"sha256":digest(z),"actual_changed_original_vertices":w["actual_changed_original_vertices"]})
   if i==19:oldadult=q;newadult=z
  ff,fw=local_fields(meta,dense,oldadult,newadult,*arr);need(fw==chart["actual_local_bark_update"] and all(garden.bits(v)==chart["actual_new_native_fields"][n]for n,v in zip(("rest","flow","birth"),ff)),"actual new local physical wood flow/rest and same original birth")
  for (n,t),v in zip(((base.P,"FLOAT_VECTOR"),(base.D,"FLOAT_VECTOR"),(base.A,"FLOAT")),ff):
   x=wood.data.attributes[n];x.data.foreach_set("vector"if t=="FLOAT_VECTOR"else"value",v.reshape(-1))
  field,fw0=grain.fields(meta,dense,off,flat,roles,newadult);need(fw0==chart["actual_new_chart"],"actual new physical arc and radial chart")
  for n,v in ((grain.RAD,field[0]),(grain.AX,field[1])):wood.data.attributes[n].data.foreach_set("vector"if v.ndim==2 else"value",v.reshape(-1))
  oldmeadow.data.attributes[garden.END].data.foreach_set("value",fade7)
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update()
  new_grass=garden.meadow_witness(oldmeadow)
  need(state()==before and garden.bark_fields(wood)==chart["actual_new_native_fields"]and r4.actual_chart(wood,garden,grain)=={q:chart["actual_new_chart"][q]for q in ("radial","axial")}and all(new_grass[q]==v for q,v in w7.items()if q in new_grass),"actual untouched old tree material graphs and rooted grass physical source")
  d={"schema":"anuxeve.rare-tree.r7-broad-rooted-foot-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"original_exact_scene_state":before,"actual_new_native_keys":keyout,"actual_native_bark_fields":garden.bark_fields(wood),"actual_native_curvilinear_chart":r4.actual_chart(wood,garden,grain),"actual_native_grass":new_grass,"geometry_proof_sha256":m["files"][p["geometry_proof"]]["sha256"],"chart_proof_sha256":m["files"][p["chart_proof"]]["sha256"],"turf_proof_sha256":m["files"][p["turf_proof"]]["sha256"],"scope":"Actual original R6 real broad root foot shape keys and dependent true native material fields, original topology/old material graphs and all earlier source exact, no optical acceptance."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dest=a.out/p["new_master_name"];need(not dest.exists(),"fresh distinct native scene");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"older original native source immutable")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("R7_FOOT_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"exact separate new physical root foot independent reopen")
  ar=json.loads(a.author.read_bytes());note=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in note.items())and ar["new_master"]=={"name":src.name,**info(src)}and before==ar["original_exact_scene_state"],"actual separate new native note and unchanged prior scene")
  need([digest(base.key_coords(q,nv))for q in keys]==[q["candidate_sha256"]for q in saved]==[q["sha256"]for q in ar["actual_new_native_keys"]]and garden.bark_fields(wood)==ar["actual_native_bark_fields"]==chart["actual_new_native_fields"]and r4.actual_chart(wood,garden,grain)==ar["actual_native_curvilinear_chart"]=={q:chart["actual_new_chart"][q]for q in ("radial","axial")}and garden.meadow_witness(oldmeadow)==ar["actual_native_grass"],"actual independent original same key bank, physical new chart and rooted grass")
  stock=runpy.run_path(str(B/p["stock_script"]),run_name="exact_native_stock")["check"];frames,anatomy=stock(s,k,nv);prev={q["frame"]:q for q in rb["frames"]};need([q["frame"]for q in frames]==list(prev)and all(all(q[x]==prev[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m"))for q in frames),"actual same 11 original native evaluated lifespan ages and original organs")
  probes=r4.evaluated_grass(s,base,garden,oldmeadow);s.frame_set(init);bpy.context.view_layer.update();need(state()==before and sha(src)==a.master_sha,"actual read-only independent native source, original all earlier root/crown")
  save(a.out/"Native-Lifecycle-Readback.json",{"schema":"anuxeve.rare-tree.r7-broad-rooted-foot-native-reopen.v1","species":k,"edition":p["edition"],"source_unchanged":True,"master_sha256":a.master_sha,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_new_native_keys":ar["actual_new_native_keys"],"actual_native_bark_fields":ar["actual_native_bark_fields"],"actual_native_curvilinear_chart":ar["actual_native_curvilinear_chart"],"actual_native_grass":ar["actual_native_grass"],"actual_grass_contact_motion":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independently reopened broader rooted cambial wood, same source topology/organ clocks and soil/grass. Art not accepted until same-lens review."})
  print("R7_FOOT_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
