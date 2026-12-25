#!/usr/bin/env python3
"""Future guarded author/reopen of exact asymmetric grounded root and bark.
Native time and source allocation remain root-owned; no render or native
launch by this source preparation. Earlier V5.2/V4.1 remain immutable; meadow
and juvenile studies remain independent. Only actual previous local source
and exact authenticated source proof accepted.
"""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy

EXACT={
 "ginkgo":{"name":"Autumn-Gold-Ginkgo-Grounded-Cambial-Crown-v5.2.blend","sha":"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0","readback":"149d8338a16c3f781997af42ab4041a3c849b141a343c161d88beefb8f8c3e45","guard":"dc1b16240fe17616f7c81c1deb8515f5399eade2d8f8707972d7aa2606aaf35a","old_proof":"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109","new_proof":"05bef6ec9e8e4401a2552f9e890c6dfcb0021f68ad8795b3cdc978696617639f","new":"Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend","title":"Autumn Gold Ginkgo | Asymmetric Grounded Crown V5.2r2","edition":"native-v5.2r2"},
 "sweetgum":{"name":"American-Sweetgum-Grounded-Cambial-Crown-v4.1.blend","sha":"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac","readback":"cd27bdb71acc8cd58a91114721bd5dd2a51b566076d73a9d7e1bc3cf8d71e137","guard":"af1fd57c06d0fb5b9530ccfab9051efbb14829bde5fabd4259a62881af622531","old_proof":"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca","new_proof":"98b234bfe687fc0c3949908b46d2e0b4eae44ebf8cbaebd7ea9130fe9ee2cda2","new":"American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend","title":"American Sweetgum | Asymmetric Grounded Crown V4.1r2","edition":"native-v4.1r2"}}
NOTE="02 | Asymmetric rooted shoulders and bark"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw_json(p,h):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<200_000 and sha(p)==h,"exact independent input/source receipt")
 return json.loads(p.read_bytes())
def data_hash(x):
 b=np.ascontiguousarray(x,dtype=np.float32).tobytes();return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(EXACT),required=True);p.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","cache","old-source-proof","new-source-proof","prior-readback","prior-reopen-guard","out"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--master-sha",required=True);p.add_argument("--author-receipt",type=Path);p.add_argument("--author-receipt-sha")
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;c=EXACT[k];src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"actual exact native input and unchanged growth/season clock")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()),"fresh separate native output")
 sys.path[:0]=[str(a.asymmetric_stage.resolve()),str(a.grounded_stage.resolve()),str(a.old_stage.resolve())]
 import author_grounded_cambial as prior
 from grounded_root_relief import source_arrays,verify_unchanged
 from asymmetric_root_burial import bury_at_age
 from asymmetric_bark_fields import local_fields
 from asymmetric_bark_shader import build_bark
 cfg=prior.CONF[k]
 old=raw_json(a.prior_readback,c["readback"]);rr=raw_json(a.prior_reopen_guard,c["guard"]);newproof=raw_json(a.new_source_proof,c["new_proof"])
 need(old["master_sha256"]==c["sha"] and old["source_unchanged"] is True and old["source_proof_sha256"]==c["old_proof"] and rr["mode"]=="reopen" and rr["result"]=="success" and rr["outputs"][a.prior_readback.name]==info(a.prior_readback) and newproof["actual_prior_master_sha256"]==c["sha"] and newproof["species"]==k,"exact authentic current native source and proposed geometry proof")
 bank=newproof["final_key_and_midpoint_replay"];measure=bank["bark_fields"];verified=bank["keys"]
 proof,meta,dense,off,flat,roles,hosts=prior.source_inputs(k,a.old_stage,a.cache,a.old_source_proof,c["old_proof"])
 wood=scene.objects[prior.TREE];keys=wood.data.shape_keys.key_blocks;nv=cfg["nv"];need(len(keys)==20 and len(verified)==20,"exact full original grounded native bank")
 prior.verify_topology(wood.data,off,flat,roles);roots,ids,trunk,allowed=source_arrays(meta,dense,off,flat);tips=np.asarray([i for q in roots for i in q["rings"][-1]],dtype=np.int32)
 initial_frame=scene.frame_current;scene.frame_set(initial_frame);bpy.context.view_layer.update();guard=prior.protected_scene(scene,wood)
 original_note=bpy.data.texts[prior.ORIGINAL_NOTE].as_string();grounded_note=bpy.data.texts[prior.NEW_NOTE].as_string()
 old_protected=old["protected_scene_sha256"];need(guard==old_protected,"unchanged exact native protected canopy, organ, terrain, clock and camera graph")
 def attrs():
  result=[]
  for name,ch in ((prior.P,3),(prior.D,3),(prior.A,1)):
   field=wood.data.attributes[name];need(field.domain=="POINT" and field.data_type==("FLOAT_VECTOR" if ch==3 else "FLOAT"),"exact native bark attribute")
   q=np.empty(nv*ch,dtype=np.float32);field.data.foreach_get("vector" if ch==3 else "value",q);result.append(q.reshape(nv,3) if ch==3 else q)
  return tuple(result)
 def bark_witness():
  out=[]
  for m in wood.data.materials:
   nt=m.node_tree;nodes=nt.nodes;special=[]
   need(sum(q.bl_idname=="ShaderNodeBump" for q in nodes)==1 and not any(q.bl_idname=="ShaderNodeTexVoronoi" for q in nodes),"actual single combined longitudinal bark bump, no slab cells")
   for q in sorted(nodes,key=lambda q:q.name):
    s={"node":q.name}
    for a0 in ("operation","noise_dimensions","blend_type","interpolation_type","attribute_name","attribute_type"):
     if hasattr(q,a0):s[a0]=getattr(q,a0)
    if q.bl_idname=="ShaderNodeValToRGB":s["color_ramp"]=[[v.position,list(v.color)] for v in q.color_ramp.elements];s["ramp_interpolation"]=q.color_ramp.interpolation
    special.append(s)
   dr=nt.animation_data.drivers;need(len(dr)==1 and dr[0].driver.expression=="v" and dr[0].driver.variables[0].targets[0].id==scene and dr[0].driver.variables[0].targets[0].data_path=='["Growth age"]',"exact actual physical wood age driver")
   out.append({"material":m.name,"graph":prior.ngraph(nt),"special_node_properties":special,"diffuse_color":list(m.diffuse_color)})
  return hashlib.sha256(json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
 if a.mode=="author":
  need(src.name==c["name"] and a.master_sha==c["sha"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"only exact local actual grounded predecessor")
  old_fields=attrs();need(all(data_hash(x)==measure[label]["old"]==old["bark_fields"][label] for label,x in zip(("rest","flow","birth"),old_fields)),"actual prior exact saved bark fields")
  adult_before=adult_after=None;witness=[]
  for i,(age,key) in enumerate(zip(prior.AGES,keys)):
   q=prior.key_coords(key,nv);expected=verified[i]
   need(age==expected["age"] and prior.digest(q.tobytes())==expected["old_sha"]==old["native_key_positions"][i]["sha256"],"actual original grounded saved key coordinates")
   new=bury_at_age(q,roots,k,allowed,trunk,age);diff=verify_unchanged(q,new,allowed,hosts);need(np.array_equal(q[tips],new[tips]) and len(diff)==expected["changed"] and prior.digest(new.tobytes())==expected["new_sha"],"exact independently verified asymmetric root and transition source")
   if i==0:need(np.array_equal(q,new),"initial living nursery form exact")
   if i==len(keys)-1:adult_before=q;adult_after=new
   if len(diff):key.data.foreach_set("co",new.reshape(-1))
   witness.append({"key":key.name,"sha256":expected["new_sha"]})
  new_fields,field_w=local_fields(meta,dense,adult_before,adult_after,*old_fields)
  need(field_w==bank["local_field_witness"] and all(data_hash(x)==measure[label]["new"] for label,x in zip(("rest","flow","birth"),new_fields)),"exact independently verified local update, actual unrelated fields unchanged")
  build_bark(wood.data,scene,k,new_fields)
  prior.verify_topology(wood.data,off,flat,roles);scene.frame_set(initial_frame);bpy.context.view_layer.update()
  need(prior.protected_scene(scene,wood)==guard and bpy.data.texts[prior.ORIGINAL_NOTE].as_string()==original_note and bpy.data.texts[prior.NEW_NOTE].as_string()==grounded_note,"actual original organ mesh, previous grounded note, camera, meadow and clock unchanged")
  result={"schema":"anuxeve.rare-tree.asymmetric-root-bark-native-author.v1","species":k,"edition":c["edition"],"prior_master_sha256":c["sha"],"prior_readback_sha256":c["readback"],"source_proof_sha256":c["new_proof"],"protected_scene_sha256":guard,"original_grounded_note_sha256":hashlib.sha256(grounded_note.encode()).hexdigest(),"keys":witness,"bark_fields":{label:data_hash(x) for label,x in zip(("rest","flow","birth"),attrs())},"bark_graph_sha256":bark_witness(),"local_field_witness":field_w,"scope":"Existing roots physically seated, exact intact distal tips, all actual anatomy/seasonal rig retained; warmer single-bump weathered bark; native beauty remains separate."}
  scene.name=c["title"];bpy.data.texts.new(NOTE).write(json.dumps(result,indent=2,sort_keys=True)+"\n")
  dest=a.out/c["new"];need(not dest.exists() and dest.resolve()!=src,"distinct new additive editable master")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file() and sha(src)==c["sha"],"actual new master and original unchanged")
  result["new_master"]={"name":dest.name,**info(dest)}
  with (a.out/c["new"].replace(".blend",".author.json")).open("x") as f:json.dump(result,f,sort_keys=True,indent=2)
  print("ASYMMETRIC_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":c["edition"],"master":result["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==c["new"] and scene.name==c["title"] and a.author_receipt is not None and a.author_receipt_sha is not None,"actual distinct new native reopen")
  ar=raw_json(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(nt[k]==ar[k] for k in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["prior_master_sha256"]==c["sha"] and ar["source_proof_sha256"]==c["new_proof"] and ar["original_grounded_note_sha256"]==hashlib.sha256(grounded_note.encode()).hexdigest(),"exact new editable and prior preserved provenance")
  for i,key in enumerate(keys):
   q=prior.key_coords(key,nv);need(prior.digest(q.tobytes())==verified[i]["new_sha"]==ar["keys"][i]["sha256"],"actual all saved new keys")
  need(all(data_hash(x)==measure[label]["new"]==ar["bark_fields"][label] for label,x in zip(("rest","flow","birth"),attrs())) and bark_witness()==ar["bark_graph_sha256"],"actual persisted root-scale bark fields and node graph")
  prev=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_lifecycle_check")
  frames,anatomy=prev["check"](scene,k,nv)
  scene.frame_set(initial_frame);bpy.context.view_layer.update();need(prior.protected_scene(scene,wood)==guard==ar["protected_scene_sha256"] and sha(src)==a.master_sha,"unchanged source and all preceding protected scene")
  result={"schema":"anuxeve.rare-tree.asymmetric-root-bark-native-reopen.v1","species":k,"edition":c["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"source_proof_sha256":c["new_proof"],"protected_scene_sha256":guard,"native_key_positions":ar["keys"],"bark_fields":ar["bark_fields"],"bark_graph_sha256":ar["bark_graph_sha256"],"anatomy_in_editable":anatomy,"frames":frames,"scope":"Actual all original lifecycle dates and revised asymmetrically seated root/bark source. Native beauty and grade appearance remain separate."}
  with (a.out/"Native-Lifecycle-Readback.json").open("x") as f:json.dump(result,f,sort_keys=True,indent=2)
  print("ASYMMETRIC_NATIVE_REOPEN "+json.dumps({"species":k,"edition":c["edition"],"frames":[q["frame"] for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
