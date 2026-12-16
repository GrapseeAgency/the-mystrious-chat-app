"""Editable optical relief of real node sites, not new wood geometry."""
import bpy
from mathutils import Vector
COORD='FW Cork coordinates'
AXIS='Imprint local axis centre'
SLOTS=6
def sockets(g,ins,outs):
 for label,kind in ins:g.interface.new_socket(name=label,in_out='INPUT',socket_type=kind)
 for label,kind in outs:g.interface.new_socket(name=label,in_out='OUTPUT',socket_type=kind)
class Board:
 def __init__(self,T):self.n,self.l=T.nodes,T.links
 def node(self,t,label,x,y):
  n=self.n.new(t);n.name=n.label=label;n.location=(x,y);return n
 def put(self,out,inp):
  if isinstance(out,bpy.types.NodeSocket):self.l.new(out,inp)
  else:inp.default_value=out
 def m(self,op,tag,a,b=None,x=0,y=0):
  z=self.node('ShaderNodeMath',tag,x,y);z.operation=op
  self.put(a,z.inputs[0])
  if b is not None:self.put(b,z.inputs[1])
  return z.outputs[0]
 def v(self,op,tag,a,b=None,x=0,y=0):
  z=self.node('ShaderNodeVectorMath',tag,x,y);z.operation=op;self.put(a,z.inputs[0])
  if b is not None:self.put(b,z.inputs[1])
  return z.outputs['Value' if op in ('DOT_PRODUCT','LENGTH','DISTANCE') else 'Vector']
 def vec(self,tag,x0,y0,z0,x=0,y=0):
  z=self.node('ShaderNodeCombineXYZ',tag,x,y)
  for a,b in zip((x0,y0,z0),z.inputs):self.put(a,b)
  return z.outputs[0]
 def split(self,tag,v,x=0,y=0):
  z=self.node('ShaderNodeSeparateXYZ',tag,x,y);self.put(v,z.inputs[0]);return z.outputs[:]
 def ramp(self,tag,w,a,b,c=0.,d=1.,x=0,y=0):
  z=self.node('ShaderNodeMapRange',tag,x,y);z.interpolation_type='SMOOTHSTEP';z.clamp=True
  for k,u in [('Value',w),('From Min',a),('From Max',b),('To Min',c),('To Max',d)]:self.put(u,z.inputs[k])
  return z.outputs['Result']
 def named(self,tag,name,kind,x,y):
  z=self.node('ShaderNodeAttribute',tag,x,y);z.attribute_type='GEOMETRY';z.attribute_name=name
  return z.outputs[kind]
 def group(self,g,tag,x,y):
  s=self.node('ShaderNodeGroup',tag,x,y);s.node_tree=g;return s
 def mix(self,tag,op,f,a,b,x,y):
  s=self.node('ShaderNodeMixRGB',tag,x,y);s.blend_type=op
  for k,z in enumerate((f,a,b)):self.put(z,s.inputs[k])
  return s.outputs[0]
FT='NodeSocketFloat';VT='NodeSocketVector'
def slotname(i,key):return 'Imprint %02d %s'%(i+1,key)
def vector_kernel():
 G=bpy.data.node_groups.new('Imprint | paired botanical marks at one node','ShaderNodeTree')
 sockets(G,[('Along',FT),('Radial unit',VT),('Frame',FT),('Station',VT),('Leaf seat',VT),('Clocks',VT)],
         [('Crease',FT),('Scuffed lip',FT),('Leaf scar',FT),('Micro height',FT)])
 b=Board(G);i=b.node('NodeGroupInput','Same woody tissue and canonical clock',-1620,320).outputs
 s,w,use=b.split('Measured cork station, model crease width, enabled',i['Station'],-1390,665)
 x,y,drop=b.split('Direction to the actual original leaf origin and abscission date',i['Leaf seat'],-1440,-60)
 open0,span,weather=b.split('Former sheath opens, leaf scar span, fade period',i['Clocks'],-1410,-680)
 target=b.vec('Direction along the circumference',x,y,0,-1200,-120)
 lateral=b.vec('Direction perpendicular to the scar',b.m('MULTIPLY','Outward transverse',-1.,y,-1300,-330),x,0,-1140,-295)
 dot=b.v('DOT_PRODUCT','Closest face of the actual leaf seat',target,i['Radial unit'],-940,-190)
 slip=b.v('DOT_PRODUCT','Opposite sides roll off',lateral,i['Radial unit'],-938,-402)
 dt=b.m('SUBTRACT','Age since the original stipule opened',i['Frame'],open0,-1190,-785)
 dt2=b.m('SUBTRACT','Age since loss of the original leaf',i['Frame'],drop,-1190,-1020)
 begin=b.ramp('Mark does not exist before the sheath releases',dt,0.,9.,x=-977,y=-641)
 attach=b.ramp('An actual leaf scar only after leaf loss',dt2,0.,7.,x=-957,y=-940)
 life=b.ramp('Worn cork trace becomes quiet as the twig ages',dt,65.,weather,1.,0.,x=-702,y=-692)
 wait=b.ramp('Season-old patch continues into flowering',dt2,100.,weather,1.,0.,x=-702,y=-1056)
 phase=b.m('MULTIPLY','Branch-side uncertainty is only the soft edge',dot,.26,-970,825)
 sine=b.m('SINE','Uneven wrapping edge',b.m('MULTIPLY','A short crease waviness',slip,5.35,-969,619),None,-766,699)
 c=b.m('ADD','No machine-perfect collar',phase,b.m('MULTIPLY','Tiny waviness',sine,.39,-560,724),-368,703)
 custom=b.m('MAXIMUM','Finite distance for an unused station',w,.000025,-1108,447)
 a=b.m('DIVIDE','Normalize along the original wood arc',b.m('SUBTRACT','Distance from the actual attachment station',i['Along'],s,-1250,585),custom,-935,455)
 u=b.m('ADD','Uneven closed stipule line at the node',a,c,-182,681)
 absu=b.m('ABSOLUTE','Two sides of the natural seam',u,None,8,656)
 core=b.ramp('Fine recessed line',absu,.18,1.18,1.,0.,x=168,y=724)
 lip=b.ramp('Cork that catches a sliver of light',b.m('ABSOLUTE','One rim side',b.m('SUBTRACT','Outside the thin seam',u,1.03,12,451),None,198,459),.2,.95,1.,0.,x=371,y=497)
 strength=b.m('MULTIPLY','Only at an authored original socket',use,b.m('MULTIPLY','Step and long-term weathering',begin,life,-478,-774),-277,-740)
 leaf_strength=b.m('MULTIPLY','Leaf scar persists separately',use,b.m('MULTIPLY','Once released and not yet absorbed',attach,wait,-439,-1082),-237,-1021)
 late=b.m('ADD','A shallow oval below the stipule line',a,2.35,-289,170)
 u0=b.m('DIVIDE','Oval height in units of the line width',late,2.39,-78,84)
 tang=b.m('DIVIDE','Small circumference at the actual seat',slip,b.m('MAXIMUM','Keep unused slots finite',span,.09,-749,-100),-540,-145)
 q1=b.m('MULTIPLY','Axis part of the scar',u0,u0,125,85)
 q2=b.m('MULTIPLY','Circumference part of the scar',tang,tang,-330,-128)
 radius=b.m('ADD','Small elliptical imprint',q1,q2,313,-35)
 mark=b.ramp('Smooth shallow shield, not a decorative dot',radius,.22,1.06,1.,0.,x=520,y=-88)
 facing=b.ramp('Do not duplicate the scar on the back of the twig',dot,.73,.97,x=116,y=-365)
 mark=b.m('MULTIPLY','A node face, not a full ring',mark,facing,755,-130)
 trace=b.m('MULTIPLY','After leaf release only',mark,leaf_strength,965,-195)
 crease=b.m('MULTIPLY','True developmental timeline gates the stipule line',core,strength,788,714)
 edge=b.m('MULTIPLY','Wear the old edge into bark',lip,strength,788,473)
 # A normal perturbation only. The actual woody skin and all control points are unmodified.
 high=b.m('ADD','Lip relief beside a shallow sheath groove',b.m('MULTIPLY','Recess',crease,-.66,1010,668),
   b.m('ADD','Shallow relief at the scar and stipule edge',b.m('MULTIPLY','Rolled cork lip',edge,.48,994,391),b.m('MULTIPLY','Bare shield relief',trace,.39,994,29),1197,379),1388,710)
 out=b.node('NodeGroupOutput','Separate annular and leaf scars on one shoot',1609,422)
 for key,val in [('Crease',crease),('Scuffed lip',edge),('Leaf scar',trace),('Micro height',high)]:b.put(val,out.inputs[key])
 return G
def fields():
 U=vector_kernel()
 G=bpy.data.node_groups.new('Imprint | persistent nodes of existing magnolia wood','ShaderNodeTree')
 sockets(G,[],[('Crease',FT),('Scuffed lip',FT),('Leaf scar',FT),('Micro height',FT)])
 b=Board(G)
 uv=b.named('Original non-sliding material coordinates',COORD,'Vector',-1370,520)
 xy=b.named('Centre of the original branch surface chart',AXIS,'Vector',-1370,230)
 px,py,pz=b.split('Branch chart in metres',uv,-1152,473)
 dx,dy,_=b.split('Remove baked lateral texture origin',b.v('SUBTRACT','Local cork coordinates',uv,xy,-1150,134),-930,134)
 d=b.v('NORMALIZE','Direction reached around the real twig',b.vec('Radial direction',dx,dy,0.,-701,178),None,-494,212)
 f=b.node('ShaderNodeValue','Native frame (no clock resets)',-920,735).outputs[0]
 drv=f.driver_add('default_value').driver;drv.type='SCRIPTED';drv.expression='frame'
 first=b.m('GREATER_THAN','Separate earlier survey unchanged',f,961.5,-693,717)
 last=b.m('LESS_THAN','Original documented seasonal timeline',f,9904.501,-690,563)
 stage=b.m('MULTIPLY','Inspect only the original growing seasons',first,last,-426,705)
 rows=[]
 for idx in range(SLOTS):
  x=-155;y=743-idx*550
  q=b.group(U,'Original mark %02d'% (idx+1),x+430,y)
  for name,v in zip(('Along','Radial unit','Frame'),(pz,d,f)):b.put(v,q.inputs[name])
  for j,key in enumerate(('Station','Leaf seat','Clocks')):
   a=b.named('Point attributes | '+slotname(idx,key),slotname(idx,key),'Vector',x,y-167*j)
   b.put(a,q.inputs[key])
  rows.append(q.outputs)
 out=b.node('NodeGroupOutput','Periderm links on the existing material',1636,612)
 for j,key in enumerate(('Crease','Scuffed lip','Leaf scar','Micro height')):
  a=rows[0][key]
  for i,r in enumerate(rows[1:],1):
   op='MINIMUM' if key=='Micro height' else 'MAXIMUM'
   # Height needs to admit both the raised lip and the depression,
   # even alongside slots which are inactive and have zero weight.
   op='ADD' if key=='Micro height'else op
   a=b.m(op,'Combine original nodes %s %s'%(key,i),a,r[key],684+i*150,677-j*459)
  b.put(b.m('MULTIPLY','Canonical clock gate '+key,a,stage,1515,692-j*313),out.inputs[key])
 return G
def continuing_skin(old,U):
 M=old.copy();M.name='Imprint | '+old.name;M.use_fake_user=True
 b=Board(M.node_tree)
 S=next(n for n in b.n if n.type=='BSDF_PRINCIPLED')
 p=Vector(S.location);point=p+Vector((-395.,-780.))
 g=b.group(U,'New thin scars, old bark',point.x,point.y)
 for k in ('Base Color','Normal'):
  i=S.inputs[k];assert i.is_linked,(M.name,k)
 source=S.inputs['Base Color'].links[0].from_socket
 normal=S.inputs['Normal'].links[0].from_socket
 shade=b.m('MULTIPLY','A narrow shaded crease, not a painted band',g.outputs['Crease'],.55,p.x-450,p.y+382)
 ring=b.mix('Same periderm with a fine line','MULTIPLY',shade,source,(.47,.42,.34,1.),p.x-247,p.y+337)
 mark=b.m('MULTIPLY','A slightly warmer leaf scar near the leaf origin',g.outputs['Leaf scar'],.48,p.x-455,p.y+612)
 warmth=b.mix('Closed leaf mark weathers into the wood','MIX',mark,ring,(.211,.132,.058,1.),p.x-35,p.y+372)
 lip=b.m('MULTIPLY','The tapered outline of the old sheath',g.outputs['Scuffed lip'],.31,p.x-247,p.y+762)
 gloss=b.mix('Original bark color with a restrained light rim','MULTIPLY',lip,warmth,(1.24,1.16,1.06,1.),p.x+187,p.y+362)
 n=b.node('ShaderNodeBump','Microscopic normals only, old skin not displaced',p.x+177,p.y-496)
 n.inputs['Strength'].default_value=.62;n.inputs['Distance'].default_value=.00024
 b.put(g.outputs['Micro height'],n.inputs['Height']);b.put(normal,n.inputs['Normal'])
 b.put(gloss,S.inputs['Base Color']);b.put(n.outputs['Normal'],S.inputs['Normal'])
 S.location+=Vector((433.0,0.))
 return M
