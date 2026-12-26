#!/usr/bin/env python3
"""Additive native existing leaf rest field only, real original branch seats
and exact donor/clock/flight. Prior actual stock R5 source; independent
native stock reopen. No launch on import or source-file replacement.
"""
import argparse,hashlib,inspect,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="07 | Living petioles at their original wood seats"
PRIOR_NOTE="05 | Rounded original root bodies and living fissures"
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def raw(p,expected):
 need(p.is_file()and not p.is_symlink()and info(p)==expected,"exact immutable source record "+p.name);return json.loads(p.read_bytes())
def save(p,d):
 with p.open("x")as f:json.dump(d,f,sort_keys=True,indent=2)
def actor_name(v):return f"Leaf and falling cohort {v}"
def attr(m,n,t):
 a=m.attributes[n];need(a.domain=="POINT"and a.data_type==t,"exact old leaf point field "+n)
 vec=t=="FLOAT_VECTOR";v=np.empty(len(a.data)*(3 if vec else 1),np.int32 if t=="INT"else np.float32);a.data.foreach_get("vector"if vec else"value",v)
 return v.reshape(-1,3)if vec else v
def protected(s,wood,base,names):
 # Old guard includes every nonwood mesh, leaves, camera, lights, world,
 # every source GN group and material graph. Only exact target cohort's
 # rest_angles vector excluded. Here include ALL wood materials too.
 code=inspect.getsource(base.protected_scene)
 def one(a,b):
  nonlocal code
  need(code.count(a)==1,"exact existing original protection definition anchor");code=code.replace(a,b)
 one("def protected_scene(s,wood):","def protected_petioles(s,wood):")
 one(" excluded={m.name for m in wood.data.materials}"," excluded=set()")
 one("   for k in ATTRS:\n    if k in o.data.attributes:","   for k in ATTRS:\n    if k=='rest_angles' and o.name in PETIOLE_TARGETS:continue\n    if k in o.data.attributes:")
 ns=dict(vars(base),PETIOLE_TARGETS=set(names));exec(compile(code,"exact_original_scene_protection_except_targeted_native_rest_angles.py","exec"),ns)
 return ns["protected_petioles"](s,wood)
def fields(m):
 return {n:{"bytes":v.nbytes,"sha256":digest(v)}for n,v in ((n,attr(m,n,t))for n,t in (("stable_organ_id","INT"),("branch_id","INT"),("original_host","INT"),("spur_id","INT"),("born_age","FLOAT"),("leaf_phase","FLOAT"),("leaf_scale","FLOAT"),("rest_angles","FLOAT_VECTOR"),("ground_seat","FLOAT_VECTOR")))}
def expected_angles(rows,records):
 old=np.asarray([[q["tilt"],q["roll"],q["spin"]]for q in rows],np.float32);new=old.copy();index={q["index"]:i for i,q in enumerate(rows)};need(len(index)==len(rows),"unique original stable native leaf IDs")
 seen=set()
 for row in records:
  i=row[0];need(i not in seen and i in index,"sealed original existing distinct leaf ID");seen.add(i);j=index[i];need(np.array_equal(old[j],np.asarray(row[1],np.float32)),"actual exact prior source rest angle values")
  new[j]=np.asarray(row[2],np.float32);need(np.any(new[j]!=old[j]),"genuine source physical seat rotation")
 return old,new
def actor_structure(wood,o,variant,k,rs,base):
 m=o.data;need(o.type=="MESH"and len(m.vertices)==len(rs)and len(o.modifiers)==1 and o.modifiers[0].type=="NODES","actual original editable source leaf point actor")
 nt=o.modifiers[0].node_group;need(nt and nt.name=="Live seat, season and wind | "+o.name,"exact original living leaf/source seasonal node group")
 attrs={n.inputs["Name"].default_value for n in nt.nodes if n.bl_idname=="GeometryNodeInputNamedAttribute"};need({"original_host","rest_angles","leaf_phase","leaf_scale","born_age","ground_seat"}<=attrs,"actual original physical native leaf host, original angles and fall target fields")
 need(any(n.bl_idname=="GeometryNodeSampleIndex" for n in nt.nodes)and any(n.bl_idname=="FunctionNodeEulerToRotation"for n in nt.nodes)and any(n.bl_idname=="GeometryNodeInstanceOnPoints"for n in nt.nodes),"same original actual live geometry and instance Euler orientation graph")
 need(any(n.bl_idname=="GeometryNodeObjectInfo" and n.inputs["Object"].default_value==wood for n in nt.nodes),"same original actual growing and wind-supported native wood object")
 need(any(n.bl_idname=="GeometryNodeObjectInfo" and n.inputs["Object"].default_value and n.inputs["Object"].default_value.name==f"True {k} leaf {variant} | lamina and veins"for n in nt.nodes),"same true original species variant donor geometry")
 expected={"stable_organ_id":("INT","index"),"branch_id":("INT","branch"),"original_host":("INT","host"),"spur_id":("INT","spur"),"born_age":("FLOAT","age"),"leaf_phase":("FLOAT","phase"),"leaf_scale":("FLOAT","scale")}
 for n,(ty,key)in expected.items():need(np.array_equal(attr(m,n,ty),np.asarray([q[key]for q in rs],np.int32 if ty=="INT"else np.float32)),"actual exact original source cohort field "+n)
 return fields(m)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","r5-stage","new-stage","cache","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out"):ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;src=Path(bpy.data.filepath).resolve();s=bpy.context.scene;need(bpy.app.version==(4,3,2)and sha(src)==a.master_sha and(s.frame_start,s.frame_end,s.render.fps)==(1,640,24),"exact actual Blender stock and unchanged original lifecycle")
 need(a.out.is_dir()and not a.out.is_symlink()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"fresh distinct local output")
 sys.path[:0]=[str(q.resolve())for q in (a.new_stage,a.r5_stage,a.grounded_stage,a.old_stage)]
 import author_grounded_cambial as base
 m=json.loads((a.new_stage/"source-manifest.json").read_bytes());p=m["actual_parents"][k]
 priorar=raw(a.prior_author,p["author"]);priorag=raw(a.prior_author_guard,p["author_guard"]);rb=raw(a.prior_readback,p["reopen"]);rg=raw(a.prior_reopen_guard,p["reopen_guard"]);need(priorar["new_master"]=={"name":p["name"],**p["master"]}and rb["source_unchanged"]is True and rb["master_sha256"]==p["master"]["sha256"]and priorag["outputs"][a.prior_author.name]==info(a.prior_author)and rg["outputs"][a.prior_readback.name]==info(a.prior_readback)and rg["result"]==priorag["result"]=="success","actual proven R5 independent saved geometry source, exact native prior receipts")
 previous=bpy.data.texts[PRIOR_NOTE].as_string();nt=json.loads(previous);need(all(nt[q]==priorar[q]for q in nt),"actual exact earlier native R5 source note")
 _,meta,dense,off,flat,roles,hosts=base.source_inputs(k,a.old_stage,a.cache,a.old_source_proof,p["old_source_proof_sha256"]);wood=s.objects[base.TREE];mesh=wood.data;keys=mesh.shape_keys.key_blocks;nv=len(mesh.vertices);need(nv==p["wood_vertices"]and len(keys)==20,"original same native wood topology")
 base.verify_topology(mesh,off,flat,roles);h=[digest(base.key_coords(q,nv))for q in keys];need(h==[q["sha256"]for q in rb["native_key_positions"]],"exact actual native all original geometry retained")
 proof=raw(a.new_stage/p["whole_proof"],m["files"][p["whole_proof"]]);local=raw(a.new_stage/p["local_proof"],m["files"][p["local_proof"]]);need(proof["actual_native_master"]==local["master_sha256"]==p["master"]["sha256"] and proof["remaining_known_strict_candidate_intersection_in_accepted_samples"]==0 and local["all_accepted_strict_local_crossing_rows"]==0 and proof["actual_previous_strict_local_source_proof"]==info(a.new_stage/p["local_proof"]),"actual original native full source contact and accepted corrected original leaf rotations")
 source=raw(a.cache/"Original-Organ-Rows.json",p["original_organ_records"]);leaves,repro=source;initial=s.frame_current;s.frame_set(initial);bpy.context.view_layer.update();target=[]
 for v in range(4):
  n=f"{k}-Final-Native-Cohort-{v}-Living-Seated-Rest-Angles.json";records=raw(a.new_stage/n,m["files"][n]);need(proof["accepted_exact_new_native_actor_rest_fields"][n]==info(a.new_stage/n),"exact accepted poses only");
  if not records:continue
  rows=[q for q in leaves if q["kind"]=="leaf"and q["variant"]==v and q["spur"]!=-1]
  old,new=expected_angles(rows,records);target.append((v,n,rows,old,new,records))
 need(sum(len(q[-1])for q in target)==proof["accepted_after_local_and_whole_source_gate"],"exact actual target rest field row count")
 names=[actor_name(q[0])for q in target];before=protected(s,wood,base,names);poses={}
 if a.mode=="author":
  need(src.name==p["name"]and s.name==p["stored_title"]and a.master_sha==p["master"]["sha256"]and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"distinct additive exact previous R5 native rest field author")
  for v,n,rows,old,new,rec in target:
   o=s.objects[actor_name(v)];f0=actor_structure(wood,o,v,k,rows,base);need(np.array_equal(attr(o.data,"rest_angles","FLOAT_VECTOR"),old),"actual native original full stable cohort angles equal original source")
   o.data.attributes["rest_angles"].data.foreach_set("vector",new.reshape(-1));o.data.update();f1=fields(o.data);need(np.array_equal(attr(o.data,"rest_angles","FLOAT_VECTOR"),new)and all(f1[q]==x for q,x in f0.items()if q!="rest_angles"),"actual only frame-stable leaf rest rotation changed; original donors, origin, phase, age and landing exact")
   poses[o.name]={"old_native_fields":f0,"new_native_fields":f1,"exact_original_changed_records":len(rec),"source_records":info(a.new_stage/n)}
  s.frame_set(initial);bpy.context.view_layer.update();need(protected(s,wood,base,names)==before and [digest(base.key_coords(q,nv))for q in keys]==h and bpy.data.texts[PRIOR_NOTE].as_string()==previous and sha(src)==a.master_sha,"actual same exact original native wood, all material graphs, original actors other fields and clocks")
  s.name=p["future_title"];need(s.name==p["future_title"]and len(s.name.encode())<=63,"exact Blender future stored scene title")
  data={"schema":"anuxeve.rare-tree.physically-seated-petiole-native-author.v1","species":k,"edition":p["future_edition"],"actual_r5_parent_sha256":p["master"]["sha256"],"actual_r5_stock_sha256":p["reopen"]["sha256"],"actual_earlier_r5_native_note_sha256":hashlib.sha256(previous.encode()).hexdigest(),"protected_scene_except_exact_original_leaf_rest_fields_sha256":before,"actual_unchanged_original_native_keys":rb["native_key_positions"],"actual_source_whole_contact_proof_sha256":p["whole_proof_sha256"],"actual_source_local_contact_proof_sha256":p["local_proof_sha256"],"actual_native_leaf_pose_fields":poses,"accepted_exact_original_leaf_pose_rows":proof["accepted_after_local_and_whole_source_gate"],"scope":"Actual original R5 saved whole wood and rooted source. Only physical rest rotation of real selected original leaves, same anchors/donors/size/season/wind/landing. Independent native and actual visual review required."}
  bpy.data.texts.new(NOTE).write(json.dumps(data,sort_keys=True,indent=2)+"\n");dest=a.out/p["future_name"];need(not dest.exists(),"new distinct original source only");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"actual saved additive source, original prior native untouched");data["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),data);print("PETIOLE_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["future_edition"],"master":data["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==p["future_name"]and s.name==p["future_title"]and a.author_receipt and a.author_receipt_sha,"actual distinct saved new pose source independent reopen")
  need(sha(a.author_receipt)==a.author_receipt_sha,"actual exact source author receipt");ar=json.loads(a.author_receipt.read_bytes());nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(nt[q]==ar[q]for q in nt)and ar["new_master"]=={"name":src.name,**info(src)}and ar["protected_scene_except_exact_original_leaf_rest_fields_sha256"]==before and ar["actual_unchanged_original_native_keys"]==rb["native_key_positions"],"actual current saved original donor/clock native source author and independent readback")
  for v,n,rows,old,new,rec in target:
   o=s.objects[actor_name(v)];f=actor_structure(wood,o,v,k,rows,base);j=ar["actual_native_leaf_pose_fields"][o.name];need(np.array_equal(attr(o.data,"rest_angles","FLOAT_VECTOR"),new)and f==j["new_native_fields"]and all(f[q]==x for q,x in j["old_native_fields"].items()if q!="rest_angles"),"actual saved exact corrected leaf poses and same old original source fields");poses[o.name]=j
  stock=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_native_stock")["check"];frames,anatomy=stock(s,k,nv);old={q["frame"]:q for q in rb["frames"]}
  need([q["frame"]for q in frames]==list(old)and all(all(q[x]==old[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m","wood_bounds_m"))for q in frames),"actual same native original age, seasonal timing, live instance counts, same origin and wood bounds")
  s.frame_set(initial);bpy.context.view_layer.update();need(protected(s,wood,base,names)==before and sha(src)==a.master_sha,"actual independently reopened native source, unaffected whole scene")
  data={"schema":"anuxeve.rare-tree.physically-seated-petiole-native-reopen.v1","species":k,"edition":p["future_edition"],"source_unchanged":True,"master_sha256":a.master_sha,"actual_r5_parent_sha256":p["master"]["sha256"],"actual_r5_stock_sha256":p["reopen"]["sha256"],"author_receipt_sha256":a.author_receipt_sha,"actual_unchanged_original_native_keys":rb["native_key_positions"],"actual_native_leaf_pose_fields":poses,"actual_source_whole_contact_proof_sha256":p["whole_proof_sha256"],"accepted_exact_original_leaf_pose_rows":proof["accepted_after_local_and_whole_source_gate"],"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual original leaf source native pose values and original donor/clock/root/geometry independently reopened. No actual beauty, complete realism or replacement."}
  save(a.out/"Native-Lifecycle-Readback.json",data);print("PETIOLE_NATIVE_REOPEN "+json.dumps({"species":k,"edition":p["future_edition"],"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
