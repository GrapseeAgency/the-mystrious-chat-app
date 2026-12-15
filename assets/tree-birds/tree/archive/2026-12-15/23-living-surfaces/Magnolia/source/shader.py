"""Original procedural surface model for smooth bark and lenticels.
No external image is used to stand in for saucer magnolia bark."""
import bpy,math

def surface():
 m=bpy.data.materials.new('Silver Skin • living bark')
 m.diffuse_color=(.273,.273,.241,1)
 m.use_nodes=True
 m['Purpose']='Smooth periderm, from exposed tender shoot to soft silver-gray bark. Cork texture and stem pores grow with material coordinates; no vertex displacement.'
 n=m.node_tree.nodes;L=m.node_tree.links
 n.clear()
 def N(t,label,x,y):
  q=n.new(t);q.name=q.label=label;q.location=(x,y);return q
 def put(v,s):
  if isinstance(v,bpy.types.NodeSocket):L.new(v,s)
  else:s.default_value=v
 def math(op,label,x,y,a,b):
  q=N('ShaderNodeMath',label,x,y);q.operation=op;put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[0]
 def a(name,label,x,y,kind='GEOMETRY'):
  q=N('ShaderNodeAttribute',label,x,y);q.attribute_type=kind;q.attribute_name=name;return q.outputs
 def mx(label,x,y,f,u,v):
  q=N('ShaderNodeMixRGB',label,x,y);put(f,q.inputs[0]);put(u,q.inputs[1]);put(v,q.inputs[2]);return q.outputs[0]
 def noise(label,x,y,vec,scale,d=2.,rough=.5):
  q=N('ShaderNodeTexNoise',label,x,y);put(vec,q.inputs['Vector']);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=d;q.inputs['Roughness'].default_value=rough;return q.outputs['Fac']
 def vec(v,x,y,label,scale):
  q=N('ShaderNodeVectorMath',label,x,y);q.operation='MULTIPLY';put(v,q.inputs[0]);q.inputs[1].default_value=scale;return q.outputs[0]
 def r(x,y,name,v,points):
  q=N('ShaderNodeValToRGB',name,x,y);put(v,q.inputs[0]);R=q.color_ramp;R.interpolation='EASE'
  rt=R.elements
  for i,(p,c) in enumerate(points):
   e=rt[i] if i<2 else rt.new(p)
   e.position=p;e.color=(c,c,c,1) if isinstance(c,(float,int)) else (*c,1)
  return q.outputs[0]
 # Slow colour changes reveal the same structure, without repainting the growth keys.
 c=a('FW Cork coordinates','Branch-aligned rest coordinates',-1540,530)['Vector']
 w=a('FW Mature cortex','Expanded age-25 rest coordinates',-1540,118)['Vector']
 birth=a('FW Cork born','First year of this wood',-1540,950)['Fac']
 season=N('ShaderNodeValue','Common calendar • elapsed years',-1520,1170).outputs[0]
 f=season.driver_add('default_value');f.driver.type='SCRIPTED'
 f.driver.expression='(2.+(frame-1.)/10.) if frame<231 else (25. if frame<962 else ((frame-962.)/183. if frame<1145 else 1.+(frame-1145.)/365.))'
 age=math('SUBTRACT','Age of the surface',-1310,1000,season,birth)
 tender=r(-1080,1100,'Young green to warm cork',math('MULTIPLY','Subannual maturity',-1310,1180,age,1.5),[(.065,0),(.96,1)])
 silver=r(-830,975,'Slow silvering of older wood',math('MULTIPLY','Tree-scale maturation',-1080,850,age,.129),[(.06,0),(.94,1)])
 weather=r(-575,860,'Trace of roughness only at oldest wood',math('MULTIPLY','Late periderm',-830,785,age,.061),[(.30,0),(.82,1)])
 broad=noise('Soft patches • never plated',-1290,505,c,49.,2.5,.56)
 mott=noise('Centimeter clouds of weathered silver',-1280,-298,w,23.,2.25,.65)
 wash=noise('Irregular pebble-grey specks',-1280,-535,w,177.,1.7,.58)
 stone=mx('Silver has larger stains and small dispersed flecks',-1040,-407,.32,mott,wash)
 small=noise('Thin periderm grain' ,-1290,246,c,365.,2.,.5)
 olive=r(-1050,540,'Wet green and yellow olive',broad,[(.2,(.037,.065,.018)),(.8,(.142,.174,.056)),(.49,(.078,.112,.031))])
 brown=r(-1050,284,'Fresh hazel cork',broad,[(.2,(.124,.093,.073)),(.8,(.295,.232,.18)),(.52,(.214,.168,.117))])
 pewter=r(-820,460,'Soft ash and silver-grey, irregular warm mottling',stone,[(.22,(.094,.092,.075)),(.78,(.398,.407,.383)),(.5,(.212,.228,.221))])
 olive2=mx('Hardening changes the rind, not the whole tree',-568,525,tender,olive,brown)
 base=mx('The established bark',-343,440,silver,olive2,pewter)
 stretch=vec(c,-1280,-172,'Cork pores elongate sideways',(.81,.81,3.4))
 q=N('ShaderNodeTexVoronoi','Uneven, sparse breathing pores',-1050,-138)
 put(stretch,q.inputs['Vector'])
 q.inputs['Scale'].default_value=850
 q.inputs['Randomness'].default_value=.96
 edge=q.outputs['Distance']
 pores=r(-800,-69,'Soft rims, not a dotted paint coat',edge,[(.14,1),(.38,0),(.25,.43)])
 thresholds=r(-815,-341,'Not every cell forms a pore',small,[(.43,0),(.695,1)])
 dots=math('MULTIPLY','Born in uneven patches',-575,-28,pores,thresholds)
 dot_life=mx('Pores strongest on younger smooth twigs',-580,-273,silver,(.86,.86,.86,1),(.315,.315,.315,1))
 cover=math('MULTIPLY','Softened cork-pore contrast',-363,-25,dots,dot_life)
 colour=mx('Pale grey-tan pores',-108,300,cover,base,(.449,.403,.342,1))
 seam=a('Velvet crease','Preserve the branch shoulder relief',-568,117)['Fac']
 accent=math('MULTIPLY','Fine shade at the existing branch bark ridge',-310,140,seam,.36)
 colour=mx('Ambient shade inside the existing crease',75,316,accent,colour,(.08,.076,.064,1))
 # A low-amplitude highlight breakup only. No cracks, cambial marks, or
 # actual gas exchange is claimed, and the existing junction meshes stay intact.
 ridges=noise('Very fine lengthwise weathering',-575,-525,vec(w,-1070,-735,'Bark softens into slight vertical grain',(1.7,1.7,.62)),198.,2.1,.58)
 height=math('ADD','Pore lips plus fine relief',-113,-155,math('MULTIPLY','Slight shallow ridges',-350,-432,ridges,weather),math('MULTIPLY','Raised cork lips',-350,-200,dots,.5))
 bump=N('ShaderNodeBump','Thin skin only • no displacement',135,-16)
 put(height,bump.inputs['Height']);bump.inputs['Distance'].default_value=.00072;bump.inputs['Strength'].default_value=.42
 rough_col=r(-575,-655,'Old bark is matte but not uniform',wash,[(.23,.56),(.81,.86)])
 gloss=mx('More matte as periderm develops',-110,601,tender,(.47,.47,.47,1),rough_col)
 bs=N('ShaderNodeBsdfPrincipled','Bark',352,341);bs.inputs['Specular IOR Level'].default_value=.29;put(colour,bs.inputs['Base Color']);put(gloss,bs.inputs['Roughness']);put(bump.outputs['Normal'],bs.inputs['Normal'])
 out=N('ShaderNodeOutputMaterial','Surface',654,341);L.new(bs.outputs[0],out.inputs['Surface'])
 return m
