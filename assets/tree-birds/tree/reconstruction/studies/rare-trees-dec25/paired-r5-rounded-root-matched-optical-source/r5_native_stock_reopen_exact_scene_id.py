#!/usr/bin/env python3
"""Separate native R5 author or independent stock reopen of the exact R4
rooted tree. Restore actual original round source root body along real buried
path, true existing finer interrupted physical bark, exact same fine meadow
with only earlier rooted contact. No renderer or launch by source worker.
"""
from __future__ import annotations
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="05 | Rounded original root bodies and living fissures"
PRIOR_NOTE="04 | Metric root crests, living bark and fine turf"
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw(p,h):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<600_000 and sha(p)==h,"exact approved source witness")
 return json.loads(p.read_bytes())
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","garden-stage","r4-stage","meadow-stage","optional-ground-stage","new-stage","cache","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"actual stock native runtime and original scene clocks")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=src.parent,"fresh distinct source and output directories")
 sys.path[:0]=[str(q.resolve()) for q in (a.new_stage,a.r4_stage,a.garden_stage,a.asymmetric_stage,a.grounded_stage,a.meadow_stage,a.optional_ground_stage,a.old_stage)]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 import r5_rounded_original_root_body as body
 import r5_species_interrupted_metric_bark as bark
 from r5_root_body_subset_loader import load_subset
 from r5_existing_turf_contact_source import native_fade
 from grounded_root_relief import source_arrays
 from asymmetric_bark_fields import local_fields
 m=json.loads((a.new_stage/"source-manifest.json").read_bytes());p=m["actual_parents"][k]
 def proof(n):return raw(a.new_stage/n,m["files"][n]["sha256"])
 rp=proof(p["geometry_proof"]);bp=proof(p["bark_proof"]);tp=proof(p["turf_proof"])
 priorar=raw(a.prior_author,p["author"]["sha256"]);priorag=raw(a.prior_author_guard,p["author_guard"]["sha256"]);rb=raw(a.prior_readback,p["reopen"]["sha256"]);rg=raw(a.prior_reopen_guard,p["reopen_guard"]["sha256"])
 need(priorar["new_master"]=={"name":p["name"],**p["master"]} and priorag["mode"]=="author" and priorag["result"]=="success" and rg["mode"]=="reopen" and rg["result"]=="success" and priorag["outputs"][a.prior_author.name]==info(a.prior_author) and rg["outputs"][a.prior_readback.name]==info(a.prior_readback) and rb["source_unchanged"] is True and rb["master_sha256"]==p["master"]["sha256"],"actual independently reopened exact prior R4 native root, bark and meadow")
 old_provenance=bpy.data.texts[PRIOR_NOTE].as_string();pn=json.loads(old_provenance);need(all(pn[q]==priorar[q] for q in pn),"exact actual R4 native source note retained")
 _,meta,dense,off,flat,roles,hosts=base.source_inputs(k,a.old_stage,a.cache,a.old_source_proof,p["old_source_proof_sha256"]);roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 wood=scene.objects[base.TREE];keys=wood.data.shape_keys.key_blocks;nv=len(wood.data.vertices);need(nv==p["wood_vertices"] and len(keys)==20,"same actual original root and true original topology")
 base.verify_topology(wood.data,off,flat,roles);initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update()
 spec=runpy.run_path(str(a.old_stage/"botanical_presets.py"))["SPEC"][k];testimony=rp["all_age_witnesses"];expected=[x for x in testimony if x["kind"]=="saved_key"]
 need(len(testimony)==39 and len(expected)==20 and not rp["failures"] and all(q["strict_gate"] is None or (q["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 and q["whole_actual_changed_face_gate"]["strict_cross_pairs"]==0) for q in testimony) and rb["bark_fields"]==bp["actual_old_native_fields"] and rb["curvilinear_chart"]=={x:bp["old_chart_exact_replay"][x] for x in ("radial","axial")} and rp["actual_r4_parent_master_sha256"]==bp["actual_r4_parent_sha256"]==tp["actual_r4_parent_master_sha256"]==p["master"]["sha256"],"actual whole-original root body all source key and midpoints, exact previous fields, true local turf")
 o=scene.objects[garden.OBJ]
 if a.mode=="author":
  need(src.name==p["name"] and a.master_sha==p["master"]["sha256"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"one additive existing exact R4 source native author")
  before=r4.protected(scene,wood,base,garden);oldgraphs=garden.actual_bark_graphs(wood);oldfields=garden.bark_fields(wood);oldchart=r4.actual_chart(wood,garden,grain);oldmeadow=garden.meadow_witness(o);fixed=r4.grass_fixed_actor(o,base,garden)
  need(oldgraphs==rb["bark_graphs"] and oldfields==bp["actual_old_native_fields"] and oldchart==rb["curvilinear_chart"] and all(oldmeadow[q]==rb["actual_grass"][q] for q in oldmeadow),"actual unchanged R4 material graph, fields, metric chart and existing true native grass source")
  arr=[garden.get_attr(wood.data,n,t) for n,t in ((base.P,"FLOAT_VECTOR"),(base.D,"FLOAT_VECTOR"),(base.A,"FLOAT"))];native=[]
  for i,age in enumerate(AGES):
   prev=base.key_coords(keys[i],nv);w=expected[i];need(w["index"]==i and w["age"]==age and garden.digest(prev)==w["old_sha256"]==rb["native_key_positions"][i]["sha256"],"exact native R4 original existing source age key")
   orig=load_subset(a.new_stage,k,roots,prev,i,m);new,_=body.reshape(prev,orig,roots,meta,age,k);z=np.flatnonzero(np.any(prev!=new,axis=1))
   need(len(z)==w["changed"] and garden.digest(new)==w["candidate_sha256"] and np.all(np.isin(z,rids)) and np.array_equal(prev[hosts],new[hosts]) and np.array_equal(prev[trunk[trunk>=0]],new[trunk[trunk>=0]]),"actual original true transported rounded root only, exact unchanged trunk/crown/organ hosts")
   if len(z):keys[i].data.foreach_set("co",new.reshape(-1))
   need(garden.digest(base.key_coords(keys[i],nv))==w["candidate_sha256"],"actual native assigned source key")
   native.append({"key":keys[i].name,"sha256":w["candidate_sha256"]})
   if i==19:old_adult=prev;new_adult=new
  local,w=local_fields(meta,dense,old_adult,new_adult,*arr)
  need(w==bp["actual_local_bark_update"] and all(garden.bits(v)==bp["actual_r5_future_native_original_fields"][n] for n,v in zip(("rest","flow","birth"),local)),"actual native dependent bark addresses exact")
  for n,ty,v,prop in ((base.P,"FLOAT_VECTOR",local[0],"vector"),(base.D,"FLOAT_VECTOR",local[1],"vector"),(base.A,"FLOAT",local[2],"value")):
   at=wood.data.attributes[n];need(at.domain=="POINT" and at.data_type==ty,"actual existing wood field address");at.data.foreach_set(prop,v.reshape(-1))
  coords,w=grain.fields(meta,dense,off,flat,roles,new_adult);need(w==bp["new_curvilinear_chart"],"exact native transported true root ring chart")
  bark.build_existing_chart(wood,scene,k,coords);wood.data.update()
  need(garden.bark_fields(wood)==bp["actual_r5_future_native_original_fields"] and r4.actual_chart(wood,garden,grain)=={q:w[q] for q in ("radial","axial")},"actual exact assigned native physical original chart")
  graphs=garden.actual_bark_graphs(wood);need(all(graphs[q]==v for q,v in oldgraphs.items() if int(q)>1) and all(graphs[q]!=oldgraphs[q] for q in ("0","1")),"only older actual wood tissue shader roles revised; fine twigs and fan spurs original")
  oldfade,newfade,w0,w1=native_fade(k,spec,a.garden_stage,a.r4_stage,tp);need(np.array_equal(garden.get_attr(o.data,garden.END,"FLOAT"),oldfade) and all(oldmeadow[q]==w0[q] for q in oldmeadow if q in w0),"actual original full R4 source meadow fields exact")
  o.data.attributes[garden.END].data.foreach_set("value",newfade);o.data.update()
  meadow=garden.meadow_witness(o);need(all(meadow[q]==w1[q] for q in meadow if q in w1) and r4.grass_fixed_actor(o,base,garden)==fixed,"actual same rooted turf positions and original wind/clock with only earlier proven retirement")
  oldmesh=priorar["actual_grass"]["retained_actual_r3_mesh"];rm=bpy.data.meshes[oldmesh["name"]];need(rm.use_fake_user and all(oldmesh[q]==v for q,v in r4.static_meadow(rm,base,garden).items()),"actual prior R3 retained old grass mesh untouched")
  scene.frame_set(initial);bpy.context.view_layer.update();base.verify_topology(wood.data,off,flat,roles)
  need(r4.protected(scene,wood,base,garden)==before and bpy.data.texts[PRIOR_NOTE].as_string()==old_provenance and sha(src)==a.master_sha,"all actual earlier nonroot wood, organ hosts, scene/lighting/clock, old material donors and camera preserved")
  scene.name=p["future_title"];data={"schema":"anuxeve.rare-tree.r5-rounded-original-root-bark-native-author.v1","species":k,"edition":p["future_edition"],"actual_r4_parent_sha256":p["master"]["sha256"],"actual_r4_stock_readback_sha256":p["reopen"]["sha256"],"earlier_r4_native_note_sha256":hashlib.sha256(old_provenance.encode()).hexdigest(),"protected_scene_sha256":before,"geometry_source_proof_sha256":m["files"][p["geometry_proof"]]["sha256"],"bark_source_proof_sha256":m["files"][p["bark_proof"]]["sha256"],"turf_source_proof_sha256":m["files"][p["turf_proof"]]["sha256"],"actual_native_keys":native,"bark_fields":garden.bark_fields(wood),"bark_graphs":graphs,"previous_unmodified_small_bark_graphs":{q:v for q,v in oldgraphs.items() if int(q)>1},"curvilinear_chart":r4.actual_chart(wood,garden,grain),"actual_grass":meadow,"fixed_original_grass_actor":fixed,"retained_actual_r3_mesh":oldmesh,"scope":"Actual separate exact R4 original true near root bodies physically restored from original native round ring records; finite physical fissures, same real turf with earlier contact, same tree and clocks. Independent stock and actual shaded same-lens review required."}
  bpy.data.texts.new(NOTE).write(json.dumps(data,sort_keys=True,indent=2)+"\n");dest=a.out/p["future_name"];need(not dest.exists(),"new distinct native editable only")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file() and sha(src)==a.master_sha,"actual new saved native scene, earlier exact R4 master retained")
  data["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),data)
  print("R5_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["future_edition"],"master":data["new_master"]},sort_keys=True),flush=True)
 else:
  # The actual stock 4.3.2 Scene.ID.name[66] stores code SC + 63 bytes + NUL.
  # Exact native stream readback of these two frozen masters established both names.
  observed={"ginkgo":("543a057960a4078ffee219d9c6519d8b7e45383f19030f349b004380f896c8aa","Autumn Gold Ginkgo | Rounded Root Bodies and Living Fissures V5"),"sweetgum":("625a90e9f5204d446470f1beeaa9828cdb56123c033b730a6e5c0e1d67b46cdd","American Sweetgum | Rounded Root Bodies and Living Fissures V4.")}
  need(src.name==p["future_name"] and a.master_sha==observed[k][0] and scene.name==observed[k][1] and len(scene.name.encode())==63 and p["future_title"].encode()[:63].decode()==scene.name and a.author_receipt and a.author_receipt_sha,"actual separate new R5 independently reopened native, exact stored DNA scene name")
  ar=raw(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(nt[q]==ar[q] for q in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["actual_r4_parent_sha256"]==p["master"]["sha256"],"actual new source and old intact lineage")
  need([garden.digest(base.key_coords(q,nv)) for q in keys]==[q["candidate_sha256"] for q in expected]==[q["sha256"] for q in ar["actual_native_keys"]],"exact actual saved root-only native age key bank")
  need(garden.bark_fields(wood)==ar["bark_fields"]==bp["actual_r5_future_native_original_fields"] and r4.actual_chart(wood,garden,grain)==ar["curvilinear_chart"]=={q:bp["new_curvilinear_chart"][q] for q in ("radial","axial")} and garden.actual_bark_graphs(wood)==ar["bark_graphs"] and all(ar["bark_graphs"][q]==v for q,v in ar["previous_unmodified_small_bark_graphs"].items()),"actual exact native physical bark/chart and unchanged original finer materials")
  meadow=garden.meadow_witness(o);need(meadow==ar["actual_grass"] and all(meadow[q]==tp["future_native_mesh_witness"][q] for q in meadow if q in tp["future_native_mesh_witness"]) and r4.grass_fixed_actor(o,base,garden)==ar["fixed_original_grass_actor"],"actual native same original turf actor, exact earlier contact dates and source")
  rm=bpy.data.meshes[ar["retained_actual_r3_mesh"]["name"]];need(rm.use_fake_user and all(ar["retained_actual_r3_mesh"][q]==v for q,v in r4.static_meadow(rm,base,garden).items()),"actual older retained R3 grass mesh intact")
  need(r4.protected(scene,wood,base,garden)==ar["protected_scene_sha256"] and hashlib.sha256(old_provenance.encode()).hexdigest()==ar["earlier_r4_native_note_sha256"],"actual earlier whole scene preserved")
  stock=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_native_stock")["check"];frames,anatomy=stock(scene,k,nv);old={q["frame"]:q for q in rb["frames"]}
  need([q["frame"] for q in frames]==list(old),"same original eleven actual dates")
  for q in frames:need(all(q[x]==old[q["frame"]][x] for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m")),"actual exact original root anchored camera, all living organs and clocks maintained")
  probes=r4.evaluated_grass(scene,base,garden,o);scene.frame_set(initial);bpy.context.view_layer.update();need(r4.protected(scene,wood,base,garden)==ar["protected_scene_sha256"] and sha(src)==a.master_sha,"actual independent read-only stock same native source")
  data={"schema":"anuxeve.rare-tree.r5-rounded-original-root-bark-native-reopen.v1","species":k,"edition":p["future_edition"],"source_unchanged":True,"master_sha256":a.master_sha,"actual_r4_parent_sha256":p["master"]["sha256"],"actual_r4_stock_readback_sha256":p["reopen"]["sha256"],"author_receipt_sha256":a.author_receipt_sha,"protected_scene_sha256":ar["protected_scene_sha256"],"native_key_positions":ar["actual_native_keys"],"bark_fields":ar["bark_fields"],"bark_graphs":ar["bark_graphs"],"curvilinear_chart":ar["curvilinear_chart"],"actual_grass":ar["actual_grass"],"actual_grass_contact_motion":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independent native R5 root-only original topology, actual physical interrupted bark, same true grass motion and original seasonal clocks. No actual same-lens beauty or production acceptance."}
  save(a.out/"Native-Lifecycle-Readback.json",data)
  print("R5_NATIVE_REOPEN "+json.dumps({"species":k,"edition":p["future_edition"],"frames":[q["frame"] for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
