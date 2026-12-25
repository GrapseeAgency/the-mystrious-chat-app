"""Broken, irregular gray-brown fissures after actual r2 matched root optics.

Actual r2 crops show elongated brush-like smears and weak natural fine grain.
This new local bark stage changes trunk/root and permanent scaffold materials
only, preserving original fine living twig/short shoot donors and exact
rooted growth field semantics; distinct species relief in one single bump.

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
  {"young":(143,135,122),"tones":((111,100,87),(143,129,113),(174,158,138)),"fiss":(79,71,62),"cross":23.,"along":10.7,"fine_cross":84.,"fine_along":34.,"relief":.0058,"strength":.54,"shade":.35,"age":(.065,.54),"rough":(.69,.87)},
  {"young":(144,131,111),"tones":((108,94,78),(139,120,101),(170,148,125)),"fiss":(81,69,58),"cross":29.,"along":13.5,"fine_cross":99.,"fine_along":41.,"relief":.0037,"strength":.45,"shade":.32,"age":(.055,.40),"rough":(.67,.84)},
  {"young":(144,132,110),"tones":((111,98,82),(134,119,98),(159,140,116)),"fiss":(94,80,67),"cross":56.,"along":11.,"fine_cross":150.,"fine_along":26.,"relief":.0018,"strength":.33,"shade":.24,"age":(.055,.37),"rough":(.65,.79)},
  {"young":(113,101,87),"tones":((89,76,64),(116,101,86),(141,124,107)),"fiss":(71,60,51),"cross":64.,"along":13.,"fine_cross":175.,"fine_along":34.,"relief":.0021,"strength":.38,"shade":.29,"age":(.035,.24),"rough":(.71,.86)}],
 "sweetgum":[
  {"young":(148,128,105),"tones":((105,86,70),(144,122,99),(177,151,125)),"fiss":(67,55,45),"cross":30.,"along":9.2,"fine_cross":98.,"fine_along":32.,"relief":.0078,"strength":.61,"shade":.43,"age":(.065,.55),"rough":(.70,.90)},
  {"young":(151,125,103),"tones":((106,86,68),(143,119,96),(173,148,122)),"fiss":(76,60,48),"cross":36.,"along":12.8,"fine_cross":115.,"fine_along":39.,"relief":.0048,"strength":.50,"shade":.38,"age":(.055,.43),"rough":(.68,.87)},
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
  # The actual matched crop concerns the base and permanent scaffold; do
  # not rewrite unrelated fine-twig/true spur materials without their own
  # independent close source evidence.
  if role not in (0,1):continue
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
  layer=noise(field,1.,2.35,.61,"Irregular broken natural bark field")
  # The former ridge ramp saturated above .45, leaving most tissue painted
  # flat grey. Span actual central noise values and couple contrast/relief
  # at visible centimetric/millimetric scales, with no black polygon cells.
  ridge=maps(layer.outputs["Fac"],.29,.70,"Broad natural uneven shoulders")
  # Fine interrupted level-line fissures from the same warped living tissue,
  # not uniform straight strokes or polygon slabs. A second isotropic
  # weathering field breaks and varies the band lengths and fine pores.
  trace=M("ABSOLUTE",M("SUBTRACT",layer.outputs["Fac"],.48),0.,"Distance from irregular fissure trace")
  narrow=M("SUBTRACT",1.,maps(trace,.022,.075 if kind=="ginkgo" else .090,"Millimetric narrow groove"))
  interrupt=noise(rest,17.5 if kind=="ginkgo" else 14.3,2.0,.64,"Irregular interruption and fleck weathering")
  broken=M("MULTIPLY",narrow,maps(interrupt.outputs["Fac"],.29,.63,"Broken natural open short fissures"),"Interrupted shallow crack network")
  finefield=V("ADD",V("ADD",V("SCALE",perp,cfg["fine_cross"]),V("SCALE",parallel,cfg["fine_along"])),V("SCALE",V("SUBTRACT",warp.outputs["Color"],(.5,.5,.5)),1.26),"Fine longitudinal ridges follow actual cambium")
  fine=noise(finefield,1.,1.7,.60,"Fine interrupted weathered fibrous grain")
  detail=maps(fine.outputs["Fac"],.37,.64,"Fine grain contrast")
  tint=noise(rest,5.6,2.6,.66,"Warm grey-brown variable older pigment")
  tree_tone=ramp(tint.outputs["Fac"],cfg["tones"],"Species natural grey-brown bark")
  youth=color_mix(.15,srgb(cfg["young"]),tree_tone,"Smoother lighter young tissue")
  old=color_mix(mature,youth,tree_tone,"Actual tissue age controls bark")
  contrast=M("ADD",M("ADD",M("MULTIPLY",M("SUBTRACT",1.,ridge),cfg["shade"]),M("MULTIPLY",broken,.34 if kind=="ginkgo" else .43)),M("MULTIPLY",M("SUBTRACT",1.,detail),.105))
  dark=M("MULTIPLY",mature,contrast,"Moderately visible pigment in natural grooves; no black slab")
  bind(p.inputs["Base Color"],color_mix(dark,old,srgb(cfg["fiss"]),"Variable warm fissure and shoulder tones"))
  # Exactly one combined physical-height bump instead of nested derivative
  # evaluations. At the current source lens the older .30-strength ramp
  # rendered almost smooth plaster. These remain millimetric, not relief slabs.
  height=M("SUBTRACT",M("ADD",M("MULTIPLY",ridge,.62),M("MULTIPLY",detail,.21)),M("MULTIPLY",broken,.24 if kind=="ginkgo" else .34),"Continuous broad textured shoulders plus fine interrupted recessed natural fissures")
  bump=node("ShaderNodeBump","Single shallow physical shoulder and broken fine fissures")
  bump.inputs["Distance"].default_value=cfg["relief"];bind(bump.inputs["Strength"],M("ADD",.10,M("MULTIPLY",mature,cfg["strength"])))
  bind(bump.inputs["Height"],height);bind(p.inputs["Normal"],bump.outputs["Normal"])
  r0,r1=cfg["rough"];bind(p.inputs["Roughness"],M("ADD",r0,M("MULTIPLY",mature,r1-r0)))
  mat.diffuse_color=srgb(cfg["tones"][1])
  need(not any(n.bl_idname=="ShaderNodeTexVoronoi" for n in nt.nodes) and sum(n.bl_idname=="ShaderNodeBump" for n in nt.nodes)==1,"no old slab cells or nested bump graph")
