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
PREV={"ginkgo":"ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa","sweetgum":"52f6203dbdf174651d756acb8946e7a0d5a1878ac6bb0e7e67caa8b243c65064"}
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
 rep("  if m.name not in excluded:add(ngraph(m.node_tree))","  if m.name not in excluded and not m.name.startswith(EXCLUDE_NEW):add(ngraph(m.node_tree))")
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
def derivative_donor(scene,bank,live,litter,spec,variant,shallow):
 # A single genuine same leaf shape and actor survives its release,
 # settling and first winter. A derivative of the original live material
 # matures naturally toward the exact old litter pigment; no donor swap or
 # duplicate ground phantom. All original mature donor meshes/materials intact.
 import bpy
 name=PREFIX+f"Same living leaf donor {variant} | {'shallow' if shallow else 'fan'}"
 ob=scene.objects.get(name)
 if ob:return ob
 mesh=live.data.copy();mesh.name=name
 need(len(mesh.materials)==len(litter.data.materials),"same exact original lamina, vein and petiole roles")
 for i,(m,dry)in enumerate(zip(live.data.materials,litter.data.materials)):
  q=m.copy();q.name=PREFIX+f"Living leaf pigment {variant}-{i} | {'shallow' if shallow else 'normal'}"
  nt=q.node_tree;drynt=dry.node_tree
  p=next(n for n in nt.nodes if n.bl_idname=="ShaderNodeBsdfPrincipled")
  d=next(n for n in drynt.nodes if n.bl_idname=="ShaderNodeBsdfPrincipled")
  src=p.inputs["Base Color"].links[0].from_socket
  dmul=d.inputs["Base Color"].links[0].from_node
  need(dmul.bl_idname=="ShaderNodeMixRGB" and dmul.blend_type=="MULTIPLY" and dmul.inputs[1].is_linked,"actual original source litter color graph")
  df=dmul.inputs[1].links[0].from_node;need(df.bl_idname=="ShaderNodeMixRGB" and not df.inputs[2].is_linked,"actual original terminal litter pigment")
  target=tuple(df.inputs[2].default_value)
  drivers=[f for f in nt.animation_data.drivers if f.driver.expression=="v-floor(v)"] if nt.animation_data else []
  need(len(drivers)==1,"actual original annual pigment calendar derivative")
  drivers[0].driver.expression="min(v,1.0)"
  av=nt.nodes.new("ShaderNodeValue");av.label="Actual first-cycle seasonal time without spring reset"
  dr=av.outputs[0].driver_add("default_value").driver;dr.type="SCRIPTED";v=dr.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["Season clock"]';dr.expression="v"
  f=nt.nodes.new("ShaderNodeMapRange");f.label="Natural dry pigment from senescence through first winter";f.interpolation_type="SMOOTHERSTEP";f.clamp=True
  f.inputs["From Min"].default_value=spec["fall_base"]+.50*spec["fall_spread"]
  f.inputs["From Max"].default_value=max(1.04,spec["fall_base"]+spec["fall_spread"]+spec["fall_time"]+.085)
  nt.links.new(av.outputs[0],f.inputs["Value"]);dry_factor=f.outputs["Result"]
  mix=nt.nodes.new("ShaderNodeMixRGB");mix.label="Single same living leaf develops actual previous litter pigment";mix.blend_type="MIX";nt.links.new(dry_factor,mix.inputs[0]);nt.links.new(src,mix.inputs[1]);mix.inputs[2].default_value=target;nt.links.new(mix.outputs[0],p.inputs["Base Color"])
  for tr in [n for n in nt.nodes if n.bl_idname=="ShaderNodeBsdfTranslucent"]:nt.links.new(mix.outputs[0],tr.inputs["Color"])
  def scalar_blend(socket,old,new,label):
   scale=nt.nodes.new("ShaderNodeMath");scale.operation="MULTIPLY";scale.label=label;nt.links.new(dry_factor,scale.inputs[0]);scale.inputs[1].default_value=float(new-old)
   add=nt.nodes.new("ShaderNodeMath");add.operation="ADD";add.inputs[0].default_value=float(old);nt.links.new(scale.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],socket)
  scalar_blend(p.inputs["Roughness"],p.inputs["Roughness"].default_value,.78,"Natural dry leaf surface roughens")
  if "Subsurface Weight" in p.inputs:scalar_blend(p.inputs["Subsurface Weight"],p.inputs["Subsurface Weight"].default_value,.002,"Dried lamina shallow translucency")
  for sh in [n for n in nt.nodes if n.bl_idname=="ShaderNodeMixShader"]:
   if not sh.inputs[0].is_linked and 0.20<sh.inputs[0].default_value<0.40:scalar_blend(sh.inputs[0],sh.inputs[0].default_value,.025,"Dry lamina no longer green-transmitting")
  mesh.materials[i]=q
 ob=bpy.data.objects.new(name,mesh);bank.objects.link(ob);ob.location=live.location
 need(np.array_equal(prior.coords(ob.data),prior.coords(live.data))and all(np.array_equal(a,b)for a,b in zip(prior.topology(ob.data),prior.topology(live.data))),"actual exact donor geometry, native material derivative only")
 return ob
def seasonal_nodes(o,scene,wood,donor,spec):
 from botanical_nodes import G,AGE,YEAR,socket
 g=G(GROUP+o.name,True);a=g.a.outputs[AGE];yr=g.a.outputs[YEAR];p=g.M("MINIMUM",yr,1.);t=g.tm()
 phase=g.attr("leaf_phase","FLOAT");sz=g.attr("leaf_scale","FLOAT");birth=g.attr(BIRTH,"FLOAT");first=g.attr(FIRST,"FLOAT")
 ori=g.attr("rest_angles","FLOAT_VECTOR");land=g.attr("ground_seat","FLOAT_VECTOR");rx,ry,rz=g.split(ori)
 def seat_at(index,label):
  n=g.node("GeometryNodeSampleIndex",label);n.data_type="FLOAT_VECTOR";n.domain="POINT";n.clamp=False;g.set(n.inputs["Geometry"],g.obj(wood));g.set(socket(n.inputs,"Value","VECTOR"),g.pos());g.set(n.inputs["Index"],index);return socket(n.outputs,"Value","VECTOR")
 seat=seat_at(g.attr("original_host","INT"),"Exact original actual nodal insertion");opp=seat_at(g.attr(OPP,"INT"),"Actual opposing original native ring address")
 dx,dy,dz=g.split(g.V("SUBTRACT",seat,opp));theta=g.plus(g.times(t,5.75 if spec["kind"]=="ginkgo" else 4.25),g.times(phase,12.0));aw=.20 if spec["kind"]=="ginkgo"else .17
 pitch=g.plus(rx,g.times(aw,g.sin(theta)));roll=g.plus(ry,g.times(aw*.66,g.sin(g.plus(theta,.87))))
 ax=g.times(g.sin(roll),g.sin(pitch));ay=g.M("COSINE",pitch);yaw=g.minus(g.M("ARCTAN2",dy,dx),g.M("ARCTAN2",ay,ax))
 enable=g.M("MAXIMUM",first,g.smooth(a,birth,g.plus(birth,.042)))
 drop=g.plus(spec["fall_base"],g.times(phase,spec["fall_spread"]));dt=g.plus(spec["fall_time"]*.76,g.times(phase,spec["fall_time"]*.24));f=g.unit(g.divide(g.minus(p,drop),dt))
 q=g.M("POWER",f,1.62);crest=g.times(g.sin(g.times(math.pi,f)),g.sin(g.plus(g.times(f,10.3),g.times(phase,14.3))))
 pos=g.V("ADD",g.mix(seat,land,q),g.c(g.times(.13,crest),g.times(.085,crest),0.))
 live=(g.plus(pitch,g.times(5.9,f)),g.plus(roll,g.times(7.1,f)),g.plus(yaw,g.times(5.7,f)))
 rest=(g.times(.14,g.sin(phase)),g.times(.12,g.sin(g.times(phase,13.))),g.times(phase,math.tau))
 settle=g.smooth(f,.72,1.)
 def short(x,y):
  d=g.minus(y,x);delta=g.M("ARCTAN2",g.sin(d),g.M("COSINE",d));return g.plus(x,g.times(settle,delta))
 rot=tuple(short(x,y)for x,y in zip(live,rest))
 # A single stable identity, geometry, scale and donor travels continuously
 # from attached live canopy to actual settled litter. No duplicate leaf
 # or shrinking disappearance during fall; seasonal pigment stays on donor.
 bud=g.plus(spec["flush"],g.times(phase,spec["flush_spread"]));leaf=g.smooth(p,bud,g.plus(bud,.068));epoch=g.M("LESS_THAN",yr,1.)
 carry=g.times(g.times(g.invert(epoch),g.M("LESS_THAN",yr,1.5)),g.invert(g.smooth(g.M("FRACT",yr),.135,.32)))
 fac=g.times(sz,g.times(enable,g.M("MAXIMUM",g.times(epoch,leaf),carry)))
 n=g.node("GeometryNodeSetPosition","Same leaf remains one physical original identity");g.set(n.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(n.inputs["Position"],pos)
 rr=g.node("FunctionNodeEulerToRotation");g.set(socket(rr.inputs,"Euler"),g.c(*rot));inst=g.node("GeometryNodeInstanceOnPoints","Single same donor through attached, falling and settled stages")
 g.set(inst.inputs["Points"],n.outputs["Geometry"]);g.set(inst.inputs["Instance"],g.obj(donor));g.set(inst.inputs["Selection"],g.M("GREATER_THAN",fac,.018));g.set(inst.inputs["Scale"],g.c(fac,fac,fac));g.set(inst.inputs["Rotation"],socket(rr.outputs,"Rotation"));g.finish(o,scene,inst.outputs["Instances"])
def apply(scene,spec,source_stage,cache,source_proof,source_proof_sha,prior_master_name,prior_key_hashes):
 import bpy,json
 k=spec["kind"];conf=prior.CONF[k];src=prior.Path(bpy.data.filepath).resolve()
 need(src.name==prior_master_name and prior.sha(src)==PREV[k],"exact actual independently reopened grounded predecessor")
 need(all(not o.name.startswith(PREFIX) for o in scene.objects) and all(not n.name.startswith(PREFIX) for n in bpy.data.node_groups),"fresh first-cycle source only")
 proof,meta,dense,off,flat,roles,hosts=prior.source_inputs(k,source_stage,cache,source_proof,source_proof_sha)
 original=json.loads((cache/"Original-Organ-Rows.json").read_bytes())
 wood=scene.objects[prior.TREE];prior.verify_topology(wood.data,off,flat,roles)
 keys=wood.data.shape_keys.key_blocks;n=conf["nv"];need(len(keys)==20,"actual complete native age bank")
 coords=[prior.key_coords(q,n) for q in keys];keyhash=prior_key_hashes;need(len(keyhash)==20 and all(prior.digest(q.tobytes())==h for q,h in zip(coords,keyhash)),"actual current R6 native key bank")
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
 from grounded_root_relief import source_arrays
 from exact_local_crossing import local_face_triangles
 from first_cycle_native_true_ground_contact_clear import settle
 rr,rids,trunk,_=source_arrays(meta,dense,off,flat)
 tri,_=local_face_triangles(n,off,flat,rids,trunk[:10][trunk[:10]>=0])
 def live_original(row):
  shallow=row["early_leaf_shape"] and k=="sweetgum";variant=row["variant"]
  return scene.objects[f"Nursery-only fewer shallow lobes | {variant}"]if shallow else scene.objects[f"True {k} leaf {variant} | lamina and veins"]
 plan["actual_true_grounded_landing_receipts"]=settle(nursery+fresh,live_original,coords,tri,lambda q:age_at_season(scene,q),spec)
 need(len(plan["actual_true_grounded_landing_receipts"])==len(nursery)+len(fresh),"all actual new living source rows use real donor physical ground contact")
 def donor(variant,shallow):
  live=scene.objects[f"Nursery-only fewer shallow lobes | {variant}"]if shallow else scene.objects[f"True {k} leaf {variant} | lamina and veins"]
  litter=scene.objects[f"Verified persistence {k} leaf {variant}"]
  return derivative_donor(scene,bank,live,litter,spec,variant,shallow)
 for i in range(4):
  rows=[x for x in nursery if x["variant"]==i];need(rows,"same original nursery row variant")
  old=scene.objects[f"Nursery form {i}"];by={r["index"]:r for r in rows};ordered=[by[int(z)]for z in get_attr(old.data,"stable_organ_id","INT")];patch_rows(old,ordered);seasonal_nodes(old,scene,wood,donor(i,k=="sweetgum"),spec)
 for i in range(4):
  for shallow in (False,True) if k=="sweetgum"else(False,):
   nrows=[x for x in fresh if x["variant"]==i and x["early_leaf_shape"]==shallow]
   if not nrows:continue
   suffix=f"{i} | {'shallow' if shallow else 'mature-outline'}"
   o=new_rows(scene,living,PREFIX+"Living alternate "+suffix,nrows,coords[-1]);seasonal_nodes(o,scene,wood,donor(i,shallow),spec)
 scene.frame_set(frame);bpy.context.view_layer.update()
 need(protected_scene(scene,wood)==before and all(prior.digest(prior.key_coords(q,n).tobytes())==h for q,h in zip(keys,keyhash)) and prior.sha(src)==PREV[k] and bpy.data.texts[prior.NEW_NOTE].as_string()==grounded_note,"all other actual woody/canopy/soil/calendar source unchanged")
 result={"schema":"anuxeve.rare-tree.first-cycle-juvenile-native-operation.v1","prior_master_sha256":PREV[k],"protected_except_first_cycle_sha256":before,"plan":plan,"scope":"Ten original nursery identities retained, dynamic true live original radial petiole. Restrained alternate first-year leaf stations use one persistent native identity through attached/falling/settled geometry with physical continuous dry donor pigment. No duplicate settled leaves or shrink handoff. Mature original foliage/reproduction, root anatomy, meadow and clock untouched. New native reopen and same-lens optical proof required."}
 return result
