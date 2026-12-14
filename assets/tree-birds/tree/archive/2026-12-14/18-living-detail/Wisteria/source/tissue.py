"""Layer vein endings, hue and micro-relief over the existing plant clocks."""
def tools(m,origin):
 g=m.node_tree;n=g.nodes;links=g.links
 def node(t,x,y,title):
  p=n.new('ShaderNode'+t);p.location=(origin+x*227.,-13400.-y*254.);p.label=title;return p
 def put(q,k):
  if hasattr(q,'node'):links.new(q,k)
  else:k.default_value=q
 def mathop(code,a,b,x,y,caption=''):
  q=node('Math',x,y,caption);q.operation=code
  put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[0]
 def blend(kind,f,a,b,x,y,title):
  q=node('MixRGB',x,y,title);q.blend_type=kind
  for i,t in enumerate([f,a,b]):put(t,q.inputs[i])
  return q.outputs[0]
 def ramp(value,stops,x,y,title):
  q=node('ValToRGB',x,y,title);q.width=186;r=q.color_ramp;r.interpolation='EASE'
  for i,(f,c) in enumerate(stops):
   k=r.elements[i] if i<2 else r.elements.new(f)
   k.position=f
   if not isinstance(c,tuple):c=(c,c,c)
   k.color=(*c,1.)
  put(value,q.inputs[0]);return q.outputs[0]
 return node,put,mathop,blend,ramp
def layer(m,label):
 return next(q for q in m.node_tree.nodes if q.label==label)
def stain_leaf(tag):
 m=member(tag);tree=m.node_tree
 node,put,op,mix,ramp=tools(m,-3900.)
 trait=layer(m,'Borne by each pinna').outputs['Vector']
 length,v,r=layer(m,'Base to apex, across, tissue').outputs[:3]
 edge=layer(m,'Distance from midrib').outputs[0]
 pigment=layer(m,'Veins hold less green')
 first=layer(m,'Fine blade tissue').outputs['Fac']
 # Preserve the hand-drawn vascular network at the centre, fade
 # its repeating side ribs as they approach the margin.
 old=pigment.inputs[0].links[0].from_socket
 fade=ramp(edge,[(0.,1.),(.365,.96),(.674,.773),(.869,.44),(.99,.117)],0,1,'Veins dissolve before the margin')
 put(op('MULTIPLY',fade,old,1,1),pigment.inputs[0])
 # Broader secondary channels breaking into much fainter veinlets.
 uv=node('VectorMath',0,2,'Oblong meshes between secondaries')
 uv.operation='MULTIPLY';put(trait,uv.inputs[0]);put((3.17,.479,6.7),uv.inputs[1])
 cells=node('TexVoronoi',1,2,'Fine mesh')
 cells.feature='DISTANCE_TO_EDGE'
 put(uv.outputs[0],cells.inputs['Vector']);put(8.6,cells.inputs['Scale'])
 threads=ramp(cells.outputs['Distance'],[(0.,.141),(.014,.094),(.042,0.)],2,2,'Veinlets')
 apical=ramp(length,[(0.,.217),(.55,.044),(.81,.097),(.97,.33),(1.,.42)],1,0,'Taper')
 sheen=ramp(edge,[(0.,0.),(.712,.009),(.876,.077),(.955,.161),(.997,.59)],2,0,'Thin lamina')
 rim=op('ADD',apical,sheen,3,0)
 cap=ramp(first,[(0.,(.48,.51,.38)),(.28,(.773,.782,.73)),(.478,(.961,.94,.882)),(.624,(1.086,1.051,.969)),(.754,(1.21,1.25,1.04)),(1.,(1.42,1.45,1.19))],3,2,'Wax over parenchyma')
 tissue=mix('MULTIPLY',.71,pigment.outputs[0],cap,4,0,'Patches of transmitted daylight')
 light=mix('MULTIPLY',threads,tissue,(1.78,1.5,1.26,1.),5,0,'Paler tissue between the ribs')
 hinted=mix('MULTIPLY',rim,light,(1.382,1.176,1.084,1.),6,0,'Silky margin')
 fresh=node('TexNoise',3,4,'Scattered surface cells')
 put(trait,fresh.inputs['Vector']);put(93.2,fresh.inputs['Scale'])
 put(3.2,fresh.inputs['Detail']);put(.233,fresh.inputs['Distortion'])
 tone=ramp(fresh.outputs[0],[(.1,(.48,.51,.4)),(.398,(.761,.732,.728)),(.51,(1.,1.,1.)),(.62,(1.28,1.33,1.17)),(.86,(1.59,1.44,1.22))],4,4,'Individual cells')
 tinted=mix('MULTIPLY',.438,hinted,tone,7,0,'Pinna pigment')
 bump=layer(m,'Vascular relief')
 before=bump.inputs['Height'].links[0].from_socket
 texture=mix('ADD',.269,before,threads,5,4,'Relief on secondary veins')
 texture=mix('MIX',.202,texture,fresh.outputs[0],6,4,'Very fine surface')
 put(texture,bump.inputs['Height'])
 bump.inputs['Strength'].default_value=.295
 for n in tree.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):put(tinted,n.inputs[0])
  if n.type=='MIX_SHADER':put(op('ADD',.262,op('MULTIPLY',rim,.267,6,2),7,2),n.inputs[0])
def stem_skin(tag):
 m=member(tag);tree=m.node_tree
 node,put,op,mix,ramp=tools(m,-1500.)
 previous=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
 base=previous.inputs[0].links[0].from_socket
 if tag in ('08','09'):
  # A released floret and its parent must share the same stalk pigment.
  # Fall back to the established texture everywhere else.
  hue=node('Attribute',0,3,'Same colour after release')
  hue.attribute_type='OBJECT';hue.attribute_name='Aoba · tone'
  old=tree.nodes['Object Info'].outputs['Random']
  sockets=[link.to_socket for link in old.links]
  use=op('GREATER_THAN',hue.outputs['Fac'],.00001,1,3)
  mapped=mix('MIX',use,old,hue.outputs['Fac'],2,3,'Floret pigmentation')
  for socket in sockets:put(mapped,socket)
 geo=node('TexCoord',0,0,'Follow the original surface')
 lines=node('TexNoise',1,0,'Stem fibres')
 put(geo.outputs['Generated'],lines.inputs['Vector']);put(12.5,lines.inputs['Scale'])
 put(.67,lines.inputs['Distortion']);put(3.1,lines.inputs['Detail'])
 fine=node('TexNoise',1,1,'Minute pores')
 put(geo.outputs['Object'],fine.inputs['Vector']);put(1462.,fine.inputs['Scale']);put(2.22,fine.inputs['Detail'])
 if tag=='08':
  wash=ramp(lines.outputs[0],[(0.,(.042,.031,.018)),(.347,(.089,.097,.033)),(.54,(.173,.191,.052)),(.714,(.252,.162,.089)),(1.,(.243,.113,.094))],2,0,'Tender green shaded with red')
  axial=node('Attribute',0,5,'Along the hanging axis');axial.attribute_name='Aoba · axis'
  parts=node('SeparateXYZ',1,5,'Base to lower buds')
  put(axial.outputs['Vector'],parts.inputs[0])
  tint=ramp(parts.outputs[2],[(.0,(.973,1.09,.99)),(.405,(1.13,1.071,.95)),(.811,(1.197,.902,.956)),(1.,(1.267,.84,1.068))],2,5,'Ruddier tip')
  wash=mix('MULTIPLY',.87,wash,tint,3,5,'Red fades into green')
  # Only the pedicel changes with that particular flower's own clock.
  age=node('Attribute',3,3,'Drying stalk');age.attribute_type='OBJECT';age.attribute_name='silk_age'
  fresh=mix('MIX',.768,base,wash,3,0,'New tissue')
  colour=mix('MIX',op('MULTIPLY',age.outputs['Fac'],.509,4,3),fresh,(.224,.119,.073,1.),4,0,'Old stalk')
 elif tag=='09':
  wash=ramp(lines.outputs[0],[(.0,(.089,.058,.049)),(.34,(.177,.075,.128)),(.659,(.317,.179,.245)),(1.,(.412,.256,.271))],2,0,'Wine tinted sepals')
  colour=mix('MIX',.568,base,wash,3,0,'Rich cup')
 else:
  colour=mix('MULTIPLY',.846,base,(1.091,1.174,1.122,1.),3,0,'Light through the rachis')
 tooth=ramp(fine.outputs[0],[(0.,.41),(.31,.567),(.469,.921),(.701,1.561),(1.,1.802)],2,1,'Pore colour')
 tint=mix('MULTIPLY',.582,colour,tooth,5,0,'Detailed cuticle')
 bump=node('Bump',5,2,'Living grain')
 put(.25,bump.inputs['Strength']);put(.00021,bump.inputs['Distance']);put(fine.outputs[0],bump.inputs['Height'])
 for n in tree.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
   put(tint,n.inputs[0]);put(bump.outputs[0],n.inputs['Normal'])
for label in ('06','06B'):stain_leaf(label)
for label in ('07','08','09'):stem_skin(label)
for o in guides:o['Aoba · tone']=.07+.86*(colourseed(o.name)%100003)/100003.
# The dark centre is a fold of the smaller petals, not a black filament.
# On the three petal materials, object-random would jump on the
# frame the floret changes parents. Carry across the same seeded tone.
for name in ('10','11','12'):
 m=member(name)
 old=m.node_tree.nodes['Object Info'].outputs['Random']
 targets=[link.to_socket for link in old.links]
 node,put,op,mix,ramp=tools(m,-3900.)
 hue=node('Attribute',0,3,'Both sides of the handoff')
 hue.attribute_type='OBJECT';hue.attribute_name='Aoba · tone'
 mapped=mix('MIX',op('GREATER_THAN',hue.outputs['Fac'],.00001,1,3),old,hue.outputs['Fac'],2,3,'One tone per flower')
 for socket in targets:put(mapped,socket)
for name in ('11','12'):
 m=member(name);fold=layer(m,'Indigo in the keel')
 fold.inputs[0].default_value=.81 if name=='11' else .593
 lip=layer(m,'Worn fringe')
 lip.color_ramp.elements[-2].color=(.437,.437,.437,1.)
 if name=='12':
  node,put,op,mix,ramp=tools(m,-1600.)
  base=layer(m,'Fine-grained skin').outputs[0]
  colour=mix('MIX',.196,base,(.34,.133,.484,1.),0,0,'Soft reflected light inside the fold')
  for n in m.node_tree.nodes:
   if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):put(colour,n.inputs[0])
log('Tissue')
