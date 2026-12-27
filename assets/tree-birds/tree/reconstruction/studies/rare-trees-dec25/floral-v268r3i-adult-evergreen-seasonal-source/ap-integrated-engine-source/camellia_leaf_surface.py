"""Camellia japonica true leaf-local colour, retained evergreen maturity and
sparse aging tissue. Existing source growth and abscission clocks unchanged.
Flora of China/International Camellia Register: glabrous glossy dark upper,
pale green underside with scattered brown glandular dots, yellow-green veins.
Art-calibrated micro details; not a measured microscopic reconstruction."""
def cam_leaf_state_bounds(rows,fixed=False,permanent_young=False):
 """Read actual source growth schedule. No new event or animation.
 Object Color encodes birth/full source dates, plus original renewal mode."""
 visible=[(f,v)for f,v in rows if v>.00001]
 assert visible
 birth=visible[0][0];full=next((f for f,v in visible if v>=.999999),visible[-1][0])
 assert 1<=birth<=full<=720
 return (birth/720.,full/720.,1. if permanent_young else .5 if fixed else 0.,1.)
def set_camellia_leaf_state(o,rows,fixed=False):
 if getattr(o,'type',None)!='MESH' or not o.data.get('actual_camellia_leaf_surface_vertices',0):return
 o.color=cam_leaf_state_bounds(rows,fixed,bool(o.get('cam_leaf_permanent_young',False)))
def refine_camellia_leaf_surface(materials,M,color):
 for name,kind,lo,hi in (
  ('cam_leaf_mature_dark','top','153d27','426638'),
  ('cam_leaf_mature_green','top','204b30','52763e'),
  ('cam_leaf_mature_deep','top','12351f','365832'),
  ('cam_leaf_young_top','top','21472c','557540'),
  ('cam_leaf_mature_under','under','77955c','b0c58e'),
  ('cam_leaf_young_under','under','83a25e','b9ca8f'),
  ('cam_leaf_mature_vein','vein','839858','b2c37f'),
  ('cam_leaf_young_vein','vein','92a263','c3cb8c')):
  ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
  def node(t,label):
   n=nd.new(t);n.label=label;return n
  def put(n,k,v):
   if isinstance(v,(int,float,tuple)):n.inputs[k].default_value=v
   else:lk.new(v,n.inputs[k])
  def calc(op,x,y,label):
   n=node('ShaderNodeMath',label);n.operation=op;put(n,0,x);put(n,1,y);return n.outputs[0]
  def mul(x,y,label):return calc('MULTIPLY',x,y,label)
  def sub(x,y,label):return calc('SUBTRACT',x,y,label)
  def add(x,y,label):return calc('ADD',x,y,label)
  def span(x,a,b,c,d,label):
   n=node('ShaderNodeMapRange',label);n.clamp=True;n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;lk.new(x,n.inputs['Value']);return n.outputs['Result']
  def rgb(h,label):
   n=node('ShaderNodeRGB',label);n.outputs[0].default_value=color(h);return n.outputs[0]
  def mix(x,y,f,label):
   n=node('ShaderNodeMixRGB',label);put(n,0,f);put(n,1,x);put(n,2,y);return n.outputs[0]
  def ramp(x,lo,hi,a,b,label):
   n=node('ShaderNodeValToRGB',label);n.color_ramp.elements[0].position=a;n.color_ramp.elements[0].color=color(lo);n.color_ramp.elements[1].position=b;n.color_ramp.elements[1].color=color(hi);lk.new(x,n.inputs[0]);return n.outputs['Color']
  def noise(q,s,d,label):
   n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=.56;lk.new(q,n.inputs['Vector']);return n.outputs['Fac']
  def attr(n,kind):
   q=node('ShaderNodeAttribute',n);q.attribute_name=n;return q.outputs[kind]
  def smooth(x,label):
   return mul(mul(x,x,label),sub(3.,mul(2.,x,label),label),label)
  metric=attr('cam_leaf_metres','Vector');uv=attr('cam_leaf_uv','Vector')
  split=node('ShaderNodeSeparateXYZ','Actual individual leaf position and phase');lk.new(uv,split.inputs[0]);u,v,phase=(split.outputs[k]for k in ('X','Y','Z'))
  side=calc('ABSOLUTE',v,0.,'Actual blade margin position')
  # Source object metadata is static (no extra object action); shader time
  # and native renewal tissue fields follow original exact source clocks.
  info=node('ShaderNodeObjectInfo','Actual Camellia cohort source dates')
  oc=node('ShaderNodeSeparateColor','Birth, full expansion, original renewal mode');lk.new(info.outputs['Color'],oc.inputs['Color'])
  birth=mul(oc.outputs['Red'],720.,'Actual growth start date')
  full=mul(oc.outputs['Green'],720.,'Actual full expansion date')
  mode=oc.outputs['Blue']
  frame=node('ShaderNodeValue','Original native leaf scene time');frame.name='Camellia original biological leaf time'
  for f in (1,720):
   frame.outputs[0].default_value=float(f);frame.outputs[0].keyframe_insert(data_path='default_value',frame=f)
  for fc in ma.node_tree.animation_data.action.fcurves:
   if frame.name in fc.data_path:
    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
  elapsed=sub(frame.outputs[0],birth,'Elapsed genuine leaf expansion')
  duration=calc('MAXIMUM',sub(full,birth,'Original expansion interval'),1.,'Finite original interval')
  ordinary=calc('DIVIDE',elapsed,duration,'Original leaf growth interval fraction')
  ordinary=span(ordinary,0.,1.,0.,1.,'Clamped original age')
  fixed=mul(calc('GREATER_THAN',mode,.25,'Actual fixed native renewal mode'),calc('LESS_THAN',mode,.75,'Actual fixed native renewal mode'),'Fixed renewal maturity selector')
  native=attr('native_leaf_maturity','Fac')
  maturity=add(mul(smooth(ordinary,'Gentle ordinary colour maturity'),sub(1.,fixed,'Ordinary leaf'), 'Ordinary leaf age'),mul(native,fixed,'Exact existing fixed renewal field'),'Actual local maturity')
  maturity=mul(maturity,sub(1.,calc('GREATER_THAN',mode,.75,'Permanent young meristem'),'Retain young source meristem'),'Biological colour age')
  # Local metric waxy surface and quietly individual variation, no glossy
  # plastic uniform green. Actual young flush deepens into mature evergreen.
  phaseoffset=node('ShaderNodeCombineXYZ','Per-blade gentle colour phase')
  lk.new(mul(phase,.045,'Stable per-leaf phase offset'),phaseoffset.inputs['X'])
  q=node('ShaderNodeVectorMath','Individual metric texture coordinate');q.operation='ADD';lk.new(metric,q.inputs[0]);lk.new(phaseoffset.outputs[0],q.inputs[1])
  tex=q.outputs['Vector'];mottle=noise(tex,75,2.1,'Quiet leaf chlorophyll variation')
  mature=ramp(mottle,lo,hi,.18,.83,'Living evergreen mature tissue')
  if kind=='top':young=ramp(mottle,'6b9346','b0c76b',.18,.80,'Soft expanding pale-green young leaf')
  elif kind=='under':young=ramp(mottle,'95b56d','c3d69b',.18,.80,'Pale clean young underside')
  else:young=ramp(mottle,'a9bc73','d3da9b',.18,.80,'Soft yellow-green young midrib')
  fresh=mix(young,mature,maturity,'Young expanding to dark retained evergreen')
  micro=noise(tex,1400,1.8,'Minute glabrous cuticle variation')
  if kind=='under':
   # Published scattered brown cork-wart/glandular punctation, not disease
   # lesions and not hair. Low coverage and small metric pigment marks.
   dots=node('ShaderNodeTexVoronoi','Scattered fine brown glandular punctation');dots.voronoi_dimensions='3D';dots.feature='F1';dots.inputs['Scale'].default_value=1150;lk.new(tex,dots.inputs['Vector'])
   rare=span(noise(tex,235,1.7,'Irregular sparse gland distribution'),.52,.79,0.,1.,'Sparse abaxial gland occurrence')
   speck=mul(span(dots.outputs['Distance'],.025,.115,1.,0.,'Tiny dark brown underside glands'),rare,'Natural sparse minute glands')
   fresh=mix(fresh,rgb('6e6045','Small warm brown abaxial glands'),mul(speck,.52,'Subtle punctation contrast'),'Camellia underside glandular dots')
  elif kind=='top':
   fresh=mix(fresh,rgb('4c702f','Muted yellow-green midrib neighborhood'),mul(span(side,.00,.09,.85,0.,'Actual near-midrib tint'),.10,'Very delicate midrib color'), 'Subtle real midrib neighborhood')
  # Only actually aging old leaf member receives existing native attr.
  # Mature retained evergreen foliage stays green across all seasons.
  age=attr('native_senescence_amount','Fac')
  edge=calc('MAXIMUM',span(u,.67,1.,0.,1.,'Real distal leaf tip'),span(side,.62,1.,0.,1.,'Real lateral blade edge'),'Natural distal/margin heterogeneity')
  patch=span(noise(tex,105,2.3,'Irregular local chlorophyll retention'),.21,.79,.08,.94,'Nonuniform local tissue')
  spatial=mix(rgb('777b38','Old olive-green leaf'),rgb('c1af55','Warm yellow/ochre aging tissue'),patch,'Patchwise chlorophyll loss color')
  fade=mul(span(age,.12,.85,0.,1.,'Actual gradual old leaf aging'),add(.38,mul(edge,.58,'Margin-first aging'),'Spatial chlorophyll fading'),'Selected aging tissue only')
  aged=mix(fresh,spatial,fade,'Only selected original old evergreen leaves yellow')
  # A restrained late dry brown perimeter, never whole-canopy orange.
  dry=mul(mul(span(age,.63,1.,0.,1.,'Late native old-leaf senescence'),edge,'Actual dry margin'),.70,'Small late brown margin')
  final=mix(aged,rgb('987047','Late dry ochre-brown margin'),dry,'Natural aged leaf margin')
  lk.new(final,bs.inputs['Base Color'])
  r0=.35 if kind=='top'else .53 if kind=='under'else .44
  r1=.245 if kind=='top'else .46 if kind=='under'else .39
  rough=add(add(r0,mul(maturity,r1-r0,'Shiny mature cuticle develops'),'Young/mature roughness'),mul(age,.18,'Loss of waxy sheen in aging leaf'),'Delicate satin-to-dry leaf variation')
  lk.new(rough,bs.inputs['Roughness']);bs.inputs['Specular IOR Level'].default_value=.40 if kind=='top'else .27
  if 'Coat Weight'in bs.inputs:bs.inputs['Coat Weight'].default_value=.07 if kind=='top'else .015
  bump=node('ShaderNodeBump','Fine smooth waxy cuticle microrelief');bump.inputs['Distance'].default_value=.000035;bump.inputs['Strength'].default_value=.09;lk.new(micro,bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
  ma['cam_leaf_surface']='Actual local Camellia evergreen leaf colour with original cohort maturity and local senescence; no whole-tree autumn recolor'
