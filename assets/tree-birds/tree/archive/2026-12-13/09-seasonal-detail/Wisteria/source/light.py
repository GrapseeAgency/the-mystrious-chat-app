# The fan attribute follows the corolla as it opens. Pigment and relief run
# out from its throat, independent of world space, pose or camera.
def lamina(m,kind):
 nt=m.node_tree;n=nt.nodes;lk=nt.links;bs=n['Principled BSDF']
 def add(typ,x,y,label):
  o=n.new('ShaderNode'+typ);o.location=(x,y);o.label=label;return o
 def conn(q,v):
  if isinstance(q,(int,float,tuple)):v.default_value=q
  else:lk.new(q,v)
 def mathnode(op,a,b,x,y,title):
  o=add('Math',x,y,title);o.operation=op;conn(a,o.inputs[0]);conn(b,o.inputs[1]);return o.outputs[0]
 def mix(weight,a,b,x,y,title,mode='MIX'):
  o=add('MixRGB',x,y,title);o.blend_type=mode;conn(weight,o.inputs[0]);conn(a,o.inputs[1]);conn(b,o.inputs[2]);return o.outputs[0]
 def ramp(f,stops,x,y,title):
  o=add('ValToRGB',x,y,title);r=o.color_ramp;r.interpolation='EASE'
  for i,(v,col) in enumerate(stops):
   e=r.elements[i] if i<2 else r.elements.new(v);e.position=v;e.color=(*col,1)
  conn(f,o.inputs[0]);return o.outputs[0]
 attr=add('Attribute',-2840,-740,'Local coordinates on the living fan');attr.attribute_name='Lamina'
 sep=add('SeparateXYZ',-2630,-660,'Across, length');lk.new(attr.outputs['Vector'],sep.inputs[0])
 u,v=sep.outputs[0:2]
 grain=add('TexNoise',-2600,-1110,'Petal crepe');grain.inputs['Scale'].default_value=14.1;grain.inputs['Detail'].default_value=3.7;grain.inputs['Distortion'].default_value=.524
 lk.new(attr.outputs['Vector'],grain.inputs[0])
 osc=mathnode('MULTIPLY',grain.outputs[0],.187,-2410,-1000,'Wander')
 ripple=mathnode('ADD',osc,u,-2230,-1080,'Streaks')
 fan=mathnode('MULTIPLY',ripple,38.,-2050,-1090,'Ribs')
 lines=mathnode('SINE',fan,0,-1870,-1090,'Fine ridges')
 lift=mathnode('MULTIPLY',lines,.5,-1690,-1080,'Range')
 ink=mathnode('ADD',lift,.5,-1510,-1070,'Pigment')
 pigment=ramp(ink,[(.05,(.68,.479,.76)),(.65,(1,1,1)),(.941,(1.18,1.09,1.116))],-1340,-1080,'Radiating veins')
 srcColor=bs.inputs[0].links[0].from_socket
 tinted=mix(.39,srcColor,pigment,-15,-755,'Petal colour','MULTIPLY')
 if kind==10:
  at=mathnode('SUBTRACT',v,.244,-2400,-705,'Ivory throat')
  y2=mathnode('MULTIPLY',at,1.453,-2190,-705,'Stretch')
  y2s=mathnode('MULTIPLY',y2,y2,-1990,-760,'Longitudinal')
  u2=mathnode('MULTIPLY',u,u,-2180,-490,'Transverse')
  rr=mathnode('ADD',y2s,u2,-1760,-740,'Guide radius²')
  fog=mathnode('MULTIPLY',grain.outputs[0],.018,-1950,-1430,'Soft edge')
  vv=mathnode('ADD',rr,fog,-1550,-720,'Natural edge')
  gate=ramp(vv,[(.061,(1,1,1)),(.347,(0,0,0))],-1270,-693,'White eye')
  flash=ramp(vv,[(.022,(.985,.543,.052)),(.051,(1.33,1.128,.833)),(.127,(1.184,.996,1.136)),(.413,(.639,.36,.875))],-921,-801,'Saffron landing mark')
  tinted=mix(gate,tinted,flash,196,-759,'Nectar guide')
 soft=mix(.29,grain.outputs[0],ink,185,-1128,'Papery relief')
 bump=add('Bump',415,-1051,'Ridge relief');bump.inputs['Strength'].default_value= .113;bump.inputs['Distance'].default_value=.000127
 lk.new(soft,bump.inputs['Height'])
 for o in n:
  if o.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
   lk.new(tinted,o.inputs[0]);lk.new(bump.outputs[0],o.inputs['Normal'])
  if o.type=='MIX_SHADER':o.inputs[0].default_value={10:.272,11:.182,12:.136}[kind]
  if o.type=='BSDF_PRINCIPLED':o.inputs['Roughness'].default_value=.594;o.location=(734,313)
  if o.type=='BSDF_TRANSLUCENT':o.location=(724,-516)
  if o.type=='MIX_SHADER':o.location=(1066,77)
  if o.type=='OUTPUT_MATERIAL':o.location=(1300,52)
for i,colors in [(10,[(.405,.179,.715),(.939,.686,1.04)]),(11,[(.188,.043,.394),(.568,.247,.882)]),(12,[(.103,.032,.264),(.326,.086,.542)])]:
 m=member(str(i));lamp=next(o for o in m.node_tree.nodes if o.type=='VALTORGB')
 for e,col in zip(lamp.color_ramp.elements,colors):e.color=(*col,1)
 lamina(m,i)
for ob in flower.objects:
 for k in [5,6]:ob.data.materials[k]=member('10')
# Tiny upright bark fissures, in the same local frame as the existing cork.
for label in ('01','01B','02','16','17'):
 m=member(label);nt=m.node_tree;n=nt.nodes;lk=nt.links;bs=n['Principled BSDF']
 def add(ty,x,y):
  z=n.new('ShaderNode'+ty);z.location=(x,y);return z
 tex=next(q for q in n if q.type=='TEX_COORD')
 stretch=add('VectorMath',-1390,-1130);stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.,1.,.127);lk.new(tex.outputs['Object'],stretch.inputs[0])
 no=add('TexNoise',-1170,-1150);no.inputs['Scale'].default_value=147;no.inputs['Detail'].default_value=3.86;no.inputs['Distortion'].default_value=.64;lk.new(stretch.outputs[0],no.inputs['Vector'])
 cr=add('ValToRGB',-925,-1125);cr.color_ramp.elements[0].position=.274;cr.color_ramp.elements[0].color=(.18,.152,.112,1)
 cr.color_ramp.elements[1].position=.489;cr.color_ramp.elements[1].color=(1.07,1.092,1.077,1)
 lk.new(no.outputs[0],cr.inputs[0])
 g=add('MixRGB',-223,-1080);g.blend_type='MULTIPLY';g.inputs[0].default_value=.64;lk.new(cr.outputs[0],g.inputs[2])
 lk.new(bs.inputs[0].links[0].from_socket,g.inputs[1]);lk.new(g.outputs[0],bs.inputs[0])
 bump=add('Bump',33,-1150);bump.inputs['Strength'].default_value=.357;bump.inputs['Distance'].default_value=.0024
 lk.new(cr.outputs[0],bump.inputs['Height']);lk.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);lk.new(bump.outputs[0],bs.inputs['Normal'])
# A late side sun separates the lilac curtain from its leaves. Colour and
# fill follow the changing season without modifying any exposure or old lens.
sun=D.objects['Low sun']
sun.rotation_euler=V((1.39,-2.8,-3.23)).to_track_quat('-Z','Y').to_euler()
sun.data.angle=.195
suns=[(1,1.28,(1,.862,.712)),(90,1.57,(1,.891,.719)),(119,1.72,(1,.734,.435)),(155,.99,(.701,.791,1)),(215,1.571,(1,.876,.742)),(514,1.59,(1,.914,.829)),(561,1.75,(1,.789,.571)),(624,1.03,(.743,.861,1)),(703,2.12,(1,.844,.693)),(743,2.24,(1,.851,.731)),(838,1.83,(1,.919,.822)),(906,1.98,(1,.777,.524)),(974,1.01,(.781,.886,1)),(1084,2.04,(1,.838,.75))]
key(sun.data,'energy',[(f,e) for f,e,c in suns]);key(sun.data,'color',[(f,c) for f,e,c in suns])
D.objects['Softbox'].data.energy=546
D.objects['Softbox.001'].data.energy=770
D.objects['Softbox.002'].data.energy=179
s.world.node_tree.nodes['Background'].inputs[1].default_value=.452
def lens(number,title,center,direction,distance,focal,stop,width,height):
 c=new('%02d · '%number+title,stage,D.cameras.new('Shizuku • '+title));c['Width']=width;c['Height']=height
 n=V(direction).normalized();c.location=V(center)-n*distance;c.rotation_euler=n.to_track_quat('-Z','Y').to_euler()
 c.data.lens=focal;c.data.dof.use_dof=True;c.data.dof.focus_distance=distance;c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
 return c
lens(27,'Blossom portrait',(-1.837,-1.071,4.679),(.145,1,.079),1.211,79,6.2,864,1152)
lens(28,'Clockwise whip',(-.072,-.051,1.364),(.064,1,-.142),3.47,62,6.75,756,1134)
lens(29,'Under the lilac curtain',(-.68,-.857,4.32),(-.03,1,.064),2.238,77,4.6,1280,928)
lens(30,'At the throat',(-.622,-.968,4.352),(-.046,1,.115),.878,94,7.7,1024,840)
log('Lantern veins and season light')

# Match the camera-visible sky to the far end of the original studio floor.
# This is only for upward-looking portrait cameras. Light paths are unaltered.
nt=s.world.node_tree
sky=nt.nodes.new('ShaderNodeBackground');sky.location=(30,-350);sky.inputs[0].default_value=(.509,.618,.597,1);sky.inputs[1].default_value=1.
lightpath=nt.nodes.new('ShaderNodeLightPath');lightpath.location=(-250,440)
skyMix=nt.nodes.new('ShaderNodeMixShader');skyMix.location=(460,98)
nt.links.new(lightpath.outputs['Is Camera Ray'],skyMix.inputs[0]);nt.links.new(nt.nodes['Background'].outputs[0],skyMix.inputs[1]);nt.links.new(sky.outputs[0],skyMix.inputs[2])
out=next(x for x in nt.nodes if x.type=='OUTPUT_WORLD');out.location=(702,117);nt.links.new(skyMix.outputs[0],out.inputs[0])
