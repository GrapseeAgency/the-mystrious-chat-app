"""Editable native standard-cohort leaf release and grounded lingering litter.
No native launch/save. Future guarded author calls apply on exact r2 master.
Original release calendar, color donors, host addresses, growth, root, meadow,
cameras and all nursery/reproductive actors retained. Early physical contact
alone shortens airborne motion within the original release interval.
"""
from __future__ import annotations
import hashlib,inspect,json,math
from pathlib import Path
import numpy as np
import author_grounded_cambial as prior
from seasonal_detachment_plan import AGES,build,digest
PREFIX="Grounded leaf fall | "
OLD=tuple(f"{p} {i}" for p in ("Leaf and falling cohort","Own last-fall litter") for i in range(4))
PIN={
 "ginkgo":{"name":"Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend","master":"52144e8ce9ed117a9af3d5933e66634064a26b3fc2fc84b3cd42dbbf993965f9","readback":"9ff8ad1b1051bdc69723548236edfb83480a8d9d5eaca4d529c1c3d8ca6dc842","native_reopen_guard":"9985261242ce2c75c19147052c49acaa88e0b3cdaa7e5f91f6138f5b1a9d908e","cache_sha":"3e87e6b607e6df528a61dadc1bdaf30943fde704ddff4dbaabfc993ca8993d41","peak":78312,"late":78312},
 "sweetgum":{"name":"American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend","master":"138769f31816ac302cf11a188a713d5459dd159b7524ad92fbef7e046af8cf01","readback":"8c791f14b3be0df81edb5071c06dcb347a0417aba35ed21e97db8c1c92cdd6d0","native_reopen_guard":"32a9aa05a4c8eb9069936ab8742b5c3c3689668193aecbd6de58c3ef952e0f46","cache_sha":"60d923a1f78842a9836c2ac5b2e674d5fbfa324860c72443c0e8183d158bbd0d","peak":48985,"late":45625}}
ROOT_NOTE="02 | Asymmetric rooted shoulders and bark"
VECTOR_FIELDS={"fall_first_release_seat","fall_adult_release_seat","fall_first_ground","fall_adult_ground"}
ATTRS=("original_host","branch_id","stable_organ_id","spur_id","born_age","leaf_phase","leaf_scale","rest_angles","ground_seat")

def need(ok,msg):
 if not bool(ok):raise RuntimeError(msg)
def protected_scene(scene,wood):
 # Same exact previously used digest, retaining every wood shader too;
 # only the eight exact standard organ actors and their new node trees are excluded.
 src=inspect.getsource(prior.protected_scene)
 def replace(a,b):
  nonlocal src
  need(src.count(a)==1,"original protected-scene source anchor");src=src.replace(a,b)
 replace("def protected_scene(s,wood):","def protected_seasonal(s,wood):")
 replace(" excluded={m.name for m in wood.data.materials}"," excluded=set()")
 replace(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name in CHANGED_ACTORS:continue")
 replace(" for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))"," for n in sorted(bpy.data.node_groups,key=lambda q:q.name):\n  if not n.name.startswith(NEW_PREFIX):add(ngraph(n))")
 ns=dict(vars(prior),CHANGED_ACTORS=OLD,NEW_PREFIX=PREFIX)
 exec(compile(src,"exact_source_minus_standard_leaf_fall.py","exec"),ns)
 return ns["protected_seasonal"](scene,wood)
def get_attr(mesh,name,kind):
 a=mesh.attributes[name];need(a.domain=="POINT" and a.data_type==kind,"exact native attribute domain")
 v=np.empty(len(a.data)*(3 if kind=="FLOAT_VECTOR" else 1),dtype=np.int32 if kind=="INT" else np.float32)
 a.data.foreach_get("vector" if kind=="FLOAT_VECTOR" else "value",v)
 return v.reshape(-1,3) if kind=="FLOAT_VECTOR" else v
def mesh_attr(mesh,name,kind,values):
 need(name not in mesh.attributes,"new additive fall fields only")
 a=mesh.attributes.new(name=name,type=kind,domain="POINT")
 v=np.asarray(values,dtype=np.float32);a.data.foreach_set("vector" if kind=="FLOAT_VECTOR" else "value",v.reshape(-1))
 need(np.array_equal(get_attr(mesh,name,kind),v),"actual new native fall attribute bytes")
def native_clock_map(scene,start,limit=2e-6):
 curves=scene.animation_data.action.fcurves
 f=next(q for q in curves if q.data_path=='["Season clock"]')
 g=next(q for q in curves if q.data_path=='["Growth age"]')
 def invert(clock):
  lo,hi=1.,640.
  need(f.evaluate(lo)<=clock<=f.evaluate(hi),"actual native seasonal inversion within original scene")
  for _ in range(36):
   m=(lo+hi)*.5
   if f.evaluate(m)<clock:lo=m
   else:hi=m
  return float(g.evaluate((lo+hi)*.5))
 # Independently verify nonoverlapping native midpoint samples. Report measured
 # interpolation error, not an unsupported all-continuous mathematical bound.
 for n in (257,513,1025,2049,4097):
  times=np.linspace(start,1.133001,n);ages=np.array([invert(t) for t in times])
  mid=(times[:-1]+times[1:])*.5;real=np.array([invert(t) for t in mid])
  error=float(np.max(np.abs(real-(ages[1:]+ages[:-1])*.5)))
  if error<=limit:break
 need(error<=limit and np.all(np.diff(ages)>=-1e-7),"dense original native age-at-release map")
 def age_at(x):
  x=np.asarray(x,dtype=np.float64);need(np.all(x>=times[0]) and np.all(x<=times[-1]),"age lookup within native verified sampled interval")
  return np.interp(x,times,ages)
 return age_at,{"samples":n,"midpoint_max_age_difference":error,"maximum_allowed_sampled_age_difference":limit,"exact_native_curve_inversion":True}
def source_actor_witness(scene):
 import bpy
 result={}
 for name in OLD:
  o=scene.objects[name];ms=o.data
  need(o.type=="MESH" and len(o.modifiers)==1 and o.modifiers[0].type=="NODES","actual original leaf/litter actor")
  fields={}
  for k in ATTRS:
   at=ms.attributes[k];q=get_attr(ms,k,at.data_type)
   fields[k]=digest(q)
  result[name]={"original_fields":fields,"original_rest_xyz_sha256":digest(prior.coords(ms)),"existing_material_names":[m.name if m else None for m in ms.materials]}
 return result
def revision_actor_witness(scene):
 result=source_actor_witness(scene)
 for name in OLD:
  o=scene.objects[name];me=o.data
  new={k:digest(get_attr(me,k,a.data_type)) for k,a in [(q.name,q) for q in me.attributes if q.name.startswith("fall_")]}
  need(len(new)==9,"all exact additive leaf fall attributes")
  t=o.modifiers[0].node_group;need(t.name.startswith(PREFIX),"native new fall group")
  # prior.ngraph captures links, socket names and defaults, but not operation
  # enum properties. Explicitly retain those that change the native field math.
  special=[]
  for n in sorted(t.nodes,key=lambda n:n.name):
   d={"name":n.name}
   for key in ("operation","data_type","domain","clamp","transform_space"):
    if hasattr(n,key):d[key]=getattr(n,key)
   special.append(d)
  graph=hashlib.sha256(json.dumps({"wiring":prior.ngraph(t),"ops":special,"drivers":prior.anim(o)},sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
  result[name]["new_fields"]=new;result[name]["new_node_driver_sha256"]=graph;result[name]["vertices"]=len(me.vertices)
 return result
def floor_model(scene):
 # Exact actual editable soil grid, not an inferred image. Both possible
 # diagonals are evaluated conservatively at every query. Real terrain stays intact.
 o=scene.objects["Continuous textured near soil through far meadow"]
 need(np.max(np.abs(np.asarray(o.matrix_world)-np.eye(4)))<1e-8,"unchanged genuine world-space terrain")
 v=prior.coords(o.data);u=np.unique(v[:,0]);n=len(u)
 need(n*n==len(v) and np.array_equal(v[:,0],np.tile(u,n)) and np.array_equal(v[:,1],np.repeat(u,n)),"actual exact regular garden grid")
 grid=v[:,2].reshape(n,n).astype(np.float64);u=u.astype(np.float64)
 starts,counts,indices,_=prior.topology(o.data)
 wanted=np.array([(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],dtype=np.int32)
 need(np.all(counts==4) and np.array_equal(indices.reshape(-1,4),wanted),"exact genuine ground quad topology")
 dx=np.diff(grid,axis=1)/np.diff(u)[None,:];dy=np.diff(grid,axis=0)/np.diff(u)[:,None]
 slope=math.hypot(float(np.abs(dx).max()),float(np.abs(dy).max()))
 def floor(xy):
  x,y=xy[:,0].astype(np.float64),xy[:,1].astype(np.float64)
  need(np.all(x>=u[0]) and np.all(x<=u[-1]) and np.all(y>=u[0]) and np.all(y<=u[-1]),"landing stays on actual source meadow")
  i=np.clip(np.searchsorted(u,x,side="right")-1,0,n-2);j=np.clip(np.searchsorted(u,y,side="right")-1,0,n-2)
  a=(x-u[i])/(u[i+1]-u[i]);b=(y-u[j])/(u[j+1]-u[j])
  p0,p1,p2,p3=grid[j,i],grid[j,i+1],grid[j+1,i+1],grid[j+1,i]
  d0=np.where(b<=a,p0+(p1-p0)*a+(p2-p1)*b,p0+(p2-p3)*a+(p3-p0)*b)
  d1=np.where(a+b<=1,p0+(p1-p0)*a+(p3-p0)*b,p2+(p3-p2)*(1-a)+(p1-p2)*(1-b))
  return np.maximum(d0,d1),np.abs(d0-d1)
 return floor,slope,{"mesh_xyz_sha256":digest(v),"maximum_slope_bound":slope,"actual_grid_side":n}
def contact_field(donor,dry,phase,slope):
 # All living/dry local donor vertices and connectivity identical. Use a
 # bounded phase lookup to conservative support of exactly that outline.
 xyz=prior.coords(donor.data);need(np.array_equal(xyz,prior.coords(dry.data)) and all(np.array_equal(a,b) for a,b in zip(prior.topology(donor.data)[:3],prior.topology(dry.data)[:3])),"exact same real living and litter donor geometry")
 coords=xyz.astype(np.float64);radius=float(np.max(np.linalg.norm(coords,axis=1)))
 phase_grid=np.linspace(0.,1.,2049)
 rx=.14*np.sin(phase_grid);ry=.12*np.sin(13.*phase_grid)
 # Euler XYZ: vertical component does not depend on yaw.
 zaxis=np.column_stack((-np.sin(ry),np.cos(ry)*np.sin(rx),np.cos(ry)*np.cos(rx)))
 support=[]
 for start in range(0,len(zaxis),128):
  support.extend(-np.min(zaxis[start:start+128]@coords.T,axis=1))
 support=np.asarray(support)
 # Lipschitz of rotated vertex height <= radius*(|rx'|+|ry'|).
 # Nearest-cell linear interpolation error <= derivative bound*half grid step.
 bound=radius*(.14+.12*13.)/(2*(len(phase_grid)-1))
 lift=np.interp(phase,phase_grid,support)+bound+slope*radius+.001
 need(np.all(lift>0) and np.all(lift<.10),"actual donor scale support bounded")
 return lift.astype(np.float32),{"real_donor_xyz_sha256":digest(xyz),"real_donor_radius_m":radius,"lookup_points":len(phase_grid),"support_interp_error_bound_m":bound,"lift_m_range":[float(lift.min()),float(lift.max())]}
def donor_pair(scene,kind,i):
 return scene.objects[f"True {kind} leaf {i} | lamina and veins"],scene.objects[f"Verified persistence {kind} leaf {i}"]
def patch_rows(obj,rows,indices,fields):
 mesh=obj.data;need(len(mesh.vertices)==len(rows)==len(indices),"exact original actor count")
 for name,t,want in (("stable_organ_id","INT",[r["index"] for r in rows]),("original_host","INT",[r["host"] for r in rows]),("branch_id","INT",[r["branch"] for r in rows]),("spur_id","INT",[r["spur"] for r in rows]),("born_age","FLOAT",[r["age"] for r in rows]),("leaf_phase","FLOAT",[r["phase"] for r in rows]),("leaf_scale","FLOAT",[r["scale"] for r in rows]),("rest_angles","FLOAT_VECTOR",[[r["tilt"],r["roll"],r["spin"]] for r in rows])):
  dtype=np.int32 if t=="INT" else np.float32
  need(np.array_equal(get_attr(mesh,name,t),np.asarray(want,dtype=dtype)),"original stable leaf source fields exactly "+name)
 need(np.array_equal(prior.coords(mesh),fields["fall_adult_release_seat"][indices]),"actual old point coordinates equal exact stable unchanged mature host")
 for name,v in fields.items():mesh_attr(mesh,name,"FLOAT_VECTOR" if name in VECTOR_FIELDS else "FLOAT",v[indices])
 mod=obj.modifiers[0];need(mod.node_group.name=="Live seat, season and wind | "+obj.name,"exact original node graph")
 mod.node_group.use_fake_user=True
 d=list(obj.animation_data.drivers);pref='modifiers["'+mod.name+'"]'
 # Only the two old native clock drivers are removed; everything else stays.
 need(len(d)==2 and all(q.data_path.startswith(pref) for q in d),"exact two current clock drivers")
 paths=[q.data_path for q in d]
 for path in paths:need(obj.driver_remove(path),"remove exact original modifier clock driver")
 obj.modifiers.remove(mod)
def seasonal_nodes(o,scene,wood,donor,spec,mode):
 from botanical_nodes import G,AGE,YEAR,socket
 g=G(PREFIX+o.name,True);a=g.a.outputs[AGE];yr=g.a.outputs[YEAR];p=g.M("FRACT",yr);t=g.tm()
 phase=g.attr("leaf_phase","FLOAT");sz=g.attr("leaf_scale","FLOAT");birth=g.attr("born_age","FLOAT")
 ori=g.attr("rest_angles","FLOAT_VECTOR");rx,ry,rz=g.split(ori);seat_idx=g.attr("original_host","INT")
 n=g.node("GeometryNodeSampleIndex","Actual persistent moving bark address");n.data_type="FLOAT_VECTOR";n.domain="POINT";n.clamp=False
 g.set(n.inputs["Geometry"],g.obj(wood));g.set(socket(n.inputs,"Value","VECTOR"),g.pos());g.set(n.inputs["Index"],seat_idx)
 seat=socket(n.outputs,"Value","VECTOR");z=g.split(seat)[2]
 live_enable=g.times(g.smooth(a,birth,g.plus(birth,.071)),g.smooth(z,.055,.175))
 # Original exact per-leaf dates and total fade interval.
 drop=g.plus(spec["fall_base"],g.times(phase,spec["fall_spread"]))
 dt=g.plus(spec["fall_time"]*.76,g.times(phase,spec["fall_time"]*.24));f=g.unit(g.divide(g.minus(p,drop),dt))
 m=g.unit(g.divide(f,g.attr("fall_airborne_fraction","FLOAT")))
 first=g.M("LESS_THAN",yr,1.)
 def smix(a,b,x):return g.plus(a,g.times(g.minus(b,a),x))
 en_first=g.attr("fall_first_eligible","FLOAT");en_adult=g.attr("fall_adult_eligible","FLOAT")
 eg=smix(en_adult,en_first,first);land_first=g.attr("fall_first_ground","FLOAT_VECTOR");land_adult=g.attr("fall_adult_ground","FLOAT_VECTOR")
 release=g.mix(g.attr("fall_adult_release_seat","FLOAT_VECTOR"),g.attr("fall_first_release_seat","FLOAT_VECTOR"),first)
 land=g.mix(land_adult,land_first,first)
 rr=(g.times(.14,g.sin(phase)),g.times(.12,g.sin(g.times(phase,13.))),g.times(phase,6.2831853))
 lift=g.attr("fall_contact_lift","FLOAT");paired=g.attr("fall_has_paired_litter","FLOAT")
 if mode=="leaf":
  # Preserve original real attached scale, growth gate, flutter, native clocks.
  theta=g.plus(g.times(t,5.75 if spec["kind"]=="ginkgo" else 4.25),g.times(phase,12.))
  aw=.26 if spec["kind"]=="ginkgo" else .20
  r=(g.plus(rx,g.times(aw,g.sin(theta))),g.plus(ry,g.times(aw*.66,g.sin(g.plus(theta,.87)))),rz)
  budtime=g.plus(spec["flush"],g.times(phase,spec["flush_spread"]))
  leaf=g.smooth(p,budtime,g.plus(budtime,.068))
  enabled=smix(live_enable,eg,g.smooth(f,0.,.10))
  weight=g.times(leaf,g.invert(g.smooth(f,.84,1.)))
  fac=g.times(sz,g.times(enabled,weight))
  # At exact abscission retain the true wind-evaluated point; blend to frozen
  # actual release age over the first small movement interval to avoid a snap.
  origin=g.mix(seat,release,g.smooth(m,0.,.12))
  land=g.V("ADD",land,g.c(0.,0.,g.times(lift,fac)))
  # Independent local drifting and flutter, no diagonal common wind sweep.
  # No upward travel in the vertical path; terminal motion decelerates.
  x0=g.smooth(m,0.,1.);h=g.M("POWER",x0,1.35)
  lx,ly,lz=g.split(g.mix(origin,land,x0));oz=g.split(origin)[2];gz=g.split(land)[2]
  wave=g.sin(g.times(math.pi,m))
  amp=g.times(g.plus(.04,g.times(.18,g.unit(g.divide(g.split(release)[2],8.)))),wave)
  flutter=g.plus(g.times(phase,19.3),g.times(m,17.2))
  pos=g.c(g.plus(lx,g.times(amp,g.sin(flutter))),g.plus(ly,g.times(g.times(.68,amp),g.sin(g.plus(flutter,1.11)))),smix(oz,gz,h))
  # Real tumble bounded by the airborne time, ending exactly in the stable
  # litter angle. Full-orbit additions end before contact, no snapping dry pose.
  settle=g.smooth(m,.53,1.)
  rollwave=g.times(wave,g.times(1.55,g.sin(g.plus(g.times(m,10.3),g.times(phase,14.3)))))
  pitchwave=g.times(wave,g.times(1.27,g.sin(g.plus(g.times(m,13.2),g.times(phase,9.7)))))
  yawwave=g.times(wave,g.times(2.35,g.sin(g.plus(g.times(m,8.8),g.times(phase,6.2)))))
  r=tuple(smix(g.plus(q,w),e,settle) for q,w,e in zip(r,(pitchwave,rollwave,yawwave),rr))
  # Preserve the old scale/fade calendar, but hold contact lift throughout.
 else:
  # Retain exactly the same sampled litter addresses, original fade calendars,
  # and actual previous-cycle frozen eligibility; no later-born phantom leaves.
  current=g.smooth(f,.82,1.)
  carry=g.times(g.M("GREATER_THAN",yr,.995),g.invert(g.smooth(p,.135,.32)))
  prev_first=g.M("LESS_THAN",yr,2.)
  prev_en=smix(en_adult,en_first,prev_first)
  now=g.times(current,eg);old=g.times(carry,prev_en)
  fac=g.times(sz,g.times(paired,g.M("MAXIMUM",old,now)))
  # In first winter/spring carry the exact first-cycle landing; only after
  # its inherited decay is invisible can the distinct adult location take over.
  first_carry=g.times(prev_first,g.M("GREATER_THAN",carry,0.))
  land=g.mix(land_adult,land_first,g.M("MAXIMUM",first,first_carry))
  # A fraction of a millimeter separates temporarily coincident live/dry
  # material meshes, avoiding z-fighting without meaningful hover.
  pos=g.V("ADD",land,g.c(0.,0.,g.plus(g.times(lift,fac),.0007)));r=rr
 n=g.node("GeometryNodeSetPosition");g.set(n.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(n.inputs["Position"],pos)
 q=g.node("FunctionNodeEulerToRotation");g.set(socket(q.inputs,"Euler"),g.c(*r))
 inst=g.node("GeometryNodeInstanceOnPoints","Original true leaf meshes; retain every stable living or sampled dry identity")
 g.set(inst.inputs["Points"],n.outputs["Geometry"]);g.set(inst.inputs["Instance"],g.obj(donor))
 g.set(inst.inputs["Selection"],g.M("GREATER_THAN",fac,.018));g.set(inst.inputs["Scale"],g.c(fac,fac,fac));g.set(inst.inputs["Rotation"],socket(q.outputs,"Rotation"))
 g.finish(o,scene,inst.outputs["Instances"])
def apply(scene,spec,cache,readback,readback_sha,reopen_guard,reopen_guard_sha):
 import bpy
 k=spec["kind"];p=PIN[k];master=Path(bpy.data.filepath).resolve();readback=Path(readback);reopen_guard=Path(reopen_guard)
 need(master.name==p["name"] and prior.sha(master)==p["master"] and prior.sha(readback)==readback_sha==p["readback"] and prior.sha(reopen_guard)==reopen_guard_sha==p["native_reopen_guard"],"only exact actual native r2 independently reopened predecessors")
 r=json.loads(readback.read_bytes());guard=json.loads(reopen_guard.read_bytes())
 need(r["master_sha256"]==p["master"] and r["source_unchanged"] and guard["mode"]=="reopen" and guard["result"]=="success" and guard["outputs"]["Native-Lifecycle-Readback.json"]["sha256"]==p["readback"],"actual reopened r2 receipt authenticated")
 need(all(not q.name.startswith(PREFIX) for q in bpy.data.node_groups),"fresh separate native fall source")
 cp=Path(cache)/"Original-Organ-Rows.json";need(cp.is_file() and not cp.is_symlink() and prior.sha(cp)==p["cache_sha"],"exact original source organ rows")
 rows=json.loads(cp.read_bytes())
 wood=scene.objects[prior.TREE];keys=wood.data.shape_keys.key_blocks;need(len(keys)==20,"actual original 20 saved key bank")
 native=[prior.key_coords(q,len(wood.data.vertices)) for q in keys];hashes=[q["sha256"] for q in r["native_key_positions"]]
 frame=scene.frame_current;scene.frame_set(frame);bpy.context.view_layer.update()
 need(prior.protected_scene(scene,wood)==r["protected_scene_sha256"],"exact independently reopened original protected source graph")
 before=protected_scene(scene,wood);orig=source_actor_witness(scene);root_note=bpy.data.texts[ROOT_NOTE].as_string();ground_note=bpy.data.texts[prior.NEW_NOTE].as_string()
 bark_before={label:{"bytes":get_attr(wood.data,n,t).nbytes,"sha256":digest(get_attr(wood.data,n,t))} for label,n,t in (("rest",prior.P,"FLOAT_VECTOR"),("flow",prior.D,"FLOAT_VECTOR"),("birth",prior.A,"FLOAT"))}
 need(bark_before==r["bark_fields"],"exact independently reopened root and trunk bark fields")
 age_at,clock= native_clock_map(scene,spec["fall_base"]-.0001)
 ids,hosts,fields,metrics=build(spec,rows,native,hashes,age_at)
 need(metrics["adult_original_attached_rows"]==p["peak"]==next(q["native_organ_counts"]["leaf"] for q in r["frames"] if q["frame"]==506),"actual original mature leaf population exact")
 row585=next(q for q in metrics["mature_release_samples"] if q["phase"]==.8310000896453857)
 need(sum(row585["old"].values())==sum(row585["same_timing_new_contact"].values())==p["late"]==next(q["native_organ_counts"]["leaf"] for q in r["frames"] if q["frame"]==585),"original actual measured rate and visibility preserved, not a generic speed change")
 # Existing leaf rows explicitly exclude the separate nursery actors.
 rows=[q for q in rows[0] if q["spur"]!=-1];idx={int(d):i for i,d in enumerate(ids)}
 fields["fall_adult_release_seat"]=native[-1][hosts]
 fields["fall_contact_lift"]=np.zeros(len(ids),dtype=np.float32)
 floor,slope,floor_w=floor_model(scene);floor_w["landing_diagonal_error_max_m"]=0.
 for n in ("fall_first_ground","fall_adult_ground"):
  f,e=floor(fields[n][:,:2]);fields[n][:,2]=f.astype(np.float32)
  floor_w["landing_diagonal_error_max_m"]=max(floor_w["landing_diagonal_error_max_m"],float(e.max()))
 donor_w={}
 for i in range(4):
  mask=np.asarray([q["variant"]==i for q in rows],dtype=bool);live,dry=donor_pair(scene,k,i)
  phases=np.asarray([q["phase"] for q in rows],dtype=np.float32)[mask]
  lift,donor_w[str(i)]=contact_field(live,dry,phases,slope);fields["fall_contact_lift"][mask]=lift
  exact={q["index"]:q for q in rows if q["variant"]==i}
  for mode,donor,prefix in (("leaf",live,"Leaf and falling cohort"),("litter",dry,"Own last-fall litter")):
   ob=scene.objects[f"{prefix} {i}"];uid=get_attr(ob.data,"stable_organ_id","INT")
   need(len(uid)==len(set(map(int,uid))) and set(map(int,uid))=={q for q in exact if mode=="leaf" or q%4==0},"actual original variant and exact paired subset")
   ordered=[exact[int(q)] for q in uid];ix=np.asarray([idx[int(q)] for q in uid],dtype=np.int32)
   patch_rows(ob,ordered,ix,fields);seasonal_nodes(ob,scene,wood,donor,spec,mode)
 scene.frame_set(frame);bpy.context.view_layer.update()
 after=revision_actor_witness(scene)
 need(all({q:v for q,v in a.items() if q in orig[n]}==orig[n] for n,a in after.items()),"all old actor attributes, original geometry and material references exact")
 need(protected_scene(scene,wood)==before and all(digest(prior.key_coords(q,len(wood.data.vertices)))==h for q,h in zip(keys,hashes)) and prior.sha(master)==p["master"] and bpy.data.texts[ROOT_NOTE].as_string()==root_note and bpy.data.texts[prior.NEW_NOTE].as_string()==ground_note and all(digest(get_attr(wood.data,n,t))==bark_before[label]["sha256"] for label,n,t in (("rest",prior.P,"FLOAT_VECTOR"),("flow",prior.D,"FLOAT_VECTOR"),("birth",prior.A,"FLOAT"))),"all other scene, rooted wood, bark, stage clocks and original master unchanged")
 return {"schema":"anuxeve.rare-tree.grounded-leaf-release-native-operation.v1","species":k,"original_master_sha256":p["master"],"original_readback_sha256":p["readback"],"protected_scene_sha256":before,"root_note_sha256":hashlib.sha256(root_note.encode()).hexdigest(),"native_key_hashes":hashes,"unchanged_bark_fields":bark_before,"actor_witness":after,"native_clock_mapping":clock,"source_metrics":metrics,"final_contact_field_hashes":{n:digest(q) for n,q in fields.items()},"ground_contact":floor_w,"actual_donor_contact_support":donor_w,"limits":"Conservative vertex-to-terrain support using genuine ground grid and real source donor outline; grass/root collision not simulated. Original sampled litter count, fade, fall schedule, donor dimensions, whole-tree growth, shade and motion preserved. Exact stock reopen and actual matched motion review required; no photorealism or production claim."}
