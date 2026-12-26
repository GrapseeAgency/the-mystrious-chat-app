"""Species-specific material-only native Blender shader construction.
All geometry and simulation are deliberately outside this file. Native
nodes use exact stationary material coordinates plus two source-age
custom scalar channels, never geometry displacement or global season.
Color values are an illustrative reference-informed sRGB palette converted
to linear RGB, not measured botanical reflectance.
"""
import math
AGE='Living_periderm_age'
THICK='Living_periderm_body_response'
REST='Living periderm fixed mature XYZ'
AXIAL='Living periderm fixed curved station'
LOCAL='Living periderm exact local normal budget'
def rgba(hexstr):
 c=[int(hexstr[i:i+2],16)/255 for i in (0,2,4)]
 return (*[v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c],1.)
def node(N,t,label):
 x=N.new(t);x.name=label;x.label=label;return x
def mul(N,L,a,b,n):
 q=node(N,'ShaderNodeMath',n);q.operation='MULTIPLY';L.new(a,q.inputs[0])
 if isinstance(b,(int,float)):q.inputs[1].default_value=b
 else:L.new(b,q.inputs[1])
 return q.outputs[0]
def vmul(N,L,v,scale,n):
 q=node(N,'ShaderNodeVectorMath',n);q.operation='MULTIPLY';L.new(v,q.inputs[0]);q.inputs[1].default_value=scale;return q.outputs[0]
def noise(N,L,v,scale,n,detail=2.5,rough=.64):
 q=node(N,'ShaderNodeTexNoise',n);q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough
 L.new(vmul(N,L,v,scale,n+' metric direction'),q.inputs['Vector'])
 return q.outputs['Fac']
def attr(N,name,type,label):
 q=node(N,'ShaderNodeAttribute',label);q.attribute_name=name;q.attribute_type=type;return q
def ramp(N,L,x,n,lo,hi,a,b):
 q=node(N,'ShaderNodeValToRGB',n)
 e=q.color_ramp.elements;e[0].position=lo;e[0].color=a;e[1].position=hi;e[1].color=b;L.new(x,q.inputs[0]);return q.outputs[0]
def rgbmix(N,L,fac,x,y,n,mode='MIX'):
 q=node(N,'ShaderNodeMixRGB',n);q.blend_type=mode;L.new(fac,q.inputs[0])
 for key,v in ((1,x),(2,y)):
  if isinstance(v,tuple):q.inputs[key].default_value=v
  else:L.new(v,q.inputs[key])
 return q.outputs['Color']
def const(N,v,label):
 q=node(N,'ShaderNodeValue',label);q.outputs[0].default_value=v;return q.outputs[0]
def scalar_range(N,L,v,n,lo,hi,l,r):
 q=node(N,'ShaderNodeMapRange',n);q.clamp=True;q.inputs['From Min'].default_value=lo;q.inputs['From Max'].default_value=hi;q.inputs['To Min'].default_value=l;q.inputs['To Max'].default_value=r;L.new(v,q.inputs['Value']);return q.outputs['Result']
def bump(N,L,h,gain,previous,dist,strength,label):
 q=node(N,'ShaderNodeBump',label);q.inputs['Distance'].default_value=dist
 L.new(mul(N,L,gain,strength,label+' bounded strength'),q.inputs['Strength']);L.new(h,q.inputs['Height'])
 if previous is not None:L.new(previous,q.inputs['Normal'])
 return q.outputs['Normal']
def build(D,slug,kind):
 assert slug in ('jac','silk')and kind in ('root','body','twig')
 silk=slug=='silk';root=kind=='root';twig=kind=='twig'
 name=('Silk'if silk else'Provisional Jac')+' • living periderm '+kind+' • source age v1'
 assert name not in D.materials
 m=D.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear()
 pr=node(N,'ShaderNodeBsdfPrincipled','Living opaque outer tissue');out=node(N,'ShaderNodeOutputMaterial','Original opaque surface only')
 L.new(pr.outputs['BSDF'],out.inputs['Surface'])
 pr.inputs['Metallic'].default_value=0.;pr.inputs['Alpha'].default_value=1.;pr.inputs['IOR'].default_value=1.45
 if silk:
  # Selected palette expressed as literal sRGB hex
  young='805C3A'if root else('79944F'if twig else'849951')
  old='746457'if root else('8B8070'if twig else'84796C')
  dark='5B5148';light='B9AD9A';lenticel_dark='574A3C';lenticel_light='B9A287'
  young_value=.62
 else:
  young='886546'if root else('80955E'if twig else'80945F')
  old='756356'if root else('969081'if twig else'81766D')
  dark='554D45';light='B4A494';lenticel_dark='6C645B';lenticel_light='B6AE9F'
  young_value=.65
 # Body/root maturity does not inherit an unrelated spring leaf tint.
 # Root tissue is never photosynthetic green in the candidate.
 age=attr(N,AGE,'OBJECT','Actual axis time since living emergence').outputs['Fac']
 thick=attr(N,THICK,'OBJECT','Actual source physical body radius response').outputs['Fac']
 local=attr(N,LOCAL,'GEOMETRY','Exact every-date local ring relief ceiling').outputs['Fac']
 rest=attr(N,REST,'GEOMETRY','Shared native mature rest-space').outputs['Vector']
 axial=attr(N,AXIAL,'GEOMETRY','Real curved material station').outputs['Vector']
 g=mul(N,L,mul(N,L,age,thick,'Existing living tissue maturity × radius'),local,'Conservative actual local tissue normal response')
 base=rgbmix(N,L,age,rgba(young),rgba(old),'Living green shoot to persistent age-brown periderm')
 # The same rest-coordinate pigment noise carries across adjacent native
 # trunk/root/primary overlaps, and cannot swim through current growth.
 blotch=noise(N,L,rest,(7.,7.,6.)if silk else(13.,13.,11.),'Mottled stationary outer tissue',3.1,.62)
 shade=ramp(N,L,blotch,'Subdued species bark tones',.20,.79,rgba(dark),rgba(light))
 pigmentation=mul(N,L,age,.27 if silk else .34,'Mottles emerge gradually with tissue')
 col=rgbmix(N,L,pigmentation,base,shade,'Stationary heterogeneous mature outer tissue')
 longitudinal=noise(N,L,axial,(52.,52.,9.)if silk else(43.,43.,12.),'Shallow directional grain',2.6,.64)
 if silk:
  # Thin mostly smooth gray-brown outer tissue. Do not impose deep plates
  # or cracks. The small transverse pore pattern is intentionally sparse.
  s=noise(N,L,axial,(110.,110.,530.)if not twig else(165.,165.,730.),'Transverse elongated lenticels',2.,.57)
  pores=scalar_range(N,L,s,'Sparse tissue pores',.70,.83,0.,1.)
  porecolor=ramp(N,L,s,'Small warm pore marks',.73,.86,rgba(lenticel_dark),rgba(lenticel_light))
  porealpha=mul(N,L,mul(N,L,age,pores,'Age-dependent lenticel visibility'),.08 if root else(.25 if twig else .32),'Restrained small pore color')
  col=rgbmix(N,L,porealpha,col,porecolor,'Botanical lenticel pigment')
  normal=bump(N,L,blotch,g,None,.0004,.25,'Nearly smooth gray-brown surface')
  normal=bump(N,L,longitudinal,g,normal,.0002,.25,'Very shallow directional relief')
  normal=bump(N,L,pores,g,normal,.0002,.25,'Small raised transverse pores')
  nominal=.00020
 else:
  # Older Jacaranda cuspidifolia described with brown-gray small
  # irregular flakes/fissures; not Albizia's conspicuous lenticels.
  # Fissure field is subdued and optically gated off very slender shoots.
  v=node(N,'ShaderNodeTexVoronoi','Fine irregular mature bark plates')
  v.voronoi_dimensions='3D';v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=1.
  L.new(vmul(N,L,axial,(31.,31.,23.),'Small asymmetric plate axes'),v.inputs['Vector'])
  edge=scalar_range(N,L,v.outputs['Distance'],'Shallow fine fissure center',.025,.085,1.,0.)
  relief=mul(N,L,g,1.,'Source actual tissue permits fissure shading')
  edgealpha=mul(N,L,mul(N,L,edge,relief,'Real local thickness controls fissure contrast'),.37 if not twig else .15,'Quiet mature fissure color')
  col=rgbmix(N,L,edgealpha,col,rgba(dark),'Subtle brown-gray fissure pigment')
  s=noise(N,L,axial,(200.,200.,420.),'Small uncommon twig pore pattern',2.,.60)
  pores=scalar_range(N,L,s,'Inconspicuous whitish punctae',.79,.90,0.,1.)
  porealpha=mul(N,L,mul(N,L,age,pores,'Sparse pore age response'),.07 if twig else .04,'Inconspicuous pale lenticel pigment')
  col=rgbmix(N,L,porealpha,col,rgba(lenticel_light),'Small pale bark punctae')
  # The normal sign points into the small fissure; use plate interior height.
  interior=scalar_range(N,L,v.outputs['Distance'],'Low edge to shallow plate interior',.025,.085,0.,1.)
  normal=bump(N,L,interior,g,None,.0015,.30,'Shallow irregular plate relief')
  normal=bump(N,L,longitudinal,g,normal,.00060,.25,'Fine directional bark surface')
  normal=bump(N,L,pores,g,normal,.00025,.20,'Very small sparse surface pores')
  nominal=.00065
 L.new(col,pr.inputs['Base Color']);L.new(normal,pr.inputs['Normal'])
 L.new(scalar_range(N,L,age,'Mature tissue roughness',0.,1.,young_value,.73 if silk else .82),pr.inputs['Roughness'])
 assert not out.inputs['Displacement'].is_linked and not out.inputs['Volume'].is_linked
 m.diffuse_color=rgba(old)
 m['native_optical_nominal_stack_distance_strength_m']=nominal
 m['species_morphology_scope']='smooth gray-brown blotches and transverse lenticels'if silk else'provisional thin irregular gray-brown flakes and inconspicuous twig lenticels'
 return m
