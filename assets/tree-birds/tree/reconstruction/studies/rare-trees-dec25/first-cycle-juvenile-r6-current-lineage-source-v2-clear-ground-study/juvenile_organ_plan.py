"""Exact source-indexed first-cycle foliage and radial petiole plan.

No bpy, no native launch, no writes. All geometry inputs must be the actual
independently reopened grounded wood key coordinates for the prior candidate.
Old original organ rows are immutable. The result corrects ten nursery
orientations and adds restrained alternate leaf stations on real living leader
and young long shoots, not new branches or short-shoot replicas.
"""
from __future__ import annotations
from math import atan2,cos,sin,pi,tau,sqrt
import hashlib
from random import Random
import numpy as np
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
GOLDEN=pi*(3.-sqrt(5.))
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(a):return hashlib.sha256(np.asarray(a,dtype="<f4").tobytes()).hexdigest()
def unit(a):
 a=np.asarray(a,dtype=np.float64);n=float(np.linalg.norm(a));return a/max(n,1.e-12)
def leaf_axis(x,y,z):
 # Blender XYZ Euler rotation of the exact local +Y petiole direction.
 return np.asarray([cos(z)*sin(y)*sin(x)-sin(z)*cos(x),sin(z)*sin(y)*sin(x)+cos(z)*cos(x),cos(y)*sin(x)])
def outward_yaw(side,rx,ry):
 xy=unit(np.asarray(side)[:2]);need(np.linalg.norm(xy)>.99,"real nonvertical outward surface direction")
 local=atan2(cos(rx),sin(ry)*sin(rx))
 return (atan2(xy[1],xy[0])-local+pi)%tau-pi
def key_pos(keys,age,indices):
 age=float(np.clip(age,0.,1.));i=int(np.clip(np.searchsorted(AGES,age,side="right")-1,0,len(AGES)-2));t=(age-AGES[i])/(AGES[i+1]-AGES[i])
 return np.asarray(keys[i][indices],dtype=np.float64)*(1-t)+np.asarray(keys[i+1][indices],dtype=np.float64)*t
def ground(spec,keys,host,phase,age_at_season):
 # Land near the actual first-cycle stem/branch at its abscission age, not the
 # unrelated mature rest coordinates used by the earlier nursery rows.
 t=spec["fall_base"]+phase*spec["fall_spread"];age=float(age_at_season(t));seed=key_pos(keys,age,[host])[0];h=max(0.,seed[2])
 x=seed[0]+min(.70,.14+.15*h)*(.72+.28*cos(phase*tau));y=seed[1]+min(.42,.09+.12*h)*sin(phase*tau+.5)
 z=.008*cos(.71*x+.48*y)-.008+.026*sin(.14*x)*sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))+.010
 return [float(x),float(y),float(z)],age
def build(spec,meta,dense,rows,keys,key_hashes,age_at_season):
 k=spec["kind"];is_g=k=="ginkgo";axes=meta["axes"];leaves,repro=rows
 need(k in ("sweetgum","ginkgo") and len(keys)==len(AGES)==len(key_hashes) and all(sha(x)==h for x,h in zip(keys,key_hashes)),"all actual native key bytes independently bound")
 need(len(keys[0])==meta["witness"]["total_wood_vertices"],"exact original anatomical vertex indexing")
 # Select only original living young shoot axes; never invent or leaf up root
 # tissue, real adult boughs, woody ginkgo short-shoot supports or dormant tips.
 selected=[q for q in axes if q["id"]==0 or (q["order"] in (1,2) and q["start"]<=.295 and q["full"]<=.90)]
 axis_index={q["id"]:q for q in selected};rings={};address={};occupied={}
 for q in selected:
  i=q["id"];T=dense[meta["offset"][i]:meta["offset"][i]+q["rings"]*q["sides"]].reshape(q["rings"],q["sides"])
  rings[i]=T;address[i]={int(v):(r,j) for r,row in enumerate(T) for j,v in enumerate(row) if v>=0};occupied[i]=[]
 for x in leaves+repro:
  i=x["branch"]
  if i in address and x["host"] in address[i]:
   r,j=address[i][x["host"]];occupied[i].append((r,j,x["index"]))
 original_ids={x["index"] for x in leaves+repro};next_id=max(original_ids)+1
 all_hosts={x["host"] for x in leaves+repro};new=[];nursery=[];pre=[]
 for x in leaves:
  if x["spur"]!=-1:continue
  need(x["branch"]==0,"the identical ten initial nursery seats")
  r,j=address[0][x["host"]];T=rings[0];opp=int(T[r,(j+T.shape[1]//2)%T.shape[1]])
  need(opp>=0 and opp!=x["host"],"actual opposite surface address on same original trunk ring")
  a=key_pos(keys,0.,[x["host"],opp]);side=unit(a[0]-a[1]);old=leaf_axis(x["tilt"],x["roll"],x["spin"])
  yaw=outward_yaw(side,x["tilt"],x["roll"]);new_axis=leaf_axis(x["tilt"],x["roll"],yaw)
  need(float(new_axis@side)>=.70,"new existing petiole outward rather than tangential/inward")
  row=dict(x);row.update({"source_kind":"nursery-existing","opposite":opp,"source_ring":r,"spin":yaw,"early_leaf_shape":not is_g,"birth_age":0.,"old_angles":[x["tilt"],x["roll"],x["spin"]]})
  row["land"],row["landing_age"]=ground(spec,keys,row["host"],row["phase"],age_at_season)
  pre.append({"stable_id":x["index"],"host":x["host"],"opposite":opp,"old_radial_dot":float(old@side),"new_radial_dot":float(new_axis@side)})
  nursery.append(row)
 need(len(nursery)==10,"exact original first leaf identities")
 rr=Random(spec["seed"]+940271)
 # Sweetgum young growth is denser and strongly alternate. Ginkgo is a
 # slower establishing clone with only single alternate fans along long shoots.
 cap=40 if is_g else 54
 for q in selected:
  i=q["id"];T=rings[i];rN,sN=T.shape
  candidates=list(range(40,84,2)) if i==0 else list(range(max(4,int(rN*.23)),rN-3,3))
  remain=12 if i==0 else 4 if is_g else 5
  for r in candidates:
   if remain<=0 or len(new)>=cap:break
   if any(abs(r-p[0])<2 for p in occupied[i]):continue
   valid=np.flatnonzero(T[r]>=0);ring=T[r,valid]
   if not len(valid):continue
   # Pick exactly one alternate insertion at an unoccupied surface vertex
   # whose actual opposing vertex exists. Angular score spreads nearby leaves
   # without forcing camera-facing behavior.
   target_angle=(q["angle"]+r*GOLDEN/2)%tau
   trial=[]
   for j in valid:
    host=int(T[r,j]);opp=int(T[r,(j+sN//2)%sN])
    if host in all_hosts or opp<0 or host==opp:continue
    angle=j*tau/sN
    nearby=[abs((angle-(z*tau/sN)+pi)%tau-pi) for r0,z,id0 in occupied[i] if abs(r0-r)<=6]
    near=min(nearby,default=pi);score=near-.16*abs((angle-target_angle+pi)%tau-pi)
    trial.append((score,j,host,opp))
   if not trial:continue
   for _,j,host,opp in sorted(trial,reverse=True):
    active=None
    for age in AGES[1:]:
     if age>.29:break # only first-year actual outgrowth before autumn transition
     if age<(.045 if i==0 else q["start"]+.035):continue
     a=key_pos(keys,age,np.asarray([host,opp]));side=a[0]-a[1]
     length=float(np.linalg.norm(side))
     if length<.003 or np.linalg.norm(side[:2])/max(length,1.e-10)<.55 or a[0,2]<.085:continue
     ctr=key_pos(keys,age,ring).mean(axis=0)
     neighboring=[r0 for r0,j0,z in occupied[i] if abs(r0-r)<=7]
     distances=[np.linalg.norm(ctr-key_pos(keys,age,T[r0][T[r0]>=0]).mean(axis=0)) for r0 in neighboring]
     # True metre-scale node spacing, not a new leaf on every original ring.
     if distances and min(distances)<(.020 if is_g else .025):continue
     if i!=0:
      base=key_pos(keys,age,T[0][T[0]>=0]).mean(axis=0)
      if np.linalg.norm(ctr-base)<.035:continue
     active=(age,side);break
    if active is None:continue
    age,side=active
    # Do not create a cohort that would have to disappear before first fall.
    # Each retains the actual annual season, leaf scale and genuine donor.
    rx=rr.uniform(.24,.73)*(-1 if rr.random()<.44 else 1.);ry=rr.uniform(-.50,.50)
    yaw=outward_yaw(side,rx,ry);v=leaf_axis(rx,ry,yaw)
    if float(v@unit(side))<=.30:
     rx=(.22+.30*abs(float(unit(side)[2])))*(1. if side[2]>=0 else -1.);yaw=outward_yaw(side,rx,ry);v=leaf_axis(rx,ry,yaw)
    need(float(v@unit(side))>.30,"actual radial petiole seat direction")
    scale=rr.uniform(.78,1.02);phase=rr.random();variant=3 if is_g else rr.randrange(3);shallow=bool(not is_g and age<=.18)
    row={"index":next_id,"branch":i,"host":host,"opposite":opp,"source_ring":r,"age":age,"birth_age":age,"spin":yaw,"tilt":rx,"roll":ry,"scale":scale,"phase":phase,"variant":variant,"spur":-2,"kind":"leaf","source_kind":"new-first-cycle-alternate","early_leaf_shape":shallow}
    row["land"],row["landing_age"]=ground(spec,keys,host,phase,age_at_season)
    new.append(row);all_hosts.add(host);occupied[i].append((r,j,next_id));next_id+=1;remain-=1;break
 need(len(new)<=cap and len({x["index"] for x in new})==len(new) and not ({x["index"] for x in new}&original_ids),"unique only additive source IDs")
 need(all(r["branch"] in axis_index and r["birth_age"]<=.29 and r["host"]!=r["opposite"] for r in new),"actual living young shoot addresses only")
 # Ensure quantitative benefit in the measured sparse first juvenile stage,
 # without claiming visual improvement until actual native same-lens readback.
 counts=[]
 for age in (0.,.088,.13,.221,.29,.36,.52,.782,1.):
  def smooth(a,b,x):
   y=float(np.clip((x-a)/(b-a),0,1));return y*y*(3.-2*y)
  visible=sum(r["scale"]*smooth(r["birth_age"],r["birth_age"]+.042,age)>.018 for r in new)
  counts.append({"age":age,"new_growth_enabled_candidates_before_season":visible})
 return {"species":k,"corrected_original_nursery":nursery,"new_juvenile_rows":new,"actual_radial_dot_witness":pre,"growth_before_season":counts,"scope":"Native key-driven physical candidate supports and original stable source IDs; season rendering and actual attachment/shape/leaf visibility require separately guarded native author/reopen."}
