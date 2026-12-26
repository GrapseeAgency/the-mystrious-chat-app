#!/usr/bin/env python3
"""Native R6 actual original mature organ first-autumn correction, guarded
source author or independent native stock. True first-year release origin,
ground and membership, one physical settled current/previous source cohort.
Later mature native scene, original growth, source organ geometry unchanged."""
import argparse,json,hashlib,sys,runpy,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Euler
NOTE="07 | True first-autumn mature cohort and grounded return"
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
 from first_autumn_native_mature_identity_operation import apply,protected,attr,OLD,PREFIX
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
   new={n:digest(attr(ob.data,n,"FLOAT"if n==ENABLE else"FLOAT_VECTOR"))for n in (RELEASE,GROUND,ENABLE)}if name.startswith("Leaf and falling")else{}
   dons=[q.inputs["Object"].default_value for q in group.nodes if q.bl_idname=="GeometryNodeObjectInfo"and q.inputs["Object"].default_value and q.inputs["Object"].default_value!=wood];ds={}
   for d in dons:
    ds[d.name]={"geometry":[digest(base.coords(d.data)),*[digest(q)for q in base.topology(d.data)]],"materials":{m.name:base.ngraph(m.node_tree)for m in d.data.materials}}
   result[name]={"original_positions":digest(base.coords(ob.data)),"original_fields":orig,"actual_new_first_source_fields":new,"actual_new_group":base.ngraph(group),"actual_new_group_ops":[[q.name,q.operation]for q in group.nodes if hasattr(q,"operation")],"actual_mod_clock_drivers":base.anim(ob),"actual_donors":ds}
  return json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
 before=state();need(before["actual_original_native_keys"]==[q["sha256"]for q in rb["native_key_positions"]]and before["actual_original_bark_fields"]==rb["bark_fields"]and before["actual_original_bark_chart"]==rb["curvilinear_chart"]and before["actual_original_bark_graphs"]==rb["bark_graphs"]and before["actual_original_meadow"]==rb["actual_grass"],"actual original full tree root, canopy source, field, bark and old meadow")
 if a.mode=="author":
  need(src.name==p["master_name"]and s.name==p["stored_scene_name"]and a.master_sha==p["master"]["sha256"]and NOTE not in bpy.data.texts and a.author is None and a.author_sha is None,"actual exact new first-autumn native only")
  result=apply(s,spec,wood,original_rows,keys,tri);need(state()==before and result["original_exact_protected_scene"]==before["actual_protected_non_first_autumn_scene"],"actual exact original other mature crown and rooted source retained")
  w=result["actual_native_release_source_witness"];need(w["actual_first_year_eligible_rows"]>=100 and w["actual_first_year_eligible_rows"]<=3500 and w["actual_max_clear_floor_gap_m"]<.012,"actual true physical grounded first-year living source count and clear soil contact")
  s.name=p["new_scene_name"];s.frame_set(init);bpy.context.view_layer.update();need(state()==before,"actual original complete prior scene after new first-autumn title")
  d={"schema":"anuxeve.rare-tree.r6-actual-first-autumn-native-author.v1","species":k,"edition":p["edition"],"prior_native_sha256":a.master_sha,"prior_native_readback_sha256":p["prior_readback"]["sha256"],"original_exact_scene_state":before,"actual_native_first_autumn_operation":result,"actual_native_actor_snapshot":snapshot(),"actual_first_autumn_census_sha256":m["files"][p["census_proof"]]["sha256"],"scope":"Actual same old original tree source. Exact current scene first-year release age and living eligibility, physically grounded young host landing, same original leaf survives settling and winter. Later mature source unchanged. Independent native and actual optical proof needed."}
  bpy.data.texts.new(NOTE).write(json.dumps(d,sort_keys=True,indent=2)+"\n");dest=a.out/p["new_master_name"];need(not dest.exists(),"fresh actual additive separate native source");bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False);need(dest.is_file()and sha(src)==a.master_sha,"actual prior native master unchanged")
  d["new_master"]={"name":dest.name,**info(dest)};save(a.out/dest.name.replace(".blend",".author.json"),d);print("FIRST_AUTUMN_NATIVE_AUTHOR "+json.dumps({"species":k,"edition":p["edition"],"master":d["new_master"]},sort_keys=True),flush=True)
 else:
  need(a.author and a.author_sha and sha(a.author)==a.author_sha and src.name==p["new_master_name"]and s.name==p["new_scene_name"],"actual separate new first-autumn native stock")
  ar=json.loads(a.author.read_bytes());nt=json.loads(bpy.data.texts[NOTE].as_string());need(all(ar[q]==v for q,v in nt.items())and ar["new_master"]=={"name":src.name,**info(src)}and before==ar["original_exact_scene_state"]and snapshot()==ar["actual_native_actor_snapshot"],"actual independently reopened exact source field, native actor graph and original same root/crown")
  wr=ar["actual_native_first_autumn_operation"]["actual_native_release_source_witness"];rowmap={};offset=0;floorflags={int(q["row"]):q for q in wr["actual_grounded_living_first_year_rows"]}
  for i in range(4):
   name=f"Leaf and falling cohort {i}";o=s.objects[name];d={n:attr(o.data,n,t)for n,t in (("original_host","INT"),("stable_organ_id","INT"),("leaf_scale","FLOAT"),("leaf_phase","FLOAT"),("born_age","FLOAT"),("rest_angles","FLOAT_VECTOR"),(RELEASE,"FLOAT_VECTOR"),(GROUND,"FLOAT_VECTOR"),(ENABLE,"FLOAT"))};d["global_indices"]=np.arange(offset,offset+len(d["stable_organ_id"]));offset+=len(d["stable_organ_id"]);rowmap[name]=d
  need(sum(int(np.count_nonzero(d["leaf_scale"]*d[ENABLE]>.018))for d in rowmap.values())==wr["actual_first_year_eligible_rows"],"actual exact independently reopened release eligible membership")
  prev_stock={q["frame"]:q for q in rb["frames"]};frames=(1,82,145,160,175,196,233,506,615,640);results=[]
  def sm(x,l,h):
   z=np.clip((x-l)/(h-l),0.,1.);return z*z*(3.-2.*z)
  for f in frames:
   s.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(dep);m0=e.to_mesh()
   try:xyz=base.coords(m0).astype(float)
   finally:e.to_mesh_clear()
   age=float(s["Growth age"]);yr=float(s["Season clock"]);p0=yr%1.;exp={};currentFirst=yr<1.;prevFirst=1.<=yr<1.5
   if currentFirst or prevFirst:
    for name,d in rowmap.items():
     ph=d["leaf_phase"].astype(float);sz=d["leaf_scale"].astype(float);birth=d["born_age"].astype(float);seat=xyz[d["original_host"]];drop=spec["fall_base"]+ph*spec["fall_spread"];dt=spec["fall_time"]*(.76+.24*ph);ff=np.clip((p0-drop)/dt,0.,1.);en=sm(age,birth,birth+.071)*sm(seat[:,2],.055,.175)
     if currentFirst:
      locked=seat*(1.-sm(ff,0.,.08)[:,None])+d[RELEASE].astype(float)*sm(ff,0.,.08)[:,None];q=ff**1.62;crest=np.sin(math.pi*ff)*np.sin(ff*10.3+ph*14.3);pos=locked*(1-q[:,None])+d[GROUND].astype(float)*q[:,None]+np.column_stack((.24*crest,.15*crest,np.zeros(len(ff))))
      scale=sz*np.where(ff>0,d[ENABLE],en)*sm(p0,spec["flush"]+ph*spec["flush_spread"],spec["flush"]+ph*spec["flush_spread"]+.068);idx=np.flatnonzero(scale>.018)
      angles=d["rest_angles"].astype(float);theta=(f/24.)*(5.75 if k=="ginkgo"else 4.25)+ph*12.;aw=.26 if k=="ginkgo"else .20
      live=angles+np.column_stack((aw*np.sin(theta)+5.9*ff,aw*.66*np.sin(theta+.87)+7.1*ff,5.7*ff));rest=np.column_stack((.14*np.sin(ph),.12*np.sin(ph*13.),math.tau*ph));diff=rest-live;rot=live+sm(ff,.72,1.)[:,None]*np.arctan2(np.sin(diff),np.cos(diff));exp[name]=(idx,pos,scale,ff,rot)
     else:
      scale=sz*d[ENABLE]*(1.-sm(p0,.135,.32));idx=np.flatnonzero(scale>.018);rot=np.column_stack((.14*np.sin(ph),.12*np.sin(ph*13.),math.tau*ph));exp[name]=(idx,d[GROUND].astype(float),scale,np.ones(len(ph)),rot)
   current=oldlitter=previous=settled=falling=attached=0;maxpos=0.;maxscale=0.;pairs=set();mingap=[];clear_gap=[]
   for inst in dep.object_instances:
    if not inst.is_instance or inst.parent is None:continue
    name=inst.parent.original.name
    if name.startswith("Own last-fall litter"):oldlitter+=1;continue
    if name not in rowmap:continue
    # Geometry Nodes may expose a temporary anonymous instance component
    # rather than the source ObjectInfo donor ID in depsgraph. Classify
    # the two distinct physical annual cohorts using actual source phase,
    # world position and exact scale, not that implementation detail.
    variant=int(name.rsplit(" ",1)[-1]);v=np.asarray(inst.matrix_world.translation,dtype=float);sc=np.asarray(inst.matrix_world.to_scale(),dtype=float)
    isprev=False;match=np.empty(0,np.int32)
    if currentFirst or prevFirst:
     d=rowmap[name];ix,pos,scale,ff,angles=exp[name];dist=np.linalg.norm(pos[ix]-v,axis=1)
     near=ix[dist<.0004];act=inst.matrix_world.to_3x3().normalized();matches=[]
     for j in near:
      if np.max(np.abs(sc-scale[j]))>=.001:continue
      rot0=Euler(tuple(angles[j]),"XYZ").to_matrix()
      if max(abs(act[a][b]-rot0[a][b])for a in range(3)for b in range(3))<.004:matches.append(j)
     match=np.asarray(matches,np.int32)
     if currentFirst:need(len(match)==1,"unique actual original same first-autumn source position, scale and orientation")
     elif len(match)==1:isprev=True
     else:need(len(match)<=1,"unique previous actual physical source landing")
    if isprev:previous+=1
    else:current+=1
    if not(currentFirst or isprev):continue
    need(len(match)==1,"actual unique source match for attached/flying/settled first leaf identity")
    i=int(match[0]);sid=int(d["stable_organ_id"][i]);need(sid not in pairs,"one original actual annual cohort leaf identity, no duplicate before/litter handoff");pairs.add(sid);maxpos=max(maxpos,float(np.linalg.norm(pos[i]-v)))
    err=float(np.max(np.abs(sc-scale[i])));need(err<.001,"actual same first-autumn release size through physical settling");maxscale=max(maxscale,err)
    donor_name=f"Verified persistence {k} leaf {variant}"if isprev else PREFIX+f"Same original leaf donor {variant}"
    if ff[i]<1e-5:attached+=1
    elif ff[i]>1.-1e-5:
     settled+=1;ph=float(d["leaf_phase"][i]);rest=Euler((.14*math.sin(ph),.12*math.sin(ph*13.),ph*math.tau),"XYZ");actual=inst.matrix_world.to_3x3().normalized();need(max(abs(actual[a][b]-rest.to_matrix()[a][b])for a in range(3)for b in range(3))<.003,"same actual final ground leaf pose across annual carry")
     donor=s.objects[donor_name];local=base.coords(donor.data).astype(float);mx=np.asarray(inst.matrix_world,dtype=float);world=local@mx[:3,:3].T+mx[:3,3];lo,hi=soil_floor_bounds(world[:,0],world[:,1]);gap=float(np.min(world[:,2]-hi));need(gap>=-.0008,"actual complete settled donor clear original true native floor");mingap.append(gap)
     if floorflags[int(d["global_indices"][i])]["root_clear"]:clear_gap.append(gap);need(gap<=.012,"actual clear root-free ground contact not floating leaf")
    else:falling+=1
   if currentFirst:need(oldlitter==previous==0 and len(pairs)==current,"no duplicate old first-year sampled litter or previous-year phantom")
   if f==82:need(current==prev_stock[f]["native_organ_counts"].get("leaf",0),"actual earlier original young canopy count unchanged before fall")
   if f==196:need(previous==wr["actual_first_year_eligible_rows"] and len(pairs)==previous and oldlitter==0 and settled==previous,"actual old real first-year physical settled original cohort, no retroactive born-after-release litter")
   if f in (233,506,615,640):
    need(previous==0 and current==prev_stock[f]["native_organ_counts"].get("leaf",0)and oldlitter==prev_stock[f]["native_organ_counts"].get("litter",0),"actual later mature native source cohort counts unchanged")
   results.append({"frame":f,"growth_age":age,"season_clock":yr,"actual_native_original_current_leaf_instances":current,"actual_native_previous_true_first_autumn_instances":previous,"actual_native_legacy_sampled_litter_instances":oldlitter,"actual_uniquely_matched_first_autumn_ids":len(pairs),"actual_first_autumn_attached":attached,"actual_first_autumn_falling":falling,"actual_first_autumn_settled":settled,"actual_native_physical_position_error_m":maxpos,"actual_native_scale_error":maxscale,"actual_native_min_final_floor_gap_m":min(mingap)if mingap else None,"actual_native_max_clear_floor_gap_m":max(clear_gap)if clear_gap else None})
  s.frame_set(init);bpy.context.view_layer.update();need(state()==before and snapshot()==ar["actual_native_actor_snapshot"]and sha(src)==a.master_sha,"actual exact original protected later life scene and new native data unchanged")
  save(a.out/"Native-First-Autumn-Readback.json",{"schema":"anuxeve.rare-tree.r6-actual-first-autumn-native-reopen.v1","species":k,"edition":p["edition"],"master_sha256":a.master_sha,"source_unchanged":True,"prior_native_sha256":p["master"]["sha256"],"author_receipt_sha256":a.author_sha,"original_exact_scene_state":before,"actual_native_first_autumn_dates":results,"actual_first_year_eligible_rows":wr["actual_first_year_eligible_rows"],"scope":"Actual independently reopened unique original first-autumn living leaf source and true carried settled cohort, actual later mature native leaf counts unchanged. No matched art acceptance."})
  print("FIRST_AUTUMN_NATIVE_REOPEN "+json.dumps({"species":k,"frames":[q["frame"]for q in results]},sort_keys=True),flush=True)
if __name__=="__main__":main()
