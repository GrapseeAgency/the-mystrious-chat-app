"""Growth belongs to a station on a stem. Each station remembers the season
it grew in; no screen-space texture or hue-changing light is involved."""
import colorsys
Uname='Kioku • pith coordinates'
Bname='Kioku • station set'
Tname='Kioku • face'
def wood_shader():
 m=D.materials.new('Kioku • sap through silvered grain')
 m.use_nodes=True;m.diffuse_color=(.199,.163,.119,1)
 g=m.node_tree;links=g.links;n=g.nodes
 output=n.get('Material Output');output.location=(1720,110)
 bs=n.get('Principled BSDF');bs.location=(1350,110);bs.inputs['Specular IOR Level'].default_value=.213
 def node(t,x,y,title):
  a=n.new('ShaderNode'+t);a.location=(x,y);a.label=title;return a
 def inp(v,port):
  if hasattr(v,'node'):links.new(v,port)
  else:port.default_value=v
 def attr(t,name,y):
  a=node('Attribute',-2290,y,name);a.attribute_name=name;return a.outputs[t]
 def op(t,a,b,x,y,title=''):
  q=node('Math',x,y,title);q.operation=t
  inp(a,q.inputs[0]);inp(b,q.inputs[1]);return q.outputs[0]
 def tint(t,r,a,b,x,y,title):
  q=node('MixRGB',x,y,title);q.blend_type=t;inp(r,q.inputs[0]);inp(a,q.inputs[1]);inp(b,q.inputs[2]);return q.outputs[0]
 def scale(pts,x,y,stretch):
  a=node('VectorMath',x,y,'Along the grain');a.operation='MULTIPLY'
  inp(pts,a.inputs[0]);inp(stretch,a.inputs[1]);return a.outputs['Vector']
 def noise(pts,x,y,hz,stretch,detail,dist,title):
  a=node('TexNoise',x,y,title)
  inp(scale(pts,x-230,y,stretch),a.inputs['Vector']);a.inputs['Scale'].default_value=hz
  a.inputs['Detail'].default_value=detail;a.inputs['Distortion'].default_value=dist
  a.inputs['Roughness'].default_value=.622;return a.outputs['Fac']
 def ramp(v,x,y,items,title):
  a=node('ValToRGB',x,y,title);a.width=252;c=a.color_ramp;c.interpolation='EASE'
  for j,(f,b) in enumerate(items):
   e=c.elements[j] if j<2 else c.elements.new(f);e.position=f;e.color=(*b,1)
  inp(v,a.inputs[0]);return a.outputs[0]
 age=node('Value',-2290,1323,'Local time • frames');age=age.outputs[0]
 age.default_value=1.;age.keyframe_insert(data_path='default_value',frame=1)
 age.default_value=1092.;age.keyframe_insert(data_path='default_value',frame=1092)
 for c in action(g).fcurves:
  for w in c.keyframe_points:w.interpolation='LINEAR'
 local=op('SUBTRACT',age,attr('Fac',Bname,1080),-1823,1220,'Age at this station')
 c=op('MULTIPLY',local,1./181.,-1563,1220)
 sap=ramp(c,-882,1208,[(0,(.143,.244,.038)),(.082,(.126,.179,.044)),(.261,(.157,.118,.057)),(.491,(.136,.098,.062)),(.97,(.214,.184,.142))],'Sap • first brown • silver')
 pos=attr('Vector',Uname,663)
 grey=noise(pos,-1678,724,8.9,(1.,1.,.683),5.4,.341,'Weathered exposure')
 dust=noise(pos,-1678,242,49.7,(1.,1.,.244),3.54,.733,'Grain')
 streak=noise(pos,-1678,-282,124,(1.,1.,.099),4.8,.53,'Fluting')
 tip=noise(pos,-1678,-730,376.,(1.,1.,.611),2.46,.32,'Fine cork')
 face=attr('Fac',Tname,-1191)
 shade=ramp(dust,-1105,337,[(.134,(.468,.44,.393)),(.347,(.778,.742,.721)),(.646,(1.124,1.126,1.138)),(.91,(1.374,1.435,1.519))],'Clouded cork')
 lines=ramp(streak,-1105,-149,[(.223,(.131,.115,.079)),(.301,(.398,.341,.285)),(.407,(.918,.927,.934)),(.69,(1.092,1.089,1.062))],'Broken threads')
 weather=ramp(grey,-1149,746,[(.16,(.257,.251,.202)),(.455,(.803,.753,.654)),(.57,(1.027,1.077,1.049)),(.748,(1.724,1.841,1.765))],'Pale, grey-green patches')
 u=op('MINIMUM',op('MAXIMUM',op('MULTIPLY',c,1.48,-735,-421),.0,-530,-421),1,-320,-421,'Set wood')
 pat=tint('MULTIPLY',u,sap,weather,-335,808,'Bleaching later in life')
 pat=tint('MULTIPLY',.85,pat,shade,-56,643,'Fibres')
 pat=tint('MULTIPLY',.743,pat,lines,194,440,'Fine grooves')
 pep=ramp(tip,-1094,-742,[(.228,(.46,.432,.399)),(.503,(.987,.997,1.008)),(.753,(1.639,1.67,1.595))],'Small silver flecks')
 pat=tint('MULTIPLY',.532,pat,pep,484,411,'Fine flecks')
 pat=tint('MULTIPLY',1.,pat,face,728,421,'Sheltered and exposed sides')
 inp(pat,bs.inputs['Base Color'])
 inp(op('ADD',op('MULTIPLY',u,.261,719,694),.512,971,698,'Wax to cork'),bs.inputs['Roughness'])
 fine=op('MULTIPLY',tip,.21,-376,-794);bump=op('ADD',fine,lines,45,-422)
 q=node('Bump',742,-199,'Shallow and smooth, not deeply fissured')
 inp(bump,q.inputs['Height']);q.inputs['Distance'].default_value=.00113
 inp(op('ADD',op('MULTIPLY',u,.297,107,-643),.023,483,-637),q.inputs['Strength']);inp(q.outputs[0],bs.inputs['Normal'])
 return m
woodmat=wood_shader()
def paint(o,P0,age,tone):
 m=o.data
 def att(name,t,v):
  a=m.attributes.new(name,t,'POINT')
  a.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',np.asarray(v,dtype='f').ravel())
 assert P0.size==len(m.vertices)*3
 att(Uname,'FLOAT_VECTOR',P0)
 att(Bname,'FLOAT',np.broadcast_to(age,P0.shape[:-1]))
 att(Tname,'FLOAT',np.broadcast_to(tone,P0.shape[:-1]))
 assert len(m.materials)==1,o.name
 m.materials[0]=woodmat
def intrinsic(p,shift):
 ctr=p.mean(1)
 length=np.concatenate(([0.],np.cumsum(np.linalg.norm(np.diff(ctr,axis=0),axis=1))))
 angle=np.arange(p.shape[1])*(2*pi/p.shape[1])
 rad=np.linalg.norm(p-ctr[:,None,:],axis=2)
 return np.stack([np.cos(angle)*rad+shift,np.sin(angle)*rad+shift*.391,np.broadcast_to(length[:,None],rad.shape)],axis=2)
log('Cork shader')
