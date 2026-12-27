"""Original metric procedural bark refinements. No external pictures or displacement
fake. Smooth gray-brown Camellia has subtle fine mottling and small lenticels;
Rhododendron soft reddish gray-brown bark has shallow irregular flaking plates.
Native keyed tissue age and groundward stain are ordinary editable material nodes.
"""
def refine_bark(materials,index,color):
 for name,rho in (('rho_bark',True),('cam_bark',False)):
  ma=materials[index[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
  co=nd.new('ShaderNodeTexCoord');co.label='Metric bark coordinates'
  def noise(scale,detail,anis,lab):
   m=nd.new('ShaderNodeVectorMath');m.operation='MULTIPLY';m.inputs[1].default_value=anis;lk.new(co.outputs['Object'],m.inputs[0])
   n=nd.new('ShaderNodeTexNoise');n.label=lab;n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.64;lk.new(m.outputs[0],n.inputs['Vector']);return n
  def ramp(value,lo,hi,p0,p1,label):
   n=nd.new('ShaderNodeValToRGB');n.label=label;n.color_ramp.elements[0].position=p0;n.color_ramp.elements[0].color=color(lo);n.color_ramp.elements[1].position=p1;n.color_ramp.elements[1].color=color(hi);lk.new(value,n.inputs[0]);return n.outputs['Color']
  def mix(a,b,f,label):
   x=nd.new('ShaderNodeMixRGB');x.blend_type='MIX';x.label=label;lk.new(a,x.inputs[1]);lk.new(b,x.inputs[2]);
   if isinstance(f,(int,float)):x.inputs[0].default_value=f
   else:lk.new(f,x.inputs[0])
   return x.outputs['Color']
  def mul(a,v,label):
   n=nd.new('ShaderNodeMath');n.operation='MULTIPLY';n.label=label;lk.new(a,n.inputs[0]);n.inputs[1].default_value=v;return n.outputs[0]
  # Broad mottled quiet gray/brown complexion, finer vertical cambial grain.
  mottle=noise(24 if rho else 29,3.0,(1.0,1.0,.74),'Metric weathered bark mottling')
  m=mottle.outputs['Fac'];col=ramp(m,'524236' if rho else '595148','8c7863' if rho else '9a8b78',.23,.80,'Natural matte gray/tan bark flecks')
  old=bs.inputs['Base Color'].links[0].from_socket;mature=mix(old,col,.62 if rho else .55,'Mineral bark mottling')
  aniso=nd.new('ShaderNodeVectorMath');aniso.operation='MULTIPLY';aniso.inputs[1].default_value=(1.0,1.0,.66) if rho else (1.0,1.0,3.8);lk.new(co.outputs['Object'],aniso.inputs[0])
  vor=nd.new('ShaderNodeTexVoronoi');vor.label='Small irregular shallow flake seams' if rho else 'Fine understated horizontal lenticel marks';vor.voronoi_dimensions='3D';vor.feature='DISTANCE_TO_EDGE' if rho else 'F1';vor.inputs['Scale'].default_value=32 if rho else 86;lk.new(aniso.outputs[0],vor.inputs['Vector'])
  accent=ramp(vor.outputs['Distance'],'514035' if rho else '62574c','947c66' if rho else '918370',.018 if rho else .045,.11 if rho else .18,'Fine bark age texture contrast')
  mature=mix(mature,accent,.31 if rho else .29,'Subtle natural bark texture')
  # Actual V2.2 close-up showed denoised cloudy gray mottling. Add visible
  # metric, age-coherent micro-albedo in the 5–12 mm physical range rather than
  # exaggerating grooves or applying a generic photo bark material. Smooth
  # Camellia has fine short warm gray-brown speckles and faint lenticels.
  albedo_grain=noise(98 if rho else 112,2.0,(1.1,1.1,1.65) if rho else (1.0,1.0,2.1),'Fine metric bark albedo texture')
  albedo=ramp(albedo_grain.outputs['Fac'],'5b4938' if rho else '554d41','8a7764' if rho else '8e7d66',.27,.72,'Faint natural warm gray-brown bark microflecks')
  mature=mix(mature,albedo,.21 if rho else .38,'Small real-scale bark mottling; not deep cracks')
  # Age-keyed development: no live external script/driver. Old bark detail
  # emerges continuously from smoother young cambial tissue over native f1..720.
  age=nd.new('ShaderNodeValue');age.name='V22 cambial tissue maturity';age.label='Living tissue age — native keyframes';s=age.outputs[0]
  for f,x in ((1,.06),(85,.18),(180,.52),(258,.79),(365,.97),(720,1.)):
   s.default_value=x;s.keyframe_insert(data_path='default_value',frame=f)
  # Actual warm olive/reddish juvenile periderm, with quiet metric
  # mottling rather than a pale unvarying adult pole. The point attribute
  # encodes the actual source station emergence on connected native wood.
  young_noise=noise(86 if rho else 102,2.0,(1.1,1.1,.64),'Living young periderm grain')
  young=ramp(young_noise.outputs['Fac'],'4e492f' if rho else '505743','756344' if rho else '77765b',.24,.79,'Warm natural juvenile periderm')
  born=nd.new('ShaderNodeAttribute');born.attribute_name='living_tissue_birth';born.label='Actual cambial station emergence frame'
  frame=nd.new('ShaderNodeValue');frame.name='V268R native biological scene time'
  for f in (1,720):
   frame.outputs[0].default_value=float(f);frame.outputs[0].keyframe_insert(data_path='default_value',frame=f)
  # Native linear clock, not scripted expression/driver.
  for c in ma.node_tree.animation_data.action.fcurves:
   if 'V268R native biological scene time' in c.data_path:
    for kp in c.keyframe_points:kp.interpolation='LINEAR'
  delta=nd.new('ShaderNodeMath');delta.operation='SUBTRACT';lk.new(frame.outputs[0],delta.inputs[0]);lk.new(born.outputs['Fac'],delta.inputs[1])
  age_local=nd.new('ShaderNodeMapRange');age_local.clamp=True;age_local.inputs['From Min'].default_value=0.;age_local.inputs['From Max'].default_value=118. if rho else 105.;age_local.inputs['To Min'].default_value=0.;age_local.inputs['To Max'].default_value=1.;lk.new(delta.outputs[0],age_local.inputs['Value'])
  local=nd.new('ShaderNodeMath');local.operation='MULTIPLY';lk.new(age_local.outputs['Result'],local.inputs[0]);lk.new(s,local.inputs[1])
  age_col=mix(young,mature,local.outputs[0],'Station-specific cambial age and juvenile periderm')
  # Damp groundward woody root tones without turning the stem into a dark
  # painted band. Actual Object coordinates in metres, moderate natural blend.
  sep=nd.new('ShaderNodeSeparateXYZ');lk.new(co.outputs['Object'],sep.inputs['Vector'])
  z=nd.new('ShaderNodeMapRange');z.clamp=True;z.inputs['From Min'].default_value=0.;z.inputs['From Max'].default_value=.13 if rho else .095;z.inputs['To Min'].default_value=1.;z.inputs['To Max'].default_value=0.;lk.new(sep.outputs['Z'],z.inputs['Value'])
  stain=nd.new('ShaderNodeRGB');stain.outputs[0].default_value=color('4a3b2e' if rho else '53463a')
  blend=mix(age_col,stain.outputs[0],mul(z.outputs['Result'],.43 if rho else .47,'Subdued ground moisture stain'),'Groundward root bark tone');lk.new(blend,bs.inputs['Base Color'])
  prior=bs.inputs['Normal'].links[0].from_socket
  # Gentle directional surface relief at real mm scale, not heavy trunk
  # grooves, simulated flaking scales or generic marble.
  grain=noise(68 if rho else 92,2.1,(1.8,1.8,.46) if rho else (1.55,1.55,.54),'Faint axial cambial grain')
  fine=nd.new('ShaderNodeBump');fine.label='Age-coherent shallow physical bark relief';lk.new(mul(local.outputs[0],.41 if rho else .43,'Subtle mature bark relief weight'),fine.inputs['Strength']);fine.inputs['Distance'].default_value=.0020 if rho else .00145;lk.new(grain.outputs['Fac'],fine.inputs['Height']);lk.new(prior,fine.inputs['Normal'])
  edge=nd.new('ShaderNodeBump');edge.label='Small flake edge' if rho else 'Very shallow lenticel relief';lk.new(mul(local.outputs[0],.32 if rho else .26,'Small mature microrelief weight'),edge.inputs['Strength']);edge.inputs['Distance'].default_value=.0018 if rho else .00085;lk.new(vor.outputs['Distance'],edge.inputs['Height']);lk.new(fine.outputs['Normal'],edge.inputs['Normal']);lk.new(edge.outputs['Normal'],bs.inputs['Normal'])
  # Explicit editable provenance (not a claim that rendered pixels satisfy art QA).
  ma['v22_bark_model']='Gray-brown smooth mottling, subdued lenticel grain and age progression' if not rho else 'Reddish gray-brown small shallow flaky plates and age progression';ma['v22_native_age_keyframes']=6;ma['v22_metric_root_moisture_stain']=True;ma['v23_native_metric_albedo_microflecks']=True
