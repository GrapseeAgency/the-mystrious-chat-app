#!/usr/bin/env python3
"""One exact R6 additive native established near meadow carpet. Existing
original soil, grass, roots, woody shading, native lineage and clocks
remain byte-identical. New actor shares exact previous live grass modifier
and materials; no camera/cover illusion and no native render."""
from __future__ import annotations
import argparse,hashlib,json,inspect,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="07 | True-floor established near-root meadow"
PRIOR="06 | Living rounded root crests and fine fissures"
NEW="Living near meadow | established fine folded grass"
def need(q,m):
 if not bool(q):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def data(p,pin):need(info(p)==pin,"exact immutable source "+p.name);return json.loads(p.read_bytes())
def digest(q):return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard"):ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;manifest=json.loads((P/"source-manifest.json").read_bytes());p=manifest["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2) and np.__version__=="2.2.4" and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24)and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"exact original native source and separate bounded output")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in manifest["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 from r6_meadow_stock_true_floor_v3_replay import replay
 from real_near_meadow_clumped_grass import mesh,witness
 prior=data(a.prior_author,p["prior_author"]);g0=data(a.prior_guard,p["prior_guard"]);rb=data(a.prior_readback,p["prior_readback"]);g1=data(a.prior_reopen_guard,p["prior_reopen_guard"])
 need(g0["result"]==g1["result"]=="success"and g0["mode"]=="author"and g1["mode"]=="reopen"and g0["outputs"][a.prior_author.name]==p["prior_author"]and g1["outputs"][a.prior_readback.name]==p["prior_readback"]and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"]and g0["outputs"][p["master_name"]]==p["master"]and prior["new_master"]=={"name":p["master_name"],**p["master"]},"actual exact older R6 authored and independently reopened rooted native source")
 oldnote=bpy.data.texts[PRIOR].as_string();need(all(prior[q]==v for q,v in json.loads(oldnote).items()),"actual previous R6 source note unchanged")
 proof=data(P/p["meadow_contact_proof"],manifest["files"][p["meadow_contact_proof"]]);stockproof=data(P/p["meadow_native_stock_proof"],manifest["files"][p["meadow_native_stock_proof"]]);spec=runpy.run_path(str(B/p["stock_script"]).replace("reopen_rare_tree.py","botanical_presets.py"))["SPEC"][k]
 rows,end=replay(B,k,spec,proof);need(stockproof["actual_contact_proof_sha256"]==manifest["files"][p["meadow_contact_proof"]]["sha256"] and stockproof["all_original_r6_grass_reproduced"] and stockproof["exact_new_native_mesh_witness"]==witness(spec,rows,end),"actual exact new physically grounded meadow stock replay and existing complete turf")
 wood=s.objects[base.TREE];old=s.objects[garden.OBJ];nv=len(wood.data.vertices);init=s.frame_current
 def protected_minus_new():
  text=inspect.getsource(base.protected_scene)
  def rep(a,b):
   nonlocal text
   need(text.count(a)==1,"actual exact existing native protected source definition");text=text.replace(a,b)
  rep("def protected_scene(s,wood):","def protected_new_meadow(s,wood):")
  rep(" excluded={m.name for m in wood.data.materials}"," excluded={wood.data.materials[0].name,wood.data.materials[1].name}")
  rep(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name in (OLD_GRASS,NEW_GRASS):continue")
  env=dict(vars(base),OLD_GRASS=garden.OBJ,NEW_GRASS=NEW);exec(compile(text,"exact_native_source_plus_distinct_near_meadow.py","exec"),env)
  return env["protected_new_meadow"](s,wood)
 def state():
  return {"original_wood_topology":[digest(q)for q in base.topology(wood.data)],"actual_original_native_keys":[digest(base.key_coords(q,nv))for q in wood.data.shape_keys.key_blocks],"bark_fields":garden.bark_fields(wood),"original_bark_graphs":garden.actual_bark_graphs(wood),"chart":r4.actual_chart(wood,garden,grain),"old_grass":garden.meadow_witness(old),"fixed_old_grass_actor":r4.grass_fixed_actor(old,base,garden),"protected_scene":protected_minus_new(),"prior_note_sha256":hashlib.sha256(oldnote.encode()).hexdigest()}
 def actual_new(ob):
  data=garden.meadow_witness(ob);fixed=r4.grass_fixed_actor(ob,base,garden);need(fixed==r4.grass_fixed_actor(old,base,garden) and all(data[q]==v for q,v in stockproof["exact_new_native_mesh_witness"].items()),"exact new folded physical blade mesh and original actual same native movement graph/clock")
  need(sorted(q.name for q in ob.users_collection)==sorted(q.name for q in old.users_collection),"same actual original meadow scene collection visibility")
  return {"actor":ob.name,"actual_new_native_mesh":data,"actual_new_native_movement_graph":fixed,"actual_new_source_blade_rows":len(rows)}
 s.frame_set(init);bpy.context.view_layer.update();before=state()
 need(before["actual_original_native_keys"]==[q["sha256"]for q in rb["native_key_positions"]]and before["bark_fields"]==rb["bark_fields"]and before["chart"]==rb["curvilinear_chart"]and before["original_bark_graphs"]==rb["bark_graphs"]and before["old_grass"]==rb["actual_grass"]and before["protected_scene"]==rb["protected_scene_sha256"],"actual root topology, all original growth, wood/grain and old grass fully unchanged")
 if a.mode=="author":
  need(src.name==p["master_name"]and s.name==p["stored_scene_name"]and a.master_sha==p["master"]["sha256"]and NOTE not in bpy.data.texts and NEW not in bpy.data.objects and a.author is None and a.author_sha is None,"exact distinct current R6 additive new meadow")
  need(len(old.data.materials)==5 and len(old.modifiers)==1 and old.modifiers[0].type=="NODES","actual original living meadow actor and wind rig")
  V,F,C,SM,OR,E,NEAR=mesh(spec,rows,end)
  m=bpy.data.meshes.new("Folded fine living near-root grass source");m.from_pydata(V.tolist(),[],F);m.update()
  for z in old.data.materials:m.materials.append(z)
  m.polygons.foreach_set("material_index",C);m.polygons.foreach_set("use_smooth",SM)
  for n,ty,v,pr in ((garden.FLOW,"FLOAT_VECTOR",OR,"vector"),(garden.END,"FLOAT",E,"value"),(garden.NEAR,"FLOAT",NEAR,"value")):
   x=m.attributes.new(name=n,type=ty,domain="POINT");x.data.foreach_set(pr,np.asarray(v,np.float32).reshape(-1))
  ob=old.copy();ob.name=NEW;ob.data=m
  for col in old.users_collection:col.objects.link(ob)
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();w=actual_new(ob);need(state()==before,"every existing original root, ground, grass, bark and tree native source unchanged")
  d={"schema":"anuxeve.rare-tree.r6-established-meadow-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"original_exact_scene_state":before,"meadow_contact_proof_sha256":manifest["files"][p["meadow_contact_proof"]]["sha256"],"meadow_native_stock_proof_sha256":manifest["files"][p["meadow_native_stock_proof"]]["sha256"],"actual_new_meadow":w,"scope":"Actual original native R6 scene and roots immutable. New rooted folded true blades, old same live wind, earlier actual root contact. Native stock and real art review separate."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dest=a.out/p["new_master_name"];need(not dest.exists(),"fresh distinct editable");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"old exact R6 source remains")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("R6_MEADOW_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"new exact native meadow independent stock")
  ar=json.loads(a.author.read_bytes());note=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in note.items())and ar["new_master"]=={"name":src.name,**info(src)}and ar["prior_native_sha256"]==p["master"]["sha256"]and ar["original_exact_scene_state"]==before,"actual separate exact native meadow note")
  ob=s.objects[NEW];w=actual_new(ob);need(w==ar["actual_new_meadow"],"actual independent new saved physical blade actor exact")
  stock=runpy.run_path(str(B/p["stock_script"]),run_name="exact_native_stock")["check"];frames,anatomy=stock(s,k,nv);prev={q["frame"]:q for q in rb["frames"]};need([q["frame"]for q in frames]==list(prev)and all(all(q[x]==prev[q["frame"]][x]for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera","organ_height_ranges_m"))for q in frames),"actual original 11 native life dates and stable organs unchanged")
  probes=r4.evaluated_grass(s,base,garden,ob);need([q["frame"]for q in probes]==[1,82,233,506,615,640] and any(q["actual_withdrawn_near_vertices"]>0 for q in probes),"actual early root contact retires new real folded blade rows and clear live wind")
  s.frame_set(init);bpy.context.view_layer.update();need(state()==before and actual_new(ob)==w and sha(src)==a.master_sha,"independently reopened exact stock immutable source")
  save(a.out/"Native-Lifecycle-Readback.json",{"schema":"anuxeve.rare-tree.r6-established-meadow-native-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_new_meadow":w,"actual_native_rooted_meadow_motion":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual independently evaluated live near meadow with actual earlier root contact and unchanged old native tree source. No native art acceptance."})
  print("R6_MEADOW_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
