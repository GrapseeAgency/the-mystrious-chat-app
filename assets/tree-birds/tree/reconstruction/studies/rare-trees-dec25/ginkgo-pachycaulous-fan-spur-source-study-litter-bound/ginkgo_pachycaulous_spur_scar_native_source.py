"""Actual existing Ginkgo short shoot buds/scars, source-only field and native shader.

Only the verified physically accepted original order-5 spur bodies receive
this subtle annual scar field. Existing trunk, root, long shoot and all held
thin-necked tissue shading are unchanged. The living original bark source
remains, with one physically shallow bump and muted incomplete scar color.
No painted external texture, fake geometric collar, or native launch.
"""
from __future__ import annotations
import numpy as np
from grounded_bark import srgb,P,A
FLAG="ginkgo_spur_scar_flag"
DIST="ginkgo_spur_scar_distance_m"
PHASE="ginkgo_spur_scar_phase"
def need(q,m):
 if not bool(q):raise RuntimeError(m)
def source_fields(meta,layout,accepted,adult):
 nv=len(adult);flag=np.zeros(nv,dtype=np.float32);dist=np.zeros(nv,dtype=np.float32);phase=np.zeros(nv,dtype=np.float32)
 for i in np.flatnonzero(accepted):
  axis=int(layout["axis_ids"][i]);ids=layout["ring_ids"][i];q=adult[ids].astype(np.float64);cent=q.mean(axis=1)
  d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))];need(d[-1]>.015,"real existing short-shoot physical woody length")
  flag[ids]=1.;dist[ids]=d[:,None];phase[ids]=float(meta["axes"][axis]["phase"])
 return flag,dist,phase
def build_native(wood,scene,fields):
 import bpy
 mesh=wood.data
 for n,v in zip((FLAG,DIST,PHASE),fields):
  need(n not in mesh.attributes and len(v)==len(mesh.vertices),"fresh exact source spur-attribute domain")
  a=mesh.attributes.new(name=n,type="FLOAT",domain="POINT");a.data.foreach_set("value",np.ascontiguousarray(v,dtype=np.float32))
 need(len(mesh.materials)==4 and mesh.materials[3].name.startswith("Historical wood 3 |"),"existing Ginkgo actual true spur material only")
 mat=mesh.materials[3];nt=mat.node_tree;prefix="Ginkgo real short-shoot | "
 need(not any(q.label.startswith(prefix) for q in nt.nodes),"fresh additive actual scar source")
 ps=[q for q in nt.nodes if q.bl_idname=="ShaderNodeBsdfPrincipled"];bs=[q for q in nt.nodes if q.bl_idname=="ShaderNodeBump"]
 age=[q for q in nt.nodes if q.bl_idname=="ShaderNodeValue" and q.label=="Persistent structural growth age, not seasons"]
 need(len(ps)==len(bs)==len(age)==1,"exact earlier single bark shader, age and one bump")
 p,b=ps[0],bs[0];need(len(p.inputs["Base Color"].links)==len(b.inputs["Height"].links)==1 and p.inputs["Normal"].links[0].from_node==b,"existing actual root-compatible single normal graph")
 oldcol=p.inputs["Base Color"].links[0].from_socket;oldh=b.inputs["Height"].links[0].from_socket
 params=(float(b.inputs["Distance"].default_value),float(b.inputs["Strength"].default_value),len(b.inputs["Strength"].links))
 def node(t,label):
  n=nt.nodes.new(t);n.label=prefix+label;n.location=(340+(len(nt.nodes)//6)*170,-180-(len(nt.nodes)%6)*140);return n
 def bind(q,v):
  if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,q)
  else:q.default_value=v
 def M(op,a,b=None):
  n=node("ShaderNodeMath",op);n.operation=op;bind(n.inputs[0],a)
  if b is not None:bind(n.inputs[1],b)
  return n.outputs[0]
 def at(name,socket):
  n=node("ShaderNodeAttribute",name);n.attribute_name=name;n.attribute_type="GEOMETRY";return n.outputs[socket]
 def smooth(x,a,b,label):
  n=node("ShaderNodeMapRange",label);n.clamp=True;n.interpolation_type="SMOOTHERSTEP";bind(n.inputs["Value"],x);n.inputs["From Min"].default_value=a;n.inputs["From Max"].default_value=b;return n.outputs["Result"]
 rest=at(P,"Vector");flag=at(FLAG,"Fac");dist=at(DIST,"Fac");phase=at(PHASE,"Fac");born=at(A,"Fac")
 mature=smooth(M("SUBTRACT",age[0].outputs[0],born),.06,.215,"Actual locally older short-shoot tissue")
 noise=node("ShaderNodeTexNoise","Mild irregular scar break and physical spacing");noise.noise_dimensions="3D";bind(noise.inputs["Vector"],rest);noise.inputs["Scale"].default_value=115.;noise.inputs["Detail"].default_value=2.2;noise.inputs["Roughness"].default_value=.62
 # Primary measured annual short-shoot extension ~1-2 mm. Physical axial
 # sine crossings spaced pi/frequency, muted and irregular on the real
 # retained woody ring; this is not a universal decorative zebra pattern.
 freq=M("ADD",1900.,M("MULTIPLY",260.,M("SINE",phase)))
 wave=M("ADD",M("ADD",M("MULTIPLY",dist,freq),phase),M("MULTIPLY",M("SUBTRACT",noise.outputs["Fac"],.5),.62))
 narrow=M("SUBTRACT",1.,smooth(M("ABSOLUTE",M("SINE",wave)),.055,.25,"Fine interrupted actual scar edge"))
 broken=M("MULTIPLY",narrow,smooth(noise.outputs["Fac"],.29,.65,"Natural incomplete annual leaf-scar bands"))
 weight=M("MULTIPLY",M("MULTIPLY",flag,mature),broken)
 color=node("ShaderNodeMixRGB","Restrained dark gray-tan leaf scars");color.blend_type="MIX";bind(color.inputs[0],M("MULTIPLY",weight,.28));bind(color.inputs[1],oldcol);bind(color.inputs[2],srgb((75,67,58)))
 height=M("SUBTRACT",oldh,M("MULTIPLY",weight,.16))
 nt.links.remove(p.inputs["Base Color"].links[0]);nt.links.remove(b.inputs["Height"].links[0]);bind(p.inputs["Base Color"],color.outputs["Color"]);bind(b.inputs["Height"],height)
 need(sum(n.bl_idname=="ShaderNodeBump" for n in nt.nodes)==1 and params==(float(b.inputs["Distance"].default_value),float(b.inputs["Strength"].default_value),len(b.inputs["Strength"].links)),"retain single original shallow physical bump and age strength")
