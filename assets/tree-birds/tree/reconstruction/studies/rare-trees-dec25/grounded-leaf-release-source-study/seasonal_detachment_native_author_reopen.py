#!/usr/bin/env python3
"""Future guarded author or independent reopen of exact standard-cohort leaf fall.
No render. Author consumes only exact actual r2 master and prior native receipts.
All previous sources and masters remain immutable, no replacement or transfer.
"""
from __future__ import annotations
import argparse,hashlib,json,runpy,sys,math
from pathlib import Path
import numpy as np
import bpy

NOTE="03 | Grounded leaf release and local resting cohort"
NAMES={
 "ginkgo":{"edition":"native-v5.2r2-fall1","name":"Autumn-Gold-Ginkgo-Leaf-Release-v5.2r2-fall1.blend","title":"Autumn Gold Ginkgo | Grounded Leaf Release V5.2r2-fall1","peak":572},
 "sweetgum":{"edition":"native-v4.1r2-fall1","name":"American-Sweetgum-Leaf-Release-v4.1r2-fall1.blend","title":"American Sweetgum | Grounded Leaf Release V4.1r2-fall1","peak":566}}
def need(ok,msg):
 if not bool(ok):raise RuntimeError(msg)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def checked(p,h):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<500_000 and sha(p)==h,"exact pinned source receipt")
 return json.loads(p.read_bytes())
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=tuple(NAMES),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("old-stage","grounded-stage","fall-stage","cache","prior-readback","prior-reopen-guard","out"):
  ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;c=NAMES[k];src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"exact genuine native input and original age/season rig")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=src.parent,"fresh separate native output only")
 sys.path[:0]=[str(a.fall_stage.resolve()),str(a.grounded_stage.resolve()),str(a.old_stage.resolve())]
 import author_grounded_cambial as base
 from seasonal_detachment_native_operation import PIN,ROOT_NOTE,OLD,apply,protected_scene,revision_actor_witness,get_attr
 p=PIN[k];r=checked(a.prior_readback,p["readback"]);g=checked(a.prior_reopen_guard,p["native_reopen_guard"])
 need(r["master_sha256"]==p["master"] and r["source_unchanged"] is True and g["species"]==k and g["result"]=="success" and g["mode"]=="reopen" and g["outputs"][a.prior_readback.name]==info(a.prior_readback),"exact actual new root/wood native chain")
 spec=runpy.run_path(str(a.old_stage/"botanical_presets.py"))["SPEC"][k];wood=scene.objects[base.TREE];nv=len(wood.data.vertices);keys=wood.data.shape_keys.key_blocks
 initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update()
 if a.mode=="author":
  need(src.name==p["name"] and a.master_sha==p["master"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"exact untouched r2 author input")
  result=apply(scene,spec,a.cache,a.prior_readback,p["readback"],a.prior_reopen_guard,p["native_reopen_guard"])
  result["edition"]=c["edition"];scene.name=c["title"]
  bpy.data.texts.new(NOTE).write(json.dumps(result,sort_keys=True,indent=2)+"\n")
  dest=a.out/c["name"];need(not dest.exists(),"new additive native master only")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
  need(dest.is_file() and sha(src)==p["master"],"actual additive author saved and original untouched")
  result["new_master"]={"name":dest.name,**info(dest)}
  with (a.out/dest.name.replace(".blend",".author.json")).open("x") as out:json.dump(result,out,indent=2,sort_keys=True)
  print("FALL_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":c["edition"],"master":result["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==c["name"] and scene.name==c["title"] and a.author_receipt is not None and a.author_receipt_sha is not None,"actual distinct saved new editable")
  ar=checked(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string())
  need(all(ar[v]==nt[v] for v in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["original_master_sha256"]==p["master"] and ar["original_readback_sha256"]==p["readback"],"actual new source receipt and exact original lineage")
  hashes=[base.digest(base.key_coords(q,nv).tobytes()) for q in keys]
  need(hashes==ar["native_key_hashes"]==[q["sha256"] for q in r["native_key_positions"]],"all exact actual authored native growth keys")
  bark={label:{"bytes":get_attr(wood.data,n,t).nbytes,"sha256":base.digest(get_attr(wood.data,n,t).tobytes())} for label,n,t in (("rest",base.P,"FLOAT_VECTOR"),("flow",base.D,"FLOAT_VECTOR"),("birth",base.A,"FLOAT"))}
  need(bark==ar["unchanged_bark_fields"]==r["bark_fields"] and hashlib.sha256(bpy.data.texts[ROOT_NOTE].as_string().encode()).hexdigest()==ar["root_note_sha256"],"exact root and actual bark lineage")
  need(protected_scene(scene,wood)==ar["protected_scene_sha256"] and revision_actor_witness(scene)==ar["actor_witness"],"actual new attr/clock graph and all unrelated scene preserved")
  check=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_stock_readback")["check"]
  frames,anatomy=check(scene,k,nv);old={v["frame"]:v for v in r["frames"]};new={v["frame"]:v for v in frames}
  need(tuple(new)==tuple(old),"all original native eleven dates")
  for f,q in new.items():
   prev=old[f]
   # Actual rooted growth, lens and all nursery/reproductive counts exact;
   # only the selected standard leaf/litter occurrence counts may change.
   for key in ("growth_age","season_clock","wood_bounds_m","root_anchor_camera","above_grade_wood_uvz","above_grade_woody_crop_fraction"):
    need(np.allclose(np.asarray(q[key]),np.asarray(prev[key]),rtol=0.,atol=5e-7),"unchanged evaluated growth/camera/clock at actual date")
   need({k:v for k,v in q["native_organ_counts"].items() if k not in {"leaf","litter"}}=={k:v for k,v in prev["native_organ_counts"].items() if k not in {"leaf","litter"}},"actual untouched reproductive and nursery clocks/census")
  for f in (506,c["peak"],585,615,640):
   need(new[f]["native_organ_counts"].get("leaf",0)==old[f]["native_organ_counts"].get("leaf",0),"original mature attached/fade visibility count, including f585, exact")
  # Additional distinct original scene dates sample first fall and actual late
  # physical contact without rendering or converting any instance geometry.
  probes=[];names={n:("dry" if n.startswith("Own ") else "living") for n in OLD}
  for f in (157,166,175,196,585,596,615):
   scene.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
   counts={q:{"total":0,"low_under_0p10m":0,"height_min":None,"height_max":None} for q in ("living","dry")}
   for inst in d.object_instances:
    if not inst.is_instance or inst.parent is None:continue
    label=names.get(inst.parent.original.name)
    if label is None:continue
    v=inst.matrix_world.translation;need(all(math.isfinite(x) for x in v),"finite exact native occurrence position")
    z=float(v.z);u=counts[label];u["total"]+=1;u["low_under_0p10m"]+=int(z<.10)
    u["height_min"]=z if u["height_min"] is None else min(u["height_min"],z)
    u["height_max"]=z if u["height_max"] is None else max(u["height_max"],z)
   probes.append({"frame":f,"age":scene["Growth age"],"season":scene["Season clock"],"native_occurrence_height_counts":counts})
  need(any(q["native_occurrence_height_counts"]["dry"]["total"] for q in probes[:4]) and all(q["native_occurrence_height_counts"]["dry"]["total"]==q["native_occurrence_height_counts"]["dry"]["low_under_0p10m"] for q in probes),"actual first-cycle carry and all sampled dry occurrences low at real source terrain")
  scene.frame_set(initial);bpy.context.view_layer.update()
  need(protected_scene(scene,wood)==ar["protected_scene_sha256"] and revision_actor_witness(scene)==ar["actor_witness"] and sha(src)==a.master_sha,"fresh stock readback changed neither source nor actual stored native rig")
  result={"schema":"anuxeve.rare-tree.grounded-leaf-release-native-reopen.v1","species":k,"edition":c["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"original_master_sha256":p["master"],"original_readback_sha256":p["readback"],"author_receipt_sha256":a.author_receipt_sha,"protected_scene_sha256":ar["protected_scene_sha256"],"native_key_hashes":hashes,"unchanged_bark_fields":bark,"actor_witness":ar["actor_witness"],"frames":frames,"anatomy_in_editable":anatomy,"actual_fall_occurrence_readback":probes,"scope":"Actual native geometry and occurrence heights only. No render, optical motion, exact per-instance surface collision or photoreal quality claim."}
  with (a.out/"Native-Lifecycle-Readback.json").open("x") as out:json.dump(result,out,indent=2,sort_keys=True)
  print("FALL_NATIVE_REOPEN "+json.dumps({"species":k,"edition":c["edition"],"frames":list(new)},sort_keys=True),flush=True)
if __name__=="__main__":main()
