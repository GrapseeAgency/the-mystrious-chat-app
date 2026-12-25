"""Natural warmer multi-scale fissure bark after actual plaster-like V5.2 crop.

Real source field directions, geometry, relative tissue age, original
material roles and continuous cambial surface remain. Ginkgo shallow ridges;
Sweetgum distinct stronger grey-brown grooves and existing true cork relief.
One combined broad/fine anisotropic bump, millimetric height, not raised slabs,
with actual age-dependent pigment. No bpy work on import.
"""
from __future__ import annotations
import numpy as np
from grounded_bark import need,P,D,A,srgb
BARK_PALETTES={
 "ginkgo":[
  {"young":(139,132,119),"tones":((101,89,77),(132,117,100),(167,151,130)),"fiss":(77,68,61),"cross":38.,"along":5.7,"fine_cross":114.,"fine_along":16.,"relief":.0065,"strength":.56,"shade":.43,"age":(.065,.54),"rough":(.69,.87)},
  {"young":(139,126,106),"tones":((103,89,73),(132,115,95),(163,143,121)),"fiss":(80,69,57),"cross":45.,"along":7.4,"fine_cross":125.,"fine_along":20.,"relief":.0041,"strength":.49,"shade":.38,"age":(.055,.40),"rough":(.67,.84)},
  {"young":(144,132,110),"tones":((111,98,82),(134,119,98),(159,140,116)),"fiss":(94,80,67),"cross":56.,"along":11.,"fine_cross":150.,"fine_along":26.,"relief":.0018,"strength":.33,"shade":.24,"age":(.055,.37),"rough":(.65,.79)},
  {"young":(113,101,87),"tones":((89,76,64),(116,101,86),(141,124,107)),"fiss":(71,60,51),"cross":64.,"along":13.,"fine_cross":175.,"fine_along":34.,"relief":.0021,"strength":.38,"shade":.29,"age":(.035,.24),"rough":(.71,.86)}],
 "sweetgum":[
  {"young":(145,124,100),"tones":((101,82,66),(135,113,91),(169,145,121)),"fiss":(77,62,51),"cross":43.,"along":6.2,"fine_cross":121.,"fine_along":17.,"relief":.0080,"strength":.60,"shade":.49,"age":(.065,.55),"rough":(.70,.90)},
  {"young":(147,121,98),"tones":((105,83,65),(140,115,91),(168,143,119)),"fiss":(80,62,50),"cross":49.,"along":8.3,"fine_cross":139.,"fine_along":22.,"relief":.0051,"strength":.53,"shade":.42,"age":(.055,.43),"rough":(.68,.87)},
  {"young":(151,128,102),"tones":((115,93,74),(143,120,94),(168,141,116)),"fiss":(98,77,61),"cross":62.,"along":12.,"fine_cross":161.,"fine_along":29.,"relief":.0021,"strength":.35,"shade":.27,"age":(.05,.32),"rough":(.64,.80)}]}
def build_bark(mesh,scene,kind,arrays):
 # Blender imports only during the separately coordinated native author.
 import bpy
 rest,flow,birth=arrays;need(len(mesh.vertices)==len(rest),"original exact wood surface")
 for name,k,v in ((P,"FLOAT_VECTOR",rest),(D,"FLOAT_VECTOR",flow),(A,"FLOAT",birth)):
  need(name in mesh.attributes,"exact existing prior anatomical bark field")
  attr=mesh.attributes[name];need(attr.domain=="POINT" and attr.data_type==k,"existing field type retained")
  attr.data.foreach_set("vector" if k=="FLOAT_VECTOR" else "value",np.asarray(v,dtype=np.float32).reshape(-1))
 specs=BARK_PALETTES[kind];need(len(mesh.materials)==len(specs),"existing exact woody roles")
 for role,mat in enumerate(mesh.materials):
  need(mat is not None and mat.name.startswith(f"Historical wood {role} |") and mat.use_nodes,"only existing woody material slots")
  cfg=specs[role];nt=mat.node_tree;nt.animation_data_clear();nt.nodes.clear()
  def node(t,label):
   n=nt.nodes.new(t);n.label=label;n.location=((len(nt.nodes)//6)*205,-(len(nt.nodes)%6)*150);return n
  def bind(sock,v):
   if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,sock)
   else:sock.default_value=v
  def V(op,x,y=None,label=""):
   n=node("ShaderNodeVectorMath",label or op);n.operation=op;bind(n.inputs[0],x)
   if y is not None:bind(n.inputs["Scale"] if op=="SCALE" else n.inputs[1],y)
   return n.outputs["Value"] if op=="DOT_PRODUCT" else n.outputs["Vector"]
  def M(op,x,y,label=""):
   n=node("ShaderNodeMath",label or op);n.operation=op;bind(n.inputs[0],x);bind(n.inputs[1],y);return n.outputs[0]
  def attr(name,socket):
   a=node("ShaderNodeAttribute",name);a.attribute_name=name;a.attribute_type="GEOMETRY";return a.outputs[socket]
  def noise(v,scale,detail,rough,label):
   n=node("ShaderNodeTexNoise",label);n.noise_dimensions="3D";bind(n.inputs["Vector"],v)
   n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=rough
   return n
  def maps(v,l,h,label):
   n=node("ShaderNodeMapRange",label);n.clamp=True;n.interpolation_type="SMOOTHERSTEP";bind(n.inputs["Value"],v)
   n.inputs["From Min"].default_value=l;n.inputs["From Max"].default_value=h;return n.outputs["Result"]
  def ramp(v,tones,label):
   n=node("ShaderNodeValToRGB",label);c=n.color_ramp
   for i,(at,col) in enumerate(zip((.18,.52,.83),tones)):
    e=c.elements[i] if i<2 else c.elements.new(at);e.position=at;e.color=srgb(col)
   bind(n.inputs[0],v);return n.outputs["Color"]
  def color_mix(t,a,b,label):
   q=node("ShaderNodeMixRGB",label);q.blend_type="MIX";bind(q.inputs[0],t);bind(q.inputs[1],a);bind(q.inputs[2],b);return q.outputs[0]
  p=node("ShaderNodeBsdfPrincipled","Non-glossy species bark");out=node("ShaderNodeOutputMaterial","Editable wood output");bind(out.inputs["Surface"],p.outputs["BSDF"])
  rest=attr(P,"Vector");d=V("NORMALIZE",attr(D,"Vector"),label="Actual growth-axis direction")
  born=attr(A,"Fac");age=node("ShaderNodeValue","Persistent structural growth age, not seasons")
  f=age.outputs[0].driver_add("default_value");driver=f.driver;driver.type="SCRIPTED";v=driver.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["Growth age"]';driver.expression="v"
  mature=maps(M("SUBTRACT",age.outputs[0],born,"Local tissue age"),*cfg["age"],"Young tissue stays smooth")
  parallel=V("SCALE",d,V("DOT_PRODUCT",rest,d),"Axial component")
  perp=V("SUBTRACT",rest,parallel,"Transverse physical position")
  fg=V("ADD",V("SCALE",perp,cfg["cross"]),V("SCALE",parallel,cfg["along"]),"Longitudinal ridges in actual wood direction")
  warp=noise(rest,3.2,2.1,.65,"Slow asymmetric longitudinal grain warp")
  field=V("ADD",fg,V("SCALE",V("SUBTRACT",warp.outputs["Color"],(.5,.5,.5)),.73),"No regular polygonal bark cells")
  layer=noise(field,1.,2.4,.61,"Irregular longitudinal shallow bark fissures")
  # The former ridge ramp saturated above .45, leaving most tissue painted
  # flat grey. Span actual central noise values and couple contrast/relief
  # at visible centimetric/millimetric scales, with no black polygon cells.
  ridge=maps(layer.outputs["Fac"],.34,.66,"Broad irregular fissure/shoulder transition")
  finefield=V("ADD",V("ADD",V("SCALE",perp,cfg["fine_cross"]),V("SCALE",parallel,cfg["fine_along"])),V("SCALE",V("SUBTRACT",warp.outputs["Color"],(.5,.5,.5)),1.26),"Fine longitudinal ridges follow actual cambium")
  fine=noise(finefield,1.,1.7,.60,"Fine interrupted weathered fibrous grain")
  detail=maps(fine.outputs["Fac"],.37,.64,"Fine grain contrast")
  tint=noise(rest,5.6,2.6,.66,"Warm grey-brown variable older pigment")
  tree_tone=ramp(tint.outputs["Fac"],cfg["tones"],"Species natural grey-brown bark")
  youth=color_mix(.15,srgb(cfg["young"]),tree_tone,"Smoother lighter young tissue")
  old=color_mix(mature,youth,tree_tone,"Actual tissue age controls bark")
  contrast=M("ADD",M("MULTIPLY",M("SUBTRACT",1.,ridge),cfg["shade"]),M("MULTIPLY",M("SUBTRACT",1.,detail),.085))
  dark=M("MULTIPLY",mature,contrast,"Moderately visible pigment in natural grooves; no black slab")
  bind(p.inputs["Base Color"],color_mix(dark,old,srgb(cfg["fiss"]),"Variable warm fissure and shoulder tones"))
  # Exactly one combined physical-height bump instead of nested derivative
  # evaluations. At the current source lens the older .30-strength ramp
  # rendered almost smooth plaster. These remain millimetric, not relief slabs.
  height=M("ADD",M("MULTIPLY",ridge,.79),M("MULTIPLY",detail,.21),"Continuous two-scale actual grain height")
  bump=node("ShaderNodeBump","Shallow longitudinal fine-ridge bark")
  bump.inputs["Distance"].default_value=cfg["relief"];bind(bump.inputs["Strength"],M("ADD",.10,M("MULTIPLY",mature,cfg["strength"])))
  bind(bump.inputs["Height"],height);bind(p.inputs["Normal"],bump.outputs["Normal"])
  r0,r1=cfg["rough"];bind(p.inputs["Roughness"],M("ADD",r0,M("MULTIPLY",mature,r1-r0)))
  mat.diffuse_color=srgb(cfg["tones"][1])
  need(not any(n.bl_idname=="ShaderNodeTexVoronoi" for n in nt.nodes) and sum(n.bl_idname=="ShaderNodeBump" for n in nt.nodes)==1,"no old slab cells or nested bump graph")
