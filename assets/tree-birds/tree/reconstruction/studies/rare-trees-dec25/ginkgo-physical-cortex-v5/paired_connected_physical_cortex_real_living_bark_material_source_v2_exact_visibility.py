"""Real species-specific pigment and micrograin beneath connected physical
cortex ridge geometry. No embosssed Voronoi plate pattern or striped wood
bump substitutes for macro relief. Actual local tissue age and warped-free
physical metre chart from actual mother root/branch source, separate outer
older cortex skin and living underlying fissure wood. Original archived
native material graph preserved; no native use until exact geometry passes."""
AGE='anuxeve_actual_evaluated_wood_growth_age';BIRTH='cambial_bark_birth_age';FLOW='cambial_bark_axis_flow';RAD='living_bark_radial_metres';AX='living_bark_axial_metres'
PALETTE={
 'ginkgo':{'youth':(139,132,120),'mother_dark':(87,77,66),'mother_light':(110,100,86),'outer_dark':(111,100,87),'outer_light':(135,123,107),'fine_accent':(121,111,96),'rough':(.68,.87),'bump':.00070},
 'sweetgum':{'youth':(139,110,84),'mother_dark':(88,70,54),'mother_light':(111,91,71),'outer_dark':(110,90,69),'outer_light':(137,114,90),'fine_accent':(127,110,88),'rough':(.64,.89),'bump':.00082}}
def need(x,m):
 if not x:raise RuntimeError(m)
def srgb(c):
 def lin(q):a=q/255.;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
 return tuple(map(lin,c))+(1.,)
def build_material(material,species,outer=False):
 import bpy
 p=PALETTE[species];material.use_nodes=True;t=material.node_tree;t.animation_data_clear();t.nodes.clear()
 def node(k,label):
  n=t.nodes.new(k);n.label=label;n.location=((len(t.nodes)//7)*210,-(len(t.nodes)%7)*155);return n
 def set_(x,v):
  if isinstance(v,bpy.types.NodeSocket):t.links.new(v,x)
  else:x.default_value=v
 def attr(name,label,out):
  n=node('ShaderNodeAttribute',label);n.attribute_type='GEOMETRY';n.attribute_name=name;return n.outputs[out]
 def M(op,a,b,label):
  n=node('ShaderNodeMath',label);n.operation=op;set_(n.inputs[0],a);set_(n.inputs[1],b);return n.outputs[0]
 def V(op,a,b,label):
  n=node('ShaderNodeVectorMath',label);n.operation=op;set_(n.inputs[0],a)
  if op=='SCALE':set_(n.inputs['Scale'],b)
  elif op!='NORMALIZE':set_(n.inputs[1],b)
  return n.outputs['Vector']
 def smooth(x,a,b,label,to0=0.,to1=1.):
  n=node('ShaderNodeMapRange',label);n.clamp=True;n.interpolation_type='SMOOTHERSTEP';set_(n.inputs['Value'],x);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=to0;n.inputs['To Max'].default_value=to1;return n.outputs['Result']
 def mix(f,a,b,label):
  n=node('ShaderNodeMixRGB',label);n.blend_type='MIX';set_(n.inputs[0],f);set_(n.inputs[1],a);set_(n.inputs[2],b);return n.outputs[0]
 def noise(P,scale,detail,label):
  n=node('ShaderNodeTexNoise',label);n.noise_dimensions='3D';set_(n.inputs['Vector'],P);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.72;return n.outputs['Fac']
 age=attr(AGE,'Actual native evaluated wood growth age','Fac');birth=attr(BIRTH,'Actual own living tissue source birth age','Fac');local=M('MAXIMUM',M('SUBTRACT',age,birth,'Actual own local living tissue elapsed age'),0.,'No negative tissue age');mature=smooth(local,.075,.55,'Smooth juvenile skin to old mature cortex')
 tangent=V('NORMALIZE',attr(FLOW,'Actual local living anatomical bark tangent','Vector'),None,'Actual native cambial tangent');rad=attr(RAD,'Actual source radial physical metre chart','Vector');ax=attr(AX,'Actual source axial physical metre chart','Fac')
 coord=V('ADD',rad,V('SCALE',tangent,M('MULTIPLY',ax,.91,'Physical axial chart gentle natural grain'),'Actual chart axial metres along real living tangent'),'Stable local physical bark metre coordinates')
 # Isotropic/moderately directional millimetre pigment, not fake large
 # cell or stripe pattern. Actual physical ridge geometry provides shade.
 meso=noise(coord,37.,3.,'Uneven natural aged bark pigment domains');micro=noise(coord,271.,2.,'Fine physical cork skin micrograin')
 soft=mix(meso,srgb(p['outer_dark'if outer else 'mother_dark']),srgb(p['outer_light'if outer else 'mother_light']),'Actual '+('weathered exposed ridge'if outer else 'underlying bark fissure')+' species colour')
 soft=mix(M('MULTIPLY',micro,.19,'Restrained fine grain pigment contrast'),soft,srgb(p['fine_accent']),'Quiet mineral/wood grain pigment');base=mix(mature,srgb(p['youth']),soft,'Actual individual tissue age colour, no global old cortex painted on new twigs')
 bs=node('ShaderNodeBsdfPrincipled','Actual physically ridged living bark pigment');set_(bs.inputs['Base Color'],base);set_(bs.inputs['Roughness'],smooth(local,.06,.54,'Actual local cambial bark roughness',p['rough'][0],p['rough'][1]));bs.inputs['Specular IOR Level'].default_value=.24;bs.inputs['Metallic'].default_value=0.
 b=node('ShaderNodeBump','Submillimetre natural residual micrograin only');b.inputs['Distance'].default_value=p['bump'];set_(b.inputs['Strength'],smooth(local,.10,.54,'Physically quiet micrograin underlying true ridges',.08,.28));set_(b.inputs['Height'],micro);set_(bs.inputs['Normal'],b.outputs['Normal'])
 if outer:
  local_opacity=smooth(local,.20,.53,'Gradual true outer old tissue visibility by own local tissue age')
  source_gate=smooth(age,.30,.37,'Exact source audited visible global age floor; no collapsed prebirth surface')
  set_(bs.inputs['Alpha'],M('MULTIPLY',local_opacity,source_gate,'Actual own tissue maturity times certified whole source visibility window'))
 o=node('ShaderNodeOutputMaterial','Actual living physical bark output');set_(o.inputs['Surface'],bs.outputs[0]);return material
def build(mother,species,physical_shells):
 import bpy
 need(species in PALETTE and len(mother.data.materials)>=3,'actual existing mother wood material slots')
 originals=[]
 for role in (0,1):
  old=mother.data.materials[role];need(old.use_nodes and old.name.startswith(f'Historical wood {role} |'),'actual previous exact mother role');old.use_fake_user=True;n=old.copy();need(n.node_tree!=old.node_tree,'actual distinct bark graph, previous material source archived');n.name=f'Historical wood {role} | {species} | physical old cortex foundation';build_material(n,species,False);mother.data.materials[role]=n;originals.append(old)
 outer=bpy.data.materials.new(f'Actual connected {species} old cortex | real ridges');build_material(outer,species,True)
 for obj in physical_shells:
  need(len(obj.data.vertices)>0,'actual real physical cortex skin geometry');obj.data.materials.clear();obj.data.materials.append(outer)
 return outer,originals
