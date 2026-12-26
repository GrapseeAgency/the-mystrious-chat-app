#!/usr/bin/env python3
"""Actual current exact R6 first-cycle leaf source. True radial juvenile
petiole and unique original source seats, one living donor/identity through
attachment, falling and winter. Original R6 mature wood, crown, ground, bark,
materials and clocks stay byte-identical. No native render or old-file edit."""
import argparse,hashlib,json,sys,runpy,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Euler
NOTE="07 | First-cycle single living leaf and settled litter"
PRIOR="06 | Living rounded root crests and fine fissures"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def data(p,z):need(info(p)==z,"exact prior actual native source "+p.name);return json.loads(p.read_bytes())
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def save(p,d):
 with p.open("x")as f:json.dump(d,f,sort_keys=True,indent=2);f.write("\n")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--species",choices=("ginkgo","sweetgum"),required=True);ap.add_argument("--mode",choices=("author","reopen"),required=True)
 for q in ("base","stage","out","prior-author","prior-guard","prior-readback","prior-reopen-guard","cache","old-source-proof"):ap.add_argument("--"+q,type=Path,required=True)
 ap.add_argument("--master-sha",required=True);ap.add_argument("--author",type=Path);ap.add_argument("--author-sha")
 a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);k=a.species;B=a.base;P=a.stage;m=json.loads((P/"source-manifest.json").read_bytes());p=m["species"][k];src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
 need(bpy.app.version==(4,3,2)and np.__version__=="2.2.4"and sha(src)==a.master_sha and (s.frame_start,s.frame_end,s.render.fps)==(1,640,24)and a.out.is_dir()and not list(a.out.iterdir())and a.out.resolve()!=src.parent,"exact current stock native source and fresh distinct output")
 sys.path[:0]=[str(P.resolve())]+[str((B/q).resolve())for q in m["import_dirs"][k]]
 import author_grounded_cambial as base
 import paired_root_r3_native_operation as garden
 import paired_root_r4_native_author_reopen as r4
 import paired_root_r4_curvilinear_grain as grain
 from juvenile_native_single_identity_r6_operation_v2 import apply,protected_scene,get_attr,OLD_ACTORS,PREFIX,OPP,BIRTH,FIRST
 p0=data(a.prior_author,p["prior_author"]);g0=data(a.prior_guard,p["prior_guard"]);rb=data(a.prior_readback,p["prior_readback"]);g1=data(a.prior_reopen_guard,p["prior_reopen_guard"])
 need(g0["result"]==g1["result"]=="success"and g0["mode"]=="author"and g1["mode"]=="reopen"and g0["outputs"][a.prior_author.name]==p["prior_author"]and g1["outputs"][a.prior_readback.name]==p["prior_readback"]and rb["master_sha256"]==p["master"]["sha256"]and rb["source_unchanged"]and p0["new_master"]=={"name":p["master_name"],**p["master"]},"actual prior R6 native author and independent stock")
 priornote=bpy.data.texts[PRIOR].as_string();need(all(p0[q]==v for q,v in json.loads(priornote).items()),"actual exact older R6 source note")
 rbind=data(P/p["rebind_proof"],m["files"][p["rebind_proof"]]);pc=data(P/p["continuity_proof"],m["files"][p["continuity_proof"]])
 need(rbind["actual_current_r6_native_stock_readback_sha256"]==p["prior_readback"]["sha256"]and pc["actual_R6_source_rebind_sha256"]==m["files"][p["rebind_proof"]]["sha256"]and rbind["actual_new_candidate_count"]==p["new_count"]and pc["actual_stable_first_cycle_rows"]==10+p["new_count"]and pc["actual_latest_settled_clock"]<1.,"actual original exact living juvenile source rows and same single identity release/settle continuity")
 old_stage=B/p["old_species_stage"];spec=runpy.run_path(str(old_stage/"botanical_presets.py"))["SPEC"][k];wood=s.objects[base.TREE];nv=len(wood.data.vertices);init=s.frame_current;s.frame_set(init);bpy.context.view_layer.update()
 def original_state():
  return {"actual_original_wood_topology":[digest(z)for z in base.topology(wood.data)],"actual_original_wood_keys":[digest(base.key_coords(q,nv))for q in wood.data.shape_keys.key_blocks],"actual_rooted_bark_fields":garden.bark_fields(wood),"actual_rooted_bark_chart":r4.actual_chart(wood,garden,grain),"actual_original_bark_graphs":garden.actual_bark_graphs(wood),"actual_original_grass":garden.meadow_witness(s.objects[garden.OBJ]),"actual_prior_native_note_sha256":hashlib.sha256(priornote.encode()).hexdigest(),"protected_non_first_cycle_scene":protected_scene(s,wood)}
 def young():return [o for o in s.objects if o.name in OLD_ACTORS or(o.name.startswith(PREFIX)and "Living alternate " in o.name)]
 def snapshot():
  out={}
  for o in young():
   attrs={}
   for n,t in (("stable_organ_id","INT"),("original_host","INT"),("branch_id","INT"),("spur_id","INT"),("leaf_scale","FLOAT"),("leaf_phase","FLOAT"),("born_age","FLOAT"),("ground_seat","FLOAT_VECTOR"),("rest_angles","FLOAT_VECTOR"),(OPP,"INT"),(BIRTH,"FLOAT"),(FIRST,"FLOAT")):
    v=get_attr(o.data,n,t);attrs[n]={"bytes":v.nbytes,"sha256":digest(v)}
   need(len(o.modifiers)==1 and o.modifiers[0].node_group.name.startswith(PREFIX),"one stable actual living first-cycle actor mode")
   q=o.modifiers[0].node_group;ds=[n.inputs["Object"].default_value for n in q.nodes if n.bl_idname=="GeometryNodeObjectInfo" and n.inputs["Object"].default_value and n.inputs["Object"].default_value.name.startswith(PREFIX)]
   need(len(ds)==1,"one actual continuous donor ID through growth, falling and settling")
   d=ds[0];mats={}
   for mat in d.data.materials:
    need(mat.name.startswith(PREFIX),"actual new derivative living leaf material only");mats[mat.name]=base.ngraph(mat.node_tree)
   out[o.name]={"positions":digest(base.coords(o.data)),"attrs":attrs,"graph":base.ngraph(q),"ops":[[n.name,n.operation]for n in q.nodes if hasattr(n,"operation")],"animation":base.anim(o),"actual_single_donor":d.name,"actual_single_donor_points":digest(base.coords(d.data)),"actual_single_donor_topology":[digest(z)for z in base.topology(d.data)],"actual_single_donor_materials":mats}
  return json.loads(json.dumps(out,sort_keys=True,allow_nan=False))
 before=original_state();need(before["actual_original_wood_keys"]==[q["sha256"]for q in rb["native_key_positions"]]and before["actual_rooted_bark_fields"]==rb["bark_fields"]and before["actual_rooted_bark_chart"]==rb["curvilinear_chart"]and before["actual_original_bark_graphs"]==rb["bark_graphs"]and before["actual_original_grass"]==rb["actual_grass"],"actual all existing original R6 rooted canopy, materials, chart and meadow remain")
 if a.mode=="author":
  need(src.name==p["master_name"]and s.name==p["stored_scene_name"]and a.master_sha==p["master"]["sha256"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"actual distinct same-source juvenile native author only")
  r=apply(s,spec,old_stage,a.cache,a.old_source_proof,p["old_source_proof_sha"],p["master_name"],before["actual_original_wood_keys"])
  need(r["plan"]["candidate_address_sha256"]==rbind["actual_current_rebound_candidate_address_sha256"] and original_state()==before,"actual same exact earlier juvenile source addresses and all protected original tree untouched")
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();need(original_state()==before,"actual protected exact original whole source after new native scene title")
  d={"schema":"anuxeve.rare-tree.r6-single-identity-first-cycle-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"original_exact_scene_state":before,"actual_native_first_cycle_operation":r,"actual_single_first_cycle_actor_snapshot":snapshot(),"actual_source_rebind_sha256":m["files"][p["rebind_proof"]]["sha256"],"actual_continuity_source_sha256":m["files"][p["continuity_proof"]]["sha256"],"scope":"Actual same living first-cycle leaves from real original support addresses and source-native clock. Single same donor through continuous falling, settling, pigment drying. Mature original tree and native source entirely unchanged."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dst=a.out/p["new_master_name"];need(not dst.exists(),"fresh new native editable");bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,check_existing=False);need(dst.is_file()and sha(src)==a.master_sha,"actual prior exact current R6 native retained")
  d["new_master"]={"name":dst.name,**info(dst)};save(a.out/dst.name.replace(".blend",".author.json"),d);print("JUV_R6_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"actual separate current R6 juvenile native reopen")
  ar=json.loads(a.author.read_bytes());note=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in note.items())and ar["new_master"]=={"name":src.name,**info(src)}and ar["original_exact_scene_state"]==before and snapshot()==ar["actual_single_first_cycle_actor_snapshot"],"actual independently saved source identity and old rooted scene")
  plan=ar["actual_native_first_cycle_operation"]["plan"];initial_ids={int(q["index"])for q in plan["corrected_original_nursery"]};new_ids={int(q["index"])for q in plan["new_juvenile_rows"]};need(len(initial_ids)==10 and len(new_ids)==p["new_count"]and initial_ids.isdisjoint(new_ids),"actual unique first-cycle stable identities")
  from r6_living_side_root_body_v2 import soil_floor_bounds
  land_receipts={int(q["stable_id"]):q for q in plan["actual_true_grounded_landing_receipts"]};need(set(land_receipts)==initial_ids|new_ids,"actual physical donor ground-contact receipt for every unique native source row")
  donor_map={name:s.objects[q["actual_single_donor"]]for name,q in ar["actual_single_first_cycle_actor_snapshot"].items()};rowmap={}
  for ob in young():
   rowmap[ob.name]={n:get_attr(ob.data,n,t)for n,t in (("stable_organ_id","INT"),("original_host","INT"),(OPP,"INT"),(BIRTH,"FLOAT"),(FIRST,"FLOAT"),("ground_seat","FLOAT_VECTOR"),("leaf_phase","FLOAT"),("leaf_scale","FLOAT"))}
  species_counts=[];frames=(1,82,111,145,160,175,196,233,506,615,640)
  def sm(x,l,h):
   d=np.clip((x-l)/(h-l),0.,1.);return d*d*(3.-2.*d)
  for frame in frames:
   s.frame_set(frame);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();tree=wood.evaluated_get(dep);m0=tree.to_mesh()
   try:xyz=base.coords(m0).astype(float)
   finally:tree.to_mesh_clear()
   age=float(s["Growth age"]);yr=float(s["Season clock"]);need(len(xyz)==nv and np.all(np.isfinite(xyz)),"actual evaluated same original source seats")
   roww={}
   for name,q in rowmap.items():
    ph=q["leaf_phase"].astype(float);u=min(yr,1.);drop=spec["fall_base"]+ph*spec["fall_spread"];dt=spec["fall_time"]*(.76+.24*ph);f=np.clip((u-drop)/dt,0.,1.);blend=f**1.62;crest=np.sin(math.pi*f)*np.sin(f*10.3+ph*14.3);seat=xyz[q["original_host"]];land=q["ground_seat"].astype(float)
    pos=seat*(1.-blend[:,None])+land*blend[:,None]+np.column_stack((.13*crest,.085*crest,np.zeros(len(f))))
    birth=q[BIRTH];enable=np.maximum(q[FIRST],sm(age,birth,birth+.042));bud=spec["flush"]+ph*spec["flush_spread"];leaf=sm(u,bud,bud+.068);carry=(1.-sm(yr%1.,.135,.32))if 1.<=yr<1.5 else 0.;scale=q["leaf_scale"]*enable*np.maximum(float(yr<1.)*leaf,carry)
    roww[name]=(f,pos,scale,ph)
   matched=set();attached=falling=settled=0;oldcount=newcount=0;dot=[];maxerr=0.;maxscale=0.;maxground=0.;actual_min_floor_gap=[];actual_clear_soil_gap=[]
   for inst in dep.object_instances:
    if not inst.is_instance or inst.parent is None:continue
    name=inst.parent.original.name
    if name not in rowmap:continue
    q=rowmap[name];f,pos,sc,ph=roww[name];v=np.asarray(inst.matrix_world.translation,dtype=float);dif=np.linalg.norm(pos-v,axis=1);near=np.flatnonzero(dif<.00035)
    need(len(near)==1,"actual first-cycle same original attached/flight/settled source position exactly unique")
    i=int(near[0]);x=int(q["stable_organ_id"][i]);need(x not in matched and sc[i]>.0179,"one actual real visible stable leaf identity no duplicates");matched.add(x);oldcount+=int(x in initial_ids);newcount+=int(x in new_ids);maxerr=max(maxerr,float(dif[i]))
    actualscale=np.asarray(inst.matrix_world.to_scale(),dtype=float);err=float(np.max(np.abs(actualscale-sc[i])));maxscale=max(maxscale,err);need(err<.001,"actual same living leaf constant scale across contact")
    if f[i]<1e-5:
     attached+=1;direction=np.asarray(inst.matrix_world.to_3x3()@Vector((0.,1.,0.)),dtype=float)[:2];side=(xyz[q["original_host"][i]]-xyz[q[OPP][i]])[:2];v0=float(direction@side/max(1e-12,np.linalg.norm(direction)*np.linalg.norm(side)));dot.append(v0);need(v0>.95,"actual same original live radial young petiole")
    elif f[i]>1.-1e-5:
     settled+=1;rest=Euler((.14*math.sin(ph[i]),.12*math.sin(ph[i]*13.),ph[i]*math.tau),"XYZ");actual=inst.matrix_world.to_3x3().normalized();e=max(abs(actual[a][b]-rest.to_matrix()[a][b])for a in range(3)for b in range(3));maxground=max(maxground,e);need(e<.003,"actual ground pose matches same leaf continuous settling")
     local=base.coords(donor_map[name].data).astype(float);mx=np.asarray(inst.matrix_world,dtype=float);world=local@mx[:3,:3].T+mx[:3,3];lo,hi=soil_floor_bounds(world[:,0],world[:,1]);gap=float(np.min(world[:,2]-hi));need(gap>=-.0007,"actual independently evaluated same settled donor does not penetrate true old native soil");actual_min_floor_gap.append(gap)
     if land_receipts[x]["actual_root_clear_through_first_winter_fade"]:actual_clear_soil_gap.append(gap);need(gap<=.012,"actual clear soil resting contact remains close, not floating prop")
    else:falling+=1
   if frame==1:need(oldcount==p["initial"]and newcount==0 and settled==falling==0,"actual original initial first-cycle count unchanged")
   if frame==82:need(oldcount==10 and newcount==10 and attached==20,"actual same twenty visible alternating original young leaf seats")
   if frame==196:need(oldcount==10 and newcount==p["new_count"]and settled==10+p["new_count"]and attached==falling==0,"actual same unique leaves settled through winter, not duplicate actors")
   if frame>=233:need(not matched,"first-cycle living settled cohort absent after actual subsequent spring fade")
   species_counts.append({"frame":frame,"growth_age":age,"season_clock":yr,"native_actual_unique_source_leaf_ids":len(matched),"native_old_nursery_ids":oldcount,"native_new_juvenile_ids":newcount,"native_attached":attached,"native_falling":falling,"native_settled":settled,"native_max_actual_source_position_error_m":maxerr,"native_max_same_scale_error":maxscale,"native_min_attached_radial_dot":min(dot)if dot else None,"native_max_settled_rotation_basis_error":maxground,"actual_native_min_full_donor_floor_gap_m":min(actual_min_floor_gap)if actual_min_floor_gap else None,"actual_native_max_clear_soil_contact_gap_m":max(actual_clear_soil_gap)if actual_clear_soil_gap else None})
  s.frame_set(init);bpy.context.view_layer.update();need(original_state()==before and snapshot()==ar["actual_single_first_cycle_actor_snapshot"]and sha(src)==a.master_sha,"all actual existing mature source protected and new single earlier actor unchanged")
  save(a.out/"Native-First-Cycle-Readback.json",{"schema":"anuxeve.rare-tree.r6-single-identity-first-cycle-native-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_native_first_cycle_dates":species_counts,"scope":"Actual independently evaluated single stable first-cycle leaf identity, source position and scale/settled pose across original lifecycle clocks, original rooted mature source unchanged. Same-lens art still required."})
  print("JUV_R6_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in species_counts]},sort_keys=True),flush=True)
if __name__=="__main__":main()
