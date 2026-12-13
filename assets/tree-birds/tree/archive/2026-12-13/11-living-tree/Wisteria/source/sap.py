"""A leaflet carries its own veins, thin film and subtly paler underside."""
def epidermis(m,young):
 nt=m.node_tree;lk=nt.links;nodes=nt.nodes;bs=nodes['Principled BSDF']
 def put(val,sock):
  if isinstance(val,(tuple,float,int)):sock.default_value=val
  else:lk.new(val,sock)
 def new1(t,x,y,title):
  a=nodes.new('ShaderNode'+t);a.location=(x,y);a.label=title;return a
 def op(t,a,b,x,y,title=''):
  k=new1('Math',x,y,title);k.operation=t;put(a,k.inputs[0]);put(b,k.inputs[1]);return k.outputs[0]
 def blend(t,amt,a,b,x,y,title):
  k=new1('MixRGB',x,y,title);k.blend_type=t;put(amt,k.inputs[0]);put(a,k.inputs[1]);put(b,k.inputs[2]);return k.outputs[0]
 def ramp(v,items,x,y,title):
  a=new1('ValToRGB',x,y,title);r=a.color_ramp;r.interpolation='EASE'
  for i,(q,c) in enumerate(items):
   z=r.elements[i] if i<2 else r.elements.new(q);z.position=q
   z.color=(c,c,c,1) if isinstance(c,(int,float)) else (*c,1)
  put(v,a.inputs[0]);return a.outputs[0]
 atv=new1('Attribute',-2780,-1950,'Borne by each pinna');atv.attribute_name='Mizue · blade'
 sep=new1('SeparateXYZ',-2570,-1850,'Base to apex, across, tissue');put(atv.outputs['Vector'],sep.inputs[0])
 a,b,c=sep.outputs
 scale=new1('VectorMath',-2550,-2240,'Stretch cells lengthwise');scale.operation='MULTIPLY'
 put(atv.outputs['Vector'],scale.inputs[0]);scale.inputs[1].default_value=(4.8,.78,22.1)
 jitter=new1('TexNoise',-2310,-2325,'Fine blade tissue');jitter.inputs['Scale'].default_value=5.21;jitter.inputs['Detail'].default_value=2.5;jitter.inputs['Distortion'].default_value=.346
 put(scale.outputs[0],jitter.inputs[0])
 w=op('ABSOLUTE',b,0,-2340,-1660,'Distance from midrib')
 width=op('MULTIPLY',w,.742,-2130,-1650)
 arc=op('MULTIPLY',width,w,-1930,-1680,'Curved laterals')
 across=op('ADD',arc,width,-1720,-1680)
 size=op('MULTIPLY',a,7.79,-2120,-1900)
 jitter1=op('MULTIPLY',jitter.outputs[0],.277,-2090,-2160)
 along=op('ADD',size,jitter1,-1890,-1900)
 skein=op('SUBTRACT',along,across,-1520,-1770)
 skein=op('MULTIPLY',skein,pi,-1330,-1770)
 skein=op('SINE',skein,0,-1140,-1790)
 skein=op('ABSOLUTE',skein,0,-950,-1790)
 lines=ramp(skein,[(.007,.971),(.167,.18),(.292,.0)],-750,-1805,'Ribs branching from the central vein')
 rib=ramp(w,[(.006,1.),(.055,.01)],-1475,-1460,'Midrib')
 green=ramp(jitter.outputs[0],[(.224,(.523,.699,.374)),(.486,(.89,.975,.805)),(.663,(1.11,1.038,.81)),(.821,(1.108,1.123,.97))],-1280,-2150,'Translucent edges')
 side=new1('NewGeometry',-2396,-2650,'Face exposed to daylight')
 under=blend('MIX',side.outputs['Backfacing'],(1.12,1.033,1.163,1),(.723,.871,.833,1),-1740,-2580,'Cool wax on reverse')
 # Material colour changes with age on each original, individually timed leaf.
 info=next(k for k in nodes if k.type=='OBJECT_INFO')
 clr=blend('MULTIPLY',.95,info.outputs['Color'],c,-890,-2300,'Pigment by leaflet')
 clr=blend('MULTIPLY',.853,clr,green,-680,-2300,'Areoles')
 clr=blend('MULTIPLY',.662,clr,under,-470,-2300,'Backlit tissue')
 lines=op('MAXIMUM',lines,rib,-433,-1550)
 veins=op('MULTIPLY',lines,.721,-204,-1610)
 clr=blend('MULTIPLY',veins,clr,(1.81,1.39,1.27,1),8,-2130,'Veins hold less green')
 # Moisture is not uniform. Each individual deforms its own epidermal pattern.
 rough=ramp(jitter.outputs[0],[(.212,.376),(.78,.611)],-623,-2640,'Lustre')
 put(rough,bs.inputs['Roughness']);bs.inputs['Specular IOR Level'].default_value=.271
 bump=new1('Bump',72,-1850,'Vascular relief')
 bump.inputs['Strength'].default_value=.241;bump.inputs['Distance'].default_value=.000237
 put(blend('MIX',.249,lines,jitter.outputs[0],-230,-1860,'Wrinkle'),bump.inputs['Height'])
 for k in nodes:
  if k.type in ['BSDF_PRINCIPLED','BSDF_TRANSLUCENT']:
   put(clr,k.inputs[0]);put(bump.outputs[0],k.inputs['Normal'])
  if k.type=='MIX_SHADER':k.inputs[0].default_value=.287 if young else .246
 if young:
  cut=new1('SeparateXYZ',-640,-3090,'Seasonal red and shade');put(info.outputs['Color'],cut.inputs[0])
  silk=ramp(cut.outputs[0],[(.04,.033),(.19,.202),(.296,.301),(.528,.014)],-404,-3155,'The bronze flush catches fine light')
  put(silk,bs.inputs['Sheen Weight']);bs.inputs['Sheen Roughness'].default_value=.547
  bs.inputs['Sheen Tint'].default_value=(.724,.612,.483,1)
epidermis(member('06'),False)
epidermis(member('06B'),True)
# Let drying leaves keep tawny midribs rather than the old permanent green.
r=member('07');nt=r.node_tree;n=nt.nodes
i=next(v for v in n if v.type=='OBJECT_INFO')
bs=n['Principled BSDF'];mix=n.new('ShaderNodeMixRGB');mix.location=(-278,-261);mix.blend_type='MIX'
mix.inputs[0].default_value=.648;nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1]);nt.links.new(i.outputs['Color'],mix.inputs[2])
for k in n:
 if k.type in ['BSDF_PRINCIPLED','BSDF_TRANSLUCENT']:nt.links.new(mix.outputs[0],k.inputs[0])
log('Veins, sheen, colour')

