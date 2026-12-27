"""Editable metric shaders for mature Rhododendron arboreum.
Flora of China: leathery glabrous upper leaf, impressed venation, compact
silvery/fawn indumentum below, gray-brown thin irregular exfoliating bark.
Lengths below are art calibration in metres, not measured microscopic anatomy.
No external image / displacement / extra bark geometry / scripted drivers."""
def refine_rhododendron_mature_anatomy(materials,M,color):
 def context(name):
  ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
  def node(t,label):
   n=nd.new(t);n.label=label;return n
  def setin(n,k,v):
   if isinstance(v,(float,int,tuple)):n.inputs[k].default_value=v
   else:lk.new(v,n.inputs[k])
  def math(op,x,y=0.,label=''):
   n=node('ShaderNodeMath',label);n.operation=op;setin(n,0,x);setin(n,1,y);return n.outputs[0]
  def mul(x,y,label=''):return math('MULTIPLY',x,y,label)
  def add(x,y,label=''):return math('ADD',x,y,label)
  def sub(x,y,label=''):return math('SUBTRACT',x,y,label)
  def clamp(x,lo,hi,to0,to1,label):
   n=node('ShaderNodeMapRange',label);n.clamp=True;n.inputs['From Min'].default_value=lo;n.inputs['From Max'].default_value=hi;n.inputs['To Min'].default_value=to0;n.inputs['To Max'].default_value=to1;lk.new(x,n.inputs['Value']);return n.outputs['Result']
  def rgb(h,label):
   n=node('ShaderNodeRGB',label);n.outputs[0].default_value=color(h);return n.outputs[0]
  def mix(x,y,f,label):
   n=node('ShaderNodeMixRGB',label);setin(n,0,f);setin(n,1,x);setin(n,2,y);return n.outputs[0]
  def ramp(x,lo,hi,p0,p1,label):
   n=node('ShaderNodeValToRGB',label);n.color_ramp.elements[0].position=p0;n.color_ramp.elements[0].color=color(lo);n.color_ramp.elements[1].position=p1;n.color_ramp.elements[1].color=color(hi);lk.new(x,n.inputs[0]);return n.outputs['Color']
  def coordattr(name):
   n=node('ShaderNodeAttribute',name);n.attribute_name=name;return n.outputs['Vector']
  def noise(coord,scale,detail,label):
   n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.60;lk.new(coord,n.inputs['Vector']);return n.outputs['Fac']
  def vector_math(op,x,y,label):
   n=node('ShaderNodeVectorMath',label);n.operation=op;setin(n,0,x);setin(n,1,y);return n.outputs[0]
  def vor(coord,scale,label):
   n=node('ShaderNodeTexVoronoi',label);n.voronoi_dimensions='3D';n.feature='DISTANCE_TO_EDGE';n.inputs['Scale'].default_value=scale;lk.new(coord,n.inputs['Vector']);return n.outputs['Distance']
  def bump(height,strength,distance,label,prior=None,invert=False):
   n=node('ShaderNodeBump',label);setin(n,'Strength',strength);n.inputs['Distance'].default_value=distance;n.invert=invert;lk.new(height,n.inputs['Height'])
   if prior is not None:lk.new(prior,n.inputs['Normal'])
   return n.outputs['Normal']
  def prior(socket):return bs.inputs[socket].links[0].from_socket if bs.inputs[socket].is_linked else None
  return locals()
 # True individual blade metric fields are carried with actual surface
 # vertices even after leaf rotation, wilting, and detachment.
 for name,lo,hi in (('rho_mature_leaf_dark','173c27','3c5933'),('rho_mature_leaf_green','20452d','4c6638'),('rho_mature_leaf_deep','132f22','344d30')):
  c=context(name);bs=c['bs'];lk=c['lk'];nd=c['nd'];metric=c['coordattr']('rho_mature_leaf_metres');uv=c['coordattr']('rho_mature_leaf_uv')
  split=c['node']('ShaderNodeSeparateXYZ','True per-leaf u/v and paired-vein count');lk.new(uv,split.inputs[0]);u,v,pairs=(split.outputs[x]for x in ('X','Y','Z'))
  side=c['math']('ABSOLUTE',v);curve=c['mul'](c['math']('MINIMUM',c['mul'](side,1/.90),1.),.085)
  phase=c['sub'](c['mul'](c['sub'](c['sub'](u,curve),.09),c['mul'](pairs,1/.77)),.5)
  periodic=c['math']('ABSOLUTE',c['sub'](c['math']('FRACT',c['add'](phase,.5)),.5))
  mask=c['clamp'](periodic,0.,.075,1.,0.,'Fine paired impressed lateral veins')
  window=c['mul'](c['clamp'](u,.07,.13,0.,1.,'Vein base fade'),c['clamp'](u,.88,.98,1.,0.,'Vein tip fade'))
  mask=c['mul'](mask,c['mul'](window,c['clamp'](side,.02,.18,0.,1.,'Prominent real midrib separate')))
  base=c['ramp'](c['noise'](metric,67,2.4,'Subtle centimetric chlorophyll variation'),lo,hi,.20,.82,'Leathery dark green, not flat painted green')
  minor=c['vor'](c['vector_math']('MULTIPLY',metric,(1.,1.2,.55),'Reticulate real-local tissue'),580,'Minor reticulate epidermal network')
  minor_mask=c['clamp'](minor,.008,.045,1.,0.,'Subtle minor vein boundaries')
  base=c['mix'](base,c['rgb']('29462d','Dark olive impressed vein'),c['mul'](mask,.20),'Low contrast true vein color')
  base=c['mix'](base,c['rgb']('29432c','Minor darker connective network'),c['mul'](minor_mask,.09),'Quiet reticulate tint')
  lk.new(base,bs.inputs['Base Color'])
  rough=c['clamp'](c['noise'](metric,930,2.,'Glabrous cuticle micro variation'),.1,.9,.31,.43,'Satin waxy leaf, not plastic mirror')
  lk.new(rough,bs.inputs['Roughness']);bs.inputs['Specular IOR Level'].default_value=.36
  if 'Coat Weight'in bs.inputs:bs.inputs['Coat Weight'].default_value=.055
  normal=c['bump'](c['noise'](metric,1700,2.,'Tiny wax cuticle microrelief'),.13,.000055,'Glabrous fine cuticle relief')
  normal=c['bump'](minor_mask,.16,.000075,'Subdued reticulate impressions',normal,True)
  normal=c['bump'](mask,.27,.00013,'Mineral-free impressed lateral veins',normal,True);lk.new(normal,bs.inputs['Normal'])
  c['ma']['rho_mature_surface']='Dark leathery glabrous adaxial tissue, true paired vein coordinate and subtle reticulation'
 # Compact silver-fawn lower indumentum (no claim to model every hair).
 c=context('rho_mature_indumentum');bs=c['bs'];lk=c['lk'];q=c['coordattr']('rho_mature_leaf_metres')
 n=c['noise'](q,310,2.3,'Fawn-silver layered compact indumentum color')
 col=c['ramp'](n,'9c987f','d7d8be',.19,.83,'Silvery cream and fawn lower tissue')
 fine=c['noise'](q,2350,2.2,'Dense short appressed indumentum microflecks')
 col=c['mix'](col,c['ramp'](fine,'a39b80','dddcc7',.25,.77,'Fine pale compact fibres'),.40,'Fine-scale indumentum color')
 lk.new(col,bs.inputs['Base Color']);lk.new(c['clamp'](fine,.15,.85,.79,.94,'Velvety lower roughness'),bs.inputs['Roughness']);bs.inputs['Specular IOR Level'].default_value=.20
 if 'Sheen Weight'in bs.inputs:bs.inputs['Sheen Weight'].default_value=.27
 if 'Sheen Roughness'in bs.inputs:bs.inputs['Sheen Roughness'].default_value=.79
 normal=c['bump'](fine,.29,.00013,'Matte compact felt-like microrelief, not individual hairs');lk.new(normal,bs.inputs['Normal'])
 c['ma']['rho_mature_surface']='Compact pale silver-fawn abaxial indumentum material; no modeled individual hairs'
 # Living mature spray stem and distal visible brown twig, muted color and
 # fine tomentose tissue relief in metric Object coordinates.
 for name,lo,hi,degree in (('rho_mature_shoot','655a43','92907a',.23),('rho_twig_brown','584a36','8c7b62',.15)):
  c=context(name);bs=c['bs'];lk=c['lk'];co=c['node']('ShaderNodeTexCoord','Metric distal woody tissue').outputs['Object']
  q=c['vector_math']('MULTIPLY',co,(1.1,1.1,.70),'Subtle stem-axis grain')
  n=c['noise'](q,260,2.5,'Fine gray-fawn young twig color')
  col=c['ramp'](n,lo,hi,.25,.75,'Muted gray-fawn branchlet periderm')
  previous=c['prior']('Base Color')
  if previous is not None:col=c['mix'](previous,col,.64,'Retain original stem complexion')
  lk.new(col,bs.inputs['Base Color'])
  fine=c['noise'](q,1700,2.0,'Compact short tomentose woody surface')
  normal=c['bump'](fine,degree,.00012,'Soft branchlet microtexture',c['prior']('Normal'));lk.new(normal,bs.inputs['Normal'])
  lk.new(c['clamp'](fine,.15,.85,.65,.82,'Matte living branchlet roughness'),bs.inputs['Roughness'])
 # Older visible bole/scaffold: retain actual existing physical bark plates;
 # enrich sub-centimetric irregular shallow flake seams, not a generic deep
 # crack network. Gate from native station age and overall age.
 c=context('rho_bark');bs=c['bs'];lk=c['lk'];nd=c['nd'];co=c['node']('ShaderNodeTexCoord','Metric stem and scaffold bark').outputs['Object']
 frame=nd.get('V268R native biological scene time').outputs[0]
 born=c['node']('ShaderNodeAttribute','Actual local cambium age');born.attribute_name='living_tissue_birth'
 age=c['sub'](frame,born.outputs['Fac']);gate=c['mul'](c['clamp'](age,70.,170.,0.,1.,'Older local periderm only'),c['clamp'](frame,180.,310.,0.,1.,'Mature branch bark emerges gradually'))
 stretched=c['vector_math']('MULTIPLY',co,(1.,1.,.86),'Uneven small scale orientation')
 warp=c['node']('ShaderNodeTexNoise','Small irregular flake outline warp');warp.inputs['Scale'].default_value=94;warp.inputs['Detail'].default_value=2.;lk.new(stretched,warp.inputs['Vector'])
 drift=c['vector_math']('MULTIPLY',warp.outputs['Color'],(.0035,.0035,.0035),'Millimetric irregular edge displacement in texture coordinates')
 warped=c['vector_math']('ADD',stretched,drift,'Irregular metric bark edges')
 seam=c['vor'](warped,105,'Small shallow irregular weathered flake boundaries')
 edge=c['clamp'](seam,.004,.045,1.,0.,'Narrow quiet flake seams')
 grain=c['noise'](warped,420,2.4,'Sub-centimetric weathered bark texture')
 col=c['ramp'](grain,'594a3f','9b8c76',.22,.80,'Gray-brown weathered small bark plates')
 col=c['mix'](col,c['rgb']('453a32','Weathered shallow seam'),c['mul'](edge,.40),'Uneven gray-brown plate seams')
 old=c['prior']('Base Color');lk.new(c['mix'](old,col,c['mul'](gate,.47),'Age-coherent plate complexion'),bs.inputs['Base Color'])
 normal=c['bump'](grain,c['mul'](gate,.24),.00040,'Fine weathered bark surface',c['prior']('Normal'))
 normal=c['bump'](edge,c['mul'](gate,.34),.00062,'Shallow irregular bark seam texture',normal,True);lk.new(normal,bs.inputs['Normal'])
 c['ma']['rho_mature_surface']='Mature local-age gray-brown fine flake material over existing physical closed bark plates'
 # The existing actual closed bark shell plates retain their physical
 # 5–14 mm nominal source size, anchored undersides and shallow curls.
 # This refinement is on their own material, never on a fake overlay.
 c=context('actual_species_bark_flake');bs=c['bs'];lk=c['lk']
 q=c['node']('ShaderNodeTexCoord','Metric physical weathered plate').outputs['Object']
 fine=c['noise'](q,760,2.3,'Small weathered fibers on actual physical shell')
 broad=c['noise'](q,145,2.1,'Quiet gray-brown scale complexion')
 plate=c['ramp'](broad,'6b5546','a89b84',.20,.81,'Paler exposed exfoliating bark surface')
 plate=c['mix'](plate,c['ramp'](fine,'68574a','ad9f87',.25,.76,'Fine real-scale plate color'),.28,'Subtle weathered shell finish')
 lk.new(plate,bs.inputs['Base Color'])
 lk.new(c['clamp'](fine,.18,.82,.82,.95,'Dry matte weathered flake'),bs.inputs['Roughness'])
 normal=c['bump'](fine,.19,.00017,'Small weathered physical plate texture',c['prior']('Normal'));lk.new(normal,bs.inputs['Normal'])
 c['ma']['rho_mature_surface']='Fine scale complexion on original actual closed shell flakes; geometry untouched'
