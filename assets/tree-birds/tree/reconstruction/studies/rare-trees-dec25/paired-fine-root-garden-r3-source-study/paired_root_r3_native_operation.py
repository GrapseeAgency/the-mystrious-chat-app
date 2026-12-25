"""Additive bounded native r3 root/bark/loam/curved tuft operation, no launcher.

Consumes only exact independently source-gated proposed root key and true
meadow-contact proofs against the exact actual prior r2 editable. It does not
claim art approval; independent saved-native stock reopen and matched proof
are mandatory. Prior master, all former stages and original cameras remain.
"""
from __future__ import annotations
import hashlib,inspect,json
from pathlib import Path
import numpy as np
import author_grounded_cambial as prior
from grounded_root_relief import source_arrays
from asymmetric_bark_fields import local_fields
from paired_fine_root_taper_r3 import reshape,digest
from paired_broken_fissure_bark_r3 import build_bark
from grounded_tuft_field_r3 import exact_sites,tufts,final_mesh
from grounded_meadow_native_operation import old_blades
from paired_root_r3_local_loam import apply_near_loam
ROOT_NOTE="02 | Asymmetric rooted shoulders and bark"
OBJ="Creased grass and dry fine stems"
SOIL="Layered dry soil and broken meadow haze"
GROUP="Rooted fine meadow | curved true blade tufts"
FLOW="meadow_blade_root";END="meadow_contact_end_age";NEAR="meadow_living_near"
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
PINS={
 "ginkgo":{"name":"Autumn-Gold-Ginkgo-Asymmetric-Grounded-Crown-v5.2r2.blend","master":"52144e8ce9ed117a9af3d5933e66634064a26b3fc2fc84b3cd42dbbf993965f9","readback":"9ff8ad1b1051bdc69723548236edfb83480a8d9d5eaca4d529c1c3d8ca6dc842","reopen_guard":"9985261242ce2c75c19147052c49acaa88e0b3cdaa7e5f91f6138f5b1a9d908e","new":"Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3.blend","edition":"native-v5.2r3-garden","title":"Autumn Gold Ginkgo | Fine Root Garden V5.2r3","old_proof":"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109"},
 "sweetgum":{"name":"American-Sweetgum-Asymmetric-Grounded-Crown-v4.1r2.blend","master":"138769f31816ac302cf11a188a713d5459dd159b7524ad92fbef7e046af8cf01","readback":"8c791f14b3be0df81edb5071c06dcb347a0417aba35ed21e97db8c1c92cdd6d0","reopen_guard":"32a9aa05a4c8eb9069936ab8742b5c3c3689668193aecbd6de58c3ef952e0f46","new":"American-Sweetgum-Fine-Root-Garden-v4.1r3.blend","edition":"native-v4.1r3-garden","title":"American Sweetgum | Fine Root Garden V4.1r3","old_proof":"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca"}}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def get_attr(m,n,t):
 a=m.attributes[n];need(a.domain=="POINT" and a.data_type==t,"actual exact native point attribute")
 out=np.empty(len(a.data)*(3 if t=="FLOAT_VECTOR" else 1),dtype=np.float32)
 a.data.foreach_get("vector" if t=="FLOAT_VECTOR" else "value",out)
 return out.reshape(-1,3) if t=="FLOAT_VECTOR" else out
def bits(x):
 q=np.ascontiguousarray(x,dtype=np.float32);return {"bytes":q.nbytes,"sha256":digest(q)}
def protected_scene(scene,wood):
 # Exact same original scene guard, including original other twig/short
 # shoot material graphs. Exclude only new grass actor and node group, soil
 # shader and trunk/permanent scaffold materials explicitly being revised.
 s=inspect.getsource(prior.protected_scene)
 def rep(a,b):
  nonlocal s
  need(s.count(a)==1,"original protected scene definition anchor");s=s.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_root_garden(s,wood):")
 rep(" excluded={m.name for m in wood.data.materials}"," excluded={TARGET_SOIL,wood.data.materials[0].name,wood.data.materials[1].name}")
 rep(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name==GRASS:continue")
 rep(" for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))"," for n in sorted(bpy.data.node_groups,key=lambda q:q.name):\n  if n.name!=GRASS_NODE:add(ngraph(n))")
 ns=dict(vars(prior),TARGET_SOIL=SOIL,GRASS=OBJ,GRASS_NODE=GROUP)
 exec(compile(s,"exact_prior_scene_minus_targeted_terrain_inputs.py","exec"),ns)
 return ns["protected_root_garden"](scene,wood)
def bark_fields(wood):
 return {label:bits(get_attr(wood.data,n,t)) for label,n,t in (("rest",prior.P,"FLOAT_VECTOR"),("flow",prior.D,"FLOAT_VECTOR"),("birth",prior.A,"FLOAT"))}
def graph_digest(nt):
 special=[]
 for n in sorted(nt.nodes,key=lambda q:q.name):
  x={"name":n.name}
  for label in ("operation","noise_dimensions","blend_type","interpolation_type","attribute_type","attribute_name","data_type"):
   if hasattr(n,label):x[label]=getattr(n,label)
  if n.bl_idname=="ShaderNodeValToRGB":x["ramp"]=[[e.position,list(e.color)] for e in n.color_ramp.elements];x["ramp_interpolation"]=n.color_ramp.interpolation
  special.append(x)
 return hashlib.sha256(json.dumps({"wires":prior.ngraph(nt),"named_native_operations":special},sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def actual_bark_graphs(wood):
 return {str(i):graph_digest(m.node_tree) for i,m in enumerate(wood.data.materials)}
def meadow_witness(o):
 mesh=o.data;start,count,flat,role=prior.topology(mesh);sm=np.empty(len(mesh.polygons),dtype=np.bool_);mesh.polygons.foreach_get("use_smooth",sm)
 return {"vertices":len(mesh.vertices),"faces":len(mesh.polygons),"vertices_sha256":digest(prior.coords(mesh)),"faces_flat_sha256":digest(flat),"face_sizes_sha256":digest(count),"roles_sha256":digest(role),"smooth_sha256":digest(sm),"origin_sha256":digest(get_attr(mesh,FLOW,"FLOAT_VECTOR")),"fade_sha256":digest(get_attr(mesh,END,"FLOAT")),"near_sha256":digest(get_attr(mesh,NEAR,"FLOAT")),"actual_node_graph_sha256":graph_digest(o.modifiers[0].node_group),"actual_clock_drivers_sha256":hashlib.sha256(json.dumps(prior.anim(o),sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()}
def meadow_apply(scene,spec,proof):
 import bpy
 from botanical_nodes import G,AGE
 old=scene.objects[OBJ];need(old.type=="MESH" and not old.modifiers and len(old.data.materials)==5,"only actual exact original old blade actor")
 before=old.data;old_rows=exact_sites(spec);v,f,r=old_blades(old_rows);starts,count,flat,role=prior.topology(before)
 need(np.array_equal(prior.coords(before),v) and np.array_equal(flat,f) and np.array_equal(role,r) and np.array_equal(count,np.tile([4,3],len(old_rows))),"actual original native blade sites, shapes and material order match source")
 rows,tuft=tufts(spec,old_rows);need(tuft==proof["tuft_source"],"exact independent new near basal blades beside original tuft IDs")
 lookup={(q[0],q[1]):i for i,q in enumerate(rows)};ends=np.full(len(rows),2.,dtype=np.float64);visited=set()
 for j,l,age in proof["exact_contact_end_records"]:
  pair=(j,l);need(pair in lookup and pair not in visited and rows[lookup[pair]][-1] and 0<=age<=1.,"only exact unique real near rooted blade contact records");visited.add(pair);ends[lookup[pair]]=age
 need(digest(ends)==proof["actual_root_contact"]["source_contact_ends_sha256"],"exact independently source-pinned actual curved and wind-envelope contact ages")
 V,F,C,smooth,origin,fade,far=final_mesh(spec,rows,ends);p=proof["mesh_witness"]
 need(len(far)==p["exact_old_far_vertices"] and digest(np.asarray(far,dtype="<f8"))==p["exact_old_far_vertices_sha256"],"original exact distant blades retained, no horizon replacement")
 mesh=bpy.data.meshes.new("Fine rooted meadow | curved existing tufts and basal blades");mesh.from_pydata(V,[],F);mesh.update()
 for m in before.materials:mesh.materials.append(m)
 mesh.polygons.foreach_set("material_index",np.asarray(C,dtype=np.int32));mesh.polygons.foreach_set("use_smooth",np.asarray(smooth,dtype=np.bool_))
 near=np.asarray([float(v[-1]) for v in rows for _ in range(22 if v[-1] else 5)],dtype=np.float32)
 need(len(near)==len(V),"all true near and unchanged far blade field sizes")
 for name,t,values,prop in ((FLOW,"FLOAT_VECTOR",origin,"vector"),(END,"FLOAT",fade,"value"),(NEAR,"FLOAT",near,"value")):
  a=mesh.attributes.new(name=name,type=t,domain="POINT");a.data.foreach_set(prop,np.asarray(values,dtype=np.float32).reshape(-1))
 # The original earlier mesh datablock is retained even within the new
 # scene. Old native master remains completely unchanged on disk.
 retained={"name":before.name,"vertices_sha256":digest(prior.coords(before)),"faces_flat_sha256":digest(flat),"face_sizes_sha256":digest(count),"roles_sha256":digest(role)}
 before.use_fake_user=True;old.data=mesh
 g=G(GROUP,True);age=g.a.outputs[AGE];last=g.attr(END,"FLOAT");root=g.attr(FLOW,"FLOAT_VECTOR");delta=g.V("SUBTRACT",g.pos(),root)
 scale=g.invert(g.smooth(age,g.minus(last,.07),last))
 px,py,pz=g.split(root);h=g.M("MAXIMUM",0.,g.split(delta)[2]);bend=g.times(g.times(.15,h),g.unit(g.divide(h,.08)))
 theta=g.plus(g.times(g.tm(),2.57),g.plus(g.times(px,1.8),g.times(py,1.27)))
 wave=g.c(g.times(g.times(bend,scale),g.sin(theta)),g.times(g.times(g.times(bend,.51),scale),g.sin(g.plus(theta,.94))),0.)
 q=g.node("GeometryNodeSetPosition","Curved near grass remains firmly rooted; actual contact withdraws before root occupies ground")
 g.set(q.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(q.inputs["Selection"],g.M("GREATER_THAN",g.attr(NEAR,"FLOAT"),.5))
 g.set(q.inputs["Position"],g.V("ADD",g.V("ADD",root,g.V("SCALE",delta,scale)),wave));g.finish(old,scene,q.outputs["Geometry"])
 witness=meadow_witness(old)
 need(all(witness[q]==p[q] for q in witness if q in p),"exact actual native curved blade geometry, source IDs and contact data")
 witness["retained_original_meadow_mesh"]=retained
 return witness
def apply(scene,spec,old_stage,cache,old_source_proof,root_proof,meadow_proof,readback,guard):
 import bpy
 k=spec["kind"];p=PINS[k];src=Path(bpy.data.filepath).resolve();need(src.name==p["name"] and prior.sha(src)==p["master"],"only exact independently stock-reopened r2 predecessor")
 need(prior.sha(readback)==p["readback"] and prior.sha(guard)==p["reopen_guard"],"exact actual r2 receipts")
 r=json.loads(Path(readback).read_bytes());g=json.loads(Path(guard).read_bytes())
 need(r["source_unchanged"] is True and r["master_sha256"]==p["master"] and g["mode"]=="reopen" and g["result"]=="success" and g["outputs"][Path(readback).name]["sha256"]==p["readback"],"actual prior r2 receipt chain")
 rp=root_proof;mp=meadow_proof;need(rp["species"]==mp["species"]==k and not rp["failures"] and len(rp["all_saved_and_midpoint_witnesses"])==39 and rp["exact_original_exhaustive_gate_equivalent_adult"] and mp["original_actual_r2_master_sha256"]==p["master"],"exact full sampled source geometry and actual true ground contact proof")
 old,meta,dense,off,flat,roles,hosts=prior.source_inputs(k,old_stage,cache,old_source_proof,p["old_proof"]);roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 wood=scene.objects[prior.TREE];keys=wood.data.shape_keys.key_blocks;nv=len(wood.data.vertices);need(len(keys)==20,"original complete native age key bank");prior.verify_topology(wood.data,off,flat,roles)
 initial=scene.frame_current;scene.frame_set(initial);bpy.context.view_layer.update();need(prior.protected_scene(scene,wood)==r["protected_scene_sha256"],"exact original protected r2 scene")
 before=protected_scene(scene,wood);root_note=bpy.data.texts[ROOT_NOTE].as_string();ground_note=bpy.data.texts[prior.NEW_NOTE].as_string()
 old_bark=bark_fields(wood);old_graphs=actual_bark_graphs(wood);need(old_bark==r["bark_fields"],"actual saved previous native exact bark fields")
 raw=[get_attr(wood.data,n,t) for n,t in ((prior.P,"FLOAT_VECTOR"),(prior.D,"FLOAT_VECTOR"),(prior.A,"FLOAT"))]
 checked={float(q["age"]):q for q in rp["all_saved_and_midpoint_witnesses"] if q["label"]=="saved_key"};meadow_keys={float(v):h for v,h in mp["actual_root_r3_key_hashes"].items()};need(len(checked)==len(meadow_keys)==20,"all actual source key proofs distinct")
 witness=[]
 for i,age in enumerate(AGES):
  q=prior.key_coords(keys[i],nv);need(digest(q)==checked[age]["old_sha"]==r["native_key_positions"][i]["sha256"],"actual original r2 native key")
  new,_=reshape(q,roots,k,age);d=np.flatnonzero(np.any(q!=new,axis=1))
  need(digest(new)==checked[age]["new_sha"]==meadow_keys[age] and len(d)==checked[age]["changed_vertices"] and np.all(np.isin(d,rids)) and not np.any(np.isin(d,hosts)) and np.array_equal(q[trunk[trunk>=0]],new[trunk[trunk>=0]]),"exact independently gated source root shape and all original trunk/organ coordinates")
  if i==19:old_adult=q;new_adult=new
  if len(d):keys[i].data.foreach_set("co",new.reshape(-1))
  need(digest(prior.key_coords(keys[i],nv))==checked[age]["new_sha"],"assigned actual native root key")
  witness.append({"key":keys[i].name,"sha256":checked[age]["new_sha"],"changed_vertices":len(d)})
 new_fields,local=local_fields(meta,dense,old_adult,new_adult,*raw)
 build_bark(wood.data,scene,k,new_fields)
 after_graphs=actual_bark_graphs(wood);need(all(after_graphs[i]==old_graphs[i] for i in after_graphs if i not in {"0","1"}) and any(after_graphs[i]!=old_graphs[i] for i in ("0","1")),"only full root/permanent wood material graphs receive new fissures; fine tissue exact")
 grass=meadow_apply(scene,spec,mp)
 loam=apply_near_loam(scene,k,p["master"])
 scene.frame_set(initial);bpy.context.view_layer.update()
 need(protected_scene(scene,wood)==before and bpy.data.texts[ROOT_NOTE].as_string()==root_note and bpy.data.texts[prior.NEW_NOTE].as_string()==ground_note and prior.sha(src)==p["master"],"all exact previous source outside designated roots, bark and ground/grass preserved")
 return {"schema":"anuxeve.rare-tree.fine-root-garden-native-operation.v1","species":k,"original_r2_master_sha256":p["master"],"original_r2_readback_sha256":p["readback"],"protected_scene_sha256":before,"older_root_note_sha256":hashlib.sha256(root_note.encode()).hexdigest(),"actual_native_keys":witness,"old_bark_fields":old_bark,"new_bark_fields":bark_fields(wood),"local_bark_witness":local,"original_bark_graphs":old_graphs,"actual_bark_graphs":after_graphs,"actual_meadow":grass,"actual_loam":loam,"scope":"Actual native new root/collar taper, genuine finer bark/loam and paired rooted curved meadow. Original other source, camera, clock, tree body and organ hosts exact. Independent stock reopen and matched optics required."}
