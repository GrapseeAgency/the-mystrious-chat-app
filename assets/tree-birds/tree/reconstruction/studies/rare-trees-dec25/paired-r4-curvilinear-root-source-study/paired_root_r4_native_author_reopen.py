#!/usr/bin/env python3
"""Native author or independent stock reopen of paired r4 root and grain.
Uses exact actual independently reopened r3 parents and sealed source proofs:
physical longer fine root crests, living curvilinear bark charts, and actual
root-safe added fine grass. Prior files/old grass retained, no native render.
"""
from __future__ import annotations
import argparse,hashlib,inspect,json,runpy,sys
from pathlib import Path
import numpy as np
import bpy
NOTE="04 | Metric root crests, living bark and fine turf"
PRIOR_NOTE="03 | Fine tapered roots, real loam and curved meadow"
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def raw(p,h):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<500_000 and sha(p)==h,"exact approved actual source proof")
 return json.loads(p.read_bytes())
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2)
def protected(scene,wood,base,oldgarden):
 # Exact controlled exclusion: the one actual meadow actor and only two
 # documented target wood shaders. All soil material, other branches,
 # cameras, lights, clocks, node groups and original organ points untouched.
 s=inspect.getsource(base.protected_scene)
 def rep(a,b):
  nonlocal s
  need(s.count(a)==1,"exact original native protected proof anchor");s=s.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_r4(s,wood):")
 rep(" excluded={m.name for m in wood.data.materials}"," excluded={wood.data.materials[0].name,wood.data.materials[1].name}")
 rep(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name==GRASS:continue")
 env=dict(vars(base),GRASS=oldgarden.OBJ);exec(compile(s,"actual_protected_scene_minus_targeted_r4_wood_and_grass.py","exec"),env)
 return env["protected_r4"](scene,wood)
def grass_fixed_actor(o,base,garden):
 return {"transform":[list(o.location),list(o.rotation_euler),list(o.scale)],"parent":o.parent.name if o.parent else None,"hide_render":bool(o.hide_render),
 "material_slots":[m.name for m in o.data.materials],"modifier_ids":[[m.name,m.type,m.node_group.name if m.type=="NODES" else None] for m in o.modifiers],
 "driver_sha256":hashlib.sha256(json.dumps(base.anim(o),sort_keys=True,separators=(",",":")).encode()).hexdigest(),"native_graph_sha256":garden.graph_digest(o.modifiers[0].node_group)}
def static_meadow(m,base,garden):
 _,ct,flat,roles=base.topology(m);sm=np.empty(len(m.polygons),dtype=np.bool_);m.polygons.foreach_get("use_smooth",sm)
 return {"vertices":len(m.vertices),"faces":len(m.polygons),"vertices_sha256":garden.digest(base.coords(m)),"face_sizes_sha256":garden.digest(ct),"faces_flat_sha256":garden.digest(flat),"roles_sha256":garden.digest(roles),"smooth_sha256":garden.digest(sm),"origin_sha256":garden.digest(garden.get_attr(m,garden.FLOW,"FLOAT_VECTOR")),"fade_sha256":garden.digest(garden.get_attr(m,garden.END,"FLOAT")),"near_sha256":garden.digest(garden.get_attr(m,garden.NEAR,"FLOAT"))}
def mesh_grass(scene,spec,base,garden,patch,old_proof,previous_contact,newproof,parent_readback):
 o=scene.objects[garden.OBJ];need(o.type=="MESH" and len(o.modifiers)==1 and o.modifiers[0].type=="NODES" and len(o.data.materials)==5,"same actual existing rooted grass actor and wind")
 before=o.data;w0=garden.meadow_witness(o);need(all(w0[k]==parent_readback["actual_meadow"][k] for k in w0),"actual exact prior r3 native meadow and unchanged native wind graph")
 fixed=grass_fixed_actor(o,base,garden);old,rows,old_ends,new_ends,_,new_patch=patch.reconstruct(spec,old_proof["exact_contact_end_records"],previous_contact["actual_existing_true_blade_row_updates"],newproof["additional_new_root_contact_records"])
 need(new_patch==newproof["actual_new_fine_patch_source"] and garden.digest(new_ends)==newproof["new_contiguous_source_full_contact_sha256"] and garden.digest(old_ends)==previous_contact["future_source_contact_ages_sha256"],"exact stock-replayed source tuft sites and proven full wind/root contacts")
 V,F,C,SM,OR,E,far=patch.final_mesh(spec,rows,new_ends);p=newproof["mesh_witness"]
 old_n=newproof["exact_old_native_mesh_prefix_vertices"];old_f=newproof["exact_old_native_mesh_prefix_faces"]
 need(old_n==len(before.vertices) and old_f==len(before.polygons) and np.array_equal(np.asarray(V[:old_n],dtype=np.float32),base.coords(before)),"every actual prior native grass position retained exact prefix")
 _,ct,fl,role=base.topology(before);same_face=np.asarray([v for f in F[:old_f] for v in f],dtype=np.int32)
 need(np.array_equal(fl,same_face) and np.array_equal(ct,np.array([len(f) for f in F[:old_f]],dtype=np.int32)) and np.array_equal(role,np.asarray(C[:old_f],dtype=np.int32)),"actual old grass topology and mesh material assignments retained")
 need(garden.digest(np.asarray(far,dtype=np.float64))==p["exact_old_far_vertices_sha256"] and len(far)==p["exact_old_far_vertices"],"exact prior far meadow retained")
 mesh=bpy.data.meshes.new("Living fine turf | exact prior roots and wind");mesh.from_pydata(V,[],F);mesh.update()
 for m in before.materials:mesh.materials.append(m)
 mesh.polygons.foreach_set("material_index",np.asarray(C,dtype=np.int32));mesh.polygons.foreach_set("use_smooth",np.asarray(SM,dtype=np.bool_))
 near=np.asarray([float(r[-1]) for r in rows for _ in range(22 if r[-1] else 5)],dtype=np.float32)
 need(len(near)==len(V),"actual fine blade source point counts")
 for n,ty,v,prop in ((garden.FLOW,"FLOAT_VECTOR",OR,"vector"),(garden.END,"FLOAT",E,"value"),(garden.NEAR,"FLOAT",near,"value")):
  a=mesh.attributes.new(name=n,type=ty,domain="POINT");a.data.foreach_set(prop,np.asarray(v,dtype=np.float32).reshape(-1))
 before.use_fake_user=True;retained={"name":before.name,**static_meadow(before,base,garden)};o.data=mesh
 w=garden.meadow_witness(o)
 need(all(w[k]==p[k] for k in w if k in p) and grass_fixed_actor(o,base,garden)==fixed,"actual new grass mesh source geometric fields and exact old actor/clock/node graph")
 w["retained_actual_r3_mesh"]=retained;w["fixed_original_grass_actor"]=fixed
 return w
def actual_chart(wood,garden,grain):
 m=wood.data;return {key:garden.bits(garden.get_attr(m,n,t)) for key,n,t in (("radial",grain.RAD,"FLOAT_VECTOR"),("axial",grain.AX,"FLOAT"))}
def same_grass_reopen(scene,base,garden,ar,proof):
 o=scene.objects[garden.OBJ];w=garden.meadow_witness(o);p=proof["mesh_witness"];old=ar["actual_grass"]["retained_actual_r3_mesh"]
 need(all(w[k]==ar["actual_grass"][k] for k in w) and all(w[k]==p[k] for k in w if k in p),"actual saved new fine turf, root-contact attribute and original native wind node graph")
 m=bpy.data.meshes[old["name"]];need(m.use_fake_user and all(old[k]==v for k,v in static_meadow(m,base,garden).items()),"original actual native r3 grass mesh retained in the new editable")
 need(grass_fixed_actor(o,base,garden)==ar["actual_grass"]["fixed_original_grass_actor"],"exact previous named grass actor, donor materials and live clock graph")
 return o
def evaluated_grass(scene,base,garden,o):
 near=garden.get_attr(o.data,garden.NEAR,"FLOAT")>.5;ends=garden.get_attr(o.data,garden.END,"FLOAT");origin=garden.get_attr(o.data,garden.FLOW,"FLOAT_VECTOR");rest=base.coords(o.data);out=[]
 for f in (1,82,233,506,615,640):
  scene.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(d);m=ev.to_mesh()
  try:
   xyz=base.coords(m);need(len(xyz)==len(rest) and np.array_equal(xyz[~near],rest[~near]),"actual unchanged far meadow remains at prior true physical source")
   age=float(scene["Growth age"]);c=near&(ends<=age-1e-6);v=near&(ends>age+.07)
   ec=float(np.max(np.abs(xyz[c]-origin[c]))) if c.any() else 0.
   bv=float(np.max(np.abs(xyz[v]-rest[v]))) if v.any() else 0.
   need(ec<=1e-6,"actual new physical grass withdrawn at rooted origin before source occupied grade")
   out.append({"frame":f,"age":age,"actual_withdrawn_near_vertices":int(c.sum()),"maximum_contact_origin_error_m":ec,"actual_clear_blade_motion_m":bv,"exact_original_far_vertices":int((~near).sum())})
  finally:ev.to_mesh_clear()
 need(any(x["actual_clear_blade_motion_m"]>.001 for x in out),"native living near meadow motion and actual grade seating")
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for n in ("old-stage","grounded-stage","asymmetric-stage","garden-stage","meadow-stage","optional-ground-stage","new-stage","cache","old-source-proof","prior-author","prior-author-guard","prior-readback","prior-reopen-guard","out"):
  ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author-receipt",type=Path);ap.add_argument("--author-receipt-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;src=Path(bpy.data.filepath).resolve();scene=bpy.context.scene
 need(bpy.app.version==(4,3,2) and sha(src)==a.master_sha and (scene.frame_start,scene.frame_end,scene.render.fps)==(1,640,24),"actual exact stock native runtime and original ages")
 need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=src.parent,"distinct fresh native output only")
 sys.path[:0]=[str(q.resolve()) for q in (a.new_stage,a.garden_stage,a.asymmetric_stage,a.grounded_stage,a.meadow_stage,a.optional_ground_stage,a.old_stage)]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_curvilinear_crest as crest
 import paired_root_r4_curvilinear_grain as grain
 import paired_root_r4_fine_grass_patch as patch
 from grounded_root_relief import source_arrays
 from asymmetric_bark_fields import local_fields
 m=json.loads((a.new_stage/"source-manifest.json").read_bytes());p=m["actual_parents"][k]
 def proof(n):return raw(a.new_stage/n,m["files"][n]["sha256"])
 rp=proof(p["geometry_proof"]);bp=proof("Paired-R4-Curvilinear-Bark-Stock-Proof.json")[k];cp=proof(p["existing_meadow_proof"]);mp=proof(p["fine_grass_proof"])
 priorar=raw(a.prior_author,p["author"]["sha256"]);priorag=raw(a.prior_author_guard,p["author_guard"]["sha256"]);rb=raw(a.prior_readback,p["reopen"]["sha256"]);rg=raw(a.prior_reopen_guard,p["reopen_guard"]["sha256"])
 need(priorar["new_master"]=={"name":p["name"],**p["master"]} and priorag["mode"]=="author" and priorag["result"]=="success" and rg["mode"]=="reopen" and rg["result"]=="success" and priorag["outputs"][a.prior_author.name]==info(a.prior_author) and rg["outputs"][a.prior_readback.name]==info(a.prior_readback) and rb["source_unchanged"] is True and rb["master_sha256"]==p["master"]["sha256"],"actual independently reopened previous same species fine-root garden")
 old_provenance=bpy.data.texts[PRIOR_NOTE].as_string();pn=json.loads(old_provenance);need(all(pn[q]==priorar[q] for q in pn),"actual previous rooted garden native source note retained")
 oldgardenmanifest=json.loads((a.garden_stage/"source-manifest.json").read_bytes());mg=oldgardenmanifest["native_parents"][k]["meadow_proof"]
 mgp=raw(a.garden_stage/mg,oldgardenmanifest["files"][mg]["sha256"])
 need(rb["meadow_source_proof_sha256"]==oldgardenmanifest["files"][mg]["sha256"]==cp["old_meadow_contact_source_proof_sha256"],"current actual old physical grass source proof")
 _,meta,dense,off,flat,roles,hosts=base.source_inputs(k,a.old_stage,a.cache,a.old_source_proof,p["old_source_proof_sha256"]);roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 wood=scene.objects[base.TREE];keys=wood.data.shape_keys.key_blocks;nv=len(wood.data.vertices);need(nv==p["wood_vertices"] and len(keys)==20,"same native original cambial topology and structural age map");base.verify_topology(wood.data,off,flat,roles)
 initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update()
 spec=runpy.run_path(str(a.old_stage/"botanical_presets.py"))["SPEC"][k]
 testimony=rp["all_age"]["keys"];expected=[x for x in testimony if x["kind"]=="saved_key"]
 need(len(testimony)==39 and len(expected)==20 and rb["bark_fields"]==bp["actual_old_native_fields"],"same complete exact r3 shape bank and actual bark source witness")
 if a.mode=="author":
  need(src.name==p["name"] and a.master_sha==p["master"]["sha256"] and NOTE not in bpy.data.texts and a.author_receipt is None and a.author_receipt_sha is None,"one distinct additive author from immutable actual r3 master")
  before=protected(scene,wood,base,garden);old_graphs=garden.actual_bark_graphs(wood);old_fields=garden.bark_fields(wood);need(old_fields==bp["actual_old_native_fields"] and old_graphs==rb["bark_graphs"],"exact actual native source older bark")
  arr=[garden.get_attr(wood.data,n,t) for n,t in ((base.P,"FLOAT_VECTOR"),(base.D,"FLOAT_VECTOR"),(base.A,"FLOAT"))];native_keys=[]
  for i,age in enumerate(AGES):
   old=base.key_coords(keys[i],nv);proof0=expected[i]
   need(garden.digest(old)==proof0["old_sha256"]==rb["native_key_positions"][i]["sha256"],"exact actual previous source age key")
   ne,_=crest.reshape(old,roots,age,k);z=np.flatnonzero(np.any(old!=ne,axis=1))
   need(len(z)==proof0["changed"] and garden.digest(ne)==proof0["candidate_sha256"] and np.all(np.isin(z,rids)) and not np.any(np.isin(z,hosts)) and np.array_equal(old[trunk[trunk>=0]],ne[trunk[trunk>=0]]),"actual root-only crest across earlier unchanged keys and proven late native key bytes")
   if len(z):keys[i].data.foreach_set("co",ne.reshape(-1))
   need(garden.digest(base.key_coords(keys[i],nv))==proof0["candidate_sha256"],"actual assigned original new root key")
   native_keys.append({"key":keys[i].name,"sha256":proof0["candidate_sha256"]})
   if i==19:old_adult=old;new_adult=ne
  local,w=local_fields(meta,dense,old_adult,new_adult,*arr)
  need(w==bp["actual_local_bark_update"] and all(garden.bits(v)==bp["actual_r4_future_native_original_fields"][n] for n,v in zip(("rest","flow","birth"),local)),"actual prior local bark flow verified and exact original direction/birth update")
  for n,ty,v,prop in ((base.P,"FLOAT_VECTOR",local[0],"vector"),(base.D,"FLOAT_VECTOR",local[1],"vector"),(base.A,"FLOAT",local[2],"value")):
   at=wood.data.attributes[n];need(at.domain=="POINT" and at.data_type==ty,"same original living bark field");at.data.foreach_set(prop,v.reshape(-1))
  coords,witness=grain.fields(meta,dense,off,flat,roles,new_adult);need(witness==bp["new_curvilinear_chart"],"actual existing native face-incidence curvilinear chart exact independent stock-system replay")
  grain.build(wood,scene,k,coords);wood.data.update();need(actual_chart(wood,garden,grain)=={q:witness[q] for q in ("radial","axial")} and garden.bark_fields(wood)==bp["actual_r4_future_native_original_fields"],"actual native physical ring charts and source bark fields assigned")
  newgraphs=garden.actual_bark_graphs(wood);need(all(newgraphs[q]==v for q,v in old_graphs.items() if int(q)>1) and all(newgraphs[q]!=old_graphs[q] for q in ("0","1")),"only trunk/root and true permanent scaffold new physical native shader graph; original fine twigs and spurs intact")
  meadow=mesh_grass(scene,spec,base,garden,patch,mgp,cp,mp,rb)
  scene.frame_set(initial);bpy.context.view_layer.update()
  need(protected(scene,wood,base,garden)==before and bpy.data.texts[PRIOR_NOTE].as_string()==old_provenance and sha(src)==a.master_sha,"actual old unrelated material, soil, topology, organs, all old camera and seasonal clock exact")
  scene.name=p["future_title"];w={"schema":"anuxeve.rare-tree.paired-r4-root-grain-turf-native-author.v1","species":k,"edition":p["future_edition"],"actual_r3_parent_sha256":p["master"]["sha256"],"actual_r3_stock_readback_sha256":p["reopen"]["sha256"],"earlier_r3_native_note_sha256":hashlib.sha256(old_provenance.encode()).hexdigest(),"protected_scene_sha256":before,"root_source_proof_sha256":m["files"][p["geometry_proof"]]["sha256"],"bark_source_proof_sha256":m["files"]["Paired-R4-Curvilinear-Bark-Stock-Proof.json"]["sha256"],"meadow_contact_proof_sha256":m["files"][p["existing_meadow_proof"]]["sha256"],"fine_grass_source_proof_sha256":m["files"][p["fine_grass_proof"]]["sha256"],"actual_native_keys":native_keys,"bark_fields":garden.bark_fields(wood),"bark_graphs":newgraphs,"previous_unmodified_small_bark_graphs":{q:v for q,v in old_graphs.items() if int(q)>1},"curvilinear_chart":actual_chart(wood,garden,grain),"actual_grass":meadow,"scope":"Actual additive physical existing root crest and older tissue material chart, prior native grass and far exact, actual independent stock reopen and shaded matched optical acceptance still pending."}
  bpy.data.texts.new(NOTE).write(json.dumps(w,sort_keys=True,indent=2)+"\n");dest=a.out/p["future_name"];need(not dest.exists(),"unique new editable only")
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
  need(dest.is_file() and sha(src)==a.master_sha,"actual new separate native master and exact intact prior")
  w["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),w)
  print("R4_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["future_edition"],"master":w["new_master"]},sort_keys=True),flush=True)
 else:
  need(src.name==p["future_name"] and scene.name==p["future_title"] and a.author_receipt and a.author_receipt_sha,"actual separate new source stock reopen")
  ar=raw(a.author_receipt,a.author_receipt_sha);nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(nt[q]==ar[q] for q in nt) and ar["new_master"]=={"name":src.name,**info(src)} and ar["actual_r3_parent_sha256"]==p["master"]["sha256"] and ar["actual_r3_stock_readback_sha256"]==p["reopen"]["sha256"],"actual immutable native new author lineage and exact prior master")
  need([garden.digest(base.key_coords(q,nv)) for q in keys]==[q["candidate_sha256"] for q in expected]==[q["sha256"] for q in ar["actual_native_keys"]],"exact native saved original root key bank")
  need(garden.bark_fields(wood)==ar["bark_fields"]==bp["actual_r4_future_native_original_fields"] and actual_chart(wood,garden,grain)==ar["curvilinear_chart"]=={q:bp["new_curvilinear_chart"][q] for q in ("radial","axial")} and garden.actual_bark_graphs(wood)==ar["bark_graphs"] and all(ar["bark_graphs"][q]==v for q,v in ar["previous_unmodified_small_bark_graphs"].items()),"actual saved curvilinear native bark attributes and source graph, other bark intact")
  need(protected(scene,wood,base,garden)==ar["protected_scene_sha256"] and hashlib.sha256(old_provenance.encode()).hexdigest()==ar["earlier_r3_native_note_sha256"],"actual previous rooted lineage and protected source unchanged")
  grass=same_grass_reopen(scene,base,garden,ar,mp);stock=runpy.run_path(str(a.old_stage/"reopen_rare_tree.py"),run_name="exact_original_native_stock")["check"];frames,anatomy=stock(scene,k,nv);old={q["frame"]:q for q in rb["frames"]}
  need([q["frame"] for q in frames]==list(old),"same actual native eleven source dates")
  for q in frames:need(all(q[x]==old[q["frame"]][x] for x in ("growth_age","season_clock","native_organ_counts","root_anchor_camera")),"exact actual existing leaf/flower/fruit/litter populations, original clocks/root anchoring")
  probes=evaluated_grass(scene,base,garden,grass);scene.frame_set(initial);bpy.context.view_layer.update()
  need(protected(scene,wood,base,garden)==ar["protected_scene_sha256"] and sha(src)==a.master_sha,"actual independent native stock read only, same master bytes")
  w={"schema":"anuxeve.rare-tree.paired-r4-root-grain-turf-native-reopen.v1","species":k,"edition":p["future_edition"],"source_unchanged":True,"master_sha256":a.master_sha,"actual_r3_parent_sha256":p["master"]["sha256"],"actual_r3_stock_readback_sha256":p["reopen"]["sha256"],"author_receipt_sha256":a.author_receipt_sha,"protected_scene_sha256":ar["protected_scene_sha256"],"native_key_positions":ar["actual_native_keys"],"bark_fields":ar["bark_fields"],"bark_graphs":ar["bark_graphs"],"curvilinear_chart":ar["curvilinear_chart"],"actual_grass":ar["actual_grass"],"actual_grass_contact_motion":probes,"frames":frames,"anatomy_in_editable":anatomy,"scope":"Actual stock independent native root-only original topology, local metric bark fields and actual native grass wind/grade/root contact and original lifecycle organ counts. No shaded native close beauty, app proof or photorealism claim."}
  save(a.out/"Native-Lifecycle-Readback.json",w)
  print("R4_NATIVE_REOPEN "+json.dumps({"species":k,"edition":p["future_edition"],"frames":[q["frame"] for q in frames]},sort_keys=True),flush=True)
if __name__=="__main__":main()
