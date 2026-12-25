"""Native first-cycle leaf attachment and season operation; no native launch/save.

Only a future guarded author calls apply() on the exact actual grounded
predecessor. It patches the existing 10 nursery leaf actor seats, attaches the
new true alternate juvenile leaves and first-year litter to original wood,
and leaves all mature organ cohorts, wood, meadow, cameras, clock and donor
geometry untouched. Independent actual reopen and optics remain required.
"""
from __future__ import annotations
import hashlib,inspect,json,math
import numpy as np
import author_grounded_cambial as prior
from juvenile_organ_plan import AGES,build

OLD_ACTORS=tuple(f"Nursery form {i}" for i in range(4))
PREFIX="First-cycle juvenile | "
GROUP=PREFIX+"Dynamic radial petiole and leaf fall | "
OPP="juvenile_opposite_host";BIRTH="juvenile_birth_age";FIRST="juvenile_initial_leaf"
PREV={"ginkgo":"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0","sweetgum":"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac"}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def protected_scene(scene,wood):
 # Exactly prior mature/tree/scene digest, include all woody materials also.
 # Exclude only designated nursery actors and fresh first-cycle-only entities.
 src=inspect.getsource(prior.protected_scene)
 def rep(a,b):
  nonlocal src
  need(src.count(a)==1,"exact original digest source anchor");src=src.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_juvenile(s,wood):")
 rep(" excluded={m.name for m in wood.data.materials}"," excluded=set()")
 rep(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name in EXCLUDE_OLD or o.name.startswith(EXCLUDE_NEW):continue")
 rep(" for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))"," for n in sorted(bpy.data.node_groups,key=lambda q:q.name):\n  if not n.name.startswith(EXCLUDE_NEW):add(ngraph(n))")
 ns=dict(vars(prior),EXCLUDE_OLD=OLD_ACTORS,EXCLUDE_NEW=PREFIX)
 exec(compile(src,"exact_prior_protection_plus_wood.py","exec"),ns)
 return ns["protected_juvenile"](scene,wood)
def age_at_season(scene,clock):
 a=scene.animation_data.action
 f=next(q for q in a.fcurves if q.data_path=='["Season clock"]');g=next(q for q in a.fcurves if q.data_path=='["Growth age"]')
 lo,hi=1.,640.
 need(f.evaluate(lo)<=clock<=f.evaluate(hi),"actual first annual sequence bound")
 for i in range(40):
  m=(lo+hi)*.5
  if f.evaluate(m)<clock:lo=m
  else:hi=m
 return float(g.evaluate((lo+hi)*.5))
def mesh_attr(mesh,name,kind,values):
 at=mesh.attributes.get(name)
 if at is None:at=mesh.attributes.new(name=name,type=kind,domain="POINT")
 need(at.domain=="POINT" and at.data_type==kind,"exact native point attribute domain")
 v=np.asarray(values,dtype=np.int32 if kind=="INT" else np.float32)
 at.data.foreach_set("vector" if kind=="FLOAT_VECTOR" else "value",v.reshape(-1))
def get_attr(mesh,n,kind):
 a=mesh.attributes[n];v=np.empty(len(a.data)*(3 if kind=="FLOAT_VECTOR" else 1),dtype=np.int32 if kind=="INT" else np.float32)
 a.data.foreach_get("vector" if kind=="FLOAT_VECTOR" else "value",v)
 return v.reshape(-1,3) if kind=="FLOAT_VECTOR" else v
def patch_rows(obj,ordered):
 mesh=obj.data
 need(len(mesh.vertices)==len(ordered),"same actual nursery leaf row count")
 for name,kind,expected in (("stable_organ_id","INT",[x["index"] for x in ordered]),("original_host","INT",[x["host"] for x in ordered]),("branch_id","INT",[x["branch"] for x in ordered]),("leaf_phase","FLOAT",[x["phase"] for x in ordered]),("leaf_scale","FLOAT",[x["scale"] for x in ordered]),("rest_angles","FLOAT_VECTOR",[x["old_angles"] for x in ordered])):
  dtype=np.int32 if kind=="INT" else np.float32
  need(np.array_equal(get_attr(mesh,name,kind),np.asarray(expected,dtype=dtype)),"actual old stable nursery ID, original seat and orientation")
 mesh_attr(mesh,"rest_angles","FLOAT_VECTOR",[[x["tilt"],x["roll"],x["spin"]] for x in ordered])
 mesh_attr(mesh,"ground_seat","FLOAT_VECTOR",[x["land"] for x in ordered])
 mesh_attr(mesh,OPP,"INT",[x["opposite"] for x in ordered])
 mesh_attr(mesh,BIRTH,"FLOAT",[x["birth_age"] for x in ordered]);mesh_attr(mesh,FIRST,"FLOAT",[1. for x in ordered])
 # Preserve the original earlier geometry node group as a datablock; it is
 # never rewritten, and the exact prior separate native master is untouched.
 need(len(obj.modifiers)==1 and obj.modifiers[0].type=="NODES","actual source nursery actor")
 mod=obj.modifiers[0];mod.node_group.use_fake_user=True
 ad=obj.animation_data;drivers=list(ad.drivers) if ad is not None else []
 pref='modifiers["'+mod.name+'"]'
 need(len(drivers)==2 and all(q.data_path.startswith(pref) for q in drivers),"only the two original nursery modifier clock drivers")
 paths=[q.data_path for q in drivers]
 for path in paths:need(obj.driver_remove(path),"remove only previous exact nursery clock driver in additive derivative")
 obj.modifiers.remove(mod)
def new_rows(scene,field,name,rows,adult):
 import bpy
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([adult[x["host"]].tolist() for x in rows],[],[]);mesh.update()
 o=bpy.data.objects.new(name,mesh);field.objects.link(o)
 for n,t,v in (("stable_organ_id","INT",[x["index"] for x in rows]),("original_host","INT",[x["host"] for x in rows]),("branch_id","INT",[x["branch"] for x in rows]),("spur_id","INT",[x["spur"] for x in rows]),("leaf_scale","FLOAT",[x["scale"] for x in rows]),("leaf_phase","FLOAT",[x["phase"] for x in rows]),("born_age","FLOAT",[x.get("age",x["birth_age"]) for x in rows]),
   ("ground_seat","FLOAT_VECTOR",[x["land"] for x in rows]),("rest_angles","FLOAT_VECTOR",[[x["tilt"],x["roll"],x["spin"]] for x in rows]),(OPP,"INT",[x["opposite"] for x in rows]),(BIRTH,"FLOAT",[x["birth_age"] for x in rows]),(FIRST,"FLOAT",[float(x["source_kind"]=="nursery-existing") for x in rows])):
  mesh_attr(mesh,n,t,v)
 return o
def seasonal_nodes(o,scene,wood,donor,spec,mode):
 from botanical_nodes import G,AGE,YEAR,socket
 g=G(GROUP+o.name,True);a=g.a.outputs[AGE];yr=g.a.outputs[YEAR];p=g.M("FRACT",yr);t=g.tm()
 phase=g.attr("leaf_phase","FLOAT");sz=g.attr("leaf_scale","FLOAT");birth=g.attr(BIRTH,"FLOAT");first=g.attr(FIRST,"FLOAT")
 ori=g.attr("rest_angles","FLOAT_VECTOR");land=g.attr("ground_seat","FLOAT_VECTOR");rx,ry,rz=g.split(ori)
 def seat_at(index,label):
  n=g.node("GeometryNodeSampleIndex",label);n.data_type="FLOAT_VECTOR";n.domain="POINT";n.clamp=False
  g.set(n.inputs["Geometry"],g.obj(wood));g.set(socket(n.inputs,"Value","VECTOR"),g.pos());g.set(n.inputs["Index"],index)
  return socket(n.outputs,"Value","VECTOR")
 seat=seat_at(g.attr("original_host","INT"),"Original exact evaluated nodal insertion")
 opp=seat_at(g.attr(OPP,"INT"),"Actual opposite surface address on same ring")
 radial=g.V("SUBTRACT",seat,opp);dx,dy,dz=g.split(radial)
 # Dynamic radial petiole direction from exact living wood even during bending.
 # Original mesh petiole is local +Y; solve XY yaw after current pitch and roll
 # so the leaf projects outward rather than tangentially through its stem.
 theta=g.plus(g.times(t,5.75 if spec["kind"]=="ginkgo" else 4.25),g.times(phase,12.0))
 aw=.20 if spec["kind"]=="ginkgo" else .17
 pitch=g.plus(rx,g.times(aw,g.sin(theta)));roll=g.plus(ry,g.times(aw*.66,g.sin(g.plus(theta,.87))))
 ax=g.times(g.sin(roll),g.sin(pitch));ay=g.M("COSINE",pitch)
 yaw=g.minus(g.M("ARCTAN2",dy,dx),g.M("ARCTAN2",ay,ax))
 enabled=g.M("MAXIMUM",first,g.smooth(a,birth,g.plus(birth,.042)))
 drop=g.plus(spec["fall_base"],g.times(phase,spec["fall_spread"]))
 dt=g.plus(spec["fall_time"]*.76,g.times(phase,spec["fall_time"]*.24));f=g.unit(g.divide(g.minus(p,drop),dt))
 epoch=g.M("LESS_THAN",yr,1.);bud=g.plus(spec["flush"],g.times(phase,spec["flush_spread"]))
 leaf=g.smooth(p,bud,g.plus(bud,.068))
 if mode=="leaf":
  q=g.M("POWER",f,1.62);crest=g.times(g.sin(g.times(math.pi,f)),g.sin(g.plus(g.times(f,10.3),g.times(phase,14.3))))
  pos=g.V("ADD",g.mix(seat,land,q),g.c(g.times(.13,crest),g.times(.085,crest),0.))
  r=(g.plus(pitch,g.times(5.9,f)),g.plus(roll,g.times(7.1,f)),g.plus(yaw,g.times(5.7,f)))
  weight=g.times(epoch,g.times(leaf,g.invert(g.smooth(f,.84,1.))))
 else:
  # Exact same source leaf becomes its matching stationary first-year litter;
  # year boundary has no gap, and only this first annual layer fades next spring.
  carry=g.times(g.times(g.invert(epoch),g.M("LESS_THAN",yr,1.5)),g.invert(g.smooth(p,.135,.32)))
  weight=g.M("MAXIMUM",g.times(epoch,g.smooth(f,.82,1.)),carry)
  pos=land;r=(g.times(.14,g.sin(phase)),g.times(.12,g.sin(g.times(phase,13.))),g.times(phase,math.tau))
 fac=g.times(sz,g.times(enabled,weight))
 n=g.node("GeometryNodeSetPosition");g.set(n.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(n.inputs["Position"],pos)
 rr=g.node("FunctionNodeEulerToRotation");g.set(socket(rr.inputs,"Euler"),g.c(*r))
 inst=g.node("GeometryNodeInstanceOnPoints","Original donor anatomy, stable first-cycle leaf identities")
 g.set(inst.inputs["Points"],n.outputs["Geometry"]);g.set(inst.inputs["Instance"],g.obj(donor));g.set(inst.inputs["Selection"],g.M("GREATER_THAN",fac,.018))
 g.set(inst.inputs["Scale"],g.c(fac,fac,fac));g.set(inst.inputs["Rotation"],socket(rr.outputs,"Rotation"));g.finish(o,scene,inst.outputs["Instances"])
def apply(scene,spec,source_stage,cache,source_proof,source_proof_sha):
 import bpy,json
 k=spec["kind"];conf=prior.CONF[k];src=prior.Path(bpy.data.filepath).resolve()
 need(src.name==conf["new_name"] and prior.sha(src)==PREV[k],"exact actual independently reopened grounded predecessor")
 need(all(not o.name.startswith(PREFIX) for o in scene.objects) and all(not n.name.startswith(PREFIX) for n in bpy.data.node_groups),"fresh first-cycle source only")
 proof,meta,dense,off,flat,roles,hosts=prior.source_inputs(k,source_stage,cache,source_proof,source_proof_sha)
 original=json.loads((cache/"Original-Organ-Rows.json").read_bytes())
 wood=scene.objects[prior.TREE];prior.verify_topology(wood.data,off,flat,roles)
 keys=wood.data.shape_keys.key_blocks;n=conf["nv"];need(len(keys)==20,"actual complete native age bank")
 coords=[prior.key_coords(q,n) for q in keys];keyhash=[q["new_key_sha256"] for q in proof["keys"]]
 frame=scene.frame_current;scene.frame_set(frame);bpy.context.view_layer.update();before=protected_scene(scene,wood)
 grounded_note=bpy.data.texts[prior.NEW_NOTE].as_string()
 plan=build(spec,meta,dense,original,coords,keyhash,lambda p:age_at_season(scene,p))
 expected={"sweetgum":(26,"31f0d1823e0a5bab9c556970a04c8097a56764e18f450726544779b51adc9694"),"ginkgo":(21,"b44ddc9eb6d49118acd4534989ca08d3b589b9bf21aad22d180a43d8b360a935")}[k]
 addresses=[[q[v] for v in ("index","branch","source_ring","host","opposite","birth_age")] for q in plan["new_juvenile_rows"]]
 address_digest=hashlib.sha256(json.dumps(addresses,separators=(",",":")).encode()).hexdigest()
 need((len(addresses),address_digest)==expected and next(x["new_growth_enabled_candidates_before_season"] for x in plan["growth_before_season"] if x["age"]==.221)==10 and min(q["new_radial_dot"] for q in plan["actual_radial_dot_witness"])>.85,"exact independently measured native-key candidate source addresses and corrected outward petioles")
 plan["candidate_address_sha256"]=address_digest
 living=scene.collection.children["01 | The same living plant"];bank=scene.collection.children["02 | Editable anatomical source organ meshes"]
 nursery=plan["corrected_original_nursery"];fresh=plan["new_juvenile_rows"]
 def donors(variant,shallow):
  live=scene.objects[f"Nursery-only fewer shallow lobes | {variant}"] if shallow else scene.objects[f"True {k} leaf {variant} | lamina and veins"]
  litter=scene.objects[f"Verified persistence {k} leaf {variant}"]
  if shallow:
   name=PREFIX+f"Litter donor shallow lobes {variant}";q=scene.objects.get(name)
   if q is None:
    me=live.data.copy();me.name=name;need(len(me.materials)==len(litter.data.materials),"same existing lamina/petiole/vein material roles")
    for i,m in enumerate(litter.data.materials):me.materials[i]=m
    q=bpy.data.objects.new(name,me);bank.objects.link(q);q.location=live.location
    need(np.array_equal(prior.coords(q.data),prior.coords(live.data)) and all(np.array_equal(a,b) for a,b in zip(prior.topology(q.data),prior.topology(live.data))),"matching true shallow-lobed fallen geometry, not adult substitute")
   litter=q
  return live,litter
 for i in range(4):
  rows=[x for x in nursery if x["variant"]==i];need(rows,"same original nursery row variant")
  old=scene.objects[f"Nursery form {i}"];by={r["index"]:r for r in rows};ordered=[by[int(z)] for z in get_attr(old.data,"stable_organ_id","INT")]
  patch_rows(old,ordered);live,_=donors(i,k=="sweetgum");seasonal_nodes(old,scene,wood,live,spec,"leaf")
 for i in range(4):
  for shallow in (False,True) if k=="sweetgum" else (False,):
   nrows=[x for x in fresh if x["variant"]==i and x["early_leaf_shape"]==shallow]
   allrows=nrows+[x for x in nursery if x["variant"]==i and x["early_leaf_shape"]==shallow]
   if not allrows:continue
   live,litter=donors(i,shallow);suffix=f"{i} | {'shallow' if shallow else 'mature-outline'}"
   if nrows:
    leaf=new_rows(scene,living,PREFIX+"Living alternate "+suffix,nrows,coords[-1]);seasonal_nodes(leaf,scene,wood,live,spec,"leaf")
   o=new_rows(scene,living,PREFIX+"Matched fallen leaves "+suffix,allrows,coords[-1]);seasonal_nodes(o,scene,wood,litter,spec,"litter")
 scene.frame_set(frame);bpy.context.view_layer.update()
 need(protected_scene(scene,wood)==before and all(prior.digest(prior.key_coords(q,n).tobytes())==h for q,h in zip(keys,keyhash)) and prior.sha(src)==PREV[k] and bpy.data.texts[prior.NEW_NOTE].as_string()==grounded_note,"all other actual woody/canopy/soil/calendar source unchanged")
 result={"schema":"anuxeve.rare-tree.first-cycle-juvenile-native-operation.v1","prior_master_sha256":PREV[k],"protected_except_first_cycle_sha256":before,"plan":plan,"scope":"Ten original nursery identities retained, petiole yaw follows live exact radial wood; restrained unique first-year alternate leaves and matching local fall/litter. Mature original foliage/reproduction, root anatomy, meadow and clock untouched. New native reopen and same-lens optical proof required."}
 return result
