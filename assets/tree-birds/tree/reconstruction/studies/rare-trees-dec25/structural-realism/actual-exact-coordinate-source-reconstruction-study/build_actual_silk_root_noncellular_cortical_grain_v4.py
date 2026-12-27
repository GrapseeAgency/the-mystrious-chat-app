"""Artist correction after actual paired root scout: eliminate conspicuous
polygon/Voronoi bark networks, use actual stable physical-scale woody atlas
with fine meandering discontinuous longitudinal cork and retained sparse
lenticels. Keep old root texture graph archived and all geometry untouched.
Normal shader detail only; mature Albizia comparative optic still necessary."""
from pathlib import Path
import bpy
from build_actual_silk_root_cortical_relief_material_v1 import ROOTMAT
from author_actual_silk_cortical_bark_v2 import ATTR
MAT='Silk mature bark | fine discontinuous longitudinal cork'
def build(root):
 assert len(root.data.materials)==1 and root.data.attributes.get(ATTR) is not None and MAT not in bpy.data.materials
 old=root.data.materials[0];assert old.name==ROOTMAT;old.use_fake_user=True;m=old.copy();m.name=MAT;m.use_fake_user=False;assert m.name==MAT;root.data.materials[0]=m
 t=m.node_tree;N=t.nodes;L=t.links;p=N['Principled BSDF'];v=N['Persistent seam-free woody ring material coordinates'].outputs['Vector'];age=N['Actual native cortical age'].outputs['Red']
 def new(kind,name):assert name not in N;n=N.new(kind);n.name=name;n.label=name;assert n.name==name;return n
 def math(op,name,a,b):
  n=new('ShaderNodeMath',name);n.operation=op
  for x,s in ((a,n.inputs[0]),(b,n.inputs[1])):
   if isinstance(x,(int,float)):s.default_value=x
   else:L.new(x,s)
  return n.outputs[0]
 def vector(op,name,a,b):
  n=new('ShaderNodeVectorMath',name);n.operation=op;L.new(a,n.inputs[0]);
  if isinstance(b,tuple):n.inputs[1].default_value=b
  elif isinstance(b,(int,float)):n.inputs['Scale'].default_value=b
  else:L.new(b,n.inputs[1])
  return n.outputs['Vector']
 def noise(name,v,scale,detail,rough=.61):
  n=new('ShaderNodeTexNoise',name);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;L.new(v,n.inputs['Vector']);return n
 def ramp(name,x,lo,hi,a,b):
  n=new('ShaderNodeMapRange',name);n.clamp=True;n.interpolation_type='SMOOTHERSTEP'
  for k,val in [('From Min',lo),('From Max',hi),('To Min',a),('To Max',b)]:n.inputs[k].default_value=val
  L.new(x,n.inputs['Value']);return n.outputs['Result']
 def mix(name,f,a,b):
  n=new('ShaderNodeMixRGB',name);n.blend_type='MIX';L.new(f,n.inputs[0]);L.new(a,n.inputs[1]);n.inputs[2].default_value=b;return n.outputs[0]
 # Thin directionally elongated, irregular noise grooves rather than closed
 # polygon cells. Physical atlas coordinates: 10–25mm cross-grain domain,
 # interrupted 30–110mm longitudinal field, about 1–2.5mm dark groove.
 warp=noise('Actual fine cork meander physical 3mm warp',v,14.0,2.0)
 shift=vector('SUBTRACT','Centred non-cellular material warp',warp.outputs['Color'],(.5,.5,.5));shift=vector('SCALE','Bound actual woody material warp to 3mm',shift,.006);warped=vector('ADD','Actual stable woody atlas with fine cork meander',v,shift)
 axis=vector('MULTIPLY','Actual narrow cork grain along woody arclength',warped,(3.7,3.7,.30));grain=noise('Natural non-cellular fine longitudinal cortex grain',axis,18.0,2.0,.65).outputs['Fac']
 low=ramp('Fine cork irregular groove inner edge',grain,.37,.43,0.,1.);high=ramp('Fine cork irregular groove outer edge',grain,.43,.49,1.,0.);f=math('MULTIPLY','Small irregular non-cell-like groove field',low,high)
 patches=noise('Interrupted longitudinal cork patch density',v,24.0,2.1).outputs['Fac'];mask=ramp('Fissures break into short irregular longitudinal segments',patches,.44,.68,0.,1.);f=math('MULTIPLY','Sparse fine discontinuous mature cork grooves',f,mask)
 destination=N['Sparse natural fissure patches'];assert destination.operation=='MULTIPLY';ridge=N['Actual shallow local cork fissure field'];assert ridge.operation=='MULTIPLY'and len(ridge.inputs[0].links)==1 and ridge.inputs[0].links[0].from_node==N['Finite softly eroded cork fissure cross-section'];L.new(f,ridge.inputs[0])
 # Prior macro compared at 384² looked overoutlined. Decrease groove
 # pigment/bump strength and old broad gray micro ridge tint, not age map.
 q=N['Restrained natural cork fissure contrast'];q.inputs[1].default_value=.36
 N['Mature root irregular dark cork fissures'].inputs[2].default_value=(.079,.065,.053,1.)
 N['Restrained mature gray micro-ridge tint'].inputs[1].default_value=.075
 q=N['Irregular shallow fissures | 2.2mm bump scale'];q.inputs['Distance'].default_value=.00085;q.inputs['Strength'].default_value=.45
 q=N['Shallow natural cork micro-ridges | 1.1mm scale'];q.inputs['Distance'].default_value=.00068;q.inputs['Strength'].default_value=.34
 # Fine warm undertone locally in irregular broad bark patches; exact old
 # age and lower root moisture color source retained. No uniform painting.
 previous=p.inputs['Base Color'].links[0].from_socket;warm=noise('Natural gray brown age weathering tonal patch',v,8.3,2.7).outputs['Fac'];warm=ramp('Restrained root neutral warm mottling',warm,.32,.73,.015,.20);warm=math('MULTIPLY','Only mature old cortex warm mottling',warm,age);color=mix('Gray brown irregular mature bark tonal correction',warm,previous,(.182,.128,.089,1.));L.new(color,p.inputs['Base Color'])
 # Actual original grade lies near the narrow vertical soil datum; this
 # color weathering is NOT a claim of exact per-point terrain seating.
 # Dark earth staining at the low root ankle removes a pale exposed rim;
 # retain original source root atlas and actual near-grade geometry.
 geo=new('ShaderNodeNewGeometry','Actual current physical low root position');sep=new('ShaderNodeSeparateXYZ','Near original rooted grade vertical weathering');L.new(geo.outputs['Position'],sep.inputs['Vector']);grade=ramp('Narrow near-grade natural earth root staining',sep.outputs['Z'],-.025,.070,.72,0.);irregular=noise('Irregular moist soil contact pockets',v,23.0,2.3).outputs['Fac'];irregular=ramp('Variable organic near-grade staining',irregular,.25,.73,.23,.81);grade=math('MULTIPLY','Localized restrained mature root soil pigment',grade,irregular);color=mix('Natural darkened cork at original rooted grade',grade,color,(.094,.071,.048,1.));L.new(color,p.inputs['Base Color'])
 m.diffuse_color=(.171,.142,.119,1.);return m
