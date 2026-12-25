#!/usr/bin/env python3
"""Future guarded native author/reopen for the separate first-cycle edition.
Neither import nor source-only review runs native Blender. Calls require a new
root-coordinated no-render slot, the unchanged actual grounded predecessor and
strict independently reviewed isolation. The meadow candidate stays separate.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

EXACT={
 "sweetgum":{"prior":"American-Sweetgum-Grounded-Cambial-Crown-v4.1.blend","sha":"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac","reopen":"cd27bdb71acc8cd58a91114721bd5dd2a51b566076d73a9d7e1bc3cf8d71e137","guard":"af1fd57c06d0fb5b9530ccfab9051efbb14829bde5fabd4259a62881af622531","proof":"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca","new":"American-Sweetgum-First-Cycle-Living-Shoots-v4.1j1.blend","title":"American Sweetgum | First-cycle Living Shoots V4.1j1","edition":"native-v4.1j1","initial":8,"new_count":26,"f82_old_juvenile":22},
 "ginkgo":{"prior":"Autumn-Gold-Ginkgo-Grounded-Cambial-Crown-v5.2.blend","sha":"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0","reopen":"149d8338a16c3f781997af42ab4041a3c849b141a343c161d88beefb8f8c3e45","guard":"dc1b16240fe17616f7c81c1deb8515f5399eade2d8f8707972d7aa2606aaf35a","proof":"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109","new":"Autumn-Gold-Ginkgo-First-Cycle-Living-Shoots-v5.2j1.blend","title":"Autumn Gold Ginkgo | First-cycle Living Shoots V5.2j1","edition":"native-v5.2j1","initial":10,"new_count":21,"f82_old_juvenile":23}}
NOTE="02 | First-cycle living shoots witness"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw_json(p,h):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<900_000 and sha(p)==h,"exact independent actual receipt")
 return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(EXACT),required=True);p.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","juvenile-stage","cache","source-proof","prior-readback","prior-reopen-guard","out"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--master-sha",required=True);p.add_argument("--author-receipt",type=Path);p.add_argument("--author-receipt-sha")
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;c=EXACT[k]
 need(all(q.is_dir() and not q.is_symlink() for q in (a.old_stage,a.grounded_stage,a.juvenile_stage,a.cache,a.out)) and not list(a.out.iterdir()),"fresh native source output")
 sys.path[:0]=[str(a.juvenile_stage.resolve()),str(a.grounded_stage.resolve()),str(a.old_stage.resolve())]
 from botanical_presets import SPEC
 import author_grounded_cambial as prior
 from juvenile_native_operation import apply,protected_scene,get_attr,OLD_ACTORS,PREFIX,OPP,BIRTH,FIRST
 old=raw_json(a.prior_readback,c["reopen"]);rg=raw_json(a.prior_reopen_guard,c["guard"])
 need(old["master_sha256"]==c["sha"] and old["source_unchanged"] is True and old["source_proof_sha256"]==c["proof"] and rg["mode"]=="reopen" and rg["result"]=="success" and rg["outputs"][a.prior_readback.name]==info(a.prior_readback),"exact actual independently reopened earlier grounded source")
 src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"exact actual native input and existing clock")
 grounded_note=bpy.data.texts[prior.NEW_NOTE].as_string()
 def young_actors():
  return [o for o in scene.objects if o.name in OLD_ACTORS or (o.name.startswith(PREFIX) and ("Living alternate " in o.name or "Matched fallen leaves " in o.name))]
 def snapshot():
  result={}
  for o in young_actors():
   mesh=o.data;attrs={}
   for name,t in (("stable_organ_id","INT"),("original_host","INT"),("branch_id","INT"),("spur_id","INT"),("leaf_scale","FLOAT"),("leaf_phase","FLOAT"),("born_age","FLOAT"),("ground_seat","FLOAT_VECTOR"),("rest_angles","FLOAT_VECTOR"),(OPP,"INT"),(BIRTH,"FLOAT"),(FIRST,"FLOAT")):
    v=get_attr(mesh,name,t);attrs[name]={"bytes":v.nbytes,"sha256":prior.digest(v.tobytes())}
   need(len(o.modifiers)==1 and o.modifiers[0].node_group.name.startswith(PREFIX),"only species source-directed first-cycle actors")
   m=o.modifiers[0].node_group
   result[o.name]={"positions_sha256":prior.digest(prior.coords(mesh).tobytes()),"attrs":attrs,"graph":prior.ngraph(m),"ops":[[n.name,n.operation] for n in m.nodes if hasattr(n,"operation")],"anim":prior.anim(o)}
  return json.loads(json.dumps(result,allow_nan=False,sort_keys=True))
 def field_hash(mesh):
  result={}
  for name,label,ch in ((prior.P,"rest",3),(prior.D,"flow",3),(prior.A,"birth",1)):
   t=mesh.attributes[name];v=np.empty(len(t.data)*ch,dtype=np.float32);t.data.foreach_get("vector" if ch==3 else "value",v);result[label]={"bytes":v.nbytes,"sha256":prior.digest(v.tobytes())}
  return result
 if a.mode=="author":
  need(src.name==c["prior"] and a.master_sha==c["sha"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"exact new author scope only")
  result=apply(scene,SPEC[k],a.old_stage,a.cache,a.source_proof,c["proof"])
  result.update({"edition":c["edition"],"previous_readback_sha256":c["reopen"],"grounded_note_sha256":hashlib.sha256(grounded_note.encode()).hexdigest(),"juvenile_snapshot":snapshot()})
  scene.name=c["title"];bpy.data.texts.new(NOTE).write(json.dumps(result,sort_keys=True,indent=2)+"\n")
  dest=a.out/c["new"];need(not dest.exists() and dest.resolve()!=src,"new separate editable first-cycle edition")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
  need(dest.is_file() and sha(src)==c["sha"],"prior master unchanged")
  result["new_master"]={"name":dest.name,**info(dest)}
  with (a.out/c["new"].replace(".blend",".author.json")).open("x") as f:json.dump(result,f,sort_keys=True,separators=(",",":"))
  print("JUVENILE_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":c["edition"],"master":result["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==c["new"] and scene.name==c["title"] and a.author_receipt is not None and a.author_receipt_sha is not None,"exact new first-cycle native reopen only")
  ar=raw_json(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string())
  need(all(nt[k]==ar[k] for k in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["prior_master_sha256"]==c["sha"] and ar["grounded_note_sha256"]==hashlib.sha256(grounded_note.encode()).hexdigest(),"exact actual new source and preserved earlier native provenance")
  wood=scene.objects[prior.TREE];keys=wood.data.shape_keys.key_blocks;nv=prior.CONF[k]["nv"]
  need(len(keys)==20 and all(prior.digest(prior.key_coords(q,nv).tobytes())==w["sha256"] for q,w in zip(keys,old["native_key_positions"])) and field_hash(wood.data)==old["bark_fields"],"identical exact grounded structural bank and bark")
  initial_frame=scene.frame_current;bpy.context.view_layer.update()
  need(protected_scene(scene,wood)==ar["protected_except_first_cycle_sha256"] and snapshot()==ar["juvenile_snapshot"],"same actual saved first-cycle actors and exact protected rest of scene")
  actors=young_actors()
  rowmap={}
  for o in actors:
   rowmap[o.name]={name:get_attr(o.data,name,kind) for name,kind in (("stable_organ_id","INT"),("original_host","INT"),(OPP,"INT"),(FIRST,"FLOAT"))}
  initial_ids={int(q["index"]) for q in ar["plan"]["corrected_original_nursery"]};new_ids={int(q["index"]) for q in ar["plan"]["new_juvenile_rows"]}
  need(len(initial_ids)==10 and len(new_ids)==c["new_count"] and set(initial_ids).isdisjoint(new_ids),"exact first-cycle stable identities")
  results=[]
  for f in (1,82,111,170,196,233,506,615,640):
   scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
   tree=wood.evaluated_get(dep);m=tree.to_mesh()
   try:xyz=prior.coords(m)
   finally:tree.to_mesh_clear()
   need(len(xyz)==nv and np.all(np.isfinite(xyz)),"actual evaluated original surface")
   count_n=count_new=count_litter=0;dots=[];matched=set()
   for inst in dep.object_instances:
    if not inst.is_instance or inst.parent is None:continue
    name=inst.parent.original.name
    if name not in rowmap:continue
    if "Matched fallen leaves " in name:count_litter+=1;continue
    initial=name in OLD_ACTORS
    if initial:count_n+=1
    else:count_new+=1
    if f not in (1,82,111):continue
    q=rowmap[name];pos=np.asarray(inst.matrix_world.translation,dtype=np.float64);ids=q["original_host"];dif=np.linalg.norm(xyz[ids]-pos,axis=1)
    near=np.flatnonzero(dif<.00020);need(len(near)==1,"actual attached petiole seat must be unique exact source location")
    i=int(near[0]);x=int(q["stable_organ_id"][i]);need(x not in matched,"exact one visible stable leaf identity");matched.add(x)
    direction=np.asarray(inst.matrix_world.to_3x3()@Vector((0.,1.,0.)),dtype=np.float64)[:2];side=(xyz[ids[i]]-xyz[q[OPP][i]])[:2].astype(np.float64)
    d=float(direction@side/(max(np.linalg.norm(direction),1.e-12)*max(np.linalg.norm(side),1.e-12)));dots.append(d);need(d>.95,"actual native moving petiole must face out from actual live ring")
   if f==1:need(count_n==c["initial"] and count_new==0 and count_litter==0,"original actual initial count unchanged, no premature new leaves")
   if f==82:need(count_n==10 and count_new==10 and count_litter==0 and len(matched)==20,"actual new juvenile leaf stations, original nursery identities intact")
   if f==196:need(count_n==count_new==0 and count_litter==10+c["new_count"],"first-cycle leaves actually become matching local litter through winter")
   if f>=233:need(count_n==count_new==count_litter==0,"first-cycle actors never recolonize mature years")
   results.append({"frame":f,"age":float(scene["Growth age"]),"season_clock":float(scene["Season clock"]),"native_nursery_leaf_instances":count_n,"native_new_juvenile_leaf_instances":count_new,"native_first_cycle_litter_instances":count_litter,"native_unique_radial_attach_ids":sorted(matched),"native_horizontal_radial_dot_min":min(dots) if dots else None})
  scene.frame_set(initial_frame);bpy.context.view_layer.update();need(protected_scene(scene,wood)==ar["protected_except_first_cycle_sha256"] and snapshot()==ar["juvenile_snapshot"] and sha(src)==a.master_sha,"all actual source bytes and original protected scene preserved")
  result={"schema":"anuxeve.rare-tree.first-cycle-juvenile-native-reopen.v1","master_sha256":a.master_sha,"species":k,"edition":c["edition"],"source_unchanged":True,"native_first_cycle_dates":results,"protected_all_other_native_scene":True,"scope":"Actual evaluated first-cycle seat directions and counts, original mature geometry/clocks protected. Native optics remain separate."}
  with (a.out/"Native-First-Cycle-Readback.json").open("x") as f:json.dump(result,f,sort_keys=True,indent=2)
  print("JUVENILE_NATIVE_REOPEN "+json.dumps({"species":k,"edition":c["edition"],"frames":[q["frame"] for q in results]},sort_keys=True),flush=True)
if __name__=="__main__":main()
