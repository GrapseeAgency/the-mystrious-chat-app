#!/usr/bin/env python3
"""Separate native author / fresh stock reopen for the source-gated Ginkgo fan spurs.
Only this new edition may be saved. The original garden is retained. No render.
"""
from __future__ import annotations
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="04 | True Ginkgo short shoots and fan seats"
TITLE="Autumn Gold Ginkgo | Pachycaulous Fan Spurs V5.2r3s1"
ED="native-v5.2r3s1-fan-spurs"
NAME="Autumn-Gold-Ginkgo-Fan-Spurs-v5.2r3s1.blend"
DATES=[1,82,233,382,447,506,552,572,585,615,640]
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def read(p,h):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<500_000 and sha(p)==h,"exact independently pinned prior source input")
 return json.loads(p.read_bytes())
def saved_json(p,v):
 with p.open("x") as f:json.dump(v,f,indent=2,sort_keys=True)
def actual_fan_pairs(scene,sp,accepted,proof,source_rows,wood,litterproof):
 old=source_rows[0];orig={int(r["index"]):r for r in old if r["branch"] in accepted and r["spur"]==30000*r["branch"]}
 need(len(orig)==25069 and litterproof["full_accepted_live_fans"]==25069,"exact original source stable live fan identities")
 sets=[]
 for prefix in ("Leaf and falling cohort","Own last-fall litter"):
  litter=prefix=="Own last-fall litter";ids=[];angles=[]
  selected={x for x in orig if not litter or x%4==0}
  for v in range(4):
   o=scene.objects[f"{prefix} {v}"];m=o.data;uid=sp.get_attr(m,"stable_organ_id");br=sp.get_attr(m,"branch_id");h=sp.get_attr(m,"original_host");e=sp.get_attr(m,sp.EFFECTIVE);a=sp.get_attr(m,"rest_angles")
   need(np.array_equal(sp.prior.coords(m),wood[e]),"actual native rest actor coordinates use effective original cap addresses")
   if litter:
    earlier=litterproof["actual_existing_litter_source_groups"][str(v)]
    need(len(uid)==earlier["count"] and np.all(uid%4==0) and sp.digest(uid)==earlier["stable_organ_id"]["sha256"] and sp.digest(h)==earlier["original_host"]["sha256"],"actual original r3 intentionally sampled litter stable IDs and historical native addresses retained")
   t=o.modifiers[0].node_group;samples=[n for n in t.nodes if n.bl_idname=="GeometryNodeSampleIndex" and n.data_type=="FLOAT_VECTOR" and n.domain=="POINT"]
   need(len(samples)==1 and len(samples[0].inputs["Index"].links)==1,"one actual on-wood native sample")
   src=samples[0].inputs["Index"].links[0].from_node
   need(src.bl_idname=="GeometryNodeInputNamedAttribute" and src.data_type=="INT" and src.inputs["Name"].default_value==sp.EFFECTIVE,"actual live and litter sampling now uses the editable effective cap address")
   for i,x in enumerate(uid):
    z=int(x)
    if z not in selected:
     need(int(h[i])==int(e[i]),"all unrelated original native organ addresses retain identity")
     continue
    q=orig[z];need(int(br[i])==q["branch"] and int(h[i])==q["host"] and q["variant"]==v,"exact original stable fan ID and historical host unchanged")
    ids.append((z,int(br[i]),int(h[i]),int(e[i])));angles.append(a[i].copy())
  si=np.asarray(ids,dtype=np.int32);an=np.asarray(angles,dtype=np.float32);ix=np.argsort(si[:,0]);si=si[ix];an=an[ix]
  count=litterproof["actual_existing_accepted_litter_sample_count"] if litter else proof["actual_fan_cap_seats"]["actual_original_fan_leaves"]
  hh=litterproof["accepted_litter_cap_mapping_i32le_sha256"] if litter else proof["actual_fan_cap_seats"]["fan_attachment_address_sha256"]
  aa=litterproof["accepted_litter_angles_f32le_sha256"] if litter else proof["actual_fan_cap_seats"]["final_native_rest_angle_sha256"]
  need(len(si)==len(np.unique(si[:,0]))==count and set(map(int,si[:,0]))==selected and sp.digest(si)==hh and sp.digest(an)==aa,"actual whole live or exact original sampled native litter cap and rest angle bytes independently matched")
  sets.append((si,an))
 mask=sets[0][0][:,0]%4==0
 need(np.array_equal(sets[0][0][mask],sets[1][0]) and np.array_equal(sets[0][1][mask],sets[1][1]),"actual preserved original sampled litter matches its original associated live leaf subset exactly; no new duplicate old-litter population")
 return {"actual_live_fan_count":len(sets[0][0]),"actual_sampled_litter_fan_count":len(sets[1][0]),
  "actual_effective_address_sha256":sp.digest(sets[0][0]),"actual_rest_angles_sha256":sp.digest(sets[0][1]),
  "actual_sampled_litter_effective_address_sha256":sp.digest(sets[1][0]),"actual_sampled_litter_angles_sha256":sp.digest(sets[1][1])}
def actual_macro_fans(scene,sp,plan,wood):
 # A distinct real spur from the accepted set, not the former unmodified
 # macro axis. Actual native cap coordinates are used to read the original
 # real per-instance transforms without expanding any canopy geometry.
 expected={int(q["index"]):q for q in plan["same_original_four_fan_source_rows"]};rows={}
 for v in sorted({q["variant"] for q in expected.values()}):
  name=f"Leaf and falling cohort {v}";ob=scene.objects[name];me=ob.data
  attrs={k:sp.get_attr(me,k) for k in ("stable_organ_id","branch_id","original_host",sp.EFFECTIVE,"leaf_scale","leaf_phase","born_age")}
  for i,k in enumerate(attrs["stable_organ_id"]):
   if int(k) not in expected:continue
   q=expected[int(k)]
   need(q["variant"]==v and int(attrs["branch_id"][i])==q["branch"] and int(attrs["original_host"][i])==q["host"] and abs(float(attrs["leaf_scale"][i])-q["scale"])<1e-6 and abs(float(attrs["leaf_phase"][i])-q["phase"])<1e-6 and abs(float(attrs["born_age"][i])-q["age"])<1e-6,"actual source four old stable fan records")
   e=int(attrs[sp.EFFECTIVE][i]);need(e in plan["actual_original_spur_ring_ids"][-1] and int(k) not in rows,"actual distinct accepted old cap ring")
   rows[int(k)]=(name,e)
 need(set(rows)==set(expected) and len({q[1] for q in rows.values()})==4,"four separately seated living leaves on the original six-sided cap")
 out=[]
 for f in plan["proposed_dates"]:
  scene.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();ev=wood.evaluated_get(d);m=ev.to_mesh()
  try:
   x=sp.prior.coords(m).astype(np.float64);T=np.array(ev.matrix_world,dtype=np.float64);v=x@T[:3,:3].T+T[:3,3]
  finally:ev.to_mesh_clear()
  attached={};count=0
  for a in d.object_instances:
   if not a.is_instance or a.parent is None:continue
   n=a.parent.original.name
   if not n.startswith("Leaf and falling cohort "):continue
   count+=1
   M=a.matrix_world;pos=np.asarray(M.translation,dtype=np.float64)
   hits=[k for k,(name,e) in rows.items() if n==name and np.linalg.norm(pos-v[e])<=.00015 and np.max(np.abs(np.asarray(M.to_scale(),dtype=np.float64)-expected[k]["scale"]))<.00007]
   if not hits:continue
   need(len(hits)==1 and hits[0] not in attached,"actual native attached fan maps uniquely to old ID/new retained cap seat")
   k=hits[0];attached[k]={"effective_original_cap_vertex":rows[k][1],"attachment_error_m":float(np.linalg.norm(pos-v[rows[k][1]])),"scale":float(np.mean(M.to_scale()))}
  need((f==506 and count==78312 and set(attached)==set(rows)) or (f==615 and count==0 and not attached),"actual native source-selected live attached summer fan group and true winter bare tips with unchanged foliage count")
  cap=v[np.asarray(plan["actual_original_spur_ring_ids"][-1],dtype=np.int32)]
  out.append({"frame":int(f),"actual_whole_normal_live_fans":count,"actual_selected_native_fans":{str(k):v for k,v in sorted(attached.items())},"actual_cap_world_position":cap.mean(axis=0).tolist()})
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","garden-stage","meadow-stage","optional-ground-stage","new-stage","cache","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"actual exact original scene clocks and stock Blender")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=src.parent,"distinct fresh output only")
 sys.path[:0]=[str(q.resolve()) for q in (a.new_stage,a.garden_stage,a.asymmetric_stage,a.grounded_stage,a.meadow_stage,a.optional_ground_stage,a.old_stage)]
 import ginkgo_pachycaulous_native_operation as sp
 mf=json.loads((a.new_stage/"source-manifest.json").read_bytes());pins=mf["files"];p=mf["actual_parent"]
 def j(n):return read(a.new_stage/n,pins[n]["sha256"])
 proof=j("Ginkgo-Pachycaulous-Final-Source-Proof.json");accepted=j("Ginkgo-Pachycaulous-Accepted-Axis-IDs.json");bark=j("Ginkgo-Pachycaulous-Native-Bark-Field-Stock-Proof.json");plan=j("Ginkgo-Pachycaulous-Short-Shoot-Macro-Plan.json");litterproof=j("Ginkgo-Pachycaulous-Existing-Litter-Subsample-Proof.json")
 oldar=read(a.prior_author,p["author"]["sha256"]);oldag=read(a.prior_author_guard,p["author_guard"]["sha256"]);rb=read(a.prior_readback,p["reopen"]["sha256"]);rg=read(a.prior_reopen_guard,p["reopen_guard"]["sha256"])
 need(oldar["new_master"]=={"name":sp.MASTER_NAME,**p["master"]} and oldag["result"]=="success" and oldag["mode"]=="author" and oldag["outputs"][a.prior_author.name]==info(a.prior_author) and rb["master_sha256"]==sp.MASTER and rb["source_unchanged"] is True and rg["result"]=="success" and rg["mode"]=="reopen" and rg["outputs"][a.prior_readback.name]==info(a.prior_readback),"actual same independently reopened fine-root garden")
 oldgarden=bpy.data.texts[sp.EARLIER_NOTE].as_string();garden=json.loads(oldgarden);need(all(garden[q]==oldar[q] for q in garden),"all exact previous native fine-root and meadow source note retained")
 wood=scene.objects[sp.prior.TREE];nv=len(wood.data.vertices);need(nv==529964,"actual same original native welded wood")
 initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update()
 if a.mode=="author":
  need(src.name==sp.MASTER_NAME and a.master_sha==sp.MASTER and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"distinct previously approved garden parent only")
  w=sp.apply(scene,a.old_stage,a.cache,a.old_source_proof,accepted,proof,rb)
  source_rows=json.loads((a.cache/"Original-Organ-Rows.json").read_bytes());w["actual_native_fan_pairs"]=actual_fan_pairs(scene,sp,set(accepted["axis_ids"]),proof,source_rows,sp.prior.key_coords(wood.data.shape_keys.key_blocks[-1],nv),litterproof)
  del source_rows
  b=w["actual_native_bark_local_fields"];need(all(b[k]==v for k,v in bark["new_candidate_hashes"].items()) and b["local_changed_direction_vertices"]==bark["changed_flow_vertices"],"actual native local bark values exactly match independent stock NumPy replay of source proof")
  w.update({"edition":ED,"species":"ginkgo","final_source_proof_sha256":pins["Ginkgo-Pachycaulous-Final-Source-Proof.json"]["sha256"],"accepted_source_axes_sha256":pins["Ginkgo-Pachycaulous-Accepted-Axis-IDs.json"]["sha256"],"candidate_native_bark_proof_sha256":pins["Ginkgo-Pachycaulous-Native-Bark-Field-Stock-Proof.json"]["sha256"]})
  scene.name=TITLE;bpy.data.texts.new(NOTE).write(json.dumps(w,sort_keys=True,indent=2)+"\n")
  dest=a.out/NAME;need(not dest.exists(),"fresh separate new native master")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
  need(dest.is_file() and sha(src)==sp.MASTER,"actual additively saved native source and unchanged previous original")
  w["new_master"]={"name":dest.name,**info(dest)};saved_json(a.out/NAME.replace(".blend",".author.json"),w)
  print("TRUE_SPUR_NATIVE_AUTHOR "+json.dumps({"species":"ginkgo","edition":ED,"master":w["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==NAME and scene.name==TITLE and a.author_receipt and a.author_receipt_sha,"independent actual new native master reopen")
  ar=read(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(nt[k]==ar[k] for k in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["actual_r3_parent_master_sha256"]==sp.MASTER and ar["actual_r3_stock_readback_sha256"]==sp.READBACK and ar["final_source_proof_sha256"]==pins["Ginkgo-Pachycaulous-Final-Source-Proof.json"]["sha256"],"exact actual separate author source and native lineage")
  keys=wood.data.shape_keys.key_blocks
  predicted=[q["candidate_shape_key_sha256"] for q in proof["final_20_19_key_witnesses"] if q["kind"]=="saved_key"]
  actual=[sp.digest(sp.prior.key_coords(q,nv)) for q in keys]
  need(actual==predicted==[q["sha256"] for q in ar["native_key_positions"]],"all actual original twenty new local spur shape keys independently reproduced")
  need(sp.protected_scene(scene,wood)==ar["protected_scene_sha256"] and hashlib.sha256(oldgarden.encode()).hexdigest()==ar["earlier_root_garden_note_sha256"],"all unchanged root garden, unrelated fine branch surface, clocks, cameras, original native source retained")
  fields={k:sp.digest(sp.get_attr(wood.data,n)) for k,n in (("rest",sp.prior.P),("flow",sp.prior.D),("birth",sp.prior.A))}
  need(fields==bark["new_candidate_hashes"] and all(fields[k]==ar["actual_native_bark_local_fields"][k] for k in fields),"actual new native directional bark source bytes")
  scar={n:{"bytes":sp.get_attr(wood.data,n).nbytes,"sha256":sp.digest(sp.get_attr(wood.data,n))} for n in (sp.FLAG,sp.DIST,sp.PHASE)}
  need(scar==proof["actual_spur_scar_field_hashes"]==ar["native_spur_scar_source_fields"] and sp.graph_digest(wood.data.materials[3].node_tree)==ar["actual_spur_material_graph_sha256"],"actual new local scar field and true native shader stored")
  need(sp.actor_snapshot(scene)==ar["native_actor_fields"],"actual exact stored new existing stable organ point records and native actor node graphs")
  for n,b in ar["retained_original_fan_node_groups"].items():
   t=bpy.data.node_groups[b["backup_name"]];main=scene.objects[n].modifiers[0].node_group
   need(t.use_fake_user and sp.graph_no_name(t)==b["old_graph_sha256"] and sp.graph_no_name(main)==b["new_graph_sha256"] and [q.identifier for q in main.interface.items_tree if q.item_type=="SOCKET"]==b["original_interface_identifiers"],"original full native fan graph retained and original active native clock interface identity")
  _,meta,dense,off,flat,roles,_=sp.prior.source_inputs("ginkgo",a.old_stage,a.cache,a.old_source_proof,"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109")
  sp.prior.verify_topology(wood.data,off,flat,roles);rows=json.loads((a.cache/"Original-Organ-Rows.json").read_bytes())
  fans=actual_fan_pairs(scene,sp,set(accepted["axis_ids"]),proof,rows,sp.prior.key_coords(keys[-1],nv),litterproof);need(fans==ar["actual_native_fan_pairs"],"actual source retained sampled litter and live fan exact from author to independent reopen")
  del rows,meta,dense,off,flat,roles
  stock=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_native_stock")["check"]
  frames,anatomy=stock(scene,"ginkgo",nv);old={q["frame"]:q for q in rb["frames"]}
  need([q["frame"] for q in frames]==DATES,"same actual original eleven native stages")
  for q in frames:
   past=old[q["frame"]];need(all(q[k]==past[k] for k in ("growth_age","season_clock","native_organ_counts","root_anchor_camera")),"same existing actual growth, seasonal population and stable portrait root framing")
  macro=actual_macro_fans(scene,sp,plan,wood);scene.frame_set(initial);bpy.context.view_layer.update()
  need(sp.protected_scene(scene,wood)==ar["protected_scene_sha256"] and sha(src)==a.master_sha,"independent actual native reopened without modifying saved source")
  w={"schema":"anuxeve.rare-tree.ginkgo-true-fan-spur-native-reopen.v1","species":"ginkgo","edition":ED,"source_unchanged":True,"master_sha256":a.master_sha,"actual_r3_parent_master_sha256":sp.MASTER,"actual_r3_stock_readback_sha256":sp.READBACK,"author_receipt_sha256":a.author_receipt_sha,"final_source_proof_sha256":ar["final_source_proof_sha256"],"protected_scene_sha256":ar["protected_scene_sha256"],"native_key_positions":ar["native_key_positions"],"local_bark_fields":fields,"native_spur_scar_source_fields":scar,"actual_native_fan_pairs":fans,"actual_native_macro_fan_witness":macro,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual native 20-key original closed wood and original organ identities, same season counts, effective physically separated original cap seats and native summer/winter sample transforms. No shaded native macro, no photorealism or app claim."}
  saved_json(a.out/"Native-Lifecycle-Readback.json",w)
  print("TRUE_SPUR_NATIVE_REOPEN "+json.dumps({"species":"ginkgo","edition":ED,"frames":DATES},sort_keys=True),flush=True)
if __name__=="__main__":main()
