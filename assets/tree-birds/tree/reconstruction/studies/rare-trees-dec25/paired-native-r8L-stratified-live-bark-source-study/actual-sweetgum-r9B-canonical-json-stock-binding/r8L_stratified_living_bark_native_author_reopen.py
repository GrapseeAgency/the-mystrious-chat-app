#!/usr/bin/env python3
"""Exact existing actual R8L native bark-only additive author / independent stock.
No original shape key, actual root, material role2+, donor, camera, ground,
phenology, or rig change. A freshly embedded source-derived atlas is the
only addition. No Blender render, no external resource or transfer."""
from __future__ import annotations
import argparse,hashlib,json,inspect,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="09 | Irregular living longitudinal bark layers"
PRIOR="08 | Living lateral roots and true individual shoulders"
def need(q,m):
 if not bool(q):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def data(p,pin):need(info(p)==pin,"exact immutable source "+p.name);return json.loads(p.read_bytes())
def bytesha(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard"):ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;manifest=json.loads((P/"source-manifest.json").read_bytes());p=manifest["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2) and np.__version__=="2.2.4" and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24) and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"exact existing guarded stock source, distinct output")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in manifest["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 import r7_native_bark_stratified_atlas_v2 as atlas
 from native_r8L_bark_age_driver import bind as bind_age,sample as sample_age,stock as rooted_stock
 prior=data(a.prior_author,p["prior_author"]);g0=data(a.prior_guard,p["prior_guard"]);rb=data(a.prior_readback,p["prior_readback"]);g1=data(a.prior_reopen_guard,p["prior_reopen_guard"])
 need(g0["result"]==g1["result"]=="success"and g0["mode"]=="author"and g1["mode"]=="reopen"and g0["outputs"][a.prior_author.name]==p["prior_author"] and g1["outputs"][a.prior_readback.name]==p["prior_readback"] and rb["master_sha256"]==p["master"]["sha256"] and rb["source_unchanged"] and g0["outputs"][p["master_name"]]==p["master"] and prior["new_master"]=={"name":p["master_name"],**p["master"]},"actual prior R8L exact native author and independent stock")
 old=bpy.data.texts[PRIOR].as_string();need(all(prior[q]==v for q,v in json.loads(old).items()),"actual older embedded source retained")
 proof=data(B/p["atlas_proof_relative"],manifest["exact_import_file_dependencies"][p["atlas_proof_relative"]]);rgba,proof0=atlas.field(k);proof0["numpy"]=np.__version__;need(proof0==proof,"actual native stock exact atlas algorithm and authored geometric layer data")
 wood=s.objects[base.TREE];nv=len(wood.data.vertices);init=s.frame_current;deps=manifest["exact_import_file_dependencies"];geom=data(B/p["r8L_geometry_relative"],deps[p["r8L_geometry_relative"]]);fld=data(B/p["r8L_field_relative"],deps[p["r8L_field_relative"]]);an0=rb["anatomy_in_editable"];need(nv==p["wood_vertices"]+96 and an0["native_new_direct_lateral_root_welds"]==2 and an0["native_connected_components"]==1 and an0["native_boundary_edges"]==0 and geom["actual_source_topology_sha256"]==rb["actual_new_native_topology_sha256"]and prior["actual_direct_root_geometry_proof_sha256"]==deps[p["r8L_geometry_relative"]]["sha256"]and prior["actual_new_physical_field_proof_sha256"]==deps[p["r8L_field_relative"]]["sha256"],"actual exact new real R8L topology and physical branch chart")
 st,ct,fl,rl=base.topology(wood.data);O=np.r_[st.astype(np.int64),int(st[-1])+int(ct[-1])].astype(np.int64);need({"offset":bytesha(O),"indices":bytesha(fl),"roles":bytesha(rl)}==rb["actual_new_native_topology_sha256"],"actual exact original current R8L native topology and material source")
 def exact_state():
  return {"wood_topology":[bytesha(x)for x in base.topology(wood.data)],"actual_original_native_keys":[bytesha(base.key_coords(q,nv))for q in wood.data.shape_keys.key_blocks],"bark_fields":garden.bark_fields(wood),"chart":r4.actual_chart(wood,garden,grain),"old_grass":garden.meadow_witness(s.objects[garden.OBJ]),"protected_scene":r4.protected(s,wood,base,garden),"old_note_sha256":hashlib.sha256(old.encode()).hexdigest()}
 def image_read(im):
  need(im is not None and im.packed_file and list(im.size)==proof["dimensions_px"] and im.colorspace_settings.name=="Non-Color" and not im.is_float,"exact native packed authored non-color physical map")
  q=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(q);b=np.rint(np.clip(q,0,1)*255).astype(np.uint8).reshape(rgba.shape)
  need(np.array_equal(b,rgba),"actual authored layer physical packed pixel equality")
  return {"map_bytes":int(len(im.packed_file.data)),"packed_file_sha256":hashlib.sha256(im.packed_file.data).hexdigest(),"actual_native_packed_pixels_sha256":bytesha(b),"actual_image":im.name}
 def graph_read(im):
  o={}
  for i,m in enumerate(wood.data.materials):
   o[str(i)]={"graph":garden.graph_digest(m.node_tree)}
   if i<2:
    ts=[n for n in m.node_tree.nodes if n.bl_idname=="ShaderNodeTexImage"];need(len(ts)==3 and all(n.image==im and n.extension=="REPEAT" and n.interpolation=="Linear"for n in ts) and not any(n.bl_idname in("ShaderNodeTexVoronoi","ShaderNodeTexNoise")for n in m.node_tree.nodes),"actual physical tangent-chart material and no fake cellular noise")
    o[str(i)]["actual_native_chart_image_references"]=len(ts)
  return o
 s.frame_set(init);bpy.context.view_layer.update();before=exact_state()
 need(before["actual_original_native_keys"]==[q["sha256"]for q in rb["actual_new_native_keys"]]and before["bark_fields"]==rb["actual_native_bark_fields"] and before["chart"]==rb["actual_native_curvilinear_chart"]and before["old_grass"]==rb["actual_native_grass"]and before["protected_scene"]==rb["original_exact_scene_state"]["protected_scene"],"actual all original native wood age keys, chart, grass and non-target scene retained")
 if a.mode=="author":
  need(src.name==p["master_name"]and s.name==p["stored_scene_name"] and a.master_sha==p["master"]["sha256"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"actual distinct R8L organic bark author only")
  old_graph=garden.actual_bark_graphs(wood);need(old_graph==rb["original_exact_scene_state"]["actual_original_bark_graphs"],"exact original R8L old polygon-like bark material")
  im=atlas.build_existing_chart(wood,s,k,rgba);driver=bind_age(wood,s,True);img=image_read(im)
  s.frame_set(506);bpy.context.view_layer.update();age_witness=sample_age(wood,s,bpy.context.evaluated_depsgraph_get(),506);s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();graphs=graph_read(im)
  need(exact_state()==before and all(graphs[q]["graph"]==v for q,v in old_graph.items()if int(q)>1),"actual unchanged existing anatomy, all age clock source, old roots, original field, and fine branch materials")
  d={"schema":"anuxeve.rare-tree.r8L-stratified-living-bark-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"physical_atlas_source_sha256":deps[p["atlas_proof_relative"]]["sha256"],"original_exact_scene_state":before,"actual_packed_physical_atlas":img,"actual_native_material_graphs":graphs,"actual_live_native_bark_driver_bindings":driver,"actual_native_bark_age_sample_f506":age_witness,"scope":"Actual additive R8L same anatomy and real source lineage; newly authored physically layered longitudinal bark texture, not a photo scan. Native stock and matched visual acceptance separate."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n")
  dest=a.out/p["new_master_name"];need(not dest.exists(),"immutable prior native master")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
  need(dest.is_file()and sha(src)==a.master_sha,"actual distinct native output; old source exact")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("R8L_BARK_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"actual independent new native scene reopen only")
  ar=json.loads(a.author.read_bytes());note=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in note.items())and ar["new_master"]=={"name":src.name,**info(src)}and ar["prior_native_sha256"]==p["master"]["sha256"] and before==ar["original_exact_scene_state"],"actual independently reopened native new bark lineage")
  im=bpy.data.images[ar["actual_packed_physical_atlas"]["actual_image"]];img=image_read(im);graphs=graph_read(im);need(img==ar["actual_packed_physical_atlas"] and graphs==ar["actual_native_material_graphs"],"actual independently read native encoded map and material graph exact")
  driver=bind_age(wood,s);need(driver==ar["actual_live_native_bark_driver_bindings"],"independently actual native bark age property still exact");frames,anatomy,ages=rooted_stock(B/p["stock_script"],deps[p["stock_script"]]["sha256"],s,k,p["wood_vertices"],an0["native_surface_faces"]-94,fld["actual_original_native_edge_count"],nv,an0["native_surface_faces"],fld["actual_new_complete_edge_count"],geom["actual_new_lateral_root_socket_params"],wood);prev={q["frame"]:q for q in rb["frames"]};need([q["frame"]for q in frames]==list(prev)and all(all(q[x]==prev[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m"))for q in frames),"actual 11 original evaluated lifespan dates unchanged")
  anatomy=json.loads(json.dumps(anatomy,sort_keys=True,allow_nan=False));need(anatomy==an0,"actual independent full canonical JSON R8L anatomy; every numeric value exact, tuple/list source representation normalized");need(next(q for q in ages if q["frame"]==506)==ar["actual_native_bark_age_sample_f506"],"actual independent full prior author f506 age witness exact");s.frame_set(init);bpy.context.view_layer.update();need(exact_state()==before and sha(src)==a.master_sha,"actual read-only source unchanged")
  save(a.out/"Native-Lifecycle-Readback.json",{"schema":"anuxeve.rare-tree.r8L-stratified-living-bark-native-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_packed_physical_atlas":img,"actual_native_material_graphs":graphs,"actual_live_native_bark_driver_bindings":driver,"actual_native_bark_age_samples":ages,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independent native authored atlas, all exact old surface and rooted lifecycle preserved. No art approval."})
  print("R8L_BARK_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
