"""Camellia japonica fleshy single-flower surface, actual local corolla fields.
No image or hair proxy. Existing native opening/senescence clocks drive the
corolla; wound color is a small spatial edge effect, not uniform maroon paint."""
# Pigment and vein parameters live in petal-local UV; the underlying V1
# solid shell and native opening/senescence fields stay exact.
VEIN_CENTERS=(0.,-.28,.31,-.62,.65)
VEIN_WIDTH=.012
VEIN_SMALL_WEIGHT=.052
PALE_THROAT_MAX=.73
EDGE_ROSE_MAX=.24
# Existing native normalized member senescence field is identical through
# actual last attached pose and first detached donor pose. No ground timer.
DRY_PATCH_MAX=.29
WATER_SOAK_MAX=.19
FRESH_TRANSMISSION=.085
AGED_TRANSMISSION=.030

def refine_camellia_flower_surface(materials,M,color):
 for name,base,tip,faded,rough in (
   ('cam_petal','b44663','d97591','a77a61',.37),
   ('cam_petal_light','c25876','e48ca4','b18a72',.36),
   ('cam_petal_back','b65d77','d7869b','a57b67',.47)):
  ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
  def node(t,label):
   n=nd.new(t);n.label=label;return n
  def inp(n,k,v):
   if isinstance(v,(float,int,tuple)):n.inputs[k].default_value=v
   else:lk.new(v,n.inputs[k])
  def calc(op,x,y,label):
   n=node('ShaderNodeMath',label);n.operation=op;inp(n,0,x);inp(n,1,y);return n.outputs[0]
  def span(x,a,b,c,d,label):
   n=node('ShaderNodeMapRange',label);n.clamp=True
   n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;lk.new(x,n.inputs['Value']);return n.outputs['Result']
  def rgb(h,label):
   n=node('ShaderNodeRGB',label);n.outputs[0].default_value=color(h);return n.outputs[0]
  def mix(x,y,f,label):
   n=node('ShaderNodeMixRGB',label);inp(n,0,f);inp(n,1,x);inp(n,2,y);return n.outputs[0]
  def noise(q,scale,detail,label):
   n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.57;lk.new(q,n.inputs['Vector']);return n.outputs['Fac']
  uv=node('ShaderNodeAttribute','Actual single petal local uv');uv.attribute_name='cam_petal_uv'
  metre=node('ShaderNodeAttribute','Actual petal metric surface coordinates');metre.attribute_name='cam_petal_metres'
  split=node('ShaderNodeSeparateXYZ','Actual corolla base and edge');lk.new(uv.outputs['Vector'],split.inputs[0]);u,v=split.outputs['X'],split.outputs['Y']
  side=calc('ABSOLUTE',v,0.,'Petal margin distance')
  phase=split.outputs['Z']
  # Warm pale petal bases around actual central staminal column, rising into
  # a rose-pink blade. Individual petal age remains the existing native field.
  pale='f1c5c5' if name!='cam_petal_back' else 'dfb0b7'
  outer='a63b5a' if name!='cam_petal_light' else 'b95072'
  color0=mix(rgb(base,'Living rose pigment'),rgb(tip,'Soft lit pink shoulder'),span(u,.20,.70,.21,.81,'Fresh shoulder gradient'),'Soft fleshy petal gradient')
  throat=span(u,.025,.52,PALE_THROAT_MAX,0.,'Pale throat around actual staminal column')
  center=span(side,.16,.88,1.,.40,'Centerward diffuse pigment')
  color0=mix(color0,rgb(pale,'Warm translucent pale pink center'),calc('MULTIPLY',throat,center,'Pale center concentrated along petal base'),'Pale central flower bowl')
  # Fine local anisotropic variation follows the physical petal rather than
  # a world texture. Microstriae are quiet and do not resemble painted stripes.
  stretch=node('ShaderNodeVectorMath','Thin local petal fiber coordinates');stretch.operation='MULTIPLY';lk.new(metre.outputs['Vector'],stretch.inputs[0]);stretch.inputs[1].default_value=(.38,2.8,1.2)
  grain=noise(stretch.outputs[0],820,2.0,'Fine local petal microstriae')
  pigment=noise(metre.outputs['Vector'],116,2.3,'Uneven soft marginal rose pigment')
  edge0=calc('MAXIMUM',span(u,.76,.98,0.,1.,'Distal petal tissue'),span(side,.68,.99,0.,1.,'Lateral petal tissue'),'Actual irregular petal rim')
  edge_strength=calc('MULTIPLY',edge0,span(pigment,.19,.82,.035,EDGE_ROSE_MAX,'Faint uneven margin pigmentation'),'Diffuse irregular living pink edge')
  color0=mix(color0,rgb(outer,'Localized warmer rose perimeter'),edge_strength,'Uneven soft petal edge, not outline')
  # Five shallow radial vascular strands branch outward toward the blade.
  # Their positions use actual local UV; phase causes gentle individually
  # different waviness. They feather away near base and edge.
  fan=span(u,.08,.81,.36,1.,'Longitudinal vascular fan width')
  waves=calc('ADD',calc('MULTIPLY',u,8.6,'Vein longitudinal slope'),calc('MULTIPLY',phase,6.28318530718,'Per-petal phase'),'Individual vein wandering')
  perturb=calc('MULTIPLY',calc('SINE',waves,0.,'Fine sinuous vein'),.013,'Restrained local meander')
  vv=calc('ADD',v,perturb,'Gently meandering local lateral coordinate')
  strands=0.
  for j,center0 in enumerate(VEIN_CENTERS):
   cc=calc('MULTIPLY',fan,center0,'Radial vein diverges from corolla base')
   d=calc('SUBTRACT',vv,cc,'Distance to longitudinal vein')
   sq=calc('MULTIPLY',d,d,'Squared vein distance')
   exponent=calc('MULTIPLY',sq,-1./(VEIN_WIDTH*(1.20 if j==0 else 1.))**2,'Fine tapered vascular strand')
   line=calc('EXPONENT',exponent,0.,'Diffuse vascular strand cross section')
   if j!=0:line=calc('MULTIPLY',line,.67 if j<3 else .46,'Secondary fine vein')
   strands=calc('MAXIMUM',strands,line,'Individual delicate veins')
  along=calc('MULTIPLY',span(u,.045,.18,0.,1.,'Veins emerge gradually from pale base'),span(u,.74,.985,1.,0.,'Vein fades into margin'),'Natural vein taper')
  veins=calc('MULTIPLY',strands,along,'Actual local longitudinal vascular mask')
  color0=mix(color0,rgb('efb0bc','Near-translucent vein tissue'),calc('MULTIPLY',veins,VEIN_SMALL_WEIGHT,'Subtle vascular color'),'Soft longitudinal petal veins')
  color0=mix(color0,rgb(tip,'Pale subtle petal fiber'),calc('MULTIPLY',grain,.075,'Understated petal microstriae color'),'Living soft variation')
  old=node('ShaderNodeAttribute','Existing native Camellia corolla senescence');old.attribute_name='native_senescence_amount';progress=old.outputs['Fac']
  edge=calc('MAXIMUM',span(u,.76,1.,0.,1.,'Distal edge'),span(side,.73,1.,0.,1.,'Lateral edge'),'Only actual petal margins')
  late=span(progress,.38,1.,0.,1.,'Late existing senescence clock')
  # Uneven edge-first water loss. The same local pigment/metric field
  # follows the actual joined corolla when it detaches; never switch to a
  # brown replacement material or introduce a new landing clock.
  weather=noise(metre.outputs['Vector'],187,2.5,'Localized uneven cell oxidation')
  fineweather=noise(metre.outputs['Vector'],860,2.0,'Fine delicate late petal tissue')
  edge_uneven=span(weather,.18,.83,.36,.92,'Irregular faded edge, no uniform brown outline')
  discolour=calc('MULTIPLY',calc('MULTIPLY',edge,late,'Edge-first natural loss of turgor'),edge_uneven,'Localized muted dry-margin color')
  color0=mix(color0,rgb('9e5262','Muted older rose'),calc('MULTIPLY',progress,.23,'Subtle bloom-wide aging'),'Old flower remains rose until release')
  final=mix(color0,rgb(faded,'Small warm tan-pink dry margin'),discolour,'Age-dependent irregular edge fading')
  verylate=span(progress,.60,1.,0.,1.,'Existing late member aging field')
  # A few darkened water-soaked cell patches in older fleshy petals.
  # Pale and brown dry patches remain restricted to the real margin.
  soaked=calc('MULTIPLY',span(weather,.52,.82,0.,1.,'Sparse translucent cell patches'),span(fineweather,.20,.79,.35,1.,'Soft irregular patch boundary'),'Subtle blotchy old petal cells')
  soaked=calc('MULTIPLY',soaked,verylate,'Only genuinely senescing corolla tissue')
  final=mix(final,rgb('945665' if name!='cam_petal_back' else '916272','Soft old rose-tissue staining'),calc('MULTIPLY',soaked,WATER_SOAK_MAX,'Very restrained water-soaked stain'),'Small irregular rose-bruised cells')
  dry=calc('MULTIPLY',span(weather,.61,.90,0.,1.,'Flecked dried margin'),calc('MULTIPLY',edge,verylate,'Real late outer edge'),'Small dry tissue islands')
  final=mix(final,rgb('bc987e','Pale warm desiccated petal fibers'),calc('MULTIPLY',dry,DRY_PATCH_MAX,'Restrained late dry patches'),'Gentle tan dried margins')
  lk.new(final,bs.inputs['Base Color'])
  roughness=span(progress,0.,1.,rough,min(.70,rough+.18),'Soft satin to dull aged petal')
  roughness=calc('MINIMUM',calc('ADD',roughness,calc('MULTIPLY',dry,.11,'Drier margin scatters more light'),'Local weathered roughness'),.82,'Bounded non-glossy aged tissue')
  lk.new(roughness,bs.inputs['Roughness'])
  lk.new(span(progress,0.,1.,.31,.22,'Less specular after turgor loss'),bs.inputs['Specular IOR Level'])
  if 'Coat Weight'in bs.inputs:lk.new(span(progress,0.,1.,.035,.009,'Soft living satin fades naturally'),bs.inputs['Coat Weight'])
  # Thin coloured diffuse transmission plus short-distance subsurface
  # scattering. No transparent alpha, fake glass or transmissive shell.
  lk.new(span(progress,0.,1.,.115,.037,'Loss of moist subsurface scattering'),bs.inputs['Subsurface Weight'])
  if 'Subsurface Scale'in bs.inputs:bs.inputs['Subsurface Scale'].default_value=.00085
  if 'Subsurface Radius'in bs.inputs:bs.inputs['Subsurface Radius'].default_value=(.36,.22,.15)
  tr=next(q for q in nd if q.bl_idname=='ShaderNodeBsdfTranslucent')
  mx=next(q for q in nd if q.bl_idname=='ShaderNodeMixShader')
  lk.new(final,tr.inputs['Color'])
  transmission=span(progress,0.,1.,FRESH_TRANSMISSION,AGED_TRANSMISSION,'Living petal diffuse transmission declines gently')
  transmission=calc('MULTIPLY',transmission,span(dry,0.,1.,1.,.55,'Dry edge scatters little transmitted light'),'Same aged tissue transmission on tree and ground')
  lk.new(transmission,mx.inputs[0])
  micro=noise(metre.outputs['Vector'],1850,1.8,'Minute natural petal surface')
  bump=node('ShaderNodeBump','Soft fleshy microrelief');bump.inputs['Distance'].default_value=.000065;bump.inputs['Strength'].default_value=.10;height=calc('ADD',micro,calc('MULTIPLY',veins,.15,'Very gentle vascular relief'),'Combined microstriae and physical scale vein relief');lk.new(height,bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
  ma['cam_natural_corolla_surface']='Fleshy single species petals, pale center, subtle individual longitudinal veins and diffuse pink margins, irregular fading and colored diffuse transmission driven only by existing native member age'
