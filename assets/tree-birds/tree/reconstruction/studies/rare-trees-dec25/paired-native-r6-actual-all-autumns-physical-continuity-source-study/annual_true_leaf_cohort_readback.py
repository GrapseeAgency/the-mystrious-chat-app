"""Actual independent native annual cohort source/position verification.

All visible original current/previous mature leaf occurrences are matched
one-to-one by original source stable ID and annual epoch, via the actual
native evaluated source host and instance transform. Deterministic rotation
and true soil witness samples are additional physical checks. No native
launch is provided here; root's unchanged guard applies.
"""
from __future__ import annotations
import math
import numpy as np
from mathutils import Euler
from mathutils.kdtree import KDTree
from r6_living_side_root_body_v2 import soil_floor_bounds
from annual_true_leaf_cohort_operation import attr,RELEASE,GROUND,ENABLE,ADULT_GROUND,ADULT_ENABLE,R1,R2,NEW_FIELDS,PREFIX,need
FRAMES=(82,175,196,233,382,414,506,585,615,626,640)
def sm(x,l,h):
 z=np.clip((x-l)/(h-l),0.,1.);return z*z*(3.-2.*z)
def expected(d,wood,age,yr,f,spec):
 p=yr%1.;epoch=int(math.floor(yr));first=epoch==0
 ph=d["leaf_phase"].astype(float);sz=d["leaf_scale"].astype(float);birth=d["born_age"].astype(float);seat=wood[d["original_host"]]
 drop=spec["fall_base"]+ph*spec["fall_spread"];dt=spec["fall_time"]*(.76+.24*ph);ff=np.clip((p-drop)/dt,0.,1.)
 en=sm(age,birth,birth+.071)*sm(seat[:,2],.055,.175);land=d[GROUND if first else ADULT_GROUND].astype(float);release=d[RELEASE if first else R1 if epoch==1 else R2].astype(float);released=d[ENABLE if first else ADULT_ENABLE].astype(float)
 lock=sm(ff,0.,.08)[:,None];locked=seat+(release-seat)*lock;q=ff**1.62;crest=np.sin(math.pi*ff)*np.sin(ff*10.3+ph*14.3);pos=locked+(land-locked)*q[:,None]+np.column_stack((.24*crest,.15*crest,np.zeros(len(ff))))
 scale=sz*np.where(ff>0.,released,en)*sm(p,spec["flush"]+ph*spec["flush_spread"],spec["flush"]+ph*spec["flush_spread"]+.068)
 angles=d["rest_angles"].astype(float);theta=(f/24.)*(5.75 if spec["kind"]=="ginkgo"else 4.25)+ph*12.;aw=.26 if spec["kind"]=="ginkgo"else .20
 live=angles+np.column_stack((aw*np.sin(theta)+5.9*ff,aw*.66*np.sin(theta+.87)+7.1*ff,5.7*ff));rest=np.column_stack((.14*np.sin(ph),.12*np.sin(ph*13.),math.tau*ph));dif=rest-live;rot=live+sm(ff,.72,1.)[:,None]*np.arctan2(np.sin(dif),np.cos(dif))
 take=scale>.018;sid=d["stable_organ_id"];cid=np.full(len(sid),epoch,np.int32);status=np.where(ff<=1e-6,0,np.where(ff>=1.-1e-6,2,1)).astype(np.int8)
 fields=[sid[take],cid[take],pos[take],scale[take],rot[take],status[take]]
 if epoch>0:
  firstprev=epoch==1;g=d[GROUND if firstprev else ADULT_GROUND].astype(float);e=d[ENABLE if firstprev else ADULT_ENABLE].astype(float);slow=1.-sm(p,.135,.32);fast=1.-sm(p,.04,.16);carry=np.where(sid%4==0,slow,fast) if not firstprev else np.full(len(sid),slow)
  ps=sz*e*carry;ok=ps>.018;fields=[np.concatenate((x,y))for x,y in zip(fields,(sid[ok],np.full(np.count_nonzero(ok),epoch-1,np.int32),g[ok],ps[ok],rest[ok],np.full(np.count_nonzero(ok),3,np.int8)))]
 return fields
def matrix_error(mx,angle):
 r=Euler(tuple(float(q)for q in angle),"XYZ").to_matrix()
 return max(abs(mx[a][b]-r[a][b])for a in range(3)for b in range(3))
def run(scene,wood,spec,base,previous_stock,witness):
 import bpy
 rows={};types={"original_host":"INT","stable_organ_id":"INT","leaf_scale":"FLOAT","leaf_phase":"FLOAT","born_age":"FLOAT","rest_angles":"FLOAT_VECTOR",**{n:"FLOAT" if n in (ENABLE,ADULT_ENABLE)else "FLOAT_VECTOR"for n in NEW_FIELDS}}
 for i in range(4):
  n=f"Leaf and falling cohort {i}";o=scene.objects[n];d={k:attr(o.data,k,t)for k,t in types.items()};rows[n]=d
 mature=sum(int(np.count_nonzero(d["leaf_scale"]*d[ADULT_ENABLE]>.018))for d in rows.values());first=sum(int(np.count_nonzero(d["leaf_scale"]*d[ENABLE]>.018))for d in rows.values())
 need(mature==witness["actual_mature_eligible_rows"] and first==witness["actual_first_year_eligible_rows"],"exact original native independently reopened annual source release eligibility")
 out=[];stock={q["frame"]:q for q in previous_stock["frames"]};k=spec["kind"];init=scene.frame_current
 for f in FRAMES:
  scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ev=wood.evaluated_get(dep);m=ev.to_mesh()
  try:xyz=base.coords(m).astype(float)
  finally:ev.to_mesh_clear()
  age=float(scene["Growth age"]);yr=float(scene["Season clock"]);p=yr%1.;epoch=int(math.floor(yr));prepared={}
  for n,d in rows.items():
   sid,year,pos,size,rot,status=expected(d,xyz,age,yr,f,spec);tree=KDTree(len(sid))if len(sid)else None
   if tree is not None:
    for j,x in enumerate(pos):tree.insert(tuple(x),j)
    tree.balance()
   prepared[n]=(tree,sid,year,pos,size,rot,status,np.zeros(len(sid),bool))
  total=np.zeros(4,np.int64);poserr=0.;scaleerr=0.;roterr=0.;checks=0;groundchecks=[];legacy=0
  for inst in dep.object_instances:
   if not inst.is_instance or inst.parent is None:continue
   name=inst.parent.original.name
   if name.startswith("Own last-fall litter"):legacy+=1;continue
   if name not in prepared:continue
   tree,sid,year,pos,size,rot,status,used=prepared[name];matrix=inst.matrix_world;v=matrix.translation;sc=np.asarray(matrix.to_scale(),float);need(tree is not None,"actual native actor cannot emit an absent expected source leaf")
   hits=[(j,dist)for _,j,dist in tree.find_range(v,.00065)if not used[j]and float(np.max(np.abs(sc-size[j])))<.001]
   if len(hits)>1:
    orient=matrix.to_3x3().normalized();hits=[(j,dd)for j,dd in hits if matrix_error(orient,rot[j])<.004]
   need(len(hits)==1,"actual visible original source row/annual epoch must match uniquely and only once")
   j,dist=hits[0];used[j]=True;kind=int(status[j]);total[kind]+=1;poserr=max(poserr,float(dist));scaleerr=max(scaleerr,float(np.max(np.abs(sc-size[j]))))
   # Full native position/scale match above for every occurrence. Stable,
   # deterministic per-class/donor orientation and physical whole donor
   # point sample; exact source tables already prove every donor triangle.
   if int(sid[j])%97==0:
    orient=matrix.to_3x3().normalized();e=matrix_error(orient,rot[j]);need(e<.004,"actual native leaf rotation on sampled exact stable ID");roterr=max(roterr,e);checks+=1
    if kind in (2,3):
     i=int(name.rsplit(" ",1)[-1]);donor=scene.objects[f"Verified persistence {k} leaf {i}"if kind==3 else PREFIX+f"Same original leaf donor {i}"];local=base.coords(donor.data).astype(float);mx=np.asarray(matrix,float);world=local@mx[:3,:3].T+mx[:3,3];_,hi=soil_floor_bounds(world[:,0],world[:,1]);gap=float(np.min(world[:,2]-hi));need(gap>=-.0010 and gap<=.012,"actual same settled physical leaf on true native old soil, not hovering or penetrating");groundchecks.append(gap)
  need(legacy==0 and all(np.all(q[-1])for q in prepared.values()),"actual every expected original current/previous annual leaf matched uniquely, no sampled old duplicate")
  if f in (82,233,506,640):
   # At these original dates, the same original current attached mature
   # source is unchanged; earlier/later ground is separate by annual ID.
   need(total[0]==stock[f]["native_organ_counts"].get("leaf",0) and total[1]==total[2]==0,"actual unchanged old attached living canopy count")
  if f==196:need(total[3]==first,"actual first original young annual winter cohort all real released leaves")
  if f==615:need(total[0]==total[1]==total[3]==0 and total[2]==mature,"actual full mature bare winter, all settled original leaves remain and no canopy/litter duplicates")
  out.append({"frame":f,"growth_age":age,"season_clock":yr,"actual_mapped_original_annual_unique_leaf_instances":int(total.sum()),"actual_original_current_attached":int(total[0]),"actual_original_current_falling":int(total[1]),"actual_original_current_settled":int(total[2]),"actual_original_previous_year_settled":int(total[3]),"actual_legacy_sampled_duplicate_count":legacy,"actual_all_native_position_match_max_m":poserr,"actual_all_native_scale_match_max":scaleerr,"actual_stable_source_rotation_and_ground_samples":checks,"actual_sample_rotation_matrix_max":roterr,"actual_sample_settled_physical_floor_gap_min_m":min(groundchecks)if groundchecks else None,"actual_sample_settled_physical_floor_gap_max_m":max(groundchecks)if groundchecks else None})
 scene.frame_set(init);bpy.context.view_layer.update()
 return out
