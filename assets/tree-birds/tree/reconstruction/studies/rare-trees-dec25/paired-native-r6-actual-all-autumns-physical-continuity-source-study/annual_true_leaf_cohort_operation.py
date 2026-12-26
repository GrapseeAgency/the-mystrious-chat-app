"""Same original, physically settled, continuous annual mature leaf identity.

The earlier first-autumn V2 source is reused exactly (including first-year
physical growing-wood deflection). All subsequent drops release from their
actual original native clock/host, settle as the same leaf at a rigorously
grounded original mature donor site, and persist through winter. No duplicate
sampled litter actor or false late-born release. Source-only; native guarded
author/reopen is separate. Original rows, native donors, wood and clocks kept.
"""
from __future__ import annotations
import inspect,json,hashlib,math
from pathlib import Path
import numpy as np
import first_autumn_native_mature_identity_operation as fa
from first_autumn_actual_native_release_fields import (actual_release_fields,curve_clock,keypos,wind,sm,digest,RELEASE,GROUND,ENABLE)
PREFIX=fa.PREFIX;OLD=fa.OLD;attr=fa.attr;protected=fa.protected
ADULT_GROUND="mature_exact_ground_contact";ADULT_ENABLE="mature_release_enable"
R1="mature_first_release_origin";R2="mature_second_release_origin"
NEW_FIELDS=(RELEASE,GROUND,ENABLE,ADULT_GROUND,ADULT_ENABLE,R1,R2)
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def contact_fields(scene,spec,keys,hosts,phase,birth,size,variants,donors,roottri,tables,actors):
 k=spec["kind"];first,w=actual_release_fields(scene,spec,keys,hosts,phase,birth,size,variants,donors,roottri)
 adults=keys[-1][hosts].astype(float);en=sm(birth.astype(float),birth.astype(float)+.071,1.)*sm(.055,.175,adults[:,2]);rel_en=en.astype(np.float32)
 land=[];proofs=[];offset=0
 for i,o in enumerate(actors):
  rec=tables[i];n=len(o.data.vertices);ix=slice(offset,offset+n);offset+=n
  stable=attr(o.data,"stable_organ_id","INT");old=attr(o.data,"ground_seat","FLOAT_VECTOR")
  need(rec["species"]==k and rec["original_native_actor"]==o.name and rec["variant"]==i and rec["row_count"]==n and digest(stable)==rec["original_stable_id_order_sha256"] and digest(old)==rec["original_exact_adult_ground_field_sha256"],"exact current original stable actor and native raw adult landing before new physical tables")
  out=old.copy();out[:,2]=np.asarray(rec["ground_height_m_original_row_order"],np.float32);idx={int(v):j for j,v in enumerate(stable)};seen=set()
  for sid,x,y in rec["actual_wood_deflected_nearby_landing_xy_m"]:
   need(sid in idx and sid not in seen,"exact original stable actor physical wood deflection");seen.add(sid);out[idx[sid],:2]=(x,y)
  need(digest(out)==rec["exact_new_ground_field_sha256"] and digest(rel_en[ix])==rec["exact_actual_mature_release_enable_field_sha256"] and np.all(np.isfinite(out)),"exact new actual native donor all mature metre fields and release membership")
  land.append(out);proofs.append({"actor":o.name,"rows":n,"stable_id_sha256":digest(stable),"original_ground_sha256":digest(old),"physical_ground_sha256":digest(out),"mature_release_enable_sha256":digest(rel_en[ix]),"root_clear_deflections":len(seen)})
 need(offset==len(hosts),"all original leaf actors exact native row order")
 drop=spec["fall_base"]+phase.astype(float)*spec["fall_spread"];origin={}
 for n,year in ((R1,1.),(R2,2.)):
  f,a=curve_clock(scene,year+drop);need(np.all(np.abs(a-1.)<1e-6),"actual native mature leaf drop takes place after full native growth, not the earlier young clock")
  q=wind(keypos(keys,a,hosts),a,f/24.,spec["height"]).astype(np.float32);origin[n]=q
  proofs.append({"source":n,"actual_native_release_frame_range":[float(f.min()),float(f.max())],"actual_native_release_age_range":[float(a.min()),float(a.max())],"release_origin_sha256":digest(q)})
 corrected={**first,ADULT_GROUND:np.concatenate(land),ADULT_ENABLE:rel_en,**origin}
 need(all(len(v)==len(hosts)and np.all(np.isfinite(v)) for v in corrected.values()),"all first and mature exact native physical original donor fields")
 w["actual_mature_eligible_rows"]=int(np.count_nonzero(size*rel_en>.018));w["actual_mature_physical_source_witnesses"]=proofs;w["actual_all_annual_source_field_sha256"]={n:digest(v)for n,v in corrected.items()}
 return corrected,w

def material_donor(scene,bank,live,dry,spec,variant):
 """Preserve old source leaf shader, change dry approach only after last
 original annual release has begun. No attached leaf is prematurely dried."""
 code=inspect.getsource(fa.material_donor)
 def rep(a,b):
  nonlocal code
  need(code.count(a)==1,"exact pinned original first-autumn dry material source");code=code.replace(a,b)
 rep('sv.label="Actual first seasonal year only, dry ground leaf"','sv.label="Annual dry phase after latest original leaf release"')
 rep('d.expression="v"','d.expression="v-floor(v)"')
 rep('spec["fall_base"]+.5*spec["fall_spread"]','spec["fall_base"]+spec["fall_spread"]')
 rep('gate=nt.nodes.new("ShaderNodeMath");gate.operation="LESS_THAN";gate.inputs[1].default_value=1.;nt.links.new(sv.outputs[0],gate.inputs[0]);amp=nt.nodes.new("ShaderNodeMath");amp.operation="MULTIPLY";nt.links.new(mp.outputs["Result"],amp.inputs[0]);nt.links.new(gate.outputs[0],amp.inputs[1]);factor=amp.outputs[0]','factor=mp.outputs["Result"]')
 env=dict(vars(fa));exec(compile(code,"actual_annual_dry_donor_source.py","exec"),env)
 return env["material_donor"](scene,bank,live,dry,spec,variant)

def groups(scene,wood,o,spec,donor_old,donor_dry,donor_new,mode):
 from botanical_nodes import G,AGE,YEAR,socket
 g=G(PREFIX+"Annual | "+o.name,True)
 if mode=="litter":
  # Original sampled actor remains intact, along with its original group
  # in fake-user storage. Both real annual epochs are rendered from their
  # one original leaf source instead; no duplicate instance or fake deletion.
  n=g.node("GeometryNodeJoinGeometry","Original historic sampled actor retained as source, no duplicated drawn leaf")
  g.finish(o,scene,n.outputs["Geometry"]);return
 a=g.a.outputs[AGE];yr=g.a.outputs[YEAR];p=g.M("FRACT",yr);t=g.tm();ph=g.attr("leaf_phase","FLOAT");sz=g.attr("leaf_scale","FLOAT");birth=g.attr("born_age","FLOAT");rx,ry,rz=g.split(g.attr("rest_angles","FLOAT_VECTOR"))
 first=g.M("LESS_THAN",yr,1.);second=g.M("LESS_THAN",yr,2.);prevfirst=g.times(g.invert(first),second)
 n=g.node("GeometryNodeSampleIndex","Actual original live wood stable address");n.data_type="FLOAT_VECTOR";n.domain="POINT";n.clamp=False;g.set(n.inputs["Geometry"],g.obj(wood));g.set(socket(n.inputs,"Value","VECTOR"),g.pos());g.set(n.inputs["Index"],g.attr("original_host","INT"));seat=socket(n.outputs,"Value","VECTOR");z=g.split(seat)[2]
 en=g.times(g.smooth(a,birth,g.plus(birth,.071)),g.smooth(z,.055,.175));drop=g.plus(spec["fall_base"],g.times(ph,spec["fall_spread"]));dt=g.plus(spec["fall_time"]*.76,g.times(ph,spec["fall_time"]*.24));f=g.unit(g.divide(g.minus(p,drop),dt))
 theta=g.plus(g.times(t,5.75 if spec["kind"]=="ginkgo"else 4.25),g.times(ph,12.));aw=.26 if spec["kind"]=="ginkgo"else .20
 crest=g.times(g.sin(g.times(math.pi,f)),g.sin(g.plus(g.times(f,10.3),g.times(ph,14.3))))
 oldr=(g.plus(g.plus(rx,g.times(aw,g.sin(theta))),g.times(5.9,f)),g.plus(g.plus(ry,g.times(aw*.66,g.sin(g.plus(theta,.87)))),g.times(7.1,f)),g.plus(rz,g.times(5.7,f)))
 bud=g.plus(spec["flush"],g.times(ph,spec["flush_spread"]));leaf=g.smooth(p,bud,g.plus(bud,.068));rest=(g.times(.14,g.sin(ph)),g.times(.12,g.sin(g.times(ph,13.))),g.times(ph,math.tau))
 def smix(x,y,t):return g.plus(g.times(g.invert(t),x),g.times(t,y))
 def instance(pos,r,fac,donor,label):
  p0=g.node("GeometryNodeSetPosition",label);g.set(p0.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(p0.inputs["Position"],pos)
  ro=g.node("FunctionNodeEulerToRotation");g.set(socket(ro.inputs,"Euler"),g.c(*r));i=g.node("GeometryNodeInstanceOnPoints",label);g.set(i.inputs["Points"],p0.outputs["Geometry"]);g.set(i.inputs["Instance"],g.obj(donor));g.set(i.inputs["Selection"],g.M("GREATER_THAN",fac,.018));g.set(i.inputs["Scale"],g.c(fac,fac,fac));g.set(i.inputs["Rotation"],socket(ro.outputs,"Rotation"));return i.outputs["Instances"]
 f0=g.attr(RELEASE,"FLOAT_VECTOR");g0=g.attr(GROUND,"FLOAT_VECTOR");e0=g.attr(ENABLE,"FLOAT")
 ga=g.attr(ADULT_GROUND,"FLOAT_VECTOR");ea=g.attr(ADULT_ENABLE,"FLOAT")
 r1=g.attr(R1,"FLOAT_VECTOR");r2=g.attr(R2,"FLOAT_VECTOR");rA=g.mix(r2,r1,second)
 release=g.mix(rA,f0,first);land=g.mix(ga,g0,first);released=smix(ea,e0,first)
 pos0=g.mix(seat,release,g.smooth(f,0.,.08));q=g.M("POWER",f,1.62);pos=g.V("ADD",g.mix(pos0,land,q),g.c(g.times(.24,crest),g.times(.15,crest),0.))
 turn=g.smooth(f,.72,1.)
 def short(x,y):
  d=g.minus(y,x);return g.plus(x,g.times(turn,g.M("ARCTAN2",g.sin(d),g.M("COSINE",d))))
 rot=tuple(short(x,y)for x,y in zip(oldr,rest));fac=g.times(sz,g.times(smix(en,released,g.M("GREATER_THAN",f,0.)),leaf))
 living=instance(pos,rot,fac,donor_new,"Same actual original current annual blade through attachment, falling, settled")
 # Exact first winter carries real first-year leaves, as in earlier V2.
 # Mature previous leaf layer contains all actual leaves. Unsampled prior
 # litter gradually decays, never vanishes at an artificial annual boundary.
 stable=g.attr("stable_organ_id","INT");sampled=g.M("LESS_THAN",g.M("MODULO",stable,4.),.5)
 slow=g.invert(g.smooth(p,.135,.32));fast=g.invert(g.smooth(p,.04,.16));adultcarry=smix(fast,slow,sampled);carry=g.times(g.invert(first),smix(adultcarry,slow,prevfirst))
 prevpos=g.mix(ga,g0,prevfirst);preven=smix(ea,e0,prevfirst);previous=instance(prevpos,rest,g.times(sz,g.times(preven,carry)),donor_dry,"Same actual previous yearly leaf, winter persistence and wetting")
 j=g.node("GeometryNodeJoinGeometry","Separate annual identities, never sampled duplicate in current year");g.set(j.inputs["Geometry"],living);g.t.links.new(previous,j.inputs["Geometry"],verify_limits=False);g.finish(o,scene,j.outputs["Geometry"])

def apply(scene,spec,wood,original_rows,keys,roottri,tables):
 actors=[scene.objects[f"Leaf and falling cohort {i}"]for i in range(4)]
 # Reuse the pinned first-autumn original actor source authentication and
 # invariance closure, replacing only its new additive release/material
 # field recipe. No patch to predecessor scripts or old master.
 def releases(*a):return contact_fields(*a,tables,actors)
 env=dict(vars(fa),actual_release_fields=releases,material_donor=material_donor,groups=groups)
 source=inspect.getsource(fa.apply)
 exec(compile(source,"actual_all_annual_first_autumn_operation_reuse.py","exec"),env)
 result=env["apply"](scene,spec,wood,original_rows,keys,roottri)
 result["scope"]="Actual original same young and mature annual source rows, all real fallen leaves remain the same physical leaf through settled winter; previous layer naturally thins with no duplicate native sampled actor. Root, wood, organs, donor geometry, earlier scene and seasonal clocks unchanged. Native and optical acceptance separate."
 return result
