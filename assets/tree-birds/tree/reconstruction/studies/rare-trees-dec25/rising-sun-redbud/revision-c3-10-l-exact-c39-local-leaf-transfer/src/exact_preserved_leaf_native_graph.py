# Exact original C3.10 direct-leaf transfer graph only.
import bpy
from leaf_mass_contact import ANCHOR as FALL_ANCHOR,EULER as FALL_EULER,SIZE as FALL_SIZE,END as FALL_END,DECAY as FALL_DECAY,PHASE1 as FALL_PHASE1,PHASE2 as FALL_PHASE2,GROUND as FALL_GROUND,SAFETY as FALL_SAFETY,N0,N1,N2,SAMPLES as FALL_GROUND_SAMPLES
sp={'H':4.1385000000000005}
bee=False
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
 def perform_preserved_leaf_flight(self,ob,proto):
  # Same single original native attached living leaf and source clock.
  # At actual detachment freeze its real visible dimensions, actual Euler
  # and live wind, then that same leaf completes unchanged flight. Only
  # grounded tissue can settle, dry and gradually leave original source.
  loc=self.n('GeometryNodeSetPosition','Original living then physically released leaf root');self.slot(loc.inputs['Geometry'],self.i.outputs['Geometry'])
  birth,span,exit0,drop,flight,close=(self.named(x) for x in ('Start frame','Open span','Exit frame','Release frame','Flight length','Senescence span'))
  onset=self.ease(self.ratio(self.f,birth,span));demise=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',exit0,self.f),close)));live_size=self.m('MULTIPLY',self.named('Specimen scale'),self.m('MULTIPLY',onset,demise))
  started=self.m('SUBTRACT',1.,self.m('LESS_THAN',self.f,drop));before=self.m('SUBTRACT',1.,started)
  end=self.named(FALL_END);decay0=self.named(FALL_DECAY);visible=self.m('MULTIPLY',self.m('GREATER_THAN',self.f,self.m('SUBTRACT',birth,.01)),self.m('LESS_THAN',self.f,self.mix(exit0,end,started)))
  fade=self.ease(self.clamp(self.m('DIVIDE',self.m('SUBTRACT',end,self.f),self.m('SUBTRACT',end,decay0))))
  land=self.m('ADD',drop,flight);q=self.ratio(self.f,drop,flight);q2=self.m('POWER',q,1.63)
  settle=self.ease(self.ratio(self.f,land,self.m('MULTIPLY',flight,.28)));dry=self.ease(self.ratio(self.f,land,16.))
  phase=self.named('Wind and phyllotaxis phase');flutter=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,5.16),phase));roll=self.m('SINE',self.m('ADD',self.m('MULTIPLY',self.sec,7.22),self.m('MULTIPLY',phase,2.64)))
  release_size=self.m('MULTIPLY',self.named(FALL_SIZE),fade);shrink=self.m('ADD',.18,self.m('MULTIPLY',self.m('SINE',phase),.04))
  horizontal=self.m('MULTIPLY',release_size,self.m('SUBTRACT',1.,self.m('MULTIPLY',shrink,dry)));thin=self.m('MULTIPLY',release_size,self.m('SUBTRACT',1.,self.m('MULTIPLY',.74,settle)))
  size=self.xyz(self.mix(live_size,horizontal,started),self.mix(live_size,horizontal,started),self.mix(live_size,thin,started))
  # Actual original native soil triangle-height contact profile evaluated
  # on this very same donor's retained fold/dehydration history, with
  # more source time samples where it first rests and lastly decays.
  t1=self.named(FALL_PHASE1);t2=self.named(FALL_PHASE2)
  fp=0.
  for count,lo,hi in ((N0,land,t1),(N1,t1,t2),(N2,t2,end)):
   fp=self.m('ADD',fp,self.m('MULTIPLY',float(count),self.ratio(self.f,lo,self.m('MAXIMUM',.00001,self.m('SUBTRACT',hi,lo)))))
  offset=0.
  for i,label in enumerate(FALL_GROUND_SAMPLES):
   w=self.m('MAXIMUM',0.,self.m('SUBTRACT',1.,self.m('ABSOLUTE',self.m('SUBTRACT',fp,float(i)))))
   offset=self.m('ADD',offset,self.m('MULTIPLY',w,self.named(label)))
  anchor=self.named(FALL_ANCHOR,'FLOAT_VECTOR');x,y,z=self.components(anchor);dx,dy,gz=self.components(self.named(FALL_GROUND,'FLOAT_VECTOR'));gz=self.m('ADD',gz,self.m('ADD',offset,self.named(FALL_SAFETY)))
  mod=self.m('MULTIPLY',self.m('MULTIPLY',q,self.m('SUBTRACT',1.,q)),.42)
  offx=self.m('ADD',self.m('MULTIPLY',dx,q),self.m('MULTIPLY',flutter,mod));offy=self.m('MULTIPLY',dy,q);offz=self.m('MULTIPLY',self.m('SUBTRACT',gz,z),q2)
  free=self.v('ADD',self.v('SUBTRACT',anchor,self.pos),self.xyz(offx,offy,offz));self.slot(loc.inputs['Offset'],self.v('ADD',self.v('SCALE',self.wind(),before),self.v('SCALE',free,started)))
  rx,ry,rz=self.components(self.named('Station attitude','FLOAT_VECTOR'));rx=self.m('ADD',rx,self.m('MULTIPLY',flutter,.086));rz=self.m('ADD',rz,self.m('MULTIPLY',roll,.041))
  fx,fy,fz=self.components(self.named(FALL_EULER,'FLOAT_VECTOR'));lx,ly,lz=self.components(self.named('Natural ground resting attitude','FLOAT_VECTOR'))
  ax=self.mix(self.m('ADD',fx,self.m('MULTIPLY',roll,self.m('MULTIPLY',mod,6.1))),lx,q2);ay=self.mix(self.m('ADD',fy,self.m('MULTIPLY',flutter,self.m('MULTIPLY',mod,5.7))),ly,q2);az=self.mix(self.m('ADD',fz,self.m('MULTIPLY',q,self.m('MULTIPLY',phase,2.))),lz,q2)
  euler=self.n('FunctionNodeEulerToRotation');self.slot(euler.inputs[0],self.xyz(self.mix(rx,ax,started),self.mix(ry,ay,started),self.mix(rz,az,started)))
  obj=self.n('GeometryNodeObjectInfo','Exact same original editable living and fallen leaf');obj.transform_space='ORIGINAL';obj.inputs['Object'].default_value=proto;obj.inputs['As Instance'].default_value=False
  inst=self.n('GeometryNodeInstanceOnPoints','Same direct leaf source identity, no duplicate detached object');self.slot(inst.inputs['Points'],loc.outputs['Geometry']);self.slot(inst.inputs['Selection'],visible);self.slot(inst.inputs['Instance'],obj.outputs['Geometry']);self.slot(inst.inputs['Rotation'],euler.outputs[0]);self.slot(inst.inputs['Scale'],size);self.slot(self.o.inputs['Geometry'],inst.outputs['Instances']);mod=ob.modifiers.new(self.t.name,'NODES');mod.node_group=self.t
