"""Additive living close meadow for the exact reopened grounded native master.

Reusable author operation only. A future separately guarded author must call
this function after validating the exact actual V4.1/V5.2 input and source
receipts, then independently reopen and verify its new output. No native launch
or master save occurs here on import or execution as a module.
"""
from __future__ import annotations
from math import sin,cos,exp
import hashlib,inspect
import numpy as np
from grounded_meadow_contact import AGES,exact_sites,local_triangles,contacts,arrays
from grounded_root_relief import source_arrays
import author_grounded_cambial as prior

GROUP="Grounded living meadow | rooted folds and quiet displacement"
OBJ="Creased grass and dry fine stems"
FLOW="meadow_blade_root";END="meadow_contact_end_age";NEAR="meadow_living_near"
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def dig(x):
 return hashlib.sha256(np.asarray(x).tobytes()).hexdigest()
def native_except_meadow(s,wood):
 # Derive exact canonical prior scene digest, excluding only the replaced
 # meadow actor and its new one node group. Unlike the previous bark revision,
 # protect every wood material node tree as well.
 src=inspect.getsource(prior.protected_scene)
 def rep(a,b):
  nonlocal src
  need(src.count(a)==1,"exact protected-scene implementation anchor");src=src.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_scene_meadow(s,wood):")
 rep(" excluded={m.name for m in wood.data.materials}"," excluded=set()")
 rep(" for o in sorted(s.objects,key=lambda q:q.name):"," for o in sorted(s.objects,key=lambda q:q.name):\n  if o.name==MEADOW_OBJ:continue")
 rep(" for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))"," for n in sorted(bpy.data.node_groups,key=lambda q:q.name):\n  if n.name!=MEADOW_GROUP:add(ngraph(n))")
 ns=dict(vars(prior),MEADOW_OBJ=OBJ,MEADOW_GROUP=GROUP)
 exec(compile(src,"exact_protected_scene_plus_wood.py","exec"),ns)
 return ns["protected_scene_meadow"](s,wood)
def old_blades(rows):
 v=[];faces=[];role=[]
 for j,l,x,y,a,h,d,s,_ in rows:
  z=.008*cos(.71*x+.48*y)-.008+.026*sin(.14*x)*sin(.12*y)-.016*(1-exp(-.22*(x*x+y*y)))
  dx,dy=cos(a),sin(a);gx,gy=-dy*s,dx*s;q=len(v)
  v.extend(((x+gx,y+gy,z),(x-gx,y-gy,z),(x-gx*.5+dx*d*.32,y-gy*.5+dy*d*.32,z+h*.62),(x+gx*.5+dx*d*.32,y+gy*.5+dy*d*.32,z+h*.62),(x+dx*d,y+dy*d,z+h)))
  faces.extend((q,q+1,q+2,q+3,q+2,q+4,q+3));role.extend((j%5,j%5))
 return np.asarray(v,dtype=np.float32),np.asarray(faces,dtype=np.int32),np.asarray(role,dtype=np.int32)
def field_fingerprints(m):
 result={}
 for name,label,channels in ((prior.P,"rest",3),(prior.D,"flow",3),(prior.A,"birth",1)):
  a=m.attributes[name];q=np.empty(len(a.data)*channels,dtype=np.float32);a.data.foreach_get("vector" if channels==3 else "value",q);result[label]={"bytes":q.nbytes,"sha256":dig(q)}
 return result
def apply_grounded_meadow(scene,spec,source_stage,cache,source_proof,source_proof_sha):
 import bpy
 from botanical_nodes import G,AGE
 k=spec["kind"];cfg=prior.CONF[k]
 before_receipt={"ginkgo":"22d1905496626235c58967fcb3e1582d29732ce4e187022d34f5871eba69f2b0","sweetgum":"179f29f741e117659e6870cca0391c50865b8a544d9a028fe1a4db0c24cc66ac"}[k]
 src=prior.Path(bpy.data.filepath).resolve();need(prior.sha(src)==before_receipt and src.name==cfg["new_name"] and scene.name==cfg["title"],"only exact actual grounded native predecessor")
 need(scene.get("Growth age") is not None and scene.get("Season clock") is not None and GROUP not in bpy.data.node_groups,"exact original animation clock and fresh meadow group")
 proof,meta,dense,off,flat,roles,hosts=prior.source_inputs(k,source_stage,cache,source_proof,source_proof_sha)
 wood=scene.objects[prior.TREE];keys=wood.data.shape_keys.key_blocks;need(len(keys)==len(AGES),"same actual grounded wood key bank")
 prior.verify_topology(wood.data,off,flat,roles)
 def key_stream():
  for i,(age,key) in enumerate(zip(AGES,keys)):
   q=prior.key_coords(key,cfg["nv"]);need(dig(q)==proof["keys"][i]["new_key_sha256"],"exact actual saved rooted key")
   yield age,q
 fields=field_fingerprints(wood.data)
 def same_fields():
  return field_fingerprints(wood.data)==fields and all(dig(q)==proof["keys"][i]["new_key_sha256"] for i,(_,q) in enumerate(key_stream()))
 frame=scene.frame_current;scene.frame_set(frame);bpy.context.view_layer.update();guard=native_except_meadow(scene,wood)
 old=scene.objects[OBJ];need(old.type=="MESH" and not old.modifiers and len(old.data.materials)==5,"only exact original meadow actor")
 rows=exact_sites(spec);v,f,mr=old_blades(rows)
 so,co,si,sm=prior.topology(old.data)
 need(np.array_equal(prior.coords(old.data),v) and np.array_equal(si,f) and np.array_equal(sm,mr) and np.array_equal(co,np.tile([4,3],len(rows))),"actual native original blade seats/faces/styles all source exact")
 root_ids,_,trunk,_=source_arrays(meta,dense,off,flat)
 tris=local_triangles(root_ids,trunk,off,flat);ends,witness=contacts(rows,tris,key_stream())
 V,F,C,smooth,origin,fade,far=arrays(spec,rows,ends)
 expected={"ginkgo":(11472,2058,47070,92346,47640,"badba7187e055685585758a6c43bb7ef9c29e81e4410fd7652be3967e11a3341"),"sweetgum":(11496,2029,47335,91973,47340,"b9358f60f4f944d54ec3a444765acb97b7b15ffee62418c718db245b8440a9f3")}[k]
 need((len(rows),witness["near_blades"],len(far),len(V),len(F),dig(np.asarray(far,dtype="<f8")))==expected,"exact independently witnessed rest mesh counts and far geometry")
 if k=="ginkgo":need(witness["sampled_origin_contact_count"]==120 and dig(ends.astype("<f8"))=="b66523b7ee16cb16f39f36c7d14d2649ab228bbacdd6530b9ce5cc8d35536590","same actual grounded Ginkgo contact bank")
 # Only the one designated grass actor receives a new mesh. Same native old
 # materials, terrain, world, tree, clocks and camera; earlier master untouched.
 mats=list(old.data.materials);new=bpy.data.meshes.new("Grounded living meadow | close curved blades");new.from_pydata(V,[],F);new.update()
 for m in mats:new.materials.append(m)
 new.polygons.foreach_set("material_index",np.asarray(C,dtype=np.int32));new.polygons.foreach_set("use_smooth",np.asarray(smooth,dtype=np.bool_))
 near_flag=np.asarray([float(x) for row in rows for x in [row[-1]]*(22 if row[-1] else 5)],dtype=np.float32)
 need(len(near_flag)==len(V),"exact per-vertex proximity selection")
 for name,kind,vals,prop in ((FLOW,"FLOAT_VECTOR",origin,"vector"),(END,"FLOAT",fade,"value"),(NEAR,"FLOAT",near_flag,"value")):
  at=new.attributes.new(name=name,type=kind,domain="POINT");at.data.foreach_set(prop,np.asarray(vals,dtype=np.float32).reshape(-1))
 old.data=new
 g=G(GROUP,True);age=g.a.outputs[AGE];last=g.attr(END,"FLOAT");root=g.attr(FLOW,"FLOAT_VECTOR");delta=g.V("SUBTRACT",g.pos(),root)
 # Withdrawal finishes before first sampled root contact, as fixed ground
 # foliage gradually loses its lit area; no grass flicker or root floating.
 scale=g.invert(g.smooth(age,g.minus(last,.07),last))
 px,py,pz=g.split(root);h=g.M("MAXIMUM",0.,g.split(delta)[2]);bend=g.times(g.times(.15,h),g.unit(g.divide(h,.08)))
 theta=g.plus(g.times(g.tm(),2.57),g.plus(g.times(px,1.8),g.times(py,1.27)))
 wave=g.c(g.times(g.times(bend,scale),g.sin(theta)),g.times(g.times(g.times(bend,.51),scale),g.sin(g.plus(theta,.94))),0.)
 q=g.node("GeometryNodeSetPosition","Native near blades remain rooted at their original ground seats")
 g.set(q.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(q.inputs["Selection"],g.M("GREATER_THAN",g.attr(NEAR,"FLOAT"),.5))
 g.set(q.inputs["Position"],g.V("ADD",g.V("ADD",root,g.V("SCALE",delta,scale)),wave));g.finish(old,scene,q.outputs["Geometry"])
 scene.frame_set(frame);bpy.context.view_layer.update()
 need(native_except_meadow(scene,wood)==guard and same_fields() and prior.sha(src)==before_receipt,"unchanged original tree, bark, organs, cameras, clocks, soil, world and input bytes")
 return {"schema":"anuxeve.rare-tree.grounded-living-meadow-native-operation.v1","species":k,"previous_native_sha256":before_receipt,"protected_scene_except_meadow_sha256":guard,"actual_contact":witness,"meter_scale_far_rest_exact":expected[2],"far_rest_f64_sha256":expected[-1],"native_mesh_vertices":len(V),"native_mesh_faces":len(F),"contact_end_sha256":dig(ends.astype("<f8")),"scope":"Actual change restricted to one existing native grass actor. Near six/seven-station smooth folded blades with age-bound root contact; far exact rest geometry and not selected by the wind graph. Original tree and planted soil unchanged. Future actual independent reopen and comparable optics remain mandatory."}
