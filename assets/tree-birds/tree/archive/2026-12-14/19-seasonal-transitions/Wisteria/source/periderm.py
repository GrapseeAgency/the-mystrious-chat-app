"""Local, node-locked tissue. The materials see three independent controls:
fresh trace, green at the base of the scales, tone. They ride on the same
bud objects through dormancy, spring opening and the following summer.
"""
from math import pi
import bpy
def palette(graph,x,y):
 link=graph.links.new
 def node(kind,text,xx,yy):
  n=graph.nodes.new('ShaderNode'+kind);n.label=text;n.location=(x+xx,y+yy);return n
 def inp(a,b):
  if hasattr(a,'node'):link(a,b)
  else:b.default_value=a
 def mathop(mode,a,b,xx,yy):
  n=node('Math',mode.title(),xx,yy);n.operation=mode
  inp(a,n.inputs[0]);inp(b,n.inputs[1]);return n.outputs[0]
 def mix(mode,amt,a,b,xx,yy,label):
  n=node('MixRGB',label,xx,yy);n.blend_type=mode
  inp(amt,n.inputs[0]);inp(a,n.inputs[1]);inp(b,n.inputs[2]);return n.outputs[0]
 def xyz(src,weight,xx,yy):
  n=node('VectorMath','Across and along',xx,yy);n.operation='MULTIPLY'
  inp(src,n.inputs[0]);inp(weight,n.inputs[1]);return n.outputs[0]
 def noise(pts,scale,dist,xx,yy):
  n=node('TexNoise','Broken fibres',xx,yy);inp(pts,n.inputs['Vector'])
  n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3.4
  n.inputs['Distortion'].default_value=dist;n.inputs['Roughness'].default_value=.578
  return n.outputs[0]
 def ramp(src,cols,xx,yy,label):
  n=node('ValToRGB',label,xx,yy);n.color_ramp.interpolation='EASE';items=n.color_ramp.elements
  for i,(pos,col)in enumerate(cols):
   q=items[i]if i<2 else items.new(pos);q.position=pos
   q.color=(*col,1.)if type(col)==tuple else (col,col,col,1.)
  inp(src,n.inputs[0]);return n.outputs['Color']
 return node,inp,mathop,mix,xyz,noise,ramp
def skin(name,start,end,channel,profile,rgh):
 m=bpy.data.materials.new('Fuyume • '+name);m.use_nodes=True;m.diffuse_color=(*start,1.)
 g=m.node_tree;B=g.nodes['Principled BSDF'];B.location=(790,40);g.nodes['Material Output'].location=(1130,250)
 node,inp,op,mix,vect,noise,ramp=palette(g,-880,0)
 info=node('ObjectInfo','Node clock',-890,410)
 sep=node('SeparateXYZ','Moisture • chlorophyll • warmth',-645,433);inp(info.outputs['Color'],sep.inputs[0])
 color=mix('MIX',sep.outputs[channel],(*start,1.),(*end,1.),-392,416,'Live phase')
 warmth=mix('MULTIPLY',sep.outputs[2],color,(1.204,.807,.729,1),-144,426,'Individual hue')
 co=node('TexCoord','Resting axes',-976,-131)
 # Generated coordinates use the undeformed bounds. Neither the pores nor
 # the papery grain slide across a scale as it bends away from the axis.
 a=vect(co.outputs['Generated'],profile,-717,-107)
 grain=noise(a,7.26,.153,-470,-61)
 light=ramp(grain,[(.131,.365),(.411,.761),(.59,1.123),(.75,1.713),(.946,1.831)],-176,-38,'Veining')
 pat=mix('MULTIPLY',.835,warmth,light,173,459,'Fibrous epidermis')
 pores=noise(co.outputs['Generated'],64,.41,-446,-614)
 step=ramp(pores,[(.284,.439),(.52,1.),(.711,1.611)],-128,-494,'Lenticel dust')
 pale=mix('MULTIPLY',.566,pat,step,488,425,'Pinpricks')
 inp(pale,B.inputs['Base Color'])
 # A soft rim under raking light without making the surface look wet.
 B.inputs['Specular IOR Level'].default_value=.19;B.inputs['Roughness'].default_value=rgh
 if channel==1:B.inputs['Sheen Weight'].default_value=.092
 grain2=mix('MIX',.382,grain,pores,397,-46,'Wax and minute relief')
 q=node('Bump','Thin skin',1114,-23)
 inp(grain2,q.inputs['Height']);q.inputs['Distance'].default_value=.000093
 q.inputs['Strength'].default_value=.431;inp(q.outputs[0],B.inputs['Normal'])
 return m
def skins():
 # Linear reflectance values. Trace centres go darker as they dry; the
 # pale upper rim catches daylight independently from the wood below.
 bark=(2.54,2.71,.728);flat=(1.278,2.08,2.67);paper=(2.741,3.54,.69)
 return [skin(*row)for row in [
 ('Shoulder',(.109,.065,.034),(.115,.109,.037),1,bark,.71),
 ('Rolled margin',(.159,.097,.059),(.232,.185,.062),1,bark,.688),
 ('Exposed pad',(.216,.128,.076),(.355,.271,.157),0,flat,.773),
 ('Three interrupted veins',(.143,.072,.035),(.334,.144,.046),0,flat,.673),
 ('Bundle centres',(.061,.026,.014),(.112,.039,.009),0,flat,.71),
 ('Outer scale',(.113,.041,.026),(.148,.085,.021),1,paper,.634),
 ('New green',(.195,.127,.037),(.159,.265,.035),1,paper,.628),
 ('Pale fold',(.307,.192,.088),(.327,.437,.084),1,paper,.621),
 ('Fine red seam',(.205,.071,.046),(.268,.131,.046),1,paper,.641),
 ('Lower scale',(.125,.048,.032),(.161,.094,.041),1,paper,.67)]]
def twig(old):
 m=old.copy();m.name='Fuyume • '+old.name.split('•')[-1].strip()
 g=m.node_tree;B=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
 src=B.inputs['Base Color'].links[0].from_socket;before=B.inputs['Normal'].links[0].from_socket
 node,inp,op,mix,vect,noise,ramp=palette(g,144,-1624)
 attr=node('Attribute','Fibre flow under the node',-1330,85);attr.attribute_name='Fuyume • current'
 v=vect(attr.outputs['Vector'],(1.,1.,1.86),-1120,23)
 islands=node('TexVoronoi','Broken silver lips',-870,75)
 islands.voronoi_dimensions='3D';islands.feature='F1';islands.distance='EUCLIDEAN'
 islands.inputs['Scale'].default_value=217.28;inp(v,islands.inputs['Vector'])
 # An irregular oval with a tiny dark opening. A grain mask breaks up
 # the smoother outer edge; distance remains in the cane's material space.
 grain=noise(v,581.7,.349,-862,-409)
 jitter=op('MULTIPLY',grain,.048,-623,-383);dist=op('ADD',islands.outputs[0],jitter,-394,196)
 halo=ramp(dist,[(.015,.231),(.072,.421),(.102,1.371),(.14,1.567),(.176,1.087),(.24,1.)],-110,242,'Slit and pale surround')
 bump=ramp(dist,[(.028,.103),(.066,.219),(.105,.798),(.13,.874),(.19,.521),(.23,.5)],-114,-138,'Low interrupted rim')
 fibres=ramp(grain,[(.157,.612),(.352,.817),(.57,1.102),(.82,1.47)],231,82,'Small patches')
 tint=mix('MULTIPLY',.744,src,fibres,592,306,'Season under the skin')
 col=mix('MULTIPLY',.845,tint,halo,925,339,'Small cork lips')
 lift=node('Attribute','Old insertion',420,-494);lift.attribute_name='Fuyume • lift'
 fleck=vect(attr.outputs['Vector'],(1.34,1.34,.216),-1128,-766)
 bands=noise(fleck,411.7,.271,-854,-790)
 fine=ramp(bands,[(.195,.473),(.372,.743),(.54,1.091),(.73,1.366)],-503,-782,'Long interrupted fibres')
 amount=op('ADD',op('MULTIPLY',lift.outputs['Fac'],.446,883,-618),.462,1120,-570)
 coat=mix('MULTIPLY',amount,col,fine,1294,424,'Around the base of the bud')
 inp(coat,B.inputs['Base Color'])
 mask=mix('ADD',.22,bump,grain,594,-73,'Minute roughness')
 q=node('Bump','Shallow along a living stem',938,-174);q.inputs['Strength'].default_value=.473;q.inputs['Distance'].default_value=.000228
 ridge=mix('ADD',.28,mask,bands,621,-342,'Shallow longitudinal ridges')
 inp(ridge,q.inputs['Height']);inp(before,q.inputs['Normal']);inp(q.outputs[0],B.inputs['Normal'])
 return m
