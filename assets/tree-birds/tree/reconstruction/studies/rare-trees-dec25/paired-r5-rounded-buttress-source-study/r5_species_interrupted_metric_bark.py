"""Species-physical shorter interrupted fissure field for the same native
curvilinear bark chart. R4 actual same-lens optics exposed 13:1 vertically
smeared streaks. Real older Ginkgo grey-brown fissures and Sweetgum deeper
irregular longitudinal ridges are not painted stripes. Existing fine bark
donors, texture chart addresses, original ages and prior scene stay intact.
No images, new topology, render or launch on import.
"""
import numpy as np
from grounded_bark import srgb,A
from paired_root_r4_curvilinear_grain import RAD,AX,need
PALETTE={
 "ginkgo":[{"young":(146,137,122),"tones":((127,119,105),(144,135,120),(157,148,132)),"fiss":(91,84,73),"cross":61.,"along":16.5,"fine_cross":177.,"fine_along":57.,"warp":.25,"bump":.0033,"strength":.49,"shade":.33,"age":(.065,.54),"rough":(.72,.87)},
 {"young":(143,132,115),"tones":((123,114,99),(140,128,110),(151,138,120)),"fiss":(92,81,68),"cross":70.,"along":19.2,"fine_cross":191.,"fine_along":65.,"warp":.22,"bump":.0024,"strength":.43,"shade":.28,"age":(.055,.40),"rough":(.69,.85)}],
 "sweetgum":[{"young":(149,130,108),"tones":((116,101,87),(137,117,98),(151,130,108)),"fiss":(81,68,54),"cross":47.,"along":11.8,"fine_cross":142.,"fine_along":48.,"warp":.28,"bump":.0046,"strength":.58,"shade":.39,"age":(.065,.55),"rough":(.73,.90)},
 {"young":(149,127,103),"tones":((120,103,85),(139,119,99),(154,131,110)),"fiss":(87,73,57),"cross":55.,"along":14.6,"fine_cross":158.,"fine_along":52.,"warp":.26,"bump":.0034,"strength":.50,"shade":.33,"age":(.055,.43),"rough":(.70,.87)}]}
def build_existing_chart(wood,scene,species,coord):
 import bpy
 mesh=wood.data;R,U=coord;need(R.shape==(len(mesh.vertices),3) and U.shape==(len(mesh.vertices),),"exact existing native ring chart dimensions")
 for n,kind,v in ((RAD,"FLOAT_VECTOR",R),(AX,"FLOAT",U)):
  need(n in mesh.attributes,"actual exact existing curvilinear material chart")
  at=mesh.attributes[n];need(at.domain=="POINT" and at.data_type==kind,"same actual native chart type and original vertex indexing");pr="vector" if kind=="FLOAT_VECTOR" else "value";at.data.foreach_set(pr,np.asarray(v,dtype=np.float32).reshape(-1))
  tmp=np.empty(v.size,np.float32);at.data.foreach_get(pr,tmp);need(np.array_equal(tmp,v.reshape(-1)),"actual exact persisted real chart")
 for role,p in enumerate(PALETTE[species]):
  mat=mesh.materials[role];need(mat and mat.use_nodes and mat.name.startswith(f"Historical wood {role} |"),"actual existing role0/1 only")
  t=mat.node_tree;t.animation_data_clear();t.nodes.clear()
  def node(k,label):
   n=t.nodes.new(k);n.label=label;n.location=((len(t.nodes)//7)*210,-(len(t.nodes)%7)*165);return n
  def set_(sock,v):
   if isinstance(v,bpy.types.NodeSocket):t.links.new(v,sock)
   else:sock.default_value=v
  def attr(name,port):
   n=node("ShaderNodeAttribute",name);n.attribute_name=name;n.attribute_type="GEOMETRY";return n.outputs[port]
  def M(op,x,y,label):
   n=node("ShaderNodeMath",label);n.operation=op;set_(n.inputs[0],x);set_(n.inputs[1],y);return n.outputs[0]
  def V(op,x,y,label):
   n=node("ShaderNodeVectorMath",label);n.operation=op;set_(n.inputs[0],x);set_(n.inputs["Scale"] if op=="SCALE" else n.inputs[1],y);return n.outputs["Vector"]
  def N(v,w,detail,rough,label):
   n=node("ShaderNodeTexNoise",label);n.noise_dimensions="4D";set_(n.inputs["Vector"],v);set_(n.inputs["W"],w);n.inputs["Scale"].default_value=1.;n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=rough;return n
  def map_(v,lo,hi,label):
   n=node("ShaderNodeMapRange",label);n.clamp=True;n.interpolation_type="SMOOTHERSTEP";set_(n.inputs["Value"],v);n.inputs["From Min"].default_value=lo;n.inputs["From Max"].default_value=hi;return n.outputs["Result"]
  def mix(v,x,y,label):
   n=node("ShaderNodeMixRGB",label);n.blend_type="MIX";set_(n.inputs[0],v);set_(n.inputs[1],x);set_(n.inputs[2],y);return n.outputs[0]
  def ramp(v,palette,label):
   n=node("ShaderNodeValToRGB",label);r=n.color_ramp
   for j,(x,c) in enumerate(zip((.18,.50,.82),palette)):
    e=r.elements[j] if j<2 else r.elements.new(x);e.position=x;e.color=srgb(c)
   set_(n.inputs[0],v);return n.outputs["Color"]
  R=attr(RAD,"Vector");U=attr(AX,"Fac");born=attr(A,"Fac")
  age=node("ShaderNodeValue","Persistent structural tissue age")
  dr=age.outputs[0].driver_add("default_value").driver;dr.type="SCRIPTED";v=dr.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["Growth age"]';dr.expression="v"
  mature=map_(M("SUBTRACT",age.outputs[0],born,"Actual local wood age"),*p["age"],"Smooth young tissue; older genuine fissures")
  # Native metre-based chart, much shorter fissure runs (physical
  # transverse/axial frequency near 4:1, not R4 smeared 13:1).
  warp=N(V("SCALE",R,p["cross"]*.32,"Slow ring-grain variation"),M("MULTIPLY",U,p["along"]*.54,"Slow axial variation"),1.45,.60,"Irregular cambial grain curvature")
  radial=V("ADD",V("SCALE",R,p["cross"],"Metric transverse tissue"),V("SCALE",V("SUBTRACT",warp.outputs["Color"],(.5,.5,.5),"Centered curvature"),p["warp"],"Subtle seam-free grain curvature"),"Original real ring chart")
  ridge_noise=N(radial,M("MULTIPLY",U,p["along"],"Shorter real axial fissure scale"),2.0,.57,"Irregular longitudinal bark ridges")
  f=ridge_noise.outputs["Fac"]
  shoulders=map_(f,.29,.72,"Rounded variable raised bark ridges")
  deep=M("POWER",M("SUBTRACT",1.,map_(f,.29,.435,"Narrow recessed fissure"),"Low physical groove"),1.85,"Narrow primary furrow")
  cut=N(V("SCALE",R,p["cross"]*.38,"Staggered cross-ring fracture width"),M("MULTIPLY",U,p["along"]*1.87,"Staggered short axial fracture length"),1.65,.58,"Natural interrupted fissure lengths and branches")
  inter=map_(cut.outputs["Fac"],.34,.68,"Uneven terminated longitudinal fissures")
  cracks=M("MULTIPLY",deep,M("ADD",.16,M("MULTIPLY",inter,.84,"Local physical fissure continuity"),"Broken finite fissure runs"),"Variable real lengthwise fissures")
  cross=N(V("SCALE",R,p["cross"]*.29,"Short transverse seam physical width"),M("MULTIPLY",U,p["along"]*2.6,"Actual transverse interruptions"),1.45,.60,"Occasional cross-fissures between longitudinal older ridges")
  seams=M("MULTIPLY",M("SUBTRACT",1.,map_(cross.outputs["Fac"],.27,.365,"Thin transverse notch"),"Short cross-crack"),map_(cut.outputs["Fac"],.30,.77,"Irregular staggered short seam sites"),"Sporadic real bark transverse fissures")
  micro=N(V("SCALE",R,p["fine_cross"],"Physical fine bark grain and pores"),M("MULTIPLY",U,p["fine_along"],"Short fine axial grain"),1.8,.62,"Fine irregular bark tissue")
  micro_v=map_(micro.outputs["Fac"],.27,.73,"Shallow native bark fibers")
  bark=ramp(shoulders,p["tones"],"Species-specific weathered grey-brown naturally recessed ridges")
  color=mix(mature,srgb(p["young"]),bark,"Smooth young tissue ages into fissured real wood")
  shade=M("ADD",M("MULTIPLY",cracks,p["shade"],"Localized mature deep-fissure pigment"),M("ADD",M("MULTIPLY",seams,.12,"Subtle transverse crack pigment"),M("MULTIPLY",M("SUBTRACT",1.,micro_v,"Fine grain shade"),.065,"Fine tissue variation"),"Physical local pigment variation"),"Mature localized fissure pigment, not gray painted stripes")
  pbr=node("ShaderNodeBsdfPrincipled","Native weathered wood");out=node("ShaderNodeOutputMaterial","Editable original wood output");set_(out.inputs["Surface"],pbr.outputs["BSDF"])
  set_(pbr.inputs["Base Color"],mix(M("MULTIPLY",mature,shade,"Local mature fissures"),color,srgb(p["fiss"]),"True longitudinal age-dependent pigment"))
  height=M("SUBTRACT",M("ADD",M("MULTIPLY",shoulders,.68,"Irregular rounded native ridge height"),M("MULTIPLY",micro_v,.16,"Fine physical bark relief"),"Actual ridge and fine pores"),M("ADD",M("MULTIPLY",cracks,.49,"Narrow interrupted actual fissure depth"),M("MULTIPLY",seams,.16,"Occasional transverse notch"),"Short real cracks"),"Continuous millimetric bark relief")
  bump=node("ShaderNodeBump","One millimetric wood relief");bump.inputs["Distance"].default_value=p["bump"];set_(bump.inputs["Height"],height);set_(bump.inputs["Strength"],M("ADD",.065,M("MULTIPLY",mature,p["strength"],"Mature relief"),"Quiet young bark relief"));set_(pbr.inputs["Normal"],bump.outputs["Normal"])
  lo,hi=p["rough"];set_(pbr.inputs["Roughness"],M("ADD",lo,M("MULTIPLY",mature,hi-lo,"Tissue weathering"),"Natural bark roughness"))
  mat.diffuse_color=srgb(p["tones"][1])
  need(sum(n.bl_idname=="ShaderNodeBump" for n in t.nodes)==1 and sum(n.bl_idname=="ShaderNodeTexNoise" for n in t.nodes)==5 and not any(n.bl_idname=="ShaderNodeTexVoronoi" for n in t.nodes),"one bounded physical bark relief, no fake cellular slabs or imported pixels")
