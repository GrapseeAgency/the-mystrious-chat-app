"""Exact original native R5 bark chart, quieter tissue pigment and genuine
narrow irregular physical fracture-edge relief. No diffuse cellular slab
color, broad camouflage noise or repeated horizontal rings. The continuous
native radial metric vector/W axial chart avoids UV seams on real roots and
welded collars. Only original role 0/1 material graphs; no native launch.
"""
import numpy as np
from grounded_bark import srgb,A
from paired_root_r4_curvilinear_grain import RAD,AX,need
TISSUE={
 "ginkgo":[{"young":(143,132,115),"base":(132,124,111),"variation":(155,144,128),"deep":(84,76,64),"cross":32.0,"along":5.0,"fine_cross":105.0,"fine_along":21.5,"edge":(.014,.075),"shoulder":(.025,.19),"fine_edge":(.012,.049),"bump":.0044,"strength":.56,"shade":.58,"age":(.065,.54),"rough":(.74,.87),"fine_amp":.075,"cross_run":.76},
 {"young":(143,132,115),"base":(135,124,108),"variation":(154,139,119),"deep":(88,77,63),"cross":43.0,"along":7.4,"fine_cross":122.0,"fine_along":27.5,"edge":(.012,.067),"shoulder":(.025,.17),"fine_edge":(.012,.048),"bump":.0031,"strength":.49,"shade":.48,"age":(.055,.40),"rough":(.72,.85),"fine_amp":.065,"cross_run":.69}],
 "sweetgum":[{"young":(147,128,105),"base":(125,109,94),"variation":(146,126,103),"deep":(74,59,46),"cross":25.5,"along":3.75,"fine_cross":87.0,"fine_along":18.5,"edge":(.017,.085),"shoulder":(.030,.21),"fine_edge":(.014,.056),"bump":.0061,"strength":.63,"shade":.64,"age":(.065,.55),"rough":(.76,.90),"fine_amp":.09,"cross_run":.82},
 {"young":(146,125,103),"base":(128,111,94),"variation":(149,128,105),"deep":(79,65,52),"cross":35.5,"along":5.2,"fine_cross":108.0,"fine_along":23.5,"edge":(.015,.079),"shoulder":(.028,.19),"fine_edge":(.013,.051),"bump":.0042,"strength":.54,"shade":.56,"age":(.055,.43),"rough":(.73,.87),"fine_amp":.075,"cross_run":.76}]}
def build_existing_chart(wood,scene,species,coord):
 import bpy
 mesh=wood.data;R,U=coord;need(R.shape==(len(mesh.vertices),3) and U.shape==(len(mesh.vertices),),"exact original same native material field")
 for name,ty,x in ((RAD,"FLOAT_VECTOR",R),(AX,"FLOAT",U)):
  a=mesh.attributes[name];need(a.domain=="POINT" and a.data_type==ty,"exact same original physical ring chart")
  p="vector"if ty=="FLOAT_VECTOR"else"value";a.data.foreach_set(p,np.asarray(x,np.float32).reshape(-1))
  d=np.empty(x.size,np.float32);a.data.foreach_get(p,d);need(np.array_equal(d,x.reshape(-1)),"actual exact original chart data after root-body change")
 for role,p in enumerate(TISSUE[species]):
  mat=mesh.materials[role];need(mat and mat.use_nodes and mat.name.startswith(f"Historical wood {role} |"),"exact original native persistent tissue material, fine twig roles untouched")
  nt=mat.node_tree;nt.animation_data_clear();nt.nodes.clear()
  def node(typ,label):
   n=nt.nodes.new(typ);n.label=label;n.location=((len(nt.nodes)//7)*210,-(len(nt.nodes)%7)*165);return n
  def bind(x,y):
   if isinstance(y,bpy.types.NodeSocket):nt.links.new(y,x)
   else:x.default_value=y
  def attr(name,port):
   n=node("ShaderNodeAttribute",name);n.attribute_name=name;n.attribute_type="GEOMETRY";return n.outputs[port]
  def M(op,x,y,label):
   n=node("ShaderNodeMath",label);n.operation=op;bind(n.inputs[0],x);bind(n.inputs[1],y);return n.outputs[0]
  def V(op,x,y,label):
   n=node("ShaderNodeVectorMath",label);n.operation=op;bind(n.inputs[0],x);bind(n.inputs["Scale"]if op=="SCALE"else n.inputs[1],y);return n.outputs["Vector"]
  def sm(v,lo,hi,label):
   n=node("ShaderNodeMapRange",label);n.interpolation_type="SMOOTHERSTEP";n.clamp=True;bind(n.inputs["Value"],v);n.inputs["From Min"].default_value=lo;n.inputs["From Max"].default_value=hi;return n.outputs["Result"]
  def noise(x,w,detail,rough,label):
   n=node("ShaderNodeTexNoise",label);n.noise_dimensions="4D";bind(n.inputs["Vector"],x);bind(n.inputs["W"],w);n.inputs["Scale"].default_value=1.;n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=rough;return n
  def edge(x,w,randomness,label):
   n=node("ShaderNodeTexVoronoi",label);n.voronoi_dimensions="4D";n.feature="DISTANCE_TO_EDGE"
   need("Distance"in n.outputs and "W"in n.inputs and "Randomness"in n.inputs,"actual Blender native 4D fracture distance-to-edge, never cellular color")
   bind(n.inputs["Vector"],x);bind(n.inputs["W"],w);n.inputs["Scale"].default_value=1.;n.inputs["Randomness"].default_value=randomness
   return n.outputs["Distance"]
  def mix(v,x,y,label):
   n=node("ShaderNodeMixRGB",label);n.blend_type="MIX";bind(n.inputs[0],v);bind(n.inputs[1],x);bind(n.inputs[2],y);return n.outputs[0]
  R=attr(RAD,"Vector");U=attr(AX,"Fac");born=attr(A,"Fac")
  age=node("ShaderNodeValue","Actual local maturing persistent bark")
  dr=age.outputs[0].driver_add("default_value").driver;dr.type="SCRIPTED";v=dr.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=scene;v.targets[0].data_path='["Growth age"]';dr.expression="v"
  mature=sm(M("SUBTRACT",age.outputs[0],born,"True original local wood tissue age"),*p["age"],"Quiet young skin through slow natural fissure formation")
  # Metric pitch ~30–40mm across by 120–270mm along older wood;
  # variable seam-free meander. Voronoi only distance-to-edge for physical
  # narrow fissures; never cell random color, cell center, slabs or noise fill.
  warp=noise(V("SCALE",R,p["cross"]*.37,"Local physical grain bend"),M("MULTIPLY",U,p["along"]*.57,"Slow local axial meander"),1.55,.58,"Natural longitudinal crooked fracture path")
  radial=V("ADD",V("SCALE",R,p["cross"],"True metre-based transverse pitch"),V("SCALE",V("SUBTRACT",warp.outputs["Color"],(.5,.5,.5),"Signed living wood path displacement"),.36,"Small physical meander"),"Seam-free physical root and trunk radial chart")
  along=M("ADD",M("MULTIPLY",U,p["along"],"Finite living longitudinal crack intervals"),M("MULTIPLY",warp.outputs["Fac"],.38,"Broken natural bending along each patch"),"Actual ring arc and axial curvature")
  dist=edge(radial,along,.94,"Narrow continuous irregular real fissure boundary")
  width=sm(dist,*p["edge"],"Millimetric fracture width, never cell pigment")
  cr=M("SUBTRACT",1.,width,"True narrow recessed fissure")
  runs=noise(V("SCALE",R,p["cross"]*.42,"Local root fracture interruption width"),M("MULTIPLY",U,p["along"]*1.55,"Irregular termination length"),1.9,.62,"Interrupted and branching older wood split")
  run=M("ADD",.48,M("MULTIPLY",sm(runs.outputs["Fac"],.28,.71,"Natural narrow fracture persistence"),.52,"Local fissure strength"),"Partial split continuity")
  crack=M("MULTIPLY",cr,run,"Narrow primary crack minimum shading and height")
  shoulder=sm(dist,*p["shoulder"],"Soft rounded bark ridge shoulder, no hard polygon face")
  fine=edge(V("SCALE",R,p["fine_cross"],"Physically fine smaller bark fracture pitch"),M("MULTIPLY",U,p["fine_along"],"Finite short shallow tissue splits"),1.,"Smaller real inter-ridge cracks")
  finecr=M("MULTIPLY",M("SUBTRACT",1.,sm(fine,*p["fine_edge"],"Fine shallow fissure width"),"Smaller fracture"),sm(runs.outputs["Fac"],.38,.76,"Discontinuous fine bark fissures"),"Fine fragmented crack depth")
  pores=noise(V("SCALE",R,p["fine_cross"]*2.2,"Fine native bark interstitial pore grain"),M("MULTIPLY",U,p["fine_along"]*2.45,"Short fine pores"),1.6,.57,"Subtle fine fibers and older tissue pores")
  tint=noise(V("SCALE",R,p["cross"]*.29,"Quiet broad tissue pigment"),M("MULTIPLY",U,p["along"]*.68,"Natural uneven dry bark tone"),1.4,.52,"Muted weathered gray brown tone in same tissue")
  color=mix(M("MULTIPLY",sm(tint.outputs["Fac"],.22,.81,"Natural low-contrast variation"),.31,"Quiet original bark undertone"),srgb(p["base"]),srgb(p["variation"]),"No cellular camouflage or filled polygon.")
  color=mix(mature,srgb(p["young"]),color,"Age-derived healthy young vs older tissue")
  thin= M("MULTIPLY",mature,M("ADD",M("MULTIPLY",crack,p["shade"],"Narrow genuine outer split pigment"),M("MULTIPLY",finecr,.11,"Local minor fracture pigment"),"Physical narrow fissures only"),"Mature weathering")
  pigment=mix(thin,color,srgb(p["deep"]),"Real quiet gray brown ridge pigment and fine dark narrow lines")
  h=M("SUBTRACT",M("ADD",M("MULTIPLY",shoulder,.50,"Rounded actual bark ridge relief from fracture shoulder"),M("MULTIPLY",pores.outputs["Fac"],p["fine_amp"],"Fine real surface relief"),"Quiet fine physical raised shoulder"),M("ADD",M("MULTIPLY",crack,.57,"Actual narrow physical longitudinal recess"),M("MULTIPLY",finecr,.19,"Fine shallow cut depth"),"Fissure depressions"),"Genuine small native light-reactive surface height")
  bump=node("ShaderNodeBump","Physical millimetric narrow fissure relief; no fake paint");bump.inputs["Distance"].default_value=p["bump"];bind(bump.inputs["Height"],h);bind(bump.inputs["Strength"],M("ADD",.04,M("MULTIPLY",mature,p["strength"],"Natural age-dependent physical rough bark"),"Smooth young tissue"))
  bs=node("ShaderNodeBsdfPrincipled","Living weathered grey-brown bark");bind(bs.inputs["Base Color"],pigment);bind(bs.inputs["Normal"],bump.outputs["Normal"]);lo,hi=p["rough"];bind(bs.inputs["Roughness"],M("ADD",lo,M("MULTIPLY",mature,hi-lo,"Natural older cork and gray-brown ridge roughness"),"Original species tissue roughness"))
  out=node("ShaderNodeOutputMaterial","Exact original editable persistent bark");bind(out.inputs["Surface"],bs.outputs["BSDF"]);mat.diffuse_color=srgb(p["base"])
  need(sum(n.bl_idname=="ShaderNodeBump"for n in nt.nodes)==1 and len([n for n in nt.nodes if n.bl_idname=="ShaderNodeTexVoronoi" and n.feature=="DISTANCE_TO_EDGE" and n.voronoi_dimensions=="4D"])==2,"actual physical fracture-distance source, no fill shader")
