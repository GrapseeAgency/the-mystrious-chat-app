"""Petal colour follows the pre-existing Lamina UV, including a falling
standard. The lower wing has a narrow pale claw; the banner has one folded
midline between the paired nectar guides. The young cup has a much lighter
lining than its exterior. No images, drivers or generated bitmaps."""
def tools(m,origin):
 g=m.node_tree;n=g.nodes;links=g.links
 def node(t,x,y,title):
  p=n.new('ShaderNode'+t);p.location=(origin+x*227.,-7400.-y*254.);p.label=title;return p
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
def refine(label):
 m=member(label);n=m.node_tree.nodes
 def find(text):return next(q for q in n if q.label==text)
 node,put,mathop,blend,ramp=tools(m,-4200.)
 upper=label=='10';wing=label=='11'
 in_color=find('Fuji • Nectar guide' if upper else 'Fuji • Fold').outputs[0]
 u,v=find('Across, length').outputs[:2]
 loc=find('Local coordinates on the living fan').outputs['Vector']
 grain=node('TexNoise',0,2,'Epidermal speckle')
 grain.inputs['Scale'].default_value=124.;grain.inputs['Detail'].default_value=2.7
 put(loc,grain.inputs['Vector'])
 paper=grain.outputs[0];tint=find('Petal crepe').outputs[0]
 age=node('Attribute',8,6,'Unbleached silk on the rolling bud')
 age.attribute_type='OBJECT';age.attribute_name='silk_age'
 patch=mathop('SUBTRACT',paper,.5,1,0)
 tracks=mathop('SUBTRACT',tint,.5,1,2)
 wiggle=mathop('ADD',mathop('MULTIPLY',patch,.051,2,0),mathop('MULTIPLY',tracks,.083,2,2),3,1)
 distal=mathop('ADD',v,wiggle,4,0,'Uneven migration of pigment')
 axis=mathop('ABSOLUTE',mathop('ADD',u,mathop('MULTIPLY',wiggle,.42,4,1),5,1),0.,6,1)
 if upper:
  fold=ramp(axis,[(0.,.972),(.021,.715),(.052,.075),(.081,0.)],7,1,'Median ridge')
  contact=ramp(distal,[(0.,(.942,.769,.491)),(.304,(1.06,.983,.566)),(.46,(.803,.833,.556)),(.64,(.686,.492,.739)),(.86,(.458,.231,.647)),(1.,(.688,.366,.951))],5,0,'Two washed lobes')
  palette=blend('MULTIPLY',.804,in_color,contact,7,0,'Violet along the outer rim')
  pigment=find('Butter-yellow and broken ivory').color_ramp.elements
  pigment[0].color=(1.092,.738,.033,1.);pigment[1].color=(1.201,1.089,.241,1.)
  pigment[2].color=(1.203,1.156,.718,1.)
  pigment[3].color=(1.15,1.12,.99,1.)
  pigment[5].color=(.607,.392,.813,1.)
  mark=ramp(distal,[(0.,(1.061,.913,.789)),(.383,(.872,.797,.444)),(.661,(.538,.308,.721)),(1.,(.237,.075,.481))],7,3,'Cream ribs to violet ridge')
  col=blend('MIX',mathop('MULTIPLY',.589,fold,8,1),palette,mark,9,0,'Fine compressed crease')
 else:
  lo=(.335,.188,.542) if wing else (.291,.128,.453)
  hi=(.731,.525,.84) if wing else (.484,.321,.646)
  contact=ramp(distal,[(0.,(.514,.456,.453)),(.271,(.427,.311,.552)),(.438,hi),(.697,lo),(.906,(.435,.33,.731)),(1.,(.605,.516,.814))],5,0,'Violet falls into the fold')
  body=blend('MULTIPLY',.977,in_color,contact,6,0,'Indigo in the keel')
  tip=ramp(distal,[(.0,1.),(.112,.885),(.192,.516),(.254,.103),(.323,0.)],7,3,'A pale filament, not a dark joint')
  neck=ramp(axis,[(0.,(.922,.818,.749)),(.49,(.707,.577,.627)),(.911,(.537,.398,.471))],7,0,'Tender claw')
  col=blend('MIX',tip,body,neck,9,0,'Flower base')
 edge=ramp(axis,[(.276,0.),(.61,.054),(.86,.308),(.964,.598),(1.,.28)],7,2,'Worn fringe')
 age_end=ramp(distal,[(.27,.061),(.62,.26),(.841,.669),(.962,.91)],7,5,'Thinning at old edges')
 age_w=mathop('ADD',mathop('MULTIPLY',edge,.264,8,4),age_end,9,4)
 wear=mathop('MULTIPLY',age_w,age.outputs['Fac'],10,4,'Spent margin')
 burn=(.784,.527,.353,1.) if upper else (.373,.184,.297,1.)
 col=blend('MIX',mathop('MULTIPLY',wear,.264,11,4),col,burn,12,0,'A curl of dry pigment')
 fleck=ramp(paper,[(.0,(.57,.47,.719)),(.362,(.794,.758,.846)),(.561,(1.062,1.064,1.096)),(.704,(1.431,1.23,1.251)),(1.,(1.59,1.434,1.284))],8,7,'Tiny individual cells')
 col=blend('MULTIPLY',.563,col,fleck,13,0,'Fine-grained skin')
 bump=find('Fuji • Matte ridges')
 bump.inputs['Strength'].default_value=.273
 bump.inputs['Distance'].default_value=.000183
 inner=bump.inputs['Height'].links[0].from_socket
 micro=blend('MIX',.271,inner,paper,9,7,'Oblique crumple')
 if upper:micro=blend('ADD',.303,micro,fold,10,7,'Folded spine')
 put(micro,bump.inputs['Height'])
 bump.location=(11*227.-4200.,-7400.-7*254.)
 for t in n:
  if t.type=='BSDF_PRINCIPLED':
   put(col,t.inputs[0]);t.inputs['Sheen Weight'].default_value=.077
   t.inputs['Roughness'].default_value=.501
  if t.type=='BSDF_TRANSLUCENT':put(col,t.inputs[0])
  if t.type=='MIX_SHADER':t.inputs[0].default_value=.231 if upper else .174
for lab in ('10','11','12'):refine(lab)
# In the upper throat a very pale inner lining, darker toward
# the five sides where the short claws tuck into the cup.
lining=D.materials.new('Kasaneiro • Warm inner throat');lining.use_nodes=True
def cup(m):
 node,put,mathop,blend,ramp=tools(m,0.)
 q=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
 q.location=(1100,-7400)
 next(k for k in m.node_tree.nodes if k.type=='OUTPUT_MATERIAL').location=(1480,-7400)
 uv=node('Attribute',0,0,'Local calyx lip');uv.attribute_name='Lamina'
 norm=node('VectorMath',1,0,'Radial tint');norm.operation='LENGTH';put(uv.outputs['Vector'],norm.inputs[0])
 inside=ramp(norm.outputs['Value'],[(.003,(.758,.624,.497)),(.309,(.71,.562,.472)),(.543,(.415,.268,.341)),(.791,(.124,.043,.115)),(1.,(.086,.031,.091))],2,0,'Blush at the throat')
 put(inside,q.inputs[0]);q.inputs['Roughness'].default_value=.642
 q.inputs['Sheen Weight'].default_value=.117
cup(lining)
log('Pigment')

