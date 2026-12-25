"""Exact additive native Ginkgo short-shoot body, fan-cap seat and scar operation.
No launcher. Input is actual independently reopened fine-root garden r3.
Existing 6,276 accepted short shoots/25,069 original fan leaves are source
gated; roots, loam, meadow, old clocks and all prior original identities stay.
"""
from __future__ import annotations
import hashlib,inspect,json
from pathlib import Path
import numpy as np
import author_grounded_cambial as prior
from asymmetric_bark_fields import axis_frame
from paired_root_r3_native_operation import graph_digest
from ginkgo_pachycaulous_spur_candidate import layout,proposed,digest
from ginkgo_pachycaulous_fan_cap_seat_plan import build as cap_seats
from ginkgo_pachycaulous_spur_scar_native_source import source_fields,build_native,FLAG,DIST,PHASE
MASTER="58a5302b56d16a2502281ccec23a930b5e3fdd624ffc2f3f45ae008c2a663201"
READBACK="3ff5e10d6cbcb3f09de87cfa8a9eb1e3a399dc22b33b728a9104b7c9549a0c06"
REOPEN_GUARD="7902e2805a68eeebc6583a0c77a5851fbd77cf67920056ba6eb7d42cfc129da5"
MASTER_NAME="Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3.blend"
EARLIER_NOTE="03 | Fine tapered roots, real loam and curved meadow"
AFFECTED=tuple(f"{p} {i}" for p in ("Leaf and falling cohort","Own last-fall litter") for i in range(4))+("Pollen / independent seasonal release","Dormant true twig buds")
LEAF_ACTORS=AFFECTED[:8]
ACTIVE_GROUPS=tuple("Live seat, season and wind | "+o for o in LEAF_ACTORS)
BACKUP="Prior fan source | "
EFFECTIVE="effective_short_shoot_host"
ATTRS=("original_host","stable_organ_id","branch_id","spur_id","born_age","leaf_phase","leaf_scale","rest_angles","ground_seat")
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
def need(q,m):
 if not bool(q):raise RuntimeError(m)
def get_attr(me,name):
 a=me.attributes[name];need(a.domain=="POINT","exact original point domain")
 vec=a.data_type=="FLOAT_VECTOR";q=np.empty(len(a.data)*(3 if vec else 1),dtype=np.int32 if a.data_type=="INT" else np.float32)
 a.data.foreach_get("vector" if vec else "value",q);return q.reshape(-1,3) if vec else q
def set_attr(me,name,values):
 a=me.attributes[name];v=np.asarray(values,dtype=np.int32 if a.data_type=="INT" else np.float32)
 a.data.foreach_set("vector" if a.data_type=="FLOAT_VECTOR" else "value",v.reshape(-1));need(np.array_equal(get_attr(me,name),v),"exact authored native attribute bytes")
def protected_scene(scene,wood):
 s=inspect.getsource(prior.protected_scene)
 def rep(a,b):
  nonlocal s
  need(s.count(a)==1,"original scene proof anchor");s=s.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_spurs(s,wood):")
 rep(" excluded={m.name for m in wood.data.materials}"," excluded={wood.data.materials[3].name}")
 rep(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name in ACTORS:continue")
 rep(" for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))"," for n in sorted(bpy.data.node_groups,key=lambda q:q.name):\n  if n.name not in GROUPS and not n.name.startswith(BACKUP_PREFIX):add(ngraph(n))")
 ns=dict(vars(prior),ACTORS=AFFECTED,GROUPS=ACTIVE_GROUPS,BACKUP_PREFIX=BACKUP)
 exec(compile(s,"exact_scene_minus_true_short_shoot_leaf_fields.py","exec"),ns)
 return ns["protected_spurs"](scene,wood)
def graph_no_name(t):
 q=prior.ngraph(t);q.pop("name")
 return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def actor_snapshot(scene):
 out={}
 for name in AFFECTED:
  o=scene.objects[name];me=o.data;need(o.type=="MESH" and len(o.modifiers)==1 and o.modifiers[0].type=="NODES","actual original native organ point actor")
  g=o.modifiers[0].node_group
  out[name]={"attrs":{n:digest(get_attr(me,n)) for n in ATTRS},"positions":digest(prior.coords(me)),"topology":[digest(q) for q in prior.topology(me)],"materials":[q.name if q else None for q in me.materials],
   "transform":[list(o.location),list(o.rotation_euler),list(o.scale)],"clock_drivers_sha256":hashlib.sha256(json.dumps(prior.anim(o),sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest(),
   "group":g.name,"graph":graph_no_name(g)}
  if EFFECTIVE in me.attributes:out[name]["effective_seat_sha256"]=digest(get_attr(me,EFFECTIVE))
 return out
def activate_seat_group(obj):
 t=obj.modifiers[0].node_group;need(t.name=="Live seat, season and wind | "+obj.name,"exact original stable editable GN source")
 old_hash=graph_no_name(t);before=t.copy();before.name=BACKUP+obj.name;before.use_fake_user=True
 need(graph_no_name(before)==old_hash,"original prior source node graph copied without rewiring")
 samples=[n for n in t.nodes if n.bl_idname=="GeometryNodeSampleIndex" and n.data_type=="FLOAT_VECTOR" and n.domain=="POINT"]
 need(len(samples)==1 and len(samples[0].inputs["Index"].links)==1,"exact one actual on-wood sampled position")
 a=samples[0].inputs["Index"].links[0].from_node
 need(a.bl_idname=="GeometryNodeInputNamedAttribute" and a.data_type=="INT" and a.inputs["Name"].default_value=="original_host","exact original historical stable source attribute is current sampled address")
 # Modify only the existing named point attribute read in this additive
 # scene. Original graph retained in the backup datablock and original r3
 # master. Interface/clock driver identifiers never changed or replaced.
 a.inputs["Name"].default_value=EFFECTIVE
 return {"backup_name":before.name,"old_graph_sha256":old_hash,"new_graph_sha256":graph_no_name(t),"original_interface_identifiers":[q.identifier for q in t.interface.items_tree if q.item_type=="SOCKET"]}
def actual_organ_updates(scene,source_rows,mapping,angles,old_wood,new_wood):
 by={int(q["index"]):q for r in source_rows for q in r};idx={int(q[0]):i for i,q in enumerate(mapping)};prev=actor_snapshot(scene);backs={}
 for name in AFFECTED:
  obj=scene.objects[name];me=obj.data;uid=get_attr(me,"stable_organ_id");hosts=get_attr(me,"original_host");branch=get_attr(me,"branch_id");spur=get_attr(me,"spur_id")
  exact=[by[int(j)] for j in uid];need(len(uid)==len(set(map(int,uid))) and np.array_equal(hosts,np.asarray([q["host"] for q in exact],dtype=np.int32)) and np.array_equal(branch,np.asarray([q["branch"] for q in exact],dtype=np.int32)) and np.array_equal(spur,np.asarray([q["spur"] for q in exact],dtype=np.int32)),"actual original indexed source leaf/bud/pollen identities")
  a0=np.asarray([[q["tilt"],q["roll"],q["spin"]] for q in exact],dtype=np.float32)
  need(np.array_equal(get_attr(me,"rest_angles"),a0) and np.array_equal(prior.coords(me),old_wood[hosts]),"original exact rest orientations and saved wood source addresses")
  eff=hosts.copy();nangle=a0.copy()
  if name in LEAF_ACTORS:
   for i,stable in enumerate(uid):
    p=idx.get(int(stable))
    if p is None:continue
    rec=mapping[p];need(rec[1]==branch[i] and rec[2]==hosts[i] and spur[i]==30000*branch[i],"genuine original clustered fan stable historical address")
    eff[i]=rec[3];nangle[i]=angles[p]
   need(EFFECTIVE not in me.attributes,"fresh effective cap seat field, no overwritten historical host")
   me.attributes.new(name=EFFECTIVE,type="INT",domain="POINT");set_attr(me,EFFECTIVE,eff);set_attr(me,"rest_angles",nangle)
   backs[name]=activate_seat_group(obj)
  q=new_wood[eff];me.vertices.foreach_set("co",np.asarray(q,dtype=np.float32).reshape(-1));me.update()
  need(np.array_equal(prior.coords(me),q) and np.array_equal(get_attr(me,"original_host"),hosts),"actual new cap coordinates follow original native wood point addresses; old historical ID exact")
 after=actor_snapshot(scene)
 for name in AFFECTED:
  before,a=prev[name],after[name]
  need(all(before[q]==a[q] for q in ("topology","materials","transform","clock_drivers_sha256","group")),"exact original organ actor mesh topology, donors/transforms and native clock drivers")
  need(all(x==a["attrs"][q] for q,x in before["attrs"].items() if not (q=="rest_angles" and name in LEAF_ACTORS)),"original source and leaf dimensions, annual phase, ground, historical host/stable IDs exact")
  if name not in LEAF_ACTORS:need(a["graph"]==before["graph"],"original pollen and bud graph unchanged")
 return after,backs
def local_spur_bark(wood,meta,dense,layout0,accepted,old_adult,new_adult):
 old={n:get_attr(wood.data,n) for n in (prior.P,prior.D,prior.A)}
 need(np.array_equal(old[prior.P],old_adult),"exact previous true rest coordinates")
 flow=old[prior.D].copy();affected=set()
 for i in np.flatnonzero(accepted):
  axis=int(layout0["axis_ids"][i]);ids,mask,_,old_flow=axis_frame(meta["axes"][axis],dense,meta,old_adult)
  rid,mk,_,new_flow=axis_frame(meta["axes"][axis],dense,meta,new_adult)
  need(np.array_equal(ids,rid) and np.array_equal(mask,mk),"same real existing short shoot ring addresses")
  for j in range(3):
   v=ids[j,mask[j]]
   need(np.array_equal(old[prior.D][v],np.broadcast_to(old_flow[j].astype(np.float32),(len(v),3))),"actual earlier source short shoot axial field agrees with current native geometry")
   flow[v]=new_flow[j].astype(np.float32);affected.update(map(int,v))
 diff=np.flatnonzero(np.any(flow!=old[prior.D],axis=1));need(set(map(int,diff))<=affected and np.max(np.abs(np.linalg.norm(flow,axis=1)-1.))<2e-6,"only local actual spur axial fields updated and unit-length")
 set_attr(wood.data,prior.P,new_adult);set_attr(wood.data,prior.D,flow);need(np.array_equal(get_attr(wood.data,prior.A),old[prior.A]),"exact existing developmental birth ages")
 return {"rest":digest(new_adult),"flow":digest(flow),"birth":digest(old[prior.A]),"local_changed_direction_vertices":len(diff)}
def apply(scene,old_stage,cache,old_proof,accepted_info,proof,stock_parent):
 import bpy
 src=Path(bpy.data.filepath).resolve();need(src.name==MASTER_NAME and prior.sha(src)==MASTER and proof["actual_r3_parent_master_sha256"]==MASTER and proof["actual_r3_stock_readback_sha256"]==READBACK and accepted_info["actual_r3_parent_master_sha256"]==MASTER and stock_parent["master_sha256"]==MASTER and stock_parent["source_unchanged"] is True,"exact actual source current garden")
 _,meta,dense,off,flat,roles,hosts=prior.source_inputs("ginkgo",old_stage,cache,old_proof,"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109")
 rows=json.loads((Path(cache)/"Original-Organ-Rows.json").read_bytes())
 wood=scene.objects[prior.TREE];nk=wood.data.shape_keys.key_blocks;nv=len(wood.data.vertices);prior.verify_topology(wood.data,off,flat,roles)
 initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update();protect=protected_scene(scene,wood)
 earlier=bpy.data.texts[EARLIER_NOTE].as_string();old_adult=prior.key_coords(nk[-1],nv)
 L=layout(meta,dense,old_adult);ids=np.asarray(accepted_info["axis_ids"],dtype=np.int32);accepted=np.isin(L["axis_ids"],ids)
 need(int(accepted.sum())==len(ids)==proof["accepted_original_short_shoot_count"]==6276 and digest(L["axis_ids"][accepted])==accepted_info["axis_ids_i32le_sha256"]==proof["accepted_axis_ids_sha256"],"exact final 20-key/19-midpoint gated existing original short-shoot identities")
 w=[q for q in proof["final_20_19_key_witnesses"] if q["kind"]=="saved_key"];wire=[]
 for i,a in enumerate(AGES):
  old=prior.key_coords(nk[i],nv);need(digest(old)==w[i]["exact_original_shape_key_sha256"]==stock_parent["native_key_positions"][i]["sha256"],"actual prior native source key and strict pass")
  new,pr=proposed(old,L,a,accepted);need(pr["candidate_shape_key_sha256"]==w[i]["candidate_shape_key_sha256"] and pr["changed_vertices"]==w[i]["changed_vertices"],"all exact final spur body source shape bytes")
  if pr["changed_vertices"]:nk[i].data.foreach_set("co",new.reshape(-1))
  need(digest(prior.key_coords(nk[i],nv))==pr["candidate_shape_key_sha256"],"actual assigned exact source key")
  wire.append({"key":nk[i].name,"sha256":pr["candidate_shape_key_sha256"]})
  if i==19:new_adult=new
 mapping,angles,fanw=cap_seats(rows,L,accepted,old_adult,new_adult);need(fanw==proof["actual_fan_cap_seats"],"actual exact deterministic source cap fan placement and minimal rest-angle corrections")
 leafw,backup=actual_organ_updates(scene,rows,mapping,angles,old_adult,new_adult)
 bark=local_spur_bark(wood,meta,dense,L,accepted,old_adult,new_adult);fields=source_fields(meta,L,accepted,new_adult)
 expected=proof["actual_spur_scar_field_hashes"];need(all({"bytes":v.nbytes,"sha256":digest(v)}==expected[n] for n,v in zip((FLAG,DIST,PHASE),fields)),"exact genuine local annual scar source attributes")
 build_native(wood,scene,fields)
 scene.frame_set(initial);bpy.context.view_layer.update();need(protected_scene(scene,wood)==protect and prior.sha(src)==MASTER and bpy.data.texts[EARLIER_NOTE].as_string()==earlier,"actual prior root garden, meadow, old fine branch materials, old clocks and all unrelated scene exact")
 return {"schema":"anuxeve.rare-tree.ginkgo-pachycaulous-fan-seat-native-operation.v1","actual_r3_parent_master_sha256":MASTER,"actual_r3_stock_readback_sha256":READBACK,"protected_scene_sha256":protect,"earlier_root_garden_note_sha256":hashlib.sha256(earlier.encode()).hexdigest(),"native_key_positions":wire,"actual_fan_source":fanw,"native_actor_fields":leafw,"retained_original_fan_node_groups":backup,"actual_native_bark_local_fields":bark,"native_spur_scar_source_fields":expected,"actual_spur_material_graph_sha256":graph_digest(wood.data.materials[3].node_tree),"scope":"Exact original accepted true existing spur geometry and effective fan seat addresses, stable IDs and historical original_host retained, prior root garden and all unrelated assets intact. No native quality claim until independent reopen and macro beauty."}
