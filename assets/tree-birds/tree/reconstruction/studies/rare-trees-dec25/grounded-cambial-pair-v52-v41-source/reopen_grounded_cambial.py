#!/usr/bin/env python3
"""Independent read-only stock Blender reopen of the new grounded cambium master.
Use the exact earlier native readback routine for the same old underlying rig.
No render, no native save and no modification of prior master or source.
"""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
SELF=Path(__file__).resolve().parent
if str(SELF) not in sys.path:sys.path.insert(0,str(SELF))
from author_grounded_cambial import CONF,TREE,NEW_NOTE,ORIGINAL_NOTE,source_inputs,verify_topology,protected_scene,key_coords,digest,sha,raw,need
from grounded_bark import P,D,A
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(CONF),required=True)
 for n in ("source-stage","cache","source-proof","author-receipt","out"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("source-proof-sha","master-sha","author-receipt-sha"):p.add_argument("--"+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);cfg=CONF[a.species];f=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and f.name==cfg["new_name"] and sha(f)==a.master_sha and scene.name==cfg["title"] and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"exact new native grounded individual")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()),"fresh native readback only")
 auth=raw(a.author_receipt,96_000);need(digest(auth)==a.author_receipt_sha,"exact independent actual native author receipt")
 ar=json.loads(auth);rev=json.loads(bpy.data.texts[NEW_NOTE].as_string())
 need(all(ar[k]==v for k,v in rev.items()) and ar["native_master"]==f.name and ar["native_master_sha256"]==a.master_sha and ar["native_master_bytes"]==f.stat().st_size and
    rev["edition"]==cfg["new_edition"] and rev["species"]==a.species and rev["prior_portable_master_sha256"]==cfg["prior_sha"] and
    rev["source_proof_sha256"]==a.source_proof_sha and rev["prior_source_manifest_sha256"]==cfg["manifest_sha"],"actual revision and prior original author lineage")
 need(digest(bpy.data.texts[ORIGINAL_NOTE].as_string().encode())==rev["original_provenance_sha256"],"exact original provenance source note preserved")
 proof,meta,dense,off,flat,roles,hosts=source_inputs(a.species,a.source_stage,a.cache,a.source_proof,a.source_proof_sha)
 wood=scene.objects[TREE];mesh=wood.data;keys=mesh.shape_keys.key_blocks;need(len(keys)==20 and len(mesh.vertices)==cfg["nv"],"same original editable shape key bank")
 verify_topology(mesh,off,flat,roles)
 frame=scene.frame_current;scene.frame_set(frame);bpy.context.view_layer.update();need(protected_scene(scene,wood)==rev["protected_scene_sha256"],"actual saved unchanged source organ data, geometry, cameras, rig and clocks")
 key_witness=[]
 for i,k in enumerate(keys):
  h=digest(key_coords(k,cfg["nv"]).tobytes());need(h==proof["keys"][i]["new_key_sha256"]==rev["key_positions"][i]["sha256"] and k.name==rev["key_positions"][i]["key"],"actual persisted source-derived complete key bytes")
  key_witness.append({"key":k.name,"sha256":h})
 attrs={}
 for name,label,k,channels in ((P,"rest","FLOAT_VECTOR",3),(D,"flow","FLOAT_VECTOR",3),(A,"birth","FLOAT",1)):
  at=mesh.attributes[name];need(at.domain=="POINT" and at.data_type==k,"persistent native bark attribute")
  data=np.empty(cfg["nv"]*channels,dtype=np.float32);at.data.foreach_get("vector" if channels==3 else "value",data)
  r={"bytes":data.nbytes,"sha256":digest(data.tobytes())};need(r==proof["bark_fields"][label],"exact saved bark field values");attrs[label]=r
 for i,m in enumerate(mesh.materials):
  nt=m.node_tree;nodes=nt.nodes;need(m.name.startswith(f"Historical wood {i} |") and not any(n.bl_idname=="ShaderNodeTexVoronoi" for n in nodes) and sum(n.bl_idname=="ShaderNodeBump" for n in nodes)==2 and
   {n.attribute_name for n in nodes if n.bl_idname=="ShaderNodeAttribute"}=={P,D,A},"actual retained role and shallow direction-dependent noncellular bark")
  dr=nt.animation_data.drivers;need(len(dr)==1 and dr[0].driver.expression=="v" and dr[0].driver.variables[0].targets[0].id==scene and dr[0].driver.variables[0].targets[0].data_path=='["Growth age"]',"actual bark responds only to actual age, not seasonal color clock")
 # The original exact independent native check consumes original unchanged
 # provenance, root IDs, morphology, stable organ rows, geometry-node actors
 # and eleven actual season/growth frames. Never call its old filename gate.
 prev=runpy.run_path(str(a.source_stage/"reopen_rare_tree.py"),run_name="original_locked_native_check")
 frames,anatomy=prev["check"](scene,a.species,cfg["nv"])
 scene.frame_set(frame);bpy.context.view_layer.update();need(protected_scene(scene,wood)==rev["protected_scene_sha256"] and sha(f)==a.master_sha,"same exact protected rig after native evaluation, file unchanged")
 out={"schema":"anuxeve.rare-tree.grounded-cambial-native-reopen.v1","species":a.species,"edition":cfg["new_edition"],"master_sha256":a.master_sha,"source_unchanged":True,"source_proof_sha256":a.source_proof_sha,"protected_scene_sha256":rev["protected_scene_sha256"],"native_key_positions":key_witness,"bark_fields":attrs,"anatomy_in_editable":anatomy,"frames":frames,"scope":"Actual native reopen of source-derived grounded anatomy, protected existing rig and eleven original actual lifecycle dates. No shaded pixels or final app proof."}
 with (a.out/"Native-Lifecycle-Readback.json").open("x") as o:json.dump(out,o,sort_keys=True,indent=2)
 print("RARE_NATIVE_READBACK "+json.dumps({"frames":[q["frame"] for q in frames],"species":a.species,"edition":cfg["new_edition"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
