#!/usr/bin/env python3
"""Future guarded native author or reopen of an additive rooted-meadow edition.
This script is not an isolation guard. Root must bind the exact source manifest,
actual master, receipts and separately reviewed identical native slot before
launch. It does not run on import. Original native master is never overwritten.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import bpy
EXACT={
 "ginkgo":{"prior":"Autumn-Gold-Ginkgo-Grounded-Cambial-Crown-v5.2.blend","sha":"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0","reopen":"149d8338a16c3f781997af42ab4041a3c849b141a343c161d88beefb8f8c3e45","guard":"dc1b16240fe17616f7c81c1deb8515f5399eade2d8f8707972d7aa2606aaf35a","new":"Autumn-Gold-Ginkgo-Grounded-Living-Meadow-v5.3.blend","title":"Autumn Gold Ginkgo | Grounded Living Meadow V5.3","edition":"native-v5.3","proof":"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109"},
 "sweetgum":{"prior":"American-Sweetgum-Grounded-Cambial-Crown-v4.1.blend","sha":"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac","reopen":"cd27bdb71acc8cd58a91114721bd5dd2a51b566076d73a9d7e1bc3cf8d71e137","guard":"af1fd57c06d0fb5b9530ccfab9051efbb14829bde5fabd4259a62881af622531","new":"American-Sweetgum-Grounded-Living-Meadow-v4.2.blend","title":"American Sweetgum | Grounded Living Meadow V4.2","edition":"native-v4.2","proof":"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca"}}
NOTE="02 | Grounded living meadow witness"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw_json(p,h):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<96_000 and sha(p)==h,"exact independent actual receipt")
 return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(EXACT),required=True);p.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","meadow-stage","curved-stage","cache","source-proof","prior-readback","prior-reopen-guard","out"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--master-sha",required=True);p.add_argument("--author-receipt",type=Path);p.add_argument("--author-receipt-sha")
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;c=EXACT[k]
 dirs=(a.old_stage,a.grounded_stage,a.meadow_stage,a.curved_stage,a.cache,a.out)
 need(all(q.is_dir() and not q.is_symlink() for q in dirs) and not list(a.out.iterdir()),"fresh separate native output")
 sys.path[:0]=[str(a.meadow_stage.resolve()),str(a.grounded_stage.resolve()),str(a.curved_stage.resolve()),str(a.old_stage.resolve())]
 from botanical_presets import SPEC
 import author_grounded_cambial as prior
 from grounded_meadow_native_operation import apply_grounded_meadow,native_except_meadow,field_fingerprints,OBJ,GROUP,FLOW,END,NEAR
 from grounded_meadow_contact import exact_sites,AGES
 old=raw_json(a.prior_readback,c["reopen"]);rg=raw_json(a.prior_reopen_guard,c["guard"])
 need(old["master_sha256"]==c["sha"] and old["source_unchanged"] is True and old["source_proof_sha256"]==c["proof"] and rg["mode"]=="reopen" and rg["result"]=="success" and rg["outputs"][a.prior_readback.name]==info(a.prior_readback),"exact actual independently reopened original")
 src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"exact native input and unchanged source clock")
 old_note=bpy.data.texts[prior.NEW_NOTE].as_string()
 def grass_snapshot():
  o=scene.objects[OBJ];mesh=o.data
  arrs={}
  for name,channel in ((FLOW,3),(END,1),(NEAR,1)):
   at=mesh.attributes[name];need(at.domain=="POINT","true per-vertex meadow input")
   q=np.empty(len(at.data)*channel,dtype=np.float32);at.data.foreach_get("vector" if channel==3 else "value",q);arrs[name]={"bytes":q.nbytes,"sha256":prior.digest(q.tobytes())}
  node=o.modifiers[0].node_group;need(len(o.modifiers)==1 and node.name==GROUP,"one rooted breeze graph")
  roles=[m.name for m in mesh.materials]
  data={"positions_sha256":prior.digest(prior.coords(mesh).tobytes()),"topology_sha256":[prior.digest(q.tobytes()) for q in prior.topology(mesh)],"fields":arrs,
    "material_roles":roles,"graph":prior.ngraph(node),"math_operations":[[n.name,n.operation] for n in node.nodes if hasattr(n,"operation")],"modifier_animation":prior.anim(o)}
  return json.loads(json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False))
 if a.mode=="author":
  need(src.name==c["prior"] and a.master_sha==c["sha"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"only actual predecessor for author")
  result=apply_grounded_meadow(scene,SPEC[k],a.old_stage,a.cache,a.source_proof,c["proof"])
  result["edition"]=c["edition"];result["prior_readback_sha256"]=c["reopen"];result["prior_reopen_guard_sha256"]=c["guard"];result["original_grounded_note_sha256"]=hashlib.sha256(old_note.encode()).hexdigest()
  result["grass_snapshot"]=grass_snapshot();scene.name=c["title"]
  bpy.data.texts.new(NOTE).write(json.dumps(result,sort_keys=True))
  dest=a.out/c["new"];need(not dest.exists() and dest.resolve()!=src,"additive distinct native output")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
  need(dest.is_file() and sha(src)==c["sha"],"new actual native master, original untouched")
  result["new_master"]={"name":dest.name,**info(dest)}
  with (a.out/c["new"].replace(".blend",".author.json")).open("x") as f:json.dump(result,f,indent=2,sort_keys=True)
  print("MEADOW_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":c["edition"],"master":result["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==c["new"] and scene.name==c["title"] and a.author_receipt is not None and a.author_receipt_sha is not None,"exact new native source for reopen")
  ar=raw_json(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(nt[k]==ar[k] for k in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["previous_native_sha256"]==c["sha"] and ar["original_grounded_note_sha256"]==hashlib.sha256(old_note.encode()).hexdigest(),"exact new native recorded meadow change and unchanged lineage")
  wood=scene.objects[prior.TREE];keys=wood.data.shape_keys.key_blocks;n=prior.CONF[k]["nv"];need(len(keys)==20 and all(prior.digest(prior.key_coords(v,n).tobytes())==w["sha256"] for v,w in zip(keys,old["native_key_positions"])) and field_fingerprints(wood.data)==old["bark_fields"],"exact protected wood key bank and bark fields")
  frame=scene.frame_current;scene.frame_set(frame);bpy.context.view_layer.update()
  need(grass_snapshot()==ar["grass_snapshot"] and native_except_meadow(scene,wood)==ar["protected_scene_except_meadow_sha256"],"same actual saved meadow and exact non-meadow rig")
  rows=exact_sites(SPEC[k]);idx=0;far=[];base=[];near=[]
  for row in rows:
   count=22 if row[-1] else 5
   if row[-1]:base.append(idx+1);near.extend(range(idx,idx+count))
   else:far.extend(range(idx,idx+count))
   idx+=count
  grass=scene.objects[OBJ];rest=prior.coords(grass.data);need(len(rest)==idx,"all original rooted blade addresses retained")
  origins=np.empty(len(rest)*3,dtype=np.float32);grass.data.attributes[FLOW].data.foreach_get("vector",origins);origins=origins.reshape(-1,3)
  end=np.empty(len(rest),dtype=np.float32);grass.data.attributes[END].data.foreach_get("value",end)
  checks=[]
  for f in (1,82,233,506,615,640):
   scene.frame_set(f);bpy.context.view_layer.update();ev=grass.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
   try:q=prior.coords(mesh)
   finally:ev.to_mesh_clear()
   age=float(scene["Growth age"]);contact=end<=age-1.e-6
   need(q.shape==rest.shape and np.isfinite(q).all() and np.array_equal(q[far],rest[far]) and np.array_equal(q[base],origins[base]) and (not np.any(contact) or np.max(np.abs(q[contact]-origins[contact]))<2.e-6),"far grass unchanged; near original ground seats fixed and contacted blades fully yield")
   checks.append({"frame":f,"age":age,"native_contact_vertices_yielded":int(contact.sum()),"same_far_vertices":len(far),"same_near_root_centres":len(base),"native_near_displacement_m_max":float(np.max(np.linalg.norm(q[near]-rest[near],axis=1))),"native_near_pose_sha256":prior.digest(q[near].tobytes())})
  scene.frame_set(frame);bpy.context.view_layer.update();need(native_except_meadow(scene,wood)==ar["protected_scene_except_meadow_sha256"] and sha(src)==a.master_sha,"native source bytes unchanged across evaluated dates")
  result={"schema":"anuxeve.rare-tree.grounded-living-meadow-native-reopen.v1","master_sha256":a.master_sha,"species":k,"edition":c["edition"],"source_unchanged":True,"actual_meadow_pose_dates":checks,"protected_wood_and_all_other_scene":True,"scope":"Actual evaluated native grass only; source-equivalent earlier complete tree rig is preserved. New optical approval remains separate."}
  with (a.out/"Native-Meadow-Readback.json").open("x") as f:json.dump(result,f,indent=2,sort_keys=True)
  print("MEADOW_NATIVE_REOPEN "+json.dumps({"species":k,"edition":c["edition"],"frames":[q["frame"] for q in checks]},sort_keys=True),flush=True)
if __name__=="__main__":main()
