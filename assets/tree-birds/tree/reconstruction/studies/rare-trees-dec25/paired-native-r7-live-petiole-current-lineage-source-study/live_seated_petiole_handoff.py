"""Additive actual original living supported petiole orientations only.
The original native rest_angles field, actual origin and former flight
motion are retained. New physically corrected attached pose is used,
with a continuous shortest-angle return to the original flight rotation
during the first 64% of real fall, exact original flight/end rotation
thereafter. Preserves original leaf donor geometry and all size/age clocks.
Native source functions, no native launch.
"""
import math,hashlib,inspect
import numpy as np
ATTR="living_physically_seated_rest_angles"
PREFIX="Living original petiole | "
HANDOFF=.64
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def protected(scene,wood,base,names):
 # Normalize only actual target modifier group reference; old original
 # source graph remains in bpy.data.node_groups and all original rest and
 # nonwood actor point attributes remain protected. New sibling graph is
 # separately hashed and independently checked.
 t=inspect.getsource(base.protected_scene)
 def rep(a,b):
  nonlocal t
  need(t.count(a)==1,"exact old native protected scene source anchor");t=t.replace(a,b)
 rep("def protected_scene(s,wood):","def protected_living_petiole(s,wood):")
 rep(" excluded={m.name for m in wood.data.materials}"," excluded=set()")
 rep('stable_val(m.node_group) if m.type=="NODES" else None','(("original-target-organ-group",ORIGINAL[o.name]) if o.name in ORIGINAL else stable_val(m.node_group)) if m.type=="NODES" else None')
 rep(' for n in sorted(bpy.data.node_groups,key=lambda q:q.name):add(ngraph(n))',' for n in sorted(bpy.data.node_groups,key=lambda q:q.name):\n  if n.name not in ADDED:add(ngraph(n))')
 env=dict(vars(base),ORIGINAL={n:"Live seat, season and wind | "+n for n in names},ADDED={PREFIX+n for n in names});exec(compile(t,"exact_actual_current_native_full_scene_except_new_paired_petiole_group.py","exec"),env);return env["protected_living_petiole"](scene,wood)
def install(o,scene,actual_new,spec,base):
 import bpy
 m=o.data;need(ATTR not in m.attributes and actual_new.shape==(len(m.vertices),3)and len(o.modifiers)==1 and o.modifiers[0].type=="NODES","actual same native original point actor and fresh additive living pose")
 mod=o.modifiers[0];old=mod.node_group;need(old.name=="Live seat, season and wind | "+o.name and PREFIX+o.name not in bpy.data.node_groups,"actual exact prior living source group")
 old.use_fake_user=True;nt=old.copy();nt.name=PREFIX+o.name;need(nt.name==PREFIX+o.name,"exact new native source group identity")
 # Copying the exact old source node tree retains its interface identifiers.
 # Preserve old modifier driver addressing, original actual graph and data.
 old_interface=[(q.identifier,q.name,q.in_out,q.socket_type)for q in old.interface.items_tree if q.item_type=="SOCKET"];new_interface=[(q.identifier,q.name,q.in_out,q.socket_type)for q in nt.interface.items_tree if q.item_type=="SOCKET"];need(old_interface==new_interface,"same actual original native age/season interface")
 old_graph=base.ngraph(old);old_drivers=base.anim(o);mod.node_group=nt;need(base.anim(o)==old_drivers,"actual same native actor original age/season driver addresses")
 a=m.attributes.new(name=ATTR,type="FLOAT_VECTOR",domain="POINT");a.data.foreach_set("vector",actual_new.reshape(-1))
 def out(n,name,typ):
  q=[q for q in n.outputs if q.name==name and q.type==typ and q.enabled and not getattr(q,"is_unavailable",False)];need(len(q)==1,"actual unique native typed vector/phase socket");return q[0]
 oldattr=next(n for n in nt.nodes if n.bl_idname=="GeometryNodeInputNamedAttribute"and n.inputs["Name"].default_value=="rest_angles");oldv=out(oldattr,"Attribute","VECTOR")
 links=list(oldv.links);need(len(links)==1 and links[0].to_node.bl_idname=="ShaderNodeSeparateXYZ","actual exact original rest-angle Euler source link")
 dest=links[0].to_socket
 phase=next(n for n in nt.nodes if n.bl_idname=="GeometryNodeInputNamedAttribute"and n.inputs["Name"].default_value=="leaf_phase");ph=out(phase,"Attribute","VALUE");gin=next(n for n in nt.nodes if n.bl_idname=="NodeGroupInput");yr=gin.outputs["Season clock"]
 serial=0
 def node(typ,label):
  nonlocal serial
  q=nt.nodes.new(typ);q.label=label;q.location=(-1800+(serial//7)*190,-1200-(serial%7)*170);serial+=1;return q
 def bind(s,v):
  if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,s)
  else:s.default_value=v
 def M(op,*vals):
  q=node("ShaderNodeMath","Actual original release and living petiole smooth return");q.operation=op
  for s,v in zip(q.inputs,vals):bind(s,v)
  return q.outputs[0]
 def split(v):
  q=node("ShaderNodeSeparateXYZ","Exact original or physically seated leaf Euler components");bind(q.inputs["Vector"],v);return tuple(q.outputs)
 def combine(v):
  q=node("ShaderNodeCombineXYZ","Continuous original flight rotation handoff")
  for s,k in zip(q.inputs,v):bind(s,k)
  return q.outputs["Vector"]
 p=M("FRACT",yr);drop=M("ADD",spec["fall_base"],M("MULTIPLY",ph,spec["fall_spread"]));dt=M("ADD",spec["fall_time"]*.76,M("MULTIPLY",ph,spec["fall_time"]*.24))
 ff=M("MINIMUM",1.,M("MAXIMUM",0.,M("DIVIDE",M("SUBTRACT",p,drop),dt)))
 t=M("MINIMUM",1.,M("MAXIMUM",0.,M("DIVIDE",ff,HANDOFF)));blend=M("MULTIPLY",M("MULTIPLY",t,t),M("SUBTRACT",3.,M("MULTIPLY",2.,t)))
 n=node("GeometryNodeInputNamedAttribute","New exact original physically supported petiole orientation");n.data_type="FLOAT_VECTOR";n.inputs["Name"].default_value=ATTR;newv=out(n,"Attribute","VECTOR")
 new_ang=split(newv);old_ang=split(oldv);joined=[]
 for x,y in zip(new_ang,old_ang):
  d=M("SUBTRACT",y,x);delta=M("ARCTAN2",M("SINE",d),M("COSINE",d));joined.append(M("ADD",x,M("MULTIPLY",blend,delta)))
 mix=combine(joined)
 def switch(flag,no,yes,label):
  s=node("GeometryNodeSwitch",label);s.input_type="VECTOR"
  def active_socket(seq,name,ty):
   matches=[q for q in seq if q.name==name and q.type==ty and q.enabled and not getattr(q,"is_unavailable",False)];need(len(matches)==1,"actual active native vector switch socket");return matches[0]
  bind(active_socket(s.inputs,"Switch","BOOLEAN"),flag);bind(active_socket(s.inputs,"False","VECTOR"),no);bind(active_socket(s.inputs,"True","VECTOR"),yes);return active_socket(s.outputs,"Output","VECTOR")
 # At the endpoints choose the exact original/new f32 source vector,
 # not an Euler representation differing by a full turn.
 returned=switch(M("GREATER_THAN",ff,HANDOFF),mix,oldv,"Actual exact old flight rotation after continuous return")
 selected=switch(M("LESS_THAN",ff,1e-8),returned,newv,"Exact corrected living attached original petiole")
 nt.links.remove(links[0]);bind(dest,selected)
 need(base.ngraph(old)==old_graph and base.anim(o)==old_drivers and mod.node_group==nt,"actual archived original graph, all original actor drivers, original data and original endpoint retained")
 return {"original_group":old.name,"original_graph":old_graph,"new_group":nt.name,"new_graph":base.ngraph(nt),"original_actor_drivers":old_drivers,"handoff_fall_fraction":HANDOFF}
