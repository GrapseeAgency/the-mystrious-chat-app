#!/usr/bin/env python3
"""Exact current actual R8L same rooted original tree with physically supported
living petioles, separate additive live-rest field and exact old native
flight return, original rest/host/donor/clock data unchanged. One bounded
root-coordinated native author or independent stock, no native render."""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="09 | Living petioles and original flight return"
PRIOR="08 | Living lateral roots and true individual shoulders"
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def raw(p,w):need(info(p)==w,"exact immutable original source "+p.name);return json.loads(p.read_bytes())
def save(p,d):
 with p.open("x")as f:json.dump(d,f,sort_keys=True,indent=2);f.write("\n")
def gh(base,nt):
 z={"graph":base.ngraph(nt),"actual_node_ops":[[n.name,*[getattr(n,a,None)for a in ("operation","data_type","input_type")]]for n in sorted(nt.nodes,key=lambda n:n.name)]};return hashlib.sha256(json.dumps(z,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard","cache","old-source-proof"):ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;m=json.loads((P/"source-manifest.json").read_bytes());p=m["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2)and np.__version__=="2.2.4"and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24)and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"actual exact original native R8L source and distinct fresh output")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in m["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 from native_physically_seated_petiole_author_reopen import actor_name,attr,fields,expected_angles,actor_structure
 from live_seated_petiole_handoff import ATTR,PREFIX,HANDOFF,protected,install
 from native_r8L_life_with_petioles_stock import run as stock_with_samples
 from grounded_root_relief import source_arrays
 from direct_original_root_fork_geometry_v4 import layout
 pa=raw(a.prior_author,p["prior_author"]);pg=raw(a.prior_guard,p["prior_guard"]);rb=raw(a.prior_readback,p["prior_readback"]);rg=raw(a.prior_reopen_guard,p["prior_reopen_guard"])
 need(pa["new_master"]=={"name":p["master_name"],**p["master"]}and rb["source_unchanged"] and rb["master_sha256"]==p["master"]["sha256"] and pg["result"]==rg["result"]=="success"and pg["outputs"][a.prior_author.name]==p["prior_author"]and rg["outputs"][a.prior_readback.name]==p["prior_readback"],"actual exact original R8L native parent/stock")
 oldnote=bpy.data.texts[PRIOR].as_string();need(all(pa[n]==x for n,x in json.loads(oldnote).items()),"actual existing R8L rooted native prior source note")
 rebind=raw(P/p["rebind_proof"],m["files"][p["rebind_proof"]]);deps=m["exact_import_file_dependencies"];earlier=raw(B/p["original_r7_rebind_relative"],deps[p["original_r7_rebind_relative"]]);handoff=raw(B/p["original_r7_handoff_relative"],deps[p["original_r7_handoff_relative"]]);whole=raw(B/p["old_whole_proof_relative"],deps[p["old_whole_proof_relative"]]);local=raw(B/p["old_local_proof_relative"],deps[p["old_local_proof_relative"]]);geom=raw(B/p["r8L_geometry_relative"],deps[p["r8L_geometry_relative"]]);fld=raw(B/p["r8L_field_relative"],deps[p["r8L_field_relative"]]);oldnv=p["wood_vertices"]
 need(not rebind["held"]and len(rebind["all_39_actual_saved_and_midpoint_source_rows"])==39 and all(x["all_live_current_donors_foreign_root_disjoint"]for x in rebind["all_39_actual_saved_and_midpoint_source_rows"])and rebind["actual_current_R8L_native_source"]["actual_R8L_native_master_sha256"]==p["master"]["sha256"]and rebind["actual_current_R8L_native_source"]["actual_R8L_native_readback_sha256"]==p["prior_readback"]["sha256"]and rebind["actual_earlier_R7_original_petiole_full_disjoint_source_proof_sha256"]==deps[p["original_r7_rebind_relative"]]["sha256"]and rebind["actual_R8L_direct_topology_and_root_motion_source_proof_sha256"]==deps[p["r8L_geometry_relative"]]["sha256"]==pa["actual_direct_root_geometry_proof_sha256"]and earlier["actual_previous_whole_wood_petioles_source_sha256"]==deps[p["old_whole_proof_relative"]]["sha256"]and whole["remaining_known_strict_candidate_intersection_in_accepted_samples"]==0 and local["all_accepted_strict_local_crossing_rows"]==0 and whole["actual_previous_strict_local_source_proof"]==deps[p["old_local_proof_relative"]]and handoff["actual_current_R7_live_root_disjoint_rebind_sha256"]==deps[p["original_r7_rebind_relative"]]["sha256"]and handoff["actual_return_to_exact_original_flight_at_normalized_fall_fraction"]==HANDOFF and handoff["actual_original_selected_rows"]==whole["accepted_after_local_and_whole_source_gate"]==rebind["actual_original_accepted_live_rows"],"actual exact independently reopened R8L same root/wood source and separate all-39 live original donor physical disjoint proof and prior continuous original flight endpoints")
 oldstage=B/p["old_species_stage"];_,meta,dense,off,flat,roles,hosts=base.source_inputs(k,oldstage,a.cache,a.old_source_proof,p["old_source_proof_sha"]);wood=s.objects[base.TREE];mesh=wood.data;nv=len(mesh.vertices);keys=mesh.shape_keys.key_blocks;need(nv==oldnv+96 and len(keys)==20,"actual exact original native R8L two new rooted physical lateral branches")
 roots,_,_,_=source_arrays(meta,dense,off,flat);params,O,F,M,aff,v=layout(roots,base.key_coords(keys[19],nv)[:oldnv].copy(),off,flat,roles);need(v==nv and params==geom["actual_new_lateral_root_socket_params"]and {"offset":digest(O),"indices":digest(F),"roles":digest(M)}==geom["actual_source_topology_sha256"]==rb["actual_new_native_topology_sha256"],"actual original directly welded R8L native topology exactly rederived")
 base.verify_topology(mesh,O,F,M);h=[digest(base.key_coords(q,nv))for q in keys];need(h==[q["sha256"]for q in rb["actual_new_native_keys"]]==rebind["actual_current_R8L_native_source"]["actual_exact_R8L_key_sha256"],"actual original current native R8L full wood key bank unchanged")
 leaves,repro=raw(a.cache/"Original-Organ-Rows.json",p["original_organ_records"]);spec=runpy.run_path(str(oldstage/"botanical_presets.py"))["SPEC"][k];target=[]
 for v in range(4):
  n=f"{k}-Final-Native-Cohort-{v}-Living-Seated-Rest-Angles.json";rel=p["old_petiole_stage"]+"/"+n;records=raw(B/rel,deps[rel]);need(whole["accepted_exact_new_native_actor_rest_fields"][n]==deps[rel],"actual exact previous accepted physically supported source angles")
  if not records:continue
  rows=[q for q in leaves if q["kind"]=="leaf"and q["variant"]==v and q["spur"]!=-1];old,new=expected_angles(rows,records);target.append((v,n,rows,old,new,records))
 need(sum(len(q[-1])for q in target)==whole["accepted_after_local_and_whole_source_gate"],"all exact accepted real original physical petiole correction rows")
 names=[actor_name(q[0])for q in target];init=s.frame_current;s.frame_set(init);bpy.context.view_layer.update();before=protected(s,wood,base,names);meadow=s.objects[garden.OBJ]
 def original_root():
  return {"bark":garden.bark_fields(wood),"chart":r4.actual_chart(wood,garden,grain),"grass":garden.meadow_witness(meadow),"wood_keys":[digest(base.key_coords(q,nv))for q in keys]}
 expectedroot={"bark":rb["actual_native_bark_fields"],"chart":rb["actual_native_curvilinear_chart"],"grass":rb["actual_native_grass"],"wood_keys":h};need(original_root()==expectedroot,"actual exact current R8L physical root, bark, meadow and native keys")
 poses={}
 if a.mode=="author":
  need(src.name==p["master_name"]and a.master_sha==p["master"]["sha256"]and s.name==p["stored_scene_name"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"actual separated exact current rooted R8L native source")
  for v,n,rows,old,new,records in target:
   o=s.objects[actor_name(v)];f0=actor_structure(wood,o,v,k,rows,base);need(np.array_equal(attr(o.data,"rest_angles","FLOAT_VECTOR"),old),"actual earlier original living angles physically retained")
   oldgroup=o.modifiers[0].node_group;oldhash=gh(base,oldgroup);drv=base.anim(o);info0=install(o,s,new,spec,base);o.data.update()
   need(fields(o.data)==f0 and np.array_equal(attr(o.data,"rest_angles","FLOAT_VECTOR"),old)and np.array_equal(attr(o.data,ATTR,"FLOAT_VECTOR"),new)and gh(base,bpy.data.node_groups[info0["original_group"]])==oldhash and base.anim(o)==drv,"actual unchanged original rest/source fields and prior native graph, exact new living orientation only")
   poses[o.name]={"all_original_actor_fields_exact":f0,"actual_new_living_rest_sha256":digest(new),"actual_original_group":oldgroup.name,"actual_original_group_graph_sha256":oldhash,"actual_new_group":o.modifiers[0].node_group.name,"actual_new_live_and_flight_group_graph_sha256":gh(base,o.modifiers[0].node_group),"actual_original_actor_driver":drv,"source_records":deps[p["old_petiole_stage"]+"/"+n],"accepted_original_changed_live_pose_rows":len(records)}
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();need(protected(s,wood,base,names)==before and original_root()==expectedroot and sha(src)==a.master_sha,"actual exact root/body, original old actor source fields and earlier original material/clock protected")
  d={"schema":"anuxeve.rare-tree.r8L-live-supported-petiole-handoff-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"actual_prior_R8L_native_note_sha256":hashlib.sha256(oldnote.encode()).hexdigest(),"actual_protected_original_scene_sha256":before,"actual_original_root_and_wood_source":expectedroot,"actual_native_live_petiole_actor_witnesses":poses,"actual_exact_live_root_disjoint_rebind_sha256":m["files"][p["rebind_proof"]]["sha256"],"actual_exact_original_flight_return_source_sha256":deps[p["original_r7_handoff_relative"]]["sha256"],"actual_original_selected_living_rows":whole["accepted_after_local_and_whole_source_gate"],"scope":"Actual original R8L same whole native tree. Exact original rest, host, donor, phase/size/flight translation and old landing retained; additive physically corrected living pose smoothly returns to original rotation during actual fall. No complete optical/flight-collision acceptance."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dest=a.out/p["new_master_name"];need(not dest.exists(),"fresh exact native source");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"original older native source preserved")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("LIVE_PETIOLE_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"actual independently reopened new living native source")
  ar=json.loads(a.author.read_bytes());nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[n]==v for n,v in nt.items())and ar["new_master"]=={"name":src.name,**info(src)}and ar["actual_protected_original_scene_sha256"]==before and ar["actual_original_root_and_wood_source"]==expectedroot,"actual separate new native source notes and exact original whole tree source")
  for v,n,rows,old,new,records in target:
   o=s.objects[actor_name(v)];rec=ar["actual_native_live_petiole_actor_witnesses"][o.name];need(fields(o.data)==rec["all_original_actor_fields_exact"]and np.array_equal(attr(o.data,"rest_angles","FLOAT_VECTOR"),old)and np.array_equal(attr(o.data,ATTR,"FLOAT_VECTOR"),new)and digest(new)==rec["actual_new_living_rest_sha256"]and gh(base,bpy.data.node_groups[rec["actual_original_group"]])==rec["actual_original_group_graph_sha256"]and gh(base,o.modifiers[0].node_group)==rec["actual_new_live_and_flight_group_graph_sha256"]and json.loads(json.dumps(base.anim(o),sort_keys=True,allow_nan=False))==rec["actual_original_actor_driver"],"actual independently reopened exact original source fields, current new physically supported live field and exact old/new original graph")
   poses[o.name]=rec
  frames,anatomy,samples=stock_with_samples(B/p["stock_script"],deps[p["stock_script"]]["sha256"],s,k,oldnv,len(roles),fld["actual_original_native_edge_count"],nv,len(M),fld["actual_new_complete_edge_count"],params,spec,target,attr);prev={q["frame"]:q for q in rb["frames"]};need([q["frame"]for q in frames]==list(prev)and all(all(q[x]==prev[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m","wood_bounds_m"))for q in frames),"actual independently reopened all original growth clock, same canopy/wood/landing origins and original biological instance population")
  need(anatomy==rb["anatomy_in_editable"],"actual original independently reopened both real R8L physical lateral root anatomy retained exactly");s.frame_set(init);bpy.context.view_layer.update();need(protected(s,wood,base,names)==before and original_root()==expectedroot and sha(src)==a.master_sha,"actual read-only independent current native original source")
  save(a.out/"Native-Lifecycle-Readback.json",{"schema":"anuxeve.rare-tree.r8L-live-supported-petiole-handoff-native-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"actual_original_root_and_wood_source":expectedroot,"actual_protected_original_scene_sha256":before,"actual_native_live_petiole_actor_witnesses":poses,"actual_sampled_native_live_and_old_flight_pose_witness":samples,"actual_original_selected_living_rows":whole["accepted_after_local_and_whole_source_gate"],"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independent native original source and selected real live/old-flight matrices in existing 506/585 dates. Actual beauty and comprehensive falling collision separate."});print("LIVE_PETIOLE_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
