"""Species-specific fine Sweetgum twig material, role2 only. Mature bole/
physical cork and all unrelated organ materials stay exact. True local
evaluated tissue age (whole scene evaluated age minus actual original
vertex tissue birth), existing living source rest position and local
axis tangent drive dark reddish-brown smooth young twigs, scattered pale
small transverse lenticels, restrained fine roughness and age-specific
gray-brown maturation. No old global bark age or coarse millimetric
furrows on a 2–10 mm twig. Native author/independent stock separate.
Species reference: https://ag.missouristate.edu/PBTrewatha/sweetgum.htm
"""
import math
AGE='anuxeve_actual_evaluated_wood_growth_age';BIRTH='cambial_bark_birth_age';REST='cambial_bark_rest_m';FLOW='cambial_bark_axis_flow'
NAME='Historical wood 2 | Liquidambar styraciflua | true locally aged twig'
PALETTE={'fresh_red_brown':(129,76,49),'older_gray_brown':(111,94,76),'subtle_dark_tender_tone':(104,62,41),'lenticel_pale_tan':(166,139,103),'lenticel_old_beige':(137,119,94)}
def need(v,m):
 if not v:raise RuntimeError(m)
def srgb(rgb):
 def f(q):
  x=q/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(map(f,rgb))+(1.,)
def build(wood,scene):
 import bpy
 mesh=wood.data;need(len(mesh.materials)==4 and mesh.materials[2].name.startswith('Historical wood 2 | Liquidambar styraciflua'),'actual original fine twig material slot 2')
 for k,ty in ((BIRTH,'FLOAT'),(REST,'FLOAT_VECTOR'),(FLOW,'FLOAT_VECTOR')):
  at=mesh.attributes[k];need(at.domain=='POINT'and at.data_type==ty and len(at.data)==len(mesh.vertices),'actual existing full native living structure field '+k)
 old=mesh.materials[2];ot=old.node_tree;need(old.use_nodes and ot.animation_data is not None,'actual preserved original valid global age fine twig source')
 drv=next((x for x in ot.animation_data.drivers if x.driver.expression=='max(0,min(1,(v-.12)/.52))'),None);need(drv is not None and len(drv.driver.variables)==1 and drv.driver.variables[0].targets[0].id==scene and drv.driver.variables[0].targets[0].data_path=='["Growth age"]','actual original role2 global-scene material driver retained source')
 old.use_fake_user=True;mat=old.copy();mat.name=NAME;mat.use_nodes=True;tree=mat.node_tree;need(tree!=old.node_tree,'actual fine twig material graph is distinct, original archived graph unchanged');tree.animation_data_clear();tree.nodes.clear();nodes=tree.nodes;links=tree.links
 def node(k,label):
  n=nodes.new(k);n.label=label;n.location=((len(nodes)//7)*210,-(len(nodes)%7)*155);return n
 def set_(i,v):
  if isinstance(v,bpy.types.NodeSocket):links.new(v,i)
  else:i.default_value=v
 def attr(name,label,output):
  n=node('ShaderNodeAttribute',label);n.attribute_type='GEOMETRY';n.attribute_name=name;return n.outputs[output]
 def mathn(op,a,b,label):
  n=node('ShaderNodeMath',label);n.operation=op;set_(n.inputs[0],a);set_(n.inputs[1],b);return n.outputs[0]
 def vec(op,a,b,label):
  n=node('ShaderNodeVectorMath',label);n.operation=op;set_(n.inputs[0],a)
  if op=='SCALE':set_(n.inputs['Scale'],b)
  elif op!='NORMALIZE':set_(n.inputs[1],b)
  return n.outputs['Value' if op=='DOT_PRODUCT'else'Vector']
 def smooth(x,a,b,label,to0=0.,to1=1.):
  n=node('ShaderNodeMapRange',label);n.clamp=True;n.interpolation_type='SMOOTHERSTEP';set_(n.inputs['Value'],x);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=to0;n.inputs['To Max'].default_value=to1;return n.outputs['Result']
 def blend(f,a,b,label):
  n=node('ShaderNodeMixRGB',label);n.blend_type='MIX';set_(n.inputs[0],f);set_(n.inputs[1],a);set_(n.inputs[2],b);return n.outputs[0]
 def noise(P,scale,detail,label):
  n=node('ShaderNodeTexNoise',label);n.noise_dimensions='3D';set_(n.inputs['Vector'],P);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.63;return n.outputs['Fac']
 age=attr(AGE,'Actual evaluated living scene growth age','Fac');birth=attr(BIRTH,'Actual individual fine twig tissue birth','Fac');local=mathn('MAXIMUM',mathn('SUBTRACT',age,birth,'Actual own twig tissue elapsed age'),0.,'No negative tissue age')
 oldness=smooth(local,.035,.29,'Gradual locally aged red-brown to gray-brown twig')
 rest=attr(REST,'Exact original living bark rest coordinates metres','Vector');tangent=vec('NORMALIZE',attr(FLOW,'Exact original local living wood tangent','Vector'),None,'Actual local source tangent normalized')
 axial=vec('DOT_PRODUCT',rest,tangent,'Source position along local stem axis');along=vec('SCALE',tangent,axial,'Local axial physical metres component');across=vec('SUBTRACT',rest,along,'Local circumferential physical metres component')
 p=vec('ADD',vec('SCALE',across,245.,'Small across-stem lenticel spacing'),vec('SCALE',along,840.,'Short axial spacing of transverse lenticels'),'Actual oriented transverse pore metric')
 pore=node('ShaderNodeTexVoronoi','Irregular transverse Sweetgum lenticels');pore.voronoi_dimensions='3D';pore.feature='F1';pore.distance='EUCLIDEAN';set_(pore.inputs['Vector'],p);pore.inputs['Scale'].default_value=1.;pore.inputs['Randomness'].default_value=.96
 d=smooth(pore.outputs['Distance'],.095,.275,'Shallow small individual lenticel pore',1.,0.);scatter=smooth(noise(rest,123.,2.,'Natural scattered fine twig lenticel population'),.38,.70,'Not evenly covering every twig');pores=mathn('MULTIPLY',d,scatter,'Sparse true transverse individual lenticels')
 mature=blend(oldness,srgb(PALETTE['fresh_red_brown']),srgb(PALETTE['older_gray_brown']),'Local fine tissue species red-brown to naturally gray-brown')
 variation=noise(rest,92.,2.,'Subtle actual fine twig pigment variation');dark=mathn('MULTIPLY',variation,.16,'Restrained fine pigment contrast');pig=blend(dark,mature,srgb(PALETTE['subtle_dark_tender_tone']),'Quiet fine twig pigment')
 lenticel=blend(oldness,srgb(PALETTE['lenticel_pale_tan']),srgb(PALETTE['lenticel_old_beige']),'Natural pale lenticels become weathered with local age')
 base=blend(mathn('MULTIPLY',pores,.58,'Subtle small pale pores, never mature bark stripes'),pig,lenticel,'Visible short transverse lenticels on smooth fine branchlets')
 bs=node('ShaderNodeBsdfPrincipled','Smooth fine Sweetgum twig only');set_(bs.inputs['Base Color'],base);set_(bs.inputs['Roughness'],smooth(local,.02,.29,'Actual tender-to-aged fine twig roughness',.60,.78));bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.28
 fine=noise(rest,650.,2.,'Tiny fine twig skin grain, no coarse bark');h=mathn('ADD',mathn('MULTIPLY',fine,.45,'Subtle skin fine grain'),mathn('MULTIPLY',pores,.55,'Small shallow lenticel physical texture'),'Actual fine twig skin relief')
 bump=node('ShaderNodeBump','Submillimetre fine twig relief');bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.00022;set_(bump.inputs['Height'],h);set_(bs.inputs['Normal'],bump.outputs['Normal']);out=node('ShaderNodeOutputMaterial','Actual fine twig material output');set_(out.inputs['Surface'],bs.outputs['BSDF'])
 mesh.materials[2]=mat;return mat,old
