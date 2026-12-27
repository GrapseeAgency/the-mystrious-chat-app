"""Rhododendron arboreum crimson fused bell material, actual local gland/pouch
coordinates. Botanical art calibration, no external image or hair proxy."""
# Preserve the W5 actual five physical pouches, and avoid treating the
# entire throat as a flat black disk. Color only, not altered geometry.
POUCH_PIGMENT_MAX=.54
FLECK_PIGMENT_MAX=.29
VEIN_COLOR_MAX=.055
WARM_THROAT_MAX=.48
BELL_RIM_DRY_MAX=.38
BELL_CELL_STAIN_MAX=.17
BELL_FRESH_TRANSMISSION=.078
BELL_OLD_TRANSMISSION=.025

def refine_rhododendron_flower_surface(materials,M,color):
 for name,inside in (('rho_petals',False),('rho_petals_inside',True),('rho_throat',True),('rho_fleck',True)):
  ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
  def node(t,label):
   n=nd.new(t);n.label=label;return n
  def inp(n,k,v):
   if isinstance(v,(int,float,tuple)):n.inputs[k].default_value=v
   else:lk.new(v,n.inputs[k])
  def calc(op,x,y,label):
   n=node('ShaderNodeMath',label);n.operation=op;inp(n,0,x);inp(n,1,y);return n.outputs[0]
  def span(x,a,b,c,d,label):
   n=node('ShaderNodeMapRange',label);n.clamp=True;n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;lk.new(x,n.inputs['Value']);return n.outputs['Result']
  def rgb(h,label):
   n=node('ShaderNodeRGB',label);n.outputs[0].default_value=color(h);return n.outputs[0]
  def mix(x,y,f,label):
   n=node('ShaderNodeMixRGB',label);inp(n,0,f);inp(n,1,x);inp(n,2,y);return n.outputs[0]
  def noise(q,s,d,label):
   n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=.58;lk.new(q,n.inputs['Vector']);return n.outputs['Fac']
  field=node('ShaderNodeAttribute','Real axial and periodic five-pouch coordinate');field.attribute_name='rho_bell_uv'
  metre=node('ShaderNodeAttribute','Real individual floral local metres');metre.attribute_name='rho_bell_metres'
  split=node('ShaderNodeSeparateXYZ','Actual fivefold periodic corolla field');lk.new(field.outputs['Vector'],split.inputs[0]);t,cos5,sin5=split.outputs['X'],split.outputs['Y'],split.outputs['Z']
  base=rgb('b22e39' if inside else 'a51f30','Warm basal crimson')
  lip=rgb('e3545a' if inside else 'cc3441','Living vivid red lobes')
  col=mix(base,lip,span(t,.05,.92,.04,.94,'Natural basal-to-lobe red'),'Tubular bell color gradient')
  if inside:
   # The bell interior catches diffuse light along the upper funnel.
   throat=calc('MULTIPLY',span(t,.09,.32,0.,1.,'Diffuse throat warming from actual pouch base'),span(t,.57,.94,1.,0.,'Warm throat fades into red lip'),'Soft warm pink central funnel')
   col=mix(col,rgb('e67e7c','Warm coral-pink interior tissue'),calc('MULTIPLY',throat,WARM_THROAT_MAX,'Moderate diffuse throat pigment'),'Natural illuminated central funnel')
  fib=node('ShaderNodeVectorMath','Fine individual corolla wall striae');fib.operation='MULTIPLY';lk.new(metre.outputs['Vector'],fib.inputs[0]);fib.inputs[1].default_value=(1.8,1.8,.48)
  grain=noise(fib.outputs[0],780,2.,'Subtle fine corolla fiber')
  col=mix(col,rgb('d64a52','Pale red microvariation'),calc('MULTIPLY',grain,.065,'Quiet epidermal color'),'Living red tissue variation')
  # Five-fold periodic fields are stored by actual W5 geometry, making
  # seam-free local pigment at every one of the physical gland pouches.
  # Delicate longitudinal vascular lines run upward along fused lobes.
  angular_waver=calc('MULTIPLY',sin5,calc('MULTIPLY',span(grain,.12,.88,-.08,.08,'Tiny local vein wander'),span(t,.10,.80,0.,1.,'Increasing vein wander toward lobe'),'Soft vascular sinuosity'),'Fivefold seam-free wandering')
  axial=calc('ADD',cos5,angular_waver,'Actual lobe radial axis')
  central=span(axial,.90,.997,0.,1.,'Fine lobe-centered vein')
  secondary=span(calc('ABSOLUTE',sin5,0.,'Intervening vascular sector'),.975,.999,0.,.40,'Very faint secondary veins')
  vein=calc('MAXIMUM',central,secondary,'Delicate five-lobe vascular pattern')
  vein=calc('MULTIPLY',vein,calc('MULTIPLY',span(t,.13,.32,0.,1.,'Veins emerge in upper funnel'),span(t,.76,.98,1.,0.,'Veins dissolve into lobe margin'),'Longitudinal vein fade'),'Only free funnel tissue')
  col=mix(col,rgb('ef8a87' if inside else 'df5f65','Quiet translucent vascular color'),calc('MULTIPLY',vein,VEIN_COLOR_MAX,'Subtle vascular pigment'),'Natural fine radial vein')
  if inside:
   angular=span(cos5,.57,.98,0.,1.,'Actual five pouch centers')
   basal=calc('MULTIPLY',span(t,.025,.13,0.,1.,'Pouch base fade'),span(t,.29,.47,1.,0.,'Pouch upper fade'),'Localized basal nectar-guide marks')
   pouch=calc('MULTIPLY',angular,basal,'Dark warm maroon pigment aligned with physical pouch')
   grain2=noise(metre.outputs['Vector'],1250,1.6,'Fine dark floral freckles')
   ragged=span(grain2,.24,.78,.60,1.,'Diffuse naturally mottled nectar-guide outline')
   pouch=calc('MULTIPLY',pouch,ragged,'Irregular soft pouch pigment boundary')
   col=mix(col,rgb('742332','Deep warm maroon nectar-guide tissue'),calc('MULTIPLY',pouch,POUCH_PIGMENT_MAX,'Localized darkened physical pouch, never black hole'),'Quiet dark basal nectary marks')
   freckles=calc('MULTIPLY',span(grain2,.72,.88,0.,1.,'Sparse tiny freckles'),calc('MULTIPLY',span(t,.15,.28,0.,1.,'Guide fleck lower fade'),span(t,.49,.72,1.,0.,'No distal lobe speckle'),'Actual inner throat fleck zone'),'Small dark inner throat flecks')
   freckles=calc('MULTIPLY',freckles,span(cos5,.15,.90,.15,1.,'Freckles near actual nectary axes'),'Sparse localized throat guide pigment')
   col=mix(col,rgb('8d3442','Warm muted tiny guide flecks'),calc('MULTIPLY',freckles,FLECK_PIGMENT_MAX,'Very subtle local fleck contrast'),'Delicate dark guide freckles')
  sen=node('ShaderNodeAttribute','Existing local member senescence clock');sen.attribute_name='native_senescence_amount';age=sen.outputs['Fac']
  # Each genuine five-lobed bell has its own existing normalized age.
  # Retained bells can still be red while one earlier member loses turgor.
  # Last-attached and detached members use the same real material/UV/age.
  col=mix(col,rgb('973e46','Subdued older crimson'),calc('MULTIPLY',age,.24,'Preserve red aging corolla'),'Gentle whole bell color aging')
  rim=span(t,.72,1.,0.,1.,'Actual distal free lobe edge')
  late=span(age,.40,1.,0.,1.,'Existing late local member age')
  weather=noise(metre.outputs['Vector'],198,2.4,'Irregular aging within each actual bell')
  fineweather=noise(metre.outputs['Vector'],920,1.9,'Fine diffuse old corolla tissue')
  # Lobe edge ages unevenly and not in a geometric painted ring.
  edge=calc('MULTIPLY',calc('MULTIPLY',rim,late,'Localized old lobe edge'),span(weather,.17,.82,.26,1.,'Uneven tissue oxidation'),'Soft irregular lobe fade')
  col=mix(col,rgb('b57968','Muted warm rose-tan rim'),calc('MULTIPLY',edge,BELL_RIM_DRY_MAX,'Restrained dry edge color'),'Subtle weathered distal margin')
  late2=span(age,.61,1.,0.,1.,'Late true member cell aging')
  cell=calc('MULTIPLY',span(weather,.61,.88,0.,1.,'Only sparse cell discoloration'),span(fineweather,.20,.82,.36,1.,'Diffuse stain boundary'),'Small mottled rose-pigment cells')
  cell=calc('MULTIPLY',cell,calc('MULTIPLY',late2,span(t,.19,.60,.12,1.,'Avoid overly dark nectar pouch base'),'Late discolored corolla tissue'),'Localized late cell stain')
  col=mix(col,rgb('9a454b' if inside else '923c46','Quiet old crimson bruise'),calc('MULTIPLY',cell,BELL_CELL_STAIN_MAX,'Restrained localized tissue staining'),'Old red corolla retains its crimson identity')
  lk.new(col,bs.inputs['Base Color'])
  roughness=span(age,0.,1.,.40 if inside else .37,.64 if inside else .59,'Soft red bell to dull older tissue')
  roughness=calc('MINIMUM',calc('ADD',roughness,calc('MULTIPLY',edge,.09,'Local desiccated edge roughness'),'Gentle uneven aged roughness'),.81,'Bounded matte lobe edge')
  lk.new(roughness,bs.inputs['Roughness'])
  lk.new(span(age,0.,1.,.32,.23,'Less specular after turgor loss'),bs.inputs['Specular IOR Level'])
  lk.new(span(age,0.,1.,.078 if name!='rho_fleck' else .035,.030 if name!='rho_fleck' else .018,'Short-distance living tissue scattering'),bs.inputs['Subsurface Weight'])
  if 'Subsurface Scale'in bs.inputs:bs.inputs['Subsurface Scale'].default_value=.00072
  if 'Subsurface Radius'in bs.inputs:bs.inputs['Subsurface Radius'].default_value=(.37,.19,.13)
  # Existing petal front/back diffuse transmission only. Throat/fleck
  # materials remain opaque short-distance scattering, not glass.
  if name in ('rho_petals','rho_petals_inside'):
   tr=next(q for q in nd if q.bl_idname=='ShaderNodeBsdfTranslucent')
   mx=next(q for q in nd if q.bl_idname=='ShaderNodeMixShader')
   lk.new(col,tr.inputs['Color'])
   transmit=span(age,0.,1.,BELL_FRESH_TRANSMISSION if inside else .060,BELL_OLD_TRANSMISSION,'Coloured diffuse transmission declines with existing member age')
   transmit=calc('MULTIPLY',transmit,span(edge,0.,1.,1.,.62,'Drier actual lobe edge transmits less'),'Same colored tissue on retained and detached real corolla')
   lk.new(transmit,mx.inputs[0])
  micro=noise(metre.outputs['Vector'],1650,1.6,'Tiny glabrous corolla wall microrelief')
  bump=node('ShaderNodeBump','Subdued velvety corolla wall');bump.inputs['Distance'].default_value=.000055;bump.inputs['Strength'].default_value=.10;height=calc('ADD',micro,calc('MULTIPLY',vein,.12,'Very subtle local vein height'),'Combined fine corolla wall and vascular relief');lk.new(height,bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
  ma['rho_bell_surface']='Warm crimson-pink funnel, subtle five physical pouch guides and delicate veins, delicate irregular aging and colored diffuse transmission from exact native member age'
 # Botanical pedicel surface fine pilose/glandular appearance, no fake
 # hair geometry. Existing true pedicels and new actual rachis share this.
 ma=materials[M['rho_pedicel']];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
 co=nd.new('ShaderNodeTexCoord');n=nd.new('ShaderNodeTexNoise');n.label='Fine metric pilose pedicel microtexture';n.inputs['Scale'].default_value=1600;n.inputs['Detail'].default_value=2.;lk.new(co.outputs['Object'],n.inputs['Vector'])
 ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=color('66573b');ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=color('ad9777');lk.new(n.outputs['Fac'],ramp.inputs[0]);lk.new(ramp.outputs['Color'],bs.inputs['Base Color'])
 b=nd.new('ShaderNodeBump');b.inputs['Strength'].default_value=.17;b.inputs['Distance'].default_value=.00011;lk.new(n.outputs['Fac'],b.inputs['Height']);lk.new(b.outputs['Normal'],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.79
 ma['rho_bell_surface']='Fine pale-fawn pilose/glandular pedicel material, not actual hairs'
