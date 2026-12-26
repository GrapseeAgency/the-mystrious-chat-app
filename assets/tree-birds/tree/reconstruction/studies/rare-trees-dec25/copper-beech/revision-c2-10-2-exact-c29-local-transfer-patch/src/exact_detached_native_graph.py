# Exact original C2.10.1 node graph implementation, no other source rebuild.
import bpy
from leaf_fold_clock import leaf_fold_keys
from host_wind_routes import ROUTE_ATTR,STRIDE
from detached_petiole_transfer import BLADE as DETACHED_BLADE,DROP as DETACHED_DROP,LOSS as DETACHED_LOSS,ATTACHED_EXIT,ATTACHED_CLOSE,SIZE as DETACHED_SIZE,EXIT as DETACHED_EXIT,DECAY as DETACHED_DECAY,ANCHOR as DETACHED_ANCHOR,EULER as DETACHED_EULER,GROUND as DETACHED_GROUND,GROUND_N,GROUND_SAMPLES,GROUND_SAFETY
sp={'H':21.6}
bee=True
class NG:
 def __init__(self,name):
  g=self.t=bpy.data.node_groups.new(name,'GeometryNodeTree')
  g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  self.i=g.nodes.new('NodeGroupInput');self.o=g.nodes.new('NodeGroupOutput')
  self.i.location=(-960,350);self.o.location=(930,360)
  self.clock=g.nodes.new('GeometryNodeInputSceneTime');self.clock.label='Authored edit clock, not native capture dates'
  self.f=self.clock.outputs['Frame'];self.sec=self.clock.outputs['Seconds']
  self.pos=g.nodes.new('GeometryNodeInputPosition').outputs['Position']
 def n(self,t,l=''):
  n=self.t.nodes.new(t)
  j=len(self.t.nodes);n.location=((-9+j%9)*180,150-(j//9)*172)
  if l:n.label=l
  return n
 def slot(self,i,v):
  if isinstance(v,bpy.types.NodeSocket):self.t.links.new(v,i)
  else:i.default_value=v
 def m(self,op,a,b=None,l=''):
  n=self.n('ShaderNodeMath',l);n.operation=op;self.slot(n.inputs[0],a)
  if b is not None:self.slot(n.inputs[1],b)
  return n.outputs[0]
 def v(self,op,a,b):
  n=self.n('ShaderNodeVectorMath');n.operation=op;self.slot(n.inputs[0],a)
  self.slot(n.inputs['Scale'] if op=='SCALE' else n.inputs[1],b)
  return n.outputs[0]
 def xyz(self,x,y,z):
  n=self.n('ShaderNodeCombineXYZ')
  for i,v in enumerate((x,y,z)):self.slot(n.inputs[i],v)
  return n.outputs['Vector']
 def components(self,v):
  n=self.n('ShaderNodeSeparateXYZ');self.slot(n.inputs[0],v)
  return tuple(n.outputs[x] for x in 'XYZ')
 def named(self,name,typ='FLOAT'):
  n=self.n('GeometryNodeInputNamedAttribute');n.data_type=typ;n.inputs['Name'].default_value=name
  return n.outputs['Attribute']
 def clamp(self,s):return self.m('MINIMUM',1.,self.m('MAXIMUM',0.,s))
 def ratio(self,x,a,b):return self.clamp(self.m('DIVIDE',self.m('SUBTRACT',x,a),b))
 def ease(self,s):return self.m('MULTIPLY',self.m('MULTIPLY',s,s),self.m('SUBTRACT',3.,self.m('MULTIPLY',2.,s)))
 def mix(self,a,b,s):return self.m('ADD',a,self.m('MULTIPLY',s,self.m('SUBTRACT',b,a)))
 def wind(self):
  x,y,z=self.components(self.pos)
  # Root zero; influence proportional to square of unrestrained height.
  lift=self.m('POWER',self.clamp(self.m('DIVIDE',z,sp['H'])),1.52)
  ph=self.m('ADD',self.m('MULTIPLY',self.sec,1.79),self.m('ADD',self.m('MULTIPLY',x,.73),self.m('MULTIPLY',z,-.38)))
  sw=self.m('SINE',ph)
  yy=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,3.73),self.m('MULTIPLY',y,1.12)))
  dx=self.m('MULTIPLY',lift,self.m('ADD',self.m('MULTIPLY',sw,(.157 if bee else .071)),self.m('MULTIPLY',yy,(.047 if bee else .022))))
  dy=self.m('MULTIPLY',lift,self.m('ADD',self.m('MULTIPLY',sw,(.058 if bee else .029)),self.m('MULTIPLY',yy,.014)))
  dz=self.m('MULTIPLY',lift,self.m('MULTIPLY',yy,.008))
  young=self.m('MULTIPLY',self.m('SUBTRACT',1.,self.ratio(self.f,36.,55.)),self.m('POWER',self.clamp(self.m('DIVIDE',z,.34)),1.64))
  dx=self.m('ADD',dx,self.m('MULTIPLY',young,self.m('MULTIPLY',sw,.0068)))
  dy=self.m('ADD',dy,self.m('MULTIPLY',young,self.m('MULTIPLY',yy,.0032)))
  return self.xyz(dx,dy,dz)
 def physical_host_wind(self,wind,reference):
  # Source mesh vertices encode the actual deformed rest parent rings and
  # child cap across the original keyed age deck. Field sampling is on that
  # point-only local control geometry, never on the modified wood itself.
  # The same small coherent offset affects all geometry and organ points
  # with this genuine original owner route. Route zero stays identical.
  info=self.n('GeometryNodeObjectInfo','Exact local wind host reference')
  info.transform_space='ORIGINAL'
  info.inputs['Object'].default_value=reference
  info.inputs['As Instance'].default_value=False
  route=self.named(ROUTE_ATTR)
  r0=self.m('MULTIPLY',self.m('MAXIMUM',0.,self.m('SUBTRACT',route,1.)),float(STRIDE))
  def sample(field,j,label):
   n=self.n('GeometryNodeSampleIndex',label)
   n.data_type='FLOAT_VECTOR';n.domain='POINT';n.clamp=False
   self.slot(n.inputs['Geometry'],info.outputs['Geometry'])
   self.slot(n.inputs['Value'],field)
   self.slot(n.inputs['Index'],self.m('ADD',r0,float(j)))
   return n.outputs['Value']
  frac=self.components(sample(self.pos,18,'Actual source host section fraction'))[0]
  def sum6(j,label):
   z=sample(wind,j,label)
   for i in range(1,6):z=self.v('ADD',z,sample(wind,j+i,label))
   return z
  h0=sum6(0,'Actual earlier host ring wind')
  h1=sum6(6,'Actual next host ring wind')
  child=sum6(12,'Actual own cap wind')
  h=self.v('ADD',self.v('SCALE',h0,self.m('SUBTRACT',1.,frac)),self.v('SCALE',h1,frac))
  residual=self.v('SCALE',self.v('SUBTRACT',h,child),1./6.)
  coherent=self.v('SCALE',residual,self.m('GREATER_THAN',route,0.))
  return self.v('ADD',wind,coherent)
 def actual_detached_transfer(self,ob,transfer_spray):
  # A real detached blade appears only when the same original attached
  # selective donor loses that blade. Released tissue follows its previously
  # frozen routed physical petiole, not the live branch position afterwards.
  loc=self.n('GeometryNodeSetPosition','True released original petiole and original flight')
  self.slot(loc.inputs['Geometry'],self.i.outputs['Geometry'])
  release=self.named(DETACHED_DROP);end=self.named(DETACHED_EXIT);ds=self.named(DETACHED_DECAY)
  attached_exit=self.named(ATTACHED_EXIT);close=self.named(ATTACHED_CLOSE);threshold=self.named(DETACHED_LOSS)
  demise=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',attached_exit,self.f),close)));area=self.m('MULTIPLY',demise,demise)
  is_last=self.m('LESS_THAN',threshold,.00001)
  ordinary=self.m('SUBTRACT',1.,self.m('GREATER_THAN',area,threshold));last=self.m('SUBTRACT',1.,self.m('LESS_THAN',self.f,attached_exit))
  released=self.mix(ordinary,last,is_last);visible=self.m('MULTIPLY',released,self.m('LESS_THAN',self.f,end))
  decay=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',end,self.f),self.m('SUBTRACT',end,ds))))
  size=self.m('MULTIPLY',self.named(DETACHED_SIZE),decay)
  q=self.ratio(self.f,release,self.named('Flight length'));q2=self.m('POWER',q,1.63)
  phase=self.named('Wind and phyllotaxis phase');flutter=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,5.16),phase));roll=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,7.22),self.m('MULTIPLY',phase,2.64)))
  mod=self.m('MULTIPLY',self.m('MULTIPLY',q,self.m('SUBTRACT',1.,q)),.42)
  anchor=self.named(DETACHED_ANCHOR,'FLOAT_VECTOR');x,y,z=self.components(anchor);dx,dy,g0=self.components(self.named(DETACHED_GROUND,'FLOAT_VECTOR'))
  # The actual original shared blade fold animation is also the exact
  # real terrain-contact envelope driver, including lying curled leaves.
  val=self.n('ShaderNodeValue','Exact original relative leaf curl clock')
  for frame,v in leaf_fold_keys(True,transfer_spray['group'],transfer_spray['kind']):
   val.outputs[0].default_value=v;val.outputs[0].keyframe_insert('default_value',frame=frame)
  ad=self.t.animation_data;assert ad and ad.action
  curves=[fc for fc in ad.action.fcurves if fc.data_path==val.outputs[0].path_from_id('default_value')];assert len(curves)==1
  for k in curves[0].keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
  curves[0].update();fp=self.m('MULTIPLY',self.clamp(val.outputs[0]),float(GROUND_N));actual_contact=0.
  for i,label in enumerate(GROUND_SAMPLES):
   weight=self.m('MAXIMUM',0.,self.m('SUBTRACT',1.,self.m('ABSOLUTE',self.m('SUBTRACT',fp,float(i)))))
   actual_contact=self.m('ADD',actual_contact,self.m('MULTIPLY',weight,self.named(label)))
  gz=self.m('ADD',g0,self.m('ADD',self.m('MULTIPLY',decay,actual_contact),self.named(GROUND_SAFETY)))
  offx=self.m('ADD',self.m('MULTIPLY',dx,q),self.m('MULTIPLY',flutter,mod));offy=self.m('MULTIPLY',dy,q);offz=self.m('MULTIPLY',self.m('SUBTRACT',gz,z),q2)
  self.slot(loc.inputs['Offset'],self.v('ADD',self.v('SUBTRACT',anchor,self.pos),self.xyz(offx,offy,offz)))
  rx,ry,rz=self.components(self.named(DETACHED_EULER,'FLOAT_VECTOR'))
  rx=self.mix(self.m('ADD',rx,self.m('MULTIPLY',roll,self.m('MULTIPLY',mod,6.1))),.04,q2)
  ry=self.mix(self.m('ADD',ry,self.m('MULTIPLY',flutter,self.m('MULTIPLY',mod,5.7))),.06,q2)
  rz=self.m('ADD',rz,self.m('MULTIPLY',q,self.m('MULTIPLY',phase,2.)))
  euler=self.n('FunctionNodeEulerToRotation');self.slot(euler.inputs[0],self.xyz(rx,ry,rz))
  joined=self.n('GeometryNodeJoinGeometry','Same existing detached row, exact original lamina donor')
  blade=self.named(DETACHED_BLADE)
  for i,o in enumerate(transfer_spray['singles']):
   source=self.n('GeometryNodeObjectInfo','Exact actual corresponding original node blade');source.transform_space='ORIGINAL';source.inputs['Object'].default_value=o;source.inputs['As Instance'].default_value=False
   inst=self.n('GeometryNodeInstanceOnPoints','Complementary physical leaf detachment from same original twig')
   selection=self.m('MULTIPLY',visible,self.m('LESS_THAN',self.m('ABSOLUTE',self.m('SUBTRACT',blade,float(i))),.25))
   self.slot(inst.inputs['Points'],loc.outputs['Geometry']);self.slot(inst.inputs['Selection'],selection);self.slot(inst.inputs['Instance'],source.outputs['Geometry']);self.slot(inst.inputs['Rotation'],euler.outputs[0]);self.slot(inst.inputs['Scale'],self.xyz(size,size,size));self.slot(joined.inputs['Geometry'],inst.outputs['Instances'])
  self.slot(self.o.inputs['Geometry'],joined.outputs['Geometry']);modifier=ob.modifiers.new(self.t.name,'NODES');modifier.node_group=self.t
