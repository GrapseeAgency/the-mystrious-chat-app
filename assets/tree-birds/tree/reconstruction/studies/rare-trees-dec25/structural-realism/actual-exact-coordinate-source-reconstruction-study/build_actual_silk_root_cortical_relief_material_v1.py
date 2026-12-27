"""Actual root0 mature Silk cortex macro relief material layer. Preserve
prior exact stable root cortical atlas, physical age clock, underlying
bark color and actual material scar graph if already present. Add
species-plausible irregular shallow longitudinal cork fissures, sparse
transverse lenticels and soil-contact moisture, all physically scaled.
Bump is real normal shading microrelief, not claimed mesh displacement.
Native/optical and ecological material comparison required."""
from pathlib import Path
import bpy
D=Path(__file__).resolve().parent
from author_actual_silk_cortical_bark_v2 import ATTR,MAT
ROOTMAT='Silk mature root cortex | irregular cork relief'
def build(root):
 assert len(root.data.materials)==1 and ROOTMAT not in bpy.data.materials
 old=root.data.materials[0];assert old.name in (MAT,'Silk cortical root | two actual aging twig scars')and old.use_nodes and root.data.attributes.get(ATTR) is not None
 m=old.copy();m.name=ROOTMAT;assert m.name==ROOTMAT;root.data.materials[0]=m
 t=m.node_tree;N=t.nodes;L=t.links;p=N['Principled BSDF'];atlas=N['Persistent seam-free woody ring material coordinates'];age=N['Actual native cortical age'].outputs['Red'];v=atlas.outputs['Vector']
 assert len(p.inputs['Base Color'].links)==1 and len(p.inputs['Normal'].links)==1
 base=p.inputs['Base Color'].links[0].from_socket;prior_normal=p.inputs['Normal'].links[0].from_socket
 def node(kind,name):
  assert name not in N;n=N.new(kind);n.name=name;n.label=name;return n
 def math(op,name,a,b):
  n=node('ShaderNodeMath',name);n.operation=op
  for x,s in ((a,n.inputs[0]),(b,n.inputs[1])):
   if isinstance(x,(int,float)):s.default_value=x
   else:L.new(x,s)
  return n.outputs[0]
 def ramp(x,lo,hi,a,b,name):
  n=node('ShaderNodeMapRange',name);n.clamp=True;n.interpolation_type='SMOOTHERSTEP'
  n.inputs['From Min'].default_value=lo;n.inputs['From Max'].default_value=hi;n.inputs['To Min'].default_value=a;n.inputs['To Max'].default_value=b;L.new(x,n.inputs['Value']);return n.outputs['Result']
 def noise(vec,s,detail,name):
  n=node('ShaderNodeTexNoise',name);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.62;L.new(vec,n.inputs['Vector']);return n.outputs['Fac']
 def mix(f,a,b,name):
  n=node('ShaderNodeMixRGB',name);n.blend_type='MIX';L.new(f,n.inputs[0])
  for x,s in ((a,n.inputs[1]),(b,n.inputs[2])):
   if isinstance(x,tuple):s.default_value=x
   else:L.new(x,s)
  return n.outputs[0]
 def stretch(vec,scale,name):
  n=node('ShaderNodeVectorMath',name);n.operation='MULTIPLY';n.inputs[1].default_value=scale;L.new(vec,n.inputs[0]);return n.outputs['Vector']
 def bump(height,normal,strength,distance,name):
  b=node('ShaderNodeBump',name);b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=distance;L.new(height,b.inputs['Height']);L.new(normal,b.inputs['Normal']);return b.outputs['Normal']
 # Actual mature Silk bark is comparatively smooth; narrow, sparse surface
 # cork fissures rather than deep generic oak-like plates. In mature rest
 # coordinates feature width is millimetric, longitudinal length 0.1–0.2m.
 longitudinal=stretch(v,(1.,1.,.23),'Root cork natural longitudinal grain direction')
 vor=node('ShaderNodeTexVoronoi','Sparse irregular shallow longitudinal cork boundaries');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=23.;vor.inputs['Randomness'].default_value=.86;L.new(longitudinal,vor.inputs['Vector'])
 fissure=ramp(vor.outputs['Distance'],.012,.070,1.,0.,'Finite softly eroded cork fissure cross-section')
 patch=noise(v,7.2,2.4,'Irregular mature root bark weathered patches')
 oldage=math('MULTIPLY','Old mature cork only',age,age)
 active=math('MULTIPLY','Sparse natural fissure patches',ramp(patch,.35,.64,0.,1.,'Fissure density varies by bark patch'),oldage)
 fissure=math('MULTIPLY','Actual shallow local cork fissure field',fissure,active)
 grain=noise(longitudinal,31.,2.5,'Fine anisotropic cork micro-ridges')
 color=mix(math('MULTIPLY','Restrained natural cork fissure contrast',fissure,.58),base,(.076,.067,.054,1.),'Mature root irregular dark cork fissures')
 ridges=math('MULTIPLY','Restrained mature gray micro-ridge tint',grain,.12);color=mix(math('MULTIPLY','Only old bark micro-ridge tint',ridges,oldage),color,(.225,.211,.190,1.),'Weathered gray-brown cortical grain')
 # Secondary sparse transverse lenticel dashes visible beneath root macro
 # light; existing old fine lenticels and exact age shader remain.
 transverse=stretch(v,(1.,1.,2.7),'Cork lenticel transverse aspect')
 lent=node('ShaderNodeTexVoronoi','Sparse actual broader shallow cork lenticels');lent.feature='F1';lent.distance='EUCLIDEAN';lent.inputs['Scale'].default_value=39.;lent.inputs['Randomness'].default_value=1.;L.new(transverse,lent.inputs['Vector'])
 dash=ramp(lent.outputs['Distance'],.035,.12,1.,0.,'Millimetric transverse localized cork dash')
 density=ramp(noise(v,18.,1.5,'Patchy broader lenticel density'),.46,.72,0.,1.,'Natural irregular dash coverage')
 dash=math('MULTIPLY','Sparse old cork dash density',math('MULTIPLY','Dash pattern',dash,density),oldage)
 color=mix(math('MULTIPLY','Subtle transverse cork pigmentation',dash,.51),color,(.067,.059,.049,1.),'Physically scaled dark lenticel contrast')
 # Ground-contact rest arclength is actual root atlas coordinate, no
 # generic world-Z texture projection or arbitrary hidden old geometry.
 sep=node('ShaderNodeSeparateXYZ','Actual root arclength versus soil influence');L.new(v,sep.inputs['Vector'])
 moist=ramp(sep.outputs['Z'],-.19,.14,.75,0.,'Irregular darker moist soil contact transition');moist=math('MULTIPLY','Moist root microsites',moist,noise(v,14.,2.,'Nonuniform retained soil moisture imprint'))
 color=mix(moist,color,(.103,.096,.080,1.),'Moist gray-brown root skin without painted bands');L.new(color,p.inputs['Base Color'])
 # Positive height field ridges and negative fissures; inherited fine
 # normal detail plus shallow mm-scaled bumps, no exaggerated deep bark.
 relief=math('SUBTRACT','Cork shallow groove relief',1.,fissure)
 normal=bump(grain,prior_normal,.31,.0011,'Shallow natural cork micro-ridges | 1.1mm scale')
 normal=bump(relief,normal,.55,.0022,'Irregular shallow fissures | 2.2mm bump scale')
 normal=bump(dash,normal,.44,.00075,'Submillimetric raised transverse lenticels')
 L.new(normal,p.inputs['Normal'])
 rough=math('ADD','Natural irregular bark roughness',math('MULTIPLY','Cork roughness microtexture',grain,.11),.73);rough=math('SUBTRACT','Moist lower root less chalky',rough,math('MULTIPLY','Restricted moisture roughness',moist,.12));L.new(rough,p.inputs['Roughness'])
 m.diffuse_color=(.19,.168,.145,1.)
 return m
