#!/usr/bin/env python3
"""Actual new welded native lateral roots on exact current R7 originals.
Sweetgum's original native old keys all stay byte exact; Ginkgo knowingly
adds the separately source-proved physical young root emergence to current
R7 before these two actual lateral grafts (not an assumed actual R8y file).
Original tree, material graphs, donor/host addresses, clocks, cameras,
soil/grass and all earlier native files preserved. Root-only bounded author
or independent stock. No render.
"""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="08 | Living lateral roots and true individual shoulders"
PRIOR="07 | Broad rooted cambial foot and living shoulders"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def data(p,w):need(info(p)==w,"exact original immutable native source "+p.name);return json.loads(p.read_bytes())
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard","cache","old-source-proof"):ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;m=json.loads((P/"source-manifest.json").read_bytes());p=m["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2)and np.__version__=="2.2.4"and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24)and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"exact current stock runtime and actual original distinct native source/output")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in m["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 from grounded_root_relief import source_arrays
 from direct_original_root_fork_geometry_v4 import layout,reshape
 from direct_lateral_root_native_mesh_v2 import mesh_author,generator_state,readsel,edges_of
 from direct_lateral_root_native_stock_check import run as stock
 from ginkgo_young_root_birth_physical_geometry_v2 import reshape as young
 from r5_existing_turf_contact_source import inputs,witness,apply_records
 pa=data(a.prior_author,p["prior_author"]);g0=data(a.prior_guard,p["prior_guard"]);rb=data(a.prior_readback,p["prior_readback"]);g1=data(a.prior_reopen_guard,p["prior_reopen_guard"]);need(g0["result"]==g1["result"]=="success"and g0["mode"]=="author"and g1["mode"]=="reopen"and g0["outputs"][a.prior_author.name]==p["prior_author"]and g1["outputs"][a.prior_readback.name]==p["prior_readback"]and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"]and pa["new_master"]=={"name":p["master_name"],**p["master"]},"actual original R7 broader root-foot native author and independent stock")
 oldnote=bpy.data.texts[PRIOR].as_string();need(all(pa[q]==v for q,v in json.loads(oldnote).items()),"actual prior original native R7 retained")
 geom=data(P/p["geometry_proof"],m["files"][p["geometry_proof"]]);fieldproof=data(P/p["field_proof"],m["files"][p["field_proof"]]);turf=data(P/p["turf_proof"],m["files"][p["turf_proof"]]);turf_stock=data(P/p["turf_stock_proof"],m["files"][p["turf_stock_proof"]]);inventory=data(P/p["native_layer_inventory"],m["files"][p["native_layer_inventory"]]);driver=data(P/p["native_driver_inventory"],m["files"][p["native_driver_inventory"]])
 saved=[q for q in geom["actual_all_source_gate_rows"]if q["kind"]=="saved"];need(len(geom["actual_all_source_gate_rows"])==40 and len(saved)==20 and not geom["failures"]and fieldproof["actual_direct_full_age_source_proof_sha256"]==turf["actual_new_direct_lateral_root_source_proof_sha256"]==m["files"][p["geometry_proof"]]["sha256"]and fieldproof["actual_native_wood_layer_inventory_sha256"]==m["files"][p["native_layer_inventory"]]["sha256"]and turf_stock["actual_direct_lateral_root_turf_proof_sha256"]==m["files"][p["turf_proof"]]["sha256"],"actual exact current full-age source geometry, stock physical chart/inventory and grass proofs")
 refs=None
 if k=="ginkgo":
  y=data(B/p["young_reference_relative"],m["exact_import_file_dependencies"][p["young_reference_relative"]]);refs=y["original_exact_native_root_direction_reference"];need(geom["separate_ginkgo_proven_young_source_composition_sha256"]==m["exact_import_file_dependencies"][p["young_proof_relative"]]["sha256"],"explicit separately source-proven Ginkgo original young correction composition, not actual R8 parent assumed")
 else:need(geom["separate_ginkgo_proven_young_source_composition_sha256"]is None,"Sweetgum exact original already clean early root source")
 oldstage=B/p["old_species_stage"];_,meta,dense,off,flat,roles,hosts=base.source_inputs(k,oldstage,a.cache,a.old_source_proof,p["old_source_proof_sha"]);spec=runpy.run_path(str(oldstage/"botanical_presets.py"))["SPEC"][k];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);wood=s.objects[base.TREE];meadow=s.objects[garden.OBJ];nv=p["wood_vertices"];newnv=geom["actual_native_direct_lateral_root_source_topology"]["vertices"];newfaces=geom["actual_native_direct_lateral_root_source_topology"]["faces"];keys0=wood.data.shape_keys.key_blocks
 need(len(keys0)==20 and len(wood.data.vertices)==(nv if a.mode=="author"else newnv),"actual same original stable source topology and distinct new native vertex count")
 adult=base.key_coords(keys0[19],len(wood.data.vertices))[:nv].copy();params,O,F,M,aff,v=layout(roots,adult,off,flat,roles);need(v==newnv and params==geom["actual_new_lateral_root_socket_params"]and {"offset":digest(O),"indices":digest(F),"roles":digest(M)}==geom["actual_source_topology_sha256"],"actual exact old native direct root sockets and new source topology")
 R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study";R7=B/"paired-native-r7-grounded-trunk-flare-source-study"
 rows,ends4,fine=inputs(k,spec,G,R4);z5=json.loads((R5/f"{k}-r5-actual-existing-turf-contact-proof.json").read_bytes());z6=json.loads((R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json").read_bytes());z7=json.loads((R7/f"{k}-Actual-R7-Broad-Rooted-Foot-Existing-Turf-Contact-Proof.json").read_bytes());ends5=apply_records(rows,ends4,z5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,z6["updated_earlier_root_contact_only_records"]);ends7=apply_records(rows,ends6,z7["actual_earlier_original_blade_contact_rows"]);fade7,w7=witness(spec,rows,ends7);ends8=apply_records(rows,ends7,turf["actual_new_earlier_original_blade_contact_rows"]);fade8,w8=witness(spec,rows,ends8)
 need(w7==turf["actual_old_native_turf_witness"]and w8==turf["actual_new_native_turf_witness"]==turf_stock["actual_new_native_turf_witness"]and digest(ends8)==turf["actual_new_contact_end_sha256"]and np.all(fade8<=fade7)and all(w8[n]==x for n,x in w7.items()if n!="fade_sha256"),"actual old native turf retained except genuine earlier new root contact")
 init=s.frame_current;s.frame_set(init);bpy.context.view_layer.update()
 def state():return {"protected_scene":r4.protected(s,wood,base,garden),"actual_original_bark_graphs":garden.actual_bark_graphs(wood),"old_meadow_fixed":r4.grass_fixed_actor(meadow,base,garden),"prior_note_sha256":hashlib.sha256(oldnote.encode()).hexdigest()}
 before=state();need(before["protected_scene"]==rb["original_exact_scene_state"]["protected_scene"]and before["actual_original_bark_graphs"]==rb["original_exact_scene_state"]["actual_original_bark_graphs"]and before["old_meadow_fixed"]==rb["original_exact_scene_state"]["old_meadow_fixed"],"actual original full nonwood scene and prior material graph, original fixed turf exact")
 def actual_fields():
  b=garden.bark_fields(wood);c=r4.actual_chart(wood,garden,grain);return b,c
 def new_fields_ok():
  b,c=actual_fields();e=fieldproof["actual_new_complete_candidate_field_sha256"];return all(b[n]["sha256"]==e[x]for n,x in (("rest",base.P),("flow",base.D),("birth",base.A))) and c["radial"]["sha256"]==e[grain.RAD]and c["axial"]["sha256"]==e[grain.AX]
 if a.mode=="author":
  need(src.name==p["master_name"]and a.master_sha==p["master"]["sha256"]and s.name==p["stored_scene_name"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"one intended distinct original R7 source author")
  base.verify_topology(wood.data,off,flat,roles);b,c=actual_fields();need(b==rb["actual_native_bark_fields"]and c==rb["actual_native_curvilinear_chart"]and garden.meadow_witness(meadow)==rb["actual_native_grass"]and np.array_equal(garden.get_attr(meadow.data,garden.END,"FLOAT"),fade7),"actual all original native geometry and old bark/grass source exact")
  oldkeys=wood.data.shape_keys;need(len(oldkeys.animation_data.drivers)==len(driver["actual_original_shape_key_drivers"])==19 and all(generator_state(x)["coefficients"]==(0.,1.)for x in oldkeys.animation_data.drivers),"actual original native stock 19 exact identity generator key drivers")
  candidates=[];keyout=[]
  for i,q in enumerate(saved):
   x=base.key_coords(keys0[i],nv);need(digest(x)==q["actual_original_R7_native_sha256"]==rb["actual_new_native_keys"][i]["sha256"],"actual current original R7 native f32 key")
   y=young(x,refs,roots,trunk,hosts,q["age"])[0]if k=="ginkgo"else x;z,detail=reshape(y,params,newnv,q["age"]);need(digest(y)==q["actual_same_original_root_body_after_proven_young_source_sha256"]and digest(z)==q["actual_new_lateral_root_candidate_sha256"]==fieldproof["actual_20_stock_exact_candidate_keys"][i]["actual_stock_candidate_key_sha256"]and np.array_equal(z[hosts],x[hosts]),"actual exact stock-proved original same native tree new physical lateral roots")
   candidates.append(z);keyout.append({"index":i,"age":q["age"],"sha256":digest(z),"actual_original_source_prefix_sha256":digest(y),"actual_old_R7_original_key_sha256":digest(x)})
  native_mesh=mesh_author(wood,s,base,garden,params,O,F,M,candidates,fieldproof,nv)
  if not np.array_equal(fade7,fade8):meadow.data.attributes[garden.END].data.foreach_set("value",fade8)
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();gnew=garden.meadow_witness(meadow);need(state()==before and new_fields_ok()and all(gnew[n]==x for n,x in w8.items()if n in gnew),"actual original nonwood scene, native old material graphs and new physical planted root sources exact")
  b,c=actual_fields();d={"schema":"anuxeve.rare-tree.direct-native-lateral-root-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"original_exact_scene_state":before,"actual_new_native_mesh_source":native_mesh,"actual_new_native_keys":keyout,"actual_new_native_topology_sha256":geom["actual_source_topology_sha256"],"actual_native_bark_fields":b,"actual_native_curvilinear_chart":c,"actual_native_grass":gnew,"actual_direct_root_geometry_proof_sha256":m["files"][p["geometry_proof"]]["sha256"],"actual_new_physical_field_proof_sha256":m["files"][p["field_proof"]]["sha256"],"actual_new_earlier_turf_proof_sha256":m["files"][p["turf_proof"]]["sha256"],"actual_ginkgo_young_geometry_composition_sha256":geom["separate_ginkgo_proven_young_source_composition_sha256"],"scope":"Actual original same R7 tree two new welded rooted lateral branches, true material physical grain charts and existing source turf. Ginkgo separately proven young geometry composition disclosed. No optical acceptance."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dest=a.out/p["new_master_name"];need(not dest.exists(),"distinct fresh native editable output");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"actual original old native file unchanged")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("LATERAL_ROOT_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"actual separately authored new native root stock")
  ar=json.loads(a.author.read_bytes());note=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in note.items())and ar["new_master"]=={"name":src.name,**info(src)}and before==ar["original_exact_scene_state"],"actual independently reopened exact new root note and original protected scene")
  base.verify_topology(wood.data,O,F,M);need([digest(base.key_coords(q,newnv))for q in keys0]==[q["actual_new_lateral_root_candidate_sha256"]for q in saved]==[q["sha256"]for q in ar["actual_new_native_keys"]]and new_fields_ok()and actual_fields()==(ar["actual_native_bark_fields"],ar["actual_native_curvilinear_chart"])and garden.meadow_witness(meadow)==ar["actual_native_grass"],"actual independent native source exact full 20 keys, new physical branch fields and original parent sources")
  mesh=wood.data;native_mesh=ar["actual_new_native_mesh_source"];need(digest(edges_of(mesh))==native_mesh["actual_new_native_edge_order_sha256"] and digest(readsel(mesh.edges))==native_mesh["actual_physical_native_edge_selection_sha256"] and digest(readsel(mesh.vertices))==fieldproof["actual_new_point_selection_sha256"]and digest(readsel(mesh.polygons))==fieldproof["actual_new_face_selection_sha256"]and digest(~readsel(mesh.polygons,"use_smooth"))==fieldproof["actual_new_face_sharp_sha256"] and all(generator_state(x)["coefficients"]==(0.,1.)for x in mesh.shape_keys.animation_data.drivers),"actual independent original/new native edge selections and retained original smooth material tissue plus original key generators")
  frames,anatomy=stock(B/p["stock_script"],m["exact_import_file_dependencies"][p["stock_script"]]["sha256"],s,k,nv,len(roles),fieldproof["actual_original_native_edge_count"],newnv,newfaces,fieldproof["actual_new_complete_edge_count"],params);prev={q["frame"]:q for q in rb["frames"]};need([q["frame"]for q in frames]==list(prev)and all(all(q[x]==prev[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m"))for q in frames),"actual independently evaluated same whole original biology, organ identities and source clock")
  probes=r4.evaluated_grass(s,base,garden,meadow);s.frame_set(init);bpy.context.view_layer.update();need(state()==before and sha(src)==a.master_sha,"actual independent read-only native original tree")
  save(a.out/"Native-Lifecycle-Readback.json",{"schema":"anuxeve.rare-tree.direct-native-lateral-root-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_new_native_keys":ar["actual_new_native_keys"],"actual_new_native_topology_sha256":ar["actual_new_native_topology_sha256"],"actual_native_bark_fields":ar["actual_native_bark_fields"],"actual_native_curvilinear_chart":ar["actual_native_curvilinear_chart"],"actual_native_grass":ar["actual_native_grass"],"actual_grass_contact_motion":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independent original biological life and two new true native rooted lateral branches; visible root shoulders and buried continuation at actual adult dates. No optics/art signoff."});print("LATERAL_ROOT_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
