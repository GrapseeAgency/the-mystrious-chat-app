#!/usr/bin/env python3
"""Future guarded native author or independent actual reopen of paired r3 garden.
No native render and no direct execution by source preparation.
"""
from __future__ import annotations
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="03 | Fine tapered roots, real loam and curved meadow"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw_json(p,h):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<500_000 and sha(p)==h,"exact approved source proof")
 return json.loads(p.read_bytes())
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","meadow-stage","optional-ground-stage","new-stage","cache","old-source-proof","root-proof","meadow-proof","prior-readback","prior-reopen-guard","out"):
  ap.add_argument("--"+n,type=Path,required=True)
 for n in ("master-sha","root-proof-sha","meadow-proof-sha"):ap.add_argument("--"+n,required=True)
 ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"actual unchanged native runtime and original scene clocks")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=src.parent,"distinct new output only")
 sys.path[:0]=[str(q.resolve()) for q in (a.new_stage,a.asymmetric_stage,a.grounded_stage,a.meadow_stage,a.optional_ground_stage,a.old_stage)]
 import author_grounded_cambial as base
 from paired_root_r3_native_operation import PINS,ROOT_NOTE,OBJ,SOIL,FLOW,END,NEAR,apply,protected_scene,bark_fields,actual_bark_graphs,meadow_witness,get_attr,digest
 p=PINS[k];rp=raw_json(a.root_proof,a.root_proof_sha);mp=raw_json(a.meadow_proof,a.meadow_proof_sha);rb=raw_json(a.prior_readback,p["readback"]);rg=raw_json(a.prior_reopen_guard,p["reopen_guard"])
 need(rp["species"]==mp["species"]==k and len(rp["all_saved_and_midpoint_witnesses"])==39 and not rp["failures"] and mp["original_actual_r2_master_sha256"]==p["master"] and rb["master_sha256"]==p["master"] and rb["source_unchanged"] is True and rg["mode"]=="reopen" and rg["result"]=="success" and rg["outputs"][a.prior_readback.name]==info(a.prior_readback),"exact earlier rooted source chain and new approved source-only proofs")
 wood=scene.objects[base.TREE];initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update()
 spec=runpy.run_path(str(a.old_stage/"botanical_presets.py"))["SPEC"][k]
 if a.mode=="author":
  need(src.name==p["name"] and a.master_sha==p["master"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"exact existing original input only")
  w=apply(scene,spec,a.old_stage,a.cache,a.old_source_proof,rp,mp,a.prior_readback,a.prior_reopen_guard);w.update({"edition":p["edition"],"root_source_proof_sha256":a.root_proof_sha,"meadow_source_proof_sha256":a.meadow_proof_sha})
  scene.name=p["title"];bpy.data.texts.new(NOTE).write(json.dumps(w,sort_keys=True,indent=2)+"\n")
  dest=a.out/p["new"];need(not dest.exists(),"distinct additive new native master")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
  need(dest.is_file() and sha(src)==p["master"],"earlier source unchanged and actual new native master saved")
  w["new_master"]={"name":dest.name,**info(dest)}
  with (a.out/dest.name.replace(".blend",".author.json")).open("x") as f:json.dump(w,f,indent=2,sort_keys=True)
  print("ROOT_GARDEN_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":w["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==p["new"] and scene.name==p["title"] and a.author_receipt and a.author_receipt_sha,"actual distinct new native editable")
  ar=raw_json(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string())
  need(all(nt[q]==ar[q] for q in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["original_r2_master_sha256"]==p["master"] and ar["root_source_proof_sha256"]==a.root_proof_sha and ar["meadow_source_proof_sha256"]==a.meadow_proof_sha,"actual new author chain and original immutable source")
  keys=wood.data.shape_keys.key_blocks;nv=len(wood.data.vertices);actual=[digest(base.key_coords(q,nv)) for q in keys]
  expected=[q["new_sha"] for q in rp["all_saved_and_midpoint_witnesses"] if q["label"]=="saved_key"]
  need(actual==expected==[q["sha256"] for q in ar["actual_native_keys"]] and bark_fields(wood)==ar["new_bark_fields"] and actual_bark_graphs(wood)==ar["actual_bark_graphs"],"real new native root geometry, physical bark coordinates and actual stored node graph")
  need(hashlib.sha256(bpy.data.texts[ROOT_NOTE].as_string().encode()).hexdigest()==ar["older_root_note_sha256"] and protected_scene(scene,wood)==ar["protected_scene_sha256"],"all previous rooted lineage, exact protected tree materials, camera and clocks retained")
  grass=scene.objects[OBJ];mw=meadow_witness(grass);expected_mw=ar["actual_meadow"];need(all(mw[q]==expected_mw[q] for q in mw),"actual persisted curved meadow and original exact native field/contact graph")
  old=expected_mw["retained_original_meadow_mesh"];m=bpy.data.meshes[old["name"]];st,ct,ft,role=base.topology(m)
  need(m.use_fake_user and digest(base.coords(m))==old["vertices_sha256"] and digest(ft)==old["faces_flat_sha256"] and digest(ct)==old["face_sizes_sha256"] and digest(role)==old["roles_sha256"],"original old meadow mesh preserved within new editable too")
  loam=bpy.data.materials[SOIL].node_tree;graph=hashlib.sha256(json.dumps(base.ngraph(loam),sort_keys=True,separators=(",",":")).encode()).hexdigest()
  need(graph==ar["actual_loam"]["new_ground_graph_sha256"],"actual saved local fixed loam material")
  stock=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_native_stock")["check"]
  frames,anatomy=stock(scene,k,nv);oldframes={q["frame"]:q for q in rb["frames"]}
  need(list(oldframes)==[q["frame"] for q in frames],"same original eleven actual native life stages")
  for q in frames:
   before=oldframes[q["frame"]]
   need(q["growth_age"]==before["growth_age"] and q["season_clock"]==before["season_clock"] and q["native_organ_counts"]==before["native_organ_counts"],"actual original growth dates and every existing organ population exact")
  near=get_attr(grass.data,NEAR,"FLOAT")>.5;ends=get_attr(grass.data,END,"FLOAT");origin=get_attr(grass.data,FLOW,"FLOAT_VECTOR");rest=base.coords(grass.data)
  probes=[]
  for f in (1,82,233,506,615,640):
   scene.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();o=grass.evaluated_get(d);m=o.to_mesh()
   try:
    xyz=base.coords(m);need(len(xyz)==len(rest) and np.array_equal(xyz[~near],rest[~near]),"actual native far blade rest exactly preserved and not selected by new wind")
    age=float(scene["Growth age"]);contact=near&(ends<=age-1e-6);clear=near&(ends>age+.07)
    max_contact=float(np.max(np.abs(xyz[contact]-origin[contact]))) if contact.any() else 0.
    max_bend=float(np.max(np.abs(xyz[clear]-rest[clear]))) if clear.any() else 0.
    need(max_contact<=1e-6,"actual native grass withdrawn at its pinned rooted contact")
    probes.append({"frame":f,"age":age,"withdrawn_native_vertices":int(contact.sum()),"rooted_contact_origin_max_error_m":max_contact,"actual_clear_near_bend_max_m":max_bend,"exact_inherited_far_vertices":int((~near).sum())})
   finally:o.to_mesh_clear()
  need(any(q["actual_clear_near_bend_max_m"]>.001 for q in probes),"actual rooted native near-blade natural motion present")
  scene.frame_set(initial);bpy.context.view_layer.update();need(protected_scene(scene,wood)==ar["protected_scene_sha256"] and sha(src)==a.master_sha,"actual saved source unchanged by independent stock reopen")
  w={"schema":"anuxeve.rare-tree.fine-root-garden-native-reopen.v1","species":k,"edition":p["edition"],"source_unchanged":True,"master_sha256":a.master_sha,"original_r2_master_sha256":p["master"],"author_receipt_sha256":a.author_receipt_sha,"root_source_proof_sha256":a.root_proof_sha,"meadow_source_proof_sha256":a.meadow_proof_sha,"protected_scene_sha256":ar["protected_scene_sha256"],"native_key_positions":ar["actual_native_keys"],"bark_fields":ar["new_bark_fields"],"bark_graphs":ar["actual_bark_graphs"],"actual_meadow":ar["actual_meadow"],"actual_loam":ar["actual_loam"],"actual_grounded_meadow_evaluations":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual native stock root/wood and organs, shader/near meadow fields and evaluated far/withdrawal/wind; no shaded close render, app or photorealism claim."}
  with (a.out/"Native-Lifecycle-Readback.json").open("x") as f:json.dump(w,f,indent=2,sort_keys=True)
  print("ROOT_GARDEN_NATIVE_REOPEN "+json.dumps({"species":k,"edition":p["edition"],"frames":[q["frame"] for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
