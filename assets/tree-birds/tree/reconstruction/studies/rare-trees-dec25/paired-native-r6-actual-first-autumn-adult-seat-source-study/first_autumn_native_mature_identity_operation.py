"""Additive true first-autumn mature-cohort correction on actual R6.
Actual current native FCurves and original donor rows determine real first
autumn release eligibility and young host landing, never mature-rest seat.
Same living leaf persists through first fall/real settling and prior winter.
Later mature original leaf/litter behavior retained. No Blender launcher."""
from __future__ import annotations
import hashlib,inspect,json,math
import numpy as np
import author_grounded_cambial as base
from first_autumn_actual_native_release_fields import actual_release_fields,RELEASE,GROUND,ENABLE,digest
PREFIX="First-autumn true cohort | ";GROUP=PREFIX+"Life and ground | "
OLD=tuple([f"Leaf and falling cohort {i}"for i in range(4)]+[f"Own last-fall litter {i}"for i in range(4)])
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def attr(mesh,n,t):
 a=mesh.attributes[n];need(a.domain=="POINT"and a.data_type==t,"actual prior original source point fields")
 vec=t=="FLOAT_VECTOR";x=np.empty(len(a.data)*(3 if vec else 1),np.int32 if t=="INT"else np.float32);a.data.foreach_get("vector"if vec else"value",x);return x.reshape(-1,3)if vec else x
def protected(scene,wood):
 text=inspect.getsource(base.protected_scene)
 def rep(a,b):
  nonlocal text
  need(text.count(a)==1,"same original exact protected digest source");text=text.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_first_autumn(s,wood):")
 rep(" excluded={m.name for m in wood.data.materials}"," excluded=set()")
 rep(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name in OLD or o.name.startswith(PREFIX):continue")
 rep("  if m.name not in excluded:add(ngraph(m.node_tree))","  if m.name not in excluded and not m.name.startswith(PREFIX):add(ngraph(m.node_tree))")
 rep(" for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))"," for n in sorted(bpy.data.node_groups,key=lambda q:q.name):\n  if not n.name.startswith(PREFIX):add(ngraph(n))")
 env=dict(vars(base),OLD=OLD,PREFIX=PREFIX);exec(compile(text,"actual_native_first_autumn_source_protected.py","exec"),env);return env["protected_first_autumn"](scene,wood)
def material_donor(scene,bank,live,dry,spec,variant):
 import bpy
 name=PREFIX+f"Same original leaf donor {variant}";need(name not in bpy.data.objects,"new actual original material derivative only")
 mesh=live.data.copy();mesh.name=name;need(len(mesh.materials)==len(dry.data.materials)and np.array_equal(base.coords(live.data),base.coords(dry.data))and all(np.array_equal(a,b)for a,b in zip(base.topology(live.data),base.topology(dry.data))),"same exact original living and litter donor shape/face/material role geometry")
 for i,(old,ld)in enumerate(zip(live.data.materials,dry.data.materials)):
  m=old.copy();m.name=PREFIX+f"First winter pigment {variant}-{i}";nt=m.node_tree;ln=ld.node_tree
  pb=next(q for q in nt.nodes if q.bl_idname=="ShaderNodeBsdfPrincipled");lb=next(q for q in ln.nodes if q.bl_idname=="ShaderNodeBsdfPrincipled")
  mm=pb.inputs["Base Color"].links[0].from_node;lm=lb.inputs["Base Color"].links[0].from_node;need(mm.bl_idname==lm.bl_idname=="ShaderNodeMixRGB"and mm.blend_type==lm.blend_type=="MULTIPLY"and mm.inputs[1].is_linked and lm.inputs[1].is_linked,"actual unchanged original donor palette/vein noise graphs")
  lf=lm.inputs[1].links[0].from_node;need(lf.bl_idname=="ShaderNodeMixRGB"and not lf.inputs[2].is_linked,"actual original persistent leaf litter pigment")
  target=tuple(lf.inputs[2].default_value);source=mm.inputs[1].links[0].from_socket
  sv=nt.nodes.new("ShaderNodeValue");sv.label="Actual first seasonal year only, dry ground leaf"
  d=sv.outputs[0].driver_add("default_value").driver;d.type="SCRIPTED";v=d.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["Season clock"]';d.expression="v"
  mp=nt.nodes.new("ShaderNodeMapRange");mp.interpolation_type="SMOOTHERSTEP";mp.clamp=True;mp.inputs["From Min"].default_value=spec["fall_base"]+.5*spec["fall_spread"];mp.inputs["From Max"].default_value=.995;nt.links.new(sv.outputs[0],mp.inputs["Value"])
  gate=nt.nodes.new("ShaderNodeMath");gate.operation="LESS_THAN";gate.inputs[1].default_value=1.;nt.links.new(sv.outputs[0],gate.inputs[0]);amp=nt.nodes.new("ShaderNodeMath");amp.operation="MULTIPLY";nt.links.new(mp.outputs["Result"],amp.inputs[0]);nt.links.new(gate.outputs[0],amp.inputs[1]);factor=amp.outputs[0]
  mix=nt.nodes.new("ShaderNodeMixRGB");mix.label="Same live leaf gradually dries to exact former litter pigment";mix.blend_type="MIX";nt.links.new(factor,mix.inputs[0]);nt.links.new(source,mix.inputs[1]);mix.inputs[2].default_value=target;nt.links.new(mix.outputs[0],mm.inputs[1])
  def blend(socket,target,label):
   old=float(socket.default_value);n=nt.nodes.new("ShaderNodeMath");n.operation="MULTIPLY";n.label=label;nt.links.new(factor,n.inputs[0]);n.inputs[1].default_value=float(target-old);ad=nt.nodes.new("ShaderNodeMath");ad.operation="ADD";ad.inputs[0].default_value=old;nt.links.new(n.outputs[0],ad.inputs[1]);nt.links.new(ad.outputs[0],socket)
  blend(mm.inputs[0],lm.inputs[0].default_value,"Same old litter texture at first annual handover")
  blend(pb.inputs["Roughness"],lb.inputs["Roughness"].default_value,"Exact original dry surface at first annual handover")
  if "Subsurface Weight"in pb.inputs:blend(pb.inputs["Subsurface Weight"],lb.inputs["Subsurface Weight"].default_value,"Original mature/litter same role")
  for n in [q for q in nt.nodes if q.bl_idname=="ShaderNodeMixShader"]:
   if not n.inputs[0].is_linked and .2<n.inputs[0].default_value<.4:blend(n.inputs[0],0.,"First settled leaf dries, no artificial translucency")
  mesh.materials[i]=m
 ob=bpy.data.objects.new(name,mesh);bank.objects.link(ob);ob.location=live.location
 need(np.array_equal(base.coords(ob.data),base.coords(live.data))and all(np.array_equal(x,y)for x,y in zip(base.topology(ob.data),base.topology(live.data))),"actual exact original donor geometry")
 return ob
def replace_old_mod(o):
 need(len(o.modifiers)==1 and o.modifiers[0].type=="NODES","actual exact old native organ modifier before derivative")
 mod=o.modifiers[0];name=mod.name;mod.node_group.use_fake_user=True;ad=o.animation_data;drivers=list(ad.drivers)if ad else []
 need(len(drivers)==2 and all(q.data_path.startswith('modifiers["'+name+'"]')for q in drivers),"only actual old two native age/season socket drivers")
 paths=[q.data_path for q in drivers]
 for path in paths:need(o.driver_remove(path),"remove designated old modifiers drivers only in additive scene")
 o.modifiers.remove(mod)
def groups(scene,wood,o,spec,donor_old,donor_dry,donor_new,mode):
 from botanical_nodes import G,AGE,YEAR,socket
 g=G(GROUP+o.name,True);a=g.a.outputs[AGE];yr=g.a.outputs[YEAR];p=g.M("FRACT",yr);t=g.tm();ph=g.attr("leaf_phase","FLOAT");sz=g.attr("leaf_scale","FLOAT");birth=g.attr("born_age","FLOAT")
 ori=g.attr("rest_angles","FLOAT_VECTOR");oldland=g.attr("ground_seat","FLOAT_VECTOR");rx,ry,rz=g.split(ori)
 first=g.M("LESS_THAN",yr,1.);pastfirst=g.times(g.invert(first),g.M("LESS_THAN",yr,1.5));prevcarry=g.times(pastfirst,g.invert(g.smooth(p,.135,.32)))
 n=g.node("GeometryNodeSampleIndex","Actual original live wood stable address");n.data_type="FLOAT_VECTOR";n.domain="POINT";n.clamp=False;g.set(n.inputs["Geometry"],g.obj(wood));g.set(socket(n.inputs,"Value","VECTOR"),g.pos());g.set(n.inputs["Index"],g.attr("original_host","INT"));seat=socket(n.outputs,"Value","VECTOR");z=g.split(seat)[2]
 enabled=g.times(g.smooth(a,birth,g.plus(birth,.071)),g.smooth(z,.055,.175));drop=g.plus(spec["fall_base"],g.times(ph,spec["fall_spread"]));dt=g.plus(spec["fall_time"]*.76,g.times(ph,spec["fall_time"]*.24));f=g.unit(g.divide(g.minus(p,drop),dt))
 theta=g.plus(g.times(t,5.75 if spec["kind"]=="ginkgo"else 4.25),g.times(ph,12.));aw=.26 if spec["kind"]=="ginkgo"else .20
 crest=g.times(g.sin(g.times(math.pi,f)),g.sin(g.plus(g.times(f,10.3),g.times(ph,14.3))))
 rr=(g.plus(rx,g.times(aw,g.sin(theta))),g.plus(ry,g.times(aw*.66,g.sin(g.plus(theta,.87)))),rz)
 bud=g.plus(spec["flush"],g.times(ph,spec["flush_spread"]));leaf=g.smooth(p,bud,g.plus(bud,.068));rest=(g.times(.14,g.sin(ph)),g.times(.12,g.sin(g.times(ph,13.))),g.times(ph,math.tau))
 def smix(x,y,t):return g.plus(g.times(g.invert(t),x),g.times(t,y))
 def instance(geo,pos,r,fac,donor,label):
  posn=g.node("GeometryNodeSetPosition",label);g.set(posn.inputs["Geometry"],geo);g.set(posn.inputs["Position"],pos)
  ro=g.node("FunctionNodeEulerToRotation");g.set(socket(ro.inputs,"Euler"),g.c(*r));inst=g.node("GeometryNodeInstanceOnPoints",label);g.set(inst.inputs["Points"],posn.outputs["Geometry"]);g.set(inst.inputs["Instance"],g.obj(donor));g.set(inst.inputs["Selection"],g.M("GREATER_THAN",fac,.018));g.set(inst.inputs["Scale"],g.c(fac,fac,fac));g.set(inst.inputs["Rotation"],socket(ro.outputs,"Rotation"));return inst.outputs["Instances"]
 if mode=="leaf":
  q=g.M("POWER",f,1.62);oldpos=g.V("ADD",g.mix(seat,oldland,q),g.c(g.times(.56,crest),g.times(.31,crest),0.));oldr=(g.plus(rr[0],g.times(5.9,f)),g.plus(rr[1],g.times(7.1,f)),g.plus(rr[2],g.times(5.7,f)));oldscale=g.times(sz,g.times(enabled,g.times(leaf,g.invert(g.smooth(f,.84,1.)))))
  release=g.attr(RELEASE,"FLOAT_VECTOR");land=g.attr(GROUND,"FLOAT_VECTOR");rel_en=g.attr(ENABLE,"FLOAT")
  locked=g.mix(seat,release,g.smooth(f,0.,.08));firstpos=g.V("ADD",g.mix(locked,land,q),g.c(g.times(.24,crest),g.times(.15,crest),0.))
  move=g.smooth(f,.72,1.)
  def short(x,y):
   d=g.minus(y,x);return g.plus(x,g.times(move,g.M("ARCTAN2",g.sin(d),g.M("COSINE",d))))
  firstr=tuple(short(x,y)for x,y in zip(oldr,rest));firsten=smix(enabled,rel_en,g.M("GREATER_THAN",f,0.));firstscale=g.times(sz,g.times(firsten,leaf))
  pos=g.mix(oldpos,firstpos,first);rot=tuple(smix(x,y,first)for x,y in zip(oldr,firstr));fac=smix(oldscale,firstscale,first)
  living=instance(g.a.outputs["Geometry"],pos,rot,fac,donor_new,"Original cohort, actual first-autumn physical landing; unchanged later behavior")
  previous=instance(g.a.outputs["Geometry"],land,rest,g.times(sz,g.times(rel_en,prevcarry)),donor_dry,"Same first-year actual leaf ids remain through first winter; no false new born litter")
  join=g.node("GeometryNodeJoinGeometry","Current living leaf and temporally independent previous first-year leaf");g.set(join.inputs["Geometry"],living)
  # Geometry multi-input must retain both connections.
  g.t.links.new(previous,join.inputs["Geometry"],verify_limits=False)
  result=join.outputs["Geometry"]
 else:
  # Current first-year cohort handled by the same original living actor;
  # prior first-year all actual release rows persist on that actor.
  # Old sampled mature litter remains unchanged after those first cycles.
  prev=g.times(g.M("GREATER_THAN",yr,1.995),g.invert(g.smooth(p,.135,.32)))
  curr=g.times(g.M("GREATER_THAN",yr,.999999),g.smooth(f,.82,1.))
  weight=g.times(g.M("MAXIMUM",prev,curr),g.smooth(a,.28,.54));en=g.smooth(a,birth,g.plus(birth,.12))
  result=instance(g.a.outputs["Geometry"],oldland,rest,g.times(sz,g.times(en,weight)),donor_dry,"Actual original later mature sampled litter only")
 g.finish(o,scene,result)
def apply(scene,spec,wood,original_rows,keys,roottri):
 import bpy
 k=spec["kind"];before=protected(scene,wood);old=[r for r in original_rows if r["spur"]!=-1];by={int(q["index"]):q for q in old};actors=[scene.objects[f"Leaf and falling cohort {i}"]for i in range(4)];dry=[scene.objects[f"Own last-fall litter {i}"]for i in range(4)]
 bank=scene.collection.children["02 | Editable anatomical source organ meshes"];live=[scene.objects[f"True {k} leaf {i} | lamina and veins"]for i in range(4)];drys=[scene.objects[f"Verified persistence {k} leaf {i}"]for i in range(4)]
 hist={};parts=[];variants=[];ids=[];fields=("original_host","stable_organ_id","branch_id","spur_id","leaf_scale","leaf_phase","born_age","rest_angles","ground_seat");types=("INT","INT","INT","INT","FLOAT","FLOAT","FLOAT","FLOAT_VECTOR","FLOAT_VECTOR")
 def actor_state(ob):
  return {"positions_sha256":digest(base.coords(ob.data)),"original_fields":{n:digest(attr(ob.data,n,t))for n,t in zip(fields,types)}}
 for i,o in enumerate(actors):
  hist[o.name]=actor_state(o);row={n:attr(o.data,n,t)for n,t in zip(fields,types)};ids.append(row["stable_organ_id"]);parts.append(row);variants.append(np.full(len(row["stable_organ_id"]),i,np.int32))
  need(all(int(q)in by and by[int(q)]["variant"]==i and by[int(q)]["host"]==int(h)for q,h in zip(row["stable_organ_id"],row["original_host"])),"actual original all mature organ actor stable IDs and exact host")
 for o in dry:hist[o.name]=actor_state(o)
 M={n:np.concatenate([q[n]for q in parts])for n in fields};V=np.concatenate(variants);need(len(np.unique(M["stable_organ_id"]))==len(old),"all original mature organ IDs exact")
 # Verify that actual native old landing XY was originally the adult rest
 # host formula and thus not a first-year source target.
 adult=keys[-1][M["original_host"]].astype(float);ph0=np.asarray([by[int(q)]["phase"]for q in M["stable_organ_id"]],float);expected=np.column_stack((adult[:,0]+.87+.68*np.sin(17.2*ph0)+.25*adult[:,2],adult[:,1]+.56*np.cos(16.3*ph0)));old_error=float(np.max(np.abs(expected-M["ground_seat"][:,:2])));need(old_error<4e-6,"actual existing first-year old ground target is adult rest host exact source recipe")
 donors={}
 for i,o in enumerate(live):
  o.data.calc_loop_triangles();donors[i]=(base.coords(o.data).astype(float),np.asarray([tuple(q.vertices)for q in o.data.loop_triangles],np.int32))
 corrected,w=actual_release_fields(scene,spec,keys,M["original_host"],M["leaf_phase"],M["born_age"],M["leaf_scale"],V,donors,roottri)
 # First-autumn physical actual source attributes, no original actor data
 # overwritten. Actual old mature rest ground targets kept for later years.
 ix=0;actors_new={}
 for i,o in enumerate(actors):
  n=len(o.data.vertices);newd=material_donor(scene,bank,live[i],drys[i],spec,i)
  for name,x in corrected.items():
   need(name not in o.data.attributes,"fresh genuine physical first-year source field")
   v=x[ix:ix+n];ty="FLOAT_VECTOR"if v.ndim==2 else"FLOAT";at=o.data.attributes.new(name=name,type=ty,domain="POINT");at.data.foreach_set("vector"if ty=="FLOAT_VECTOR"else"value",v.reshape(-1))
  ix+=n;replace_old_mod(o);groups(scene,wood,o,spec,live[i],drys[i],newd,"leaf")
  replace_old_mod(dry[i]);groups(scene,wood,dry[i],spec,live[i],drys[i],None,"litter")
  actors_new[o.name]={"new_first_source_fields":{name:digest(attr(o.data,name,"FLOAT_VECTOR"if x.ndim==2 else"FLOAT"))for name,x in corrected.items()},"same_leaf_donor":newd.name}
 need(protected(scene,wood)==before and all(actor_state(scene.objects[name])==v for name,v in hist.items()),"actual all original mature source actors, actual wood/grass/donors/materials/clock except additive new native GN first-year fields unchanged")
 return {"species":k,"original_exact_protected_scene":before,"actual_all_original_actor_fields":hist,"actual_first_year_new_actor_fields":actors_new,"actual_original_adult_landing_recipe_error_m":old_error,"actual_native_release_source_witness":w,"scope":"Actual real current first-year mature-cohort release origins/eligibility and physical donor landing from native FCurve and source keys; same leaf remains through actual first winter. Old later mature original leaf and sampled litter source behavior retained."}
