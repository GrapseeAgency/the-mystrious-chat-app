#!/usr/bin/env python3
"""Native R6 actual all-annual leaf identity and rooted ground correction.
Actual original young and mature native FCurve release origin and membership;
one physical settled current/previous annual cohort. Original growth,
source organ geometry, root, bark, grass, cameras and clocks unchanged."""
import argparse,json,hashlib,sys,runpy,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Euler
NOTE="07 | All actual annual leaf cohorts and living settled return"
PRIOR="06 | Living rounded root crests and fine fissures"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def data(p,w):need(info(p)==w,"exact immutable prior original source "+p.name);return json.loads(p.read_bytes())
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard","cache","old-source-proof"):ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;m=json.loads((P/"source-manifest.json").read_bytes());p=m["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2)and np.__version__=="2.2.4"and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24)and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"actual current R6 exact stock native source and fresh separate output")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in m["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 from grounded_root_relief import source_arrays
 from exact_local_crossing import local_face_triangles
 from r6_living_side_root_body_v2 import soil_floor_bounds
 from annual_true_leaf_cohort_operation import apply,protected,attr,OLD,PREFIX,NEW_FIELDS,ADULT_ENABLE
 from annual_true_leaf_cohort_readback import run as annual_reopen
 from first_autumn_actual_native_release_fields import RELEASE,GROUND,ENABLE
 pa=data(a.prior_author,p["prior_author"]);g0=data(a.prior_guard,p["prior_guard"]);rb=data(a.prior_readback,p["prior_readback"]);g1=data(a.prior_reopen_guard,p["prior_reopen_guard"])
 need(g0["result"]==g1["result"]=="success"and g0["mode"]=="author"and g1["mode"]=="reopen"and g0["outputs"][a.prior_author.name]==p["prior_author"]and g1["outputs"][a.prior_readback.name]==p["prior_readback"]and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"]and pa["new_master"]=={"name":p["master_name"],**p["master"]},"actual R6 author and independent stock")
 oldnote=bpy.data.texts[PRIOR].as_string();need(all(pa[q]==v for q,v in json.loads(oldnote).items()),"actual earlier R6 native note preserved")
 audit=data(P/p["census_proof"],m["files"][p["census_proof"]]);need(audit["actual_current_native_stock_readback_sha256"]==p["prior_readback"]["sha256"] and audit["source_linear_first_year_old_actual_eligible_rows"]>400 and audit["source_linear_retroactive_litter_rows"]>900,"actual original first-autumn source defect evidence")
 oldstage=B/p["old_species_stage"];spec=runpy.run_path(str(oldstage/"botanical_presets.py"))["SPEC"][k];_,meta,dense,off,flat,roles,hosts=base.source_inputs(k,oldstage,a.cache,a.old_source_proof,p["old_source_proof_sha"]);wood=s.objects[base.TREE];nv=len(wood.data.vertices);base.verify_topology(wood.data,off,flat,roles);roots,rids,trunk,_=source_arrays(meta,dense,off,flat);tri,_=local_face_triangles(nv,off,flat,rids,trunk[:10][trunk[:10]>=0]);keys=[base.key_coords(q,nv)for q in wood.data.shape_keys.key_blocks];original_rows=json.loads((a.cache/"Original-Organ-Rows.json").read_bytes())[0];need(sha(a.cache/"Original-Organ-Rows.json")==audit["original_exact_organ_rows_sha256"],"actual original source row bank current source audit")
 init=s.frame_current;s.frame_set(init);bpy.context.view_layer.update()
 def state():
  return {"actual_original_native_keys":[digest(base.key_coords(q,nv))for q in wood.data.shape_keys.key_blocks],"actual_original_native_topology":[digest(q)for q in base.topology(wood.data)],"actual_original_bark_fields":garden.bark_fields(wood),"actual_original_bark_chart":r4.actual_chart(wood,garden,grain),"actual_original_bark_graphs":garden.actual_bark_graphs(wood),"actual_original_meadow":garden.meadow_witness(s.objects[garden.OBJ]),"actual_prior_R6_source_note_sha256":hashlib.sha256(oldnote.encode()).hexdigest(),"actual_protected_non_first_autumn_scene":protected(s,wood)}
 def snapshot():
  result={}
  for name in OLD:
   ob=s.objects[name];need(len(ob.modifiers)==1 and ob.modifiers[0].node_group.name.startswith(PREFIX),"actual single new native first-autumn organ actor group")
   group=ob.modifiers[0].node_group;orig={n:digest(attr(ob.data,n,t))for n,t in (("original_host","INT"),("stable_organ_id","INT"),("branch_id","INT"),("spur_id","INT"),("leaf_scale","FLOAT"),("leaf_phase","FLOAT"),("born_age","FLOAT"),("rest_angles","FLOAT_VECTOR"),("ground_seat","FLOAT_VECTOR"))}
   new={n:digest(attr(ob.data,n,"FLOAT"if n in (ENABLE,ADULT_ENABLE)else"FLOAT_VECTOR"))for n in NEW_FIELDS}if name.startswith("Leaf and falling")else{}
   dons=[q.inputs["Object"].default_value for q in group.nodes if q.bl_idname=="GeometryNodeObjectInfo"and q.inputs["Object"].default_value and q.inputs["Object"].default_value!=wood];ds={}
   for d in dons:
    ds[d.name]={"geometry":[digest(base.coords(d.data)),*[digest(q)for q in base.topology(d.data)]],"materials":{m.name:base.ngraph(m.node_tree)for m in d.data.materials}}
   result[name]={"original_positions":digest(base.coords(ob.data)),"original_fields":orig,"actual_new_first_source_fields":new,"actual_new_group":base.ngraph(group),"actual_new_group_ops":[[q.name,q.operation]for q in group.nodes if hasattr(q,"operation")],"actual_mod_clock_drivers":base.anim(ob),"actual_donors":ds}
  return json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
 before=state();need(before["actual_original_native_keys"]==[q["sha256"]for q in rb["native_key_positions"]]and before["actual_original_bark_fields"]==rb["bark_fields"]and before["actual_original_bark_chart"]==rb["curvilinear_chart"]and before["actual_original_bark_graphs"]==rb["bark_graphs"]and before["actual_original_meadow"]==rb["actual_grass"],"actual original full tree root, canopy source, field, bark and old meadow")
 if a.mode=="author":
  need(src.name==p["master_name"]and s.name==p["stored_scene_name"]and a.master_sha==p["master"]["sha256"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"actual exact new first-autumn native only")
  tables=[data(B/q,m["exact_import_file_dependencies"][q])for q in p["mature_contact_table_relatives"]];result=apply(s,spec,wood,original_rows,keys,tri,tables);need(state()==before and result["original_exact_protected_scene"]==before["actual_protected_non_first_autumn_scene"],"actual exact original other mature crown and rooted source retained")
  w=result["actual_native_release_source_witness"];need(w["actual_first_year_eligible_rows"]>=100 and w["actual_first_year_eligible_rows"]<=3500 and w["actual_max_clear_floor_gap_m"]<.012 and w["actual_root_clear_landing_rows"]==w["actual_first_year_eligible_rows"] and w["actual_mature_eligible_rows"]==p["exact_mature_visible_rows"] and len(w["actual_mature_physical_source_witnesses"])==6,"actual true physical grounded first-year living source count and clear soil contact")
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();need(state()==before,"actual original complete prior scene after new first-autumn title")
  d={"schema":"anuxeve.rare-tree.r6-actual-all-annual-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"original_exact_scene_state":before,"actual_native_first_autumn_operation":result,"actual_native_actor_snapshot":snapshot(),"actual_first_autumn_census_sha256":m["files"][p["census_proof"]]["sha256"],"scope":"Actual same old original tree source. Exact current native first, intermediate and mature release clock/physical ground, true single original source identity per epoch through settled winter. Every original host, donor geometry, wood, ground and clock retained. Independent native and actual optic needed."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dest=a.out/p["new_master_name"];need(not dest.exists(),"fresh actual additive separate native source");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"actual prior native master unchanged")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("ANNUAL_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"actual separate new first-autumn native stock")
  ar=json.loads(a.author.read_bytes());nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in nt.items())and ar["new_master"]=={"name":src.name,**info(src)}and before==ar["original_exact_scene_state"]and snapshot()==ar["actual_native_actor_snapshot"],"actual independently reopened exact source field, native actor graph and original same root/crown")
  witness=ar["actual_native_first_autumn_operation"]["actual_native_release_source_witness"];results=annual_reopen(s,wood,spec,base,rb,witness)
  need(state()==before and snapshot()==ar["actual_native_actor_snapshot"]and sha(src)==a.master_sha,"actual exact original protected source and annual leaf outputs unchanged after independent native evaluation")
  save(a.out/"Native-All-Annual-Readback.json",{"schema":"anuxeve.rare-tree.r6-actual-all-annual-native-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_native_all_annual_dates":results,"actual_first_year_eligible_rows":witness["actual_first_year_eligible_rows"],"actual_mature_eligible_rows":witness["actual_mature_eligible_rows"],"scope":"Actual independently reopened original annual stable source identities, all evaluated native occurrence positions and scales matched, sampled physical rotation and true ground checked. No native art signoff."})
  print("ANNUAL_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in results]},sort_keys=True),flush=True)
if __name__=="__main__":main()
