#!/usr/bin/env python3
"""One distinct R6 editable author or independent stock reopen only. Exact
prior R5 native authored and stock source, true rounded side body, actual
coarse cambial geometry and physical fracture material, retained grass."""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="06 | Living rounded root crests and fine fissures"
PRIOR_NOTE="05 | Rounded original root bodies and living fissures"
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw(p,h):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<800000 and sha(p)==h,"exact approved original source witness "+p.name)
 return json.loads(p.read_bytes())
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2)
def graph_physical(wood):
 out={}
 for j in (0,1):
  nt=wood.data.materials[j].node_tree
  e=[n for n in nt.nodes if n.bl_idname=="ShaderNodeTexVoronoi"];b=[n for n in nt.nodes if n.bl_idname=="ShaderNodeBump"];need(len(e)==2 and len(b)==1,"actual two true fracture physical edges and one bump only")
  need(all(n.feature=="DISTANCE_TO_EDGE" and n.voronoi_dimensions=="4D" and all(l.from_socket.name=="Distance" for l in nt.links if l.from_node==n) for n in e),"actual native true narrow fracture distance only, no filled cellular pigment")
  out[str(j)]={"physical_fracture_nodes":[{"feature":n.feature,"dimensions":n.voronoi_dimensions,"actual_distance_output_links":len([l for l in nt.links if l.from_node==n])} for n in sorted(e,key=lambda x:x.name)],"actual_bump_distance_m":float(b[0].inputs["Distance"].default_value)}
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","garden-stage","r4-stage","r5-stage","meadow-stage","optional-ground-stage","new-stage","cache","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"exact same stock runtime and authored lifecycle clocks")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=src.parent,"fresh distinct source/output")
 sys.path[:0]=[str(q.resolve())for q in (a.new_stage,a.r5_stage,a.r4_stage,a.garden_stage,a.asymmetric_stage,a.grounded_stage,a.meadow_stage,a.optional_ground_stage,a.old_stage)]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 import r6_living_side_root_body_v2 as body
 import r6_actual_basal_cambial_mantle as mantle
 import r6_physical_fissure_edge_bark as bark
 from r6_retained_native_turf_contact import native_fade
 from grounded_root_relief import source_arrays
 from asymmetric_bark_fields import local_fields
 m=json.loads((a.new_stage/"source-manifest.json").read_bytes());p=m["actual_parents"][k];m5=json.loads((a.r5_stage/"source-manifest.json").read_bytes());p5=m5["actual_parents"][k]
 def proof(n):return raw(a.new_stage/n,m["files"][n]["sha256"])
 rp=proof(p["geometry_proof"]);bp=proof(p["bark_proof"]);tp=proof(p["turf_proof"]);tp5=raw(a.r5_stage/p5["turf_proof"],m5["files"][p5["turf_proof"]]["sha256"])
 pa=raw(a.prior_author,p["author"]["sha256"]);pg=raw(a.prior_author_guard,p["author_guard"]["sha256"]);rb=raw(a.prior_readback,p["reopen"]["sha256"]);rg=raw(a.prior_reopen_guard,p["reopen_guard"]["sha256"])
 need(pa["new_master"]=={"name":p["name"],**p["master"]} and pg["result"]==rg["result"]=="success" and pg["mode"]=="author" and rg["mode"]=="reopen" and rg["actual_saved_scene_id_name"]==p["stored_title"] and pg["outputs"][a.prior_author.name]==info(a.prior_author) and rg["outputs"][a.prior_readback.name]==info(a.prior_readback) and rb["source_unchanged"] is True and rb["master_sha256"]==p["master"]["sha256"],"actual independently reopened earlier R5 exact native geometry, chart, root/organ clocks")
 oldtxt=bpy.data.texts[PRIOR_NOTE].as_string();note=json.loads(oldtxt);need(all(note[q]==pa[q]for q in note),"actual previous R5 embedded native source unchanged")
 _,meta,dense,off,flat,roles,hosts=base.source_inputs(k,a.old_stage,a.cache,a.old_source_proof,p["old_source_proof_sha256"])
 roots,rids,trunk,allowed=source_arrays(meta,dense,off,flat);protect,near=mantle.real_layout(trunk,rids,hosts,off,flat)
 wood=scene.objects[base.TREE];keys=wood.data.shape_keys.key_blocks;nv=len(wood.data.vertices);need(nv==p["wood_vertices"] and len(keys)==20,"actual original connected true native topology source and source key bank")
 base.verify_topology(wood.data,off,flat,roles);initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update()
 spec=runpy.run_path(str(a.old_stage/"botanical_presets.py"))["SPEC"][k];w=rp["all_age_witnesses"];exp=[q for q in w if q["kind"]=="saved_key"]
 need(len(w)==39 and len(exp)==20 and not rp["failures"] and all(q["strict_gate"] is None or (q["strict_gate"]["strict_nonadjacent_cross_pairs"]==0 and q["whole_actual_changed_face_gate"]["strict_cross_pairs"]==0)for q in w) and rp["actual_r5_parent_master_sha256"]==bp["actual_r5_parent_sha256"]==tp["actual_r5_parent_master_sha256"]==p["master"]["sha256"] and rb["bark_fields"]==bp["actual_old_native_fields"] and rb["curvilinear_chart"]=={n:bp["actual_old_chart_exact_replay"][n]for n in ("radial","axial")},"actual full original affected-triangle source gates and same existing native dependent fields")
 actor=scene.objects[garden.OBJ]
 if a.mode=="author":
  need(src.name==p["name"] and scene.name==p["stored_title"] and a.master_sha==p["master"]["sha256"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"one additive current R5 source author only")
  before=r4.protected(scene,wood,base,garden);graphs0=garden.actual_bark_graphs(wood);fields0=garden.bark_fields(wood);chart0=r4.actual_chart(wood,garden,grain);meadow0=garden.meadow_witness(actor);fixed=r4.grass_fixed_actor(actor,base,garden)
  need(graphs0==rb["bark_graphs"] and fields0==rb["bark_fields"] and chart0==rb["curvilinear_chart"] and meadow0==rb["actual_grass"],"actual exact original R5 material, field, chart and real rooted meadow")
  arr=[garden.get_attr(wood.data,n,t)for n,t in ((base.P,"FLOAT_VECTOR"),(base.D,"FLOAT_VECTOR"),(base.A,"FLOAT"))];native=[]
  for i,age in enumerate(AGES):
   old=base.key_coords(keys[i],nv);q=exp[i];need(q["index"]==i and q["age"]==age and garden.digest(old)==q["old_sha256"]==rb["native_key_positions"][i]["sha256"],"actual exact original R5 native source age key")
   root,_=body.reshape(old,roots,meta,age,k);new,rr=mantle.mantle(old,root,trunk,protect,near,age,k);changed=np.flatnonzero(np.any(old!=new,axis=1))
   need(len(changed)==q["changed_existing_vertices"] and garden.digest(new)==q["candidate_sha256"] and np.all(np.isin(changed,allowed)) and np.array_equal(old[hosts],new[hosts]) and np.array_equal(root[protect],new[protect]) and len(rr)==q["changed_original_coarse_basal_trunk_vertices"],"actual true side root crest and original physical trunk mantle geometry, same host/rim and all unrelated original wood")
   if len(changed):keys[i].data.foreach_set("co",new.reshape(-1))
   need(garden.digest(base.key_coords(keys[i],nv))==q["candidate_sha256"],"actual assigned exact native original source key")
   native.append({"key":keys[i].name,"sha256":q["candidate_sha256"]})
   if i==19:old_ad=old;new_ad=new
  local,lw=local_fields(meta,dense,old_ad,new_ad,*arr)
  need(lw==bp["actual_local_bark_update"] and all(garden.bits(v)==bp["actual_r6_future_native_fields"][n]for n,v in zip(("rest","flow","birth"),local)),"actual same native dependent original bark material tissue fields")
  for n,ty,v,prop in ((base.P,"FLOAT_VECTOR",local[0],"vector"),(base.D,"FLOAT_VECTOR",local[1],"vector"),(base.A,"FLOAT",local[2],"value")):
   at=wood.data.attributes[n];need(at.domain=="POINT"and at.data_type==ty,"same exact original field type");at.data.foreach_set(prop,v.reshape(-1))
  chart,wc=grain.fields(meta,dense,off,flat,roles,new_ad);need(wc==bp["actual_new_curvilinear_chart"],"actual exact physical rooted source curvilinear field")
  bark.build_existing_chart(wood,scene,k,chart);wood.data.update()
  need(garden.bark_fields(wood)==bp["actual_r6_future_native_fields"] and r4.actual_chart(wood,garden,grain)=={n:wc[n]for n in ("radial","axial")},"actual new exact material field and chart")
  graphs=garden.actual_bark_graphs(wood);fracture=graph_physical(wood);need(all(graphs[q]==v for q,v in graphs0.items()if int(q)>1)and all(graphs[q]!=graphs0[q]for q in ("0","1")),"only existing mature role0/1 physical fracture graph revised, original twig material graphs retained")
  oldfade,newfade,w0,w1=native_fade(k,spec,a.garden_stage,a.r4_stage,tp5,tp)
  need(np.array_equal(garden.get_attr(actor.data,garden.END,"FLOAT"),oldfade) and all(meadow0[q]==w0[q]for q in meadow0 if q in w0),"actual exact previous same retained turf geometry old source fade")
  actor.data.attributes[garden.END].data.foreach_set("value",newfade);actor.data.update();meadow=garden.meadow_witness(actor)
  need(all(meadow[q]==w1[q]for q in meadow if q in w1)and r4.grass_fixed_actor(actor,base,garden)==fixed,"actual only physically proven earlier original root contact retirement")
  oldmesh=pa["retained_actual_r3_mesh"];rm=bpy.data.meshes[oldmesh["name"]];need(rm.use_fake_user and all(oldmesh[q]==v for q,v in r4.static_meadow(rm,base,garden).items()),"actual previous retained native ground meadow donor untouched")
  scene.frame_set(initial);bpy.context.view_layer.update();base.verify_topology(wood.data,off,flat,roles);need(r4.protected(scene,wood,base,garden)==before and bpy.data.texts[PRIOR_NOTE].as_string()==oldtxt and sha(src)==a.master_sha,"all actual earlier persistent geometry identities, live organ fields, optics, clocks, exact old source")
  scene.name=p["future_title"];need(scene.name==p["future_title"] and len(scene.name.encode())<=63,"actual native stored future scene identity no truncated name")
  data={"schema":"anuxeve.rare-tree.r6-rounded-side-root-mantle-native-author.v1","species":k,"edition":p["future_edition"],"actual_r5_parent_sha256":p["master"]["sha256"],"actual_r5_stock_readback_sha256":p["reopen"]["sha256"],"earlier_r5_native_note_sha256":hashlib.sha256(oldtxt.encode()).hexdigest(),"protected_scene_sha256":before,"geometry_source_proof_sha256":m["files"][p["geometry_proof"]]["sha256"],"bark_source_proof_sha256":m["files"][p["bark_proof"]]["sha256"],"turf_source_proof_sha256":m["files"][p["turf_proof"]]["sha256"],"actual_native_keys":native,"bark_fields":garden.bark_fields(wood),"bark_graphs":graphs,"physical_fracture_graph":fracture,"previous_unmodified_small_bark_graphs":{q:v for q,v in graphs0.items()if int(q)>1},"curvilinear_chart":r4.actual_chart(wood,garden,grain),"actual_grass":meadow,"fixed_original_grass_actor":fixed,"retained_actual_r3_mesh":oldmesh,"scope":"Actual additive original R5 rounded side root body real near basal cambial geometry and physical narrow age-tied fracture edges. Same original grass and contact. Independent stock and shaded same-lens review required."}
  bpy.data.texts.new(NOTE).write(json.dumps(data,sort_keys=True,indent=2)+"\n");dest=a.out/p["future_name"];need(not dest.exists(),"distinct editable source only");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"actual new native saved source, prior R5 immutable")
  data["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),data)
  print("R6_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["future_edition"],"master":data["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==p["future_name"]and scene.name==p["future_title"]and a.author_receipt and a.author_receipt_sha,"exact distinct current R6 source independently read back");ar=raw(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string())
  need(all(nt[q]==ar[q]for q in nt)and ar["new_master"]=={"name":src.name,**info(src)}and ar["actual_r5_parent_sha256"]==p["master"]["sha256"],"exact actual separate frame-independent R6 native source note and immutable prior lineage")
  need([garden.digest(base.key_coords(q,nv))for q in keys]==[q["candidate_sha256"]for q in exp]==[q["sha256"]for q in ar["actual_native_keys"]],"actual independent saved native rooted original key bank")
  need(garden.bark_fields(wood)==ar["bark_fields"]==bp["actual_r6_future_native_fields"] and r4.actual_chart(wood,garden,grain)==ar["curvilinear_chart"]=={q:bp["actual_new_curvilinear_chart"][q]for q in ("radial","axial")} and garden.actual_bark_graphs(wood)==ar["bark_graphs"] and graph_physical(wood)==ar["physical_fracture_graph"] and all(ar["bark_graphs"][q]==v for q,v in ar["previous_unmodified_small_bark_graphs"].items()),"actual independent new fracture graph edges, real chart and earlier fine branches preserved")
  meadow=garden.meadow_witness(actor);need(meadow==ar["actual_grass"]and all(meadow[q]==tp["actual_future_native_mesh_witness"][q]for q in meadow if q in tp["actual_future_native_mesh_witness"])and r4.grass_fixed_actor(actor,base,garden)==ar["fixed_original_grass_actor"],"actual exact original turf/earlier rooted guard")
  rm=bpy.data.meshes[ar["retained_actual_r3_mesh"]["name"]];need(rm.use_fake_user and all(ar["retained_actual_r3_mesh"][q]==v for q,v in r4.static_meadow(rm,base,garden).items()),"actual older retained source intact")
  need(r4.protected(scene,wood,base,garden)==ar["protected_scene_sha256"]and hashlib.sha256(oldtxt.encode()).hexdigest()==ar["earlier_r5_native_note_sha256"],"actual previous whole scene preserved")
  stock=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_native_stock")["check"];frames,anatomy=stock(scene,k,nv);old={q["frame"]:q for q in rb["frames"]}
  need([q["frame"]for q in frames]==list(old) and all(all(q[x]==old[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m"))for q in frames),"actual exact 11 original evaluated living lifecycle dates, optics, age, organ counts")
  probes=r4.evaluated_grass(scene,base,garden,actor);scene.frame_set(initial);bpy.context.view_layer.update();need(r4.protected(scene,wood,base,garden)==ar["protected_scene_sha256"]and sha(src)==a.master_sha,"actual independent read-only stock same saved source")
  data={"schema":"anuxeve.rare-tree.r6-rounded-side-root-mantle-native-reopen.v1","species":k,"edition":p["future_edition"],"source_unchanged":True,"master_sha256":a.master_sha,"actual_r5_parent_sha256":p["master"]["sha256"],"actual_r5_stock_readback_sha256":p["reopen"]["sha256"],"author_receipt_sha256":a.author_receipt_sha,"protected_scene_sha256":ar["protected_scene_sha256"],"native_key_positions":ar["actual_native_keys"],"bark_fields":ar["bark_fields"],"bark_graphs":ar["bark_graphs"],"physical_fracture_graph":ar["physical_fracture_graph"],"curvilinear_chart":ar["curvilinear_chart"],"actual_grass":ar["actual_grass"],"actual_grass_contact_motion":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independent R6 native side root bodies, real coarse trunk--fine physical bark, old terrain/clock retained. No same-lens beauty or production acceptance."}
  save(a.out/"Native-Lifecycle-Readback.json",data);print("R6_NATIVE_REOPEN "+json.dumps({"species":k,"edition":p["future_edition"],"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
