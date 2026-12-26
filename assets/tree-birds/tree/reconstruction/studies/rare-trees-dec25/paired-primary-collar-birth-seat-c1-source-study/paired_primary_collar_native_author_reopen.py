#!/usr/bin/env python3
"""Additive actual native author or separate stock reopen of selected original
primary living branch junctions, against the exact previously verified R3
native parent. Native artist source only: no renderer, no launch on import,
no rebuild, no additional shape keys or scene clock changes.
"""
from __future__ import annotations
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="04c1 | Original primary living junctions"
PRIOR_NOTE="03 | Fine tapered roots, real loam and curved meadow"
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw(p,h):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<500_000 and sha(p)==h,"exact approved source proof or actual stock receipt")
 return json.loads(p.read_bytes())
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2)
def previous_scene(scene,wood,base,garden):
 # Exact full preceding source guard including native all grass/soil/organ
 # actor geometry, camera, light and wind/annual node graphs. Only original
 # wood shape positions and existing bark field arrays may differ.
 return {"all_actual_other_scene_sha256":base.protected_scene(scene,wood),"all_existing_wood_material_graphs":garden.actual_bark_graphs(wood),"all_existing_grounded_meadow":garden.meadow_witness(scene.objects[garden.OBJ]),"existing_soil_material_graph_sha256":hashlib.sha256(json.dumps(base.ngraph(bpy.data.materials[garden.SOIL].node_tree),sort_keys=True,separators=(",",":")).encode()).hexdigest()}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","garden-stage","meadow-stage","optional-ground-stage","new-stage","cache","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"actual same stock native runtime and original source clocks")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=src.parent,"distinct original and fresh additive output")
 sys.path[:0]=[str(q.resolve()) for q in (a.new_stage,a.garden_stage,a.asymmetric_stage,a.grounded_stage,a.meadow_stage,a.optional_ground_stage,a.old_stage)]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_primary_collar_curved_mantle as collar
 from paired_primary_collar_dependent_bark_fields import update_primary_fields
 m=json.loads((a.new_stage/"source-manifest.json").read_bytes());p=m["actual_parents"][k]
 def proof(n):return raw(a.new_stage/n,m["files"][n]["sha256"])
 rp=proof(p["geometry_proof"]);bp=proof("Paired-Primary-Collar-Bark-Stock-Proof.json")[k]
 priorar=raw(a.prior_author,p["author"]["sha256"]);priorag=raw(a.prior_author_guard,p["author_guard"]["sha256"]);rb=raw(a.prior_readback,p["reopen"]["sha256"]);rg=raw(a.prior_reopen_guard,p["reopen_guard"]["sha256"])
 need(priorar["new_master"]=={"name":p["name"],**p["master"]} and priorag["mode"]=="author" and priorag["result"]=="success" and rg["mode"]=="reopen" and rg["result"]=="success" and priorag["outputs"][a.prior_author.name]==info(a.prior_author) and rg["outputs"][a.prior_readback.name]==info(a.prior_readback) and rb["source_unchanged"] is True and rb["master_sha256"]==p["master"]["sha256"],"actual earlier same-species guarded author and stock time/organ lineage")
 old_provenance=bpy.data.texts[PRIOR_NOTE].as_string();pn=json.loads(old_provenance);need(all(pn[q]==priorar[q] for q in pn),"exact actual earlier native root garden note")
 _,meta,dense,off,flat,roles,hosts=base.source_inputs(k,a.old_stage,a.cache,a.old_source_proof,p["old_source_proof_sha256"]);wood=scene.objects[base.TREE];keys=wood.data.shape_keys.key_blocks;nv=len(wood.data.vertices)
 need(nv==p["wood_vertices"] and len(keys)==20 and rp["species"]==k and rp["actual_parent_master_sha256"]==p["master"]["sha256"] and rp["actual_stock_readback_sha256"]==p["reopen"]["sha256"],"same original native woody topology and selected existing primary anatomy")
 base.verify_topology(wood.data,off,flat,roles);layout,_=collar.layout(meta,dense,off,flat,hosts,k)
 need([q["axis"] for q in layout]==rp["selected_primary_axes"],"exact original source selected primary branch and actual socket topology")
 initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update();spec=runpy.run_path(str(a.old_stage/"botanical_presets.py"))["SPEC"][k]
 testimony=rp["all_age_witnesses"];expected=[q for q in testimony if q["kind"]=="saved_key"]
 need(len(testimony)==77 and len(expected)==20 and len([q for q in testimony if q["kind"]=="midpoint"])==19 and len([q for q in testimony if q["kind"]=="quarter"])==38 and not rp["failures"] and all(q["strict_total"]==0 for q in testimony) and rb["bark_fields"]==bp["actual_old_native_fields"],"complete exact source all original age keys, midpoints, quarter samples and actual prior native bark source")
 if a.mode=="author":
  need(src.name==p["name"] and a.master_sha==p["master"]["sha256"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"immutable actual R3 native parent and additive new editable only")
  before=previous_scene(scene,wood,base,garden);old_fields=garden.bark_fields(wood);old_ar=priorar["actual_meadow"];old_meadow=before["all_existing_grounded_meadow"]
  need(before["all_existing_wood_material_graphs"]==rb["bark_graphs"] and all(old_meadow[q]==old_ar[q] for q in old_meadow) and before["existing_soil_material_graph_sha256"]==rb["actual_loam"]["new_ground_graph_sha256"] and old_fields==bp["actual_old_native_fields"],"earlier actual old bark, wood shader, grass and local soil exactly preserved")
  arr=[garden.get_attr(wood.data,n,t) for n,t in ((base.P,"FLOAT_VECTOR"),(base.D,"FLOAT_VECTOR"),(base.A,"FLOAT"))];native_keys=[]
  for i,age in enumerate(AGES):
   old=base.key_coords(keys[i],nv);w0=expected[i];need(w0["index"]==i and w0["age"]==age and garden.digest(old)==w0["old_sha256"]==rb["native_key_positions"][i]["sha256"],"exact actual original source age key")
   if i==0:need(np.array_equal(base.coords(wood.data),old),"actual original base wood coordinates match existing Basis")
   new,w,z=collar.revise_saved_key(old,layout,meta,spec,age,hosts,k)
   need(len(z)==w0["changed_vertices"] and garden.digest(new)==w0["candidate_sha256"] and np.array_equal(old[hosts],new[hosts]),"native original local neck source replay exact and actual source organ hosts unchanged")
   if len(z):keys[i].data.foreach_set("co",new.reshape(-1))
   need(garden.digest(base.key_coords(keys[i],nv))==w0["candidate_sha256"],"actual new native existing key readback exact")
   native_keys.append({"key":keys[i].name,"sha256":w0["candidate_sha256"]})
   if i==0:new_basis=new
   if i==19:old_adult=old;new_adult=new;physical=w
  # Basis geometry is the existing source mesh's actual topology, not a
  # new object; preserve exact original original index and all unchanged
  # coordinates when setting the corresponding real Basis positions.
  wood.data.vertices.foreach_set("co",new_basis.reshape(-1));wood.data.update()
  need(garden.digest(base.coords(wood.data))==expected[0]["candidate_sha256"] and [garden.digest(base.key_coords(q,nv)) for q in keys]==[q["candidate_sha256"] for q in expected],"actual assigned Basis geometry and all existing age positions exact")
  local,w=update_primary_fields(meta,dense,old_adult,new_adult,*arr,layout,physical,k)
  need(w==bp["actual_local_bark_update"] and all(garden.bits(v)==bp["actual_future_native_fields"][n] for n,v in zip(("rest","flow","birth"),local)),"actual source previous dependent bark fields and exact new rooted primary grain update")
  for n,ty,v,prop in ((base.P,"FLOAT_VECTOR",local[0],"vector"),(base.D,"FLOAT_VECTOR",local[1],"vector"),(base.A,"FLOAT",local[2],"value")):
   at=wood.data.attributes[n];need(at.domain=="POINT" and at.data_type==ty,"original living native bark field");at.data.foreach_set(prop,v.reshape(-1))
  wood.data.update();scene.frame_set(initial);bpy.context.view_layer.update();base.verify_topology(wood.data,off,flat,roles)
  need(previous_scene(scene,wood,base,garden)==before and garden.bark_fields(wood)==bp["actual_future_native_fields"] and bpy.data.texts[PRIOR_NOTE].as_string()==old_provenance and sha(src)==a.master_sha,"all old actual nonwood geometry, wood shader graph, rooted terrain, organs, cameras, clocks and prior native master intact")
  scene.name=p["future_title"];w={"schema":"anuxeve.rare-tree.original-primary-living-junctions-author.v1","edition":p["future_edition"],"species":k,"actual_r3_parent_sha256":p["master"]["sha256"],"actual_r3_stock_readback_sha256":p["reopen"]["sha256"],"earlier_r3_native_note_sha256":hashlib.sha256(old_provenance.encode()).hexdigest(),"protected_scene":before,"geometry_source_proof_sha256":m["files"][p["geometry_proof"]]["sha256"],"bark_source_proof_sha256":m["files"]["Paired-Primary-Collar-Bark-Stock-Proof.json"]["sha256"],"actual_native_keys":native_keys,"bark_fields":garden.bark_fields(wood),"actual_adult_primary_junction_geometry":physical,"scope":"Actual additive same original six/seven primary junctions, unchanged original connected topology, true living parent mantle and neck, original age and season, all native organ hosts and protected source fixed. Independent stock and real shaded close-up still required."}
  bpy.data.texts.new(NOTE).write(json.dumps(w,sort_keys=True,indent=2)+"\n");dest=a.out/p["future_name"];need(not dest.exists(),"unique new native editable")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file() and sha(src)==a.master_sha,"actual separate editable saved and native parent intact")
  w["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),w)
  print("PRIMARY_COLLAR_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["future_edition"],"master":w["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==p["future_name"] and scene.name==p["future_title"] and a.author_receipt and a.author_receipt_sha,"actual distinct new editable independent stock reopen")
  ar=raw(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(nt[q]==ar[q] for q in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["actual_r3_parent_sha256"]==p["master"]["sha256"] and ar["actual_r3_stock_readback_sha256"]==p["reopen"]["sha256"],"actual newly saved native source and exact previous authored lineage")
  need(garden.digest(base.coords(wood.data))==expected[0]["candidate_sha256"] and [garden.digest(base.key_coords(q,nv)) for q in keys]==[q["candidate_sha256"] for q in expected]==[q["sha256"] for q in ar["actual_native_keys"]],"actual true original native Basis and 20 age keys after stock reopen")
  need(garden.bark_fields(wood)==ar["bark_fields"]==bp["actual_future_native_fields"] and previous_scene(scene,wood,base,garden)==ar["protected_scene"] and hashlib.sha256(old_provenance.encode()).hexdigest()==ar["earlier_r3_native_note_sha256"],"actual dependent bark fields and every protected original prior scene/terrain/camera/material graph exact")
  stock=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_native_stock")["check"];frames,anatomy=stock(scene,k,nv);old={q["frame"]:q for q in rb["frames"]}
  need([q["frame"] for q in frames]==list(old),"same actual original eleven native growth/season dates")
  for q in frames:
   need(all(q[x]==old[q["frame"]][x] for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m")),"actual existing root camera, leaf/flower/litter populations, source hosts and seasonal timing exact")
  scene.frame_set(initial);bpy.context.view_layer.update();base.verify_topology(wood.data,off,flat,roles);need(previous_scene(scene,wood,base,garden)==ar["protected_scene"] and sha(src)==a.master_sha,"actual earlier complete source unchanged after independent stock read-only")
  w={"schema":"anuxeve.rare-tree.original-primary-living-junctions-stock-reopen.v1","species":k,"edition":p["future_edition"],"source_unchanged":True,"master_sha256":a.master_sha,"actual_r3_parent_sha256":p["master"]["sha256"],"actual_r3_stock_readback_sha256":p["reopen"]["sha256"],"author_receipt_sha256":a.author_receipt_sha,"protected_scene":ar["protected_scene"],"native_key_positions":ar["actual_native_keys"],"bark_fields":ar["bark_fields"],"actual_adult_primary_junction_geometry":ar["actual_adult_primary_junction_geometry"],"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independent native source connected topology, same original branch and organ clocks/roots/soil and complete original native growth keys. No real shaded close optics, final artistic acceptance, app or film claim."}
  save(a.out/"Native-Lifecycle-Readback.json",w)
  print("PRIMARY_COLLAR_NATIVE_REOPEN "+json.dumps({"species":k,"edition":p["future_edition"],"frames":[q["frame"] for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
