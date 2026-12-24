"""Native Geometry Nodes used by the Rare Trees pair. All animated networks editable."""
import bpy
AGE="Growth age"
YEAR="Season clock"
def socket(seq,name=None,t=None):
 matches=[q for q in seq if (name is None or q.name==name) and (t is None or q.type==t) and q.enabled and not getattr(q,"is_unavailable",False)]
 if not matches:raise RuntimeError(f"Missing native socket {name} / {t}")
 return matches[0]
def prop_driver(id,path,sc,key,expression="v"):
 d=id.driver_add(path);r=d.driver;r.type="SCRIPTED"
 v=r.variables.new();v.name="v";v.type="SINGLE_PROP";v.targets[0].id_type="SCENE";v.targets[0].id=sc;v.targets[0].data_path='["'+key+'"]'
 r.expression=expression
 return d
class G:
 def __init__(self,label,lives=False):
  self.t=bpy.data.node_groups.new(label,"GeometryNodeTree");self.i=0;self.d={}
  for d in ("INPUT","OUTPUT"):self.t.interface.new_socket(name="Geometry",in_out=d,socket_type="NodeSocketGeometry")
  if lives:
   for k in (AGE,YEAR):self.d[k]=self.t.interface.new_socket(name=k,in_out="INPUT",socket_type="NodeSocketFloat")
  self.a=self.node("NodeGroupInput");self.z=self.node("NodeGroupOutput")
 def node(self,k,label=None):
  x=self.t.nodes.new(k);x.location=((self.i//7)*210,-(self.i%7)*160);self.i+=1
  if label:x.label=label
  return x
 def set(self,s,q):
  if isinstance(q,bpy.types.NodeSocket):self.t.links.new(q,s)
  else:s.default_value=q
 def M(self,o,*a):
  n=self.node("ShaderNodeMath");n.operation=o
  for q,v in zip(n.inputs,a):self.set(q,v)
  return n.outputs[0]
 def V(self,o,a,b):
  n=self.node("ShaderNodeVectorMath");n.operation=o
  self.set(n.inputs[0],a);self.set(socket(n.inputs,"Scale") if o=="SCALE" else n.inputs[1],b)
  return n.outputs[0]
 def c(self,*x): 
  n=self.node("ShaderNodeCombineXYZ")
  for q,v in zip(n.inputs,x):self.set(q,v)
  return n.outputs[0]
 def split(self,x):
  n=self.node("ShaderNodeSeparateXYZ");self.set(n.inputs[0],x);return tuple(n.outputs)
 def times(self,a,b):return self.M("MULTIPLY",a,b)
 def divide(self,a,b):return self.M("DIVIDE",a,b)
 def plus(self,a,b):return self.M("ADD",a,b)
 def minus(self,a,b):return self.M("SUBTRACT",a,b)
 def invert(self,x):return self.minus(1.,x)
 def sin(self,x):return self.M("SINE",x)
 def unit(self,x):return self.M("MINIMUM",1.,self.M("MAXIMUM",0.,x))
 def smooth(self,t,a,b):
  x=self.unit(self.divide(self.minus(t,a),self.minus(b,a)))
  return self.times(self.times(x,x),self.minus(3.,self.times(2.,x)))
 def mix(self,a,b,x):return self.V("ADD",a,self.V("SCALE",self.V("SUBTRACT",b,a),x))
 def attr(self,k,t):
  n=self.node("GeometryNodeInputNamedAttribute",k);n.data_type=t;n.inputs["Name"].default_value=k
  return socket(n.outputs,"Attribute")
 def obj(self,obj):
  n=self.node("GeometryNodeObjectInfo",obj.name);n.transform_space="ORIGINAL"
  n.inputs["Object"].default_value=obj;n.inputs["As Instance"].default_value=False
  return n.outputs["Geometry"]
 def pos(self):return self.node("GeometryNodeInputPosition").outputs["Position"]
 def tm(self):return self.node("GeometryNodeInputSceneTime").outputs["Seconds"]
 def finish(self,o,scene,q):
  self.set(self.z.inputs["Geometry"],q);m=o.modifiers.new(self.t.name,"NODES");m.node_group=self.t
  for k,v in self.d.items():m[v.identifier]=0.;prop_driver(m,'["'+v.identifier+'"]',scene,k)
  return m
def woodwind(o,s,spec):
 g=G("Root-fixed wood flex | delayed height waves",True)
 a=g.a.outputs[AGE]; t=g.tm();x,y,z=g.split(g.pos())
 by=g.M("POWER",g.unit(g.divide(z,spec["height"])),1.72)
 tender=g.times(g.times(.046,g.smooth(z,.08,1.65)),g.invert(g.smooth(a,.23,.53)))
 w=g.plus(g.times(.28,by),tender)
 p=g.times(.63,g.sin(g.plus(g.minus(g.times(t,1.31),g.times(z,.27)),g.times(x,.40))))
 s2=g.times(.25,g.sin(g.plus(g.times(t,2.13),g.minus(g.times(y,.73),g.times(z,.15)))))
 s3=g.times(.12,g.sin(g.plus(g.times(t,3.12),g.plus(g.times(x,.71),g.times(y,.55)))))
 px=g.times(w,g.plus(p,g.plus(s2,s3)))
 py=g.times(g.times(w,.42),g.sin(g.plus(g.times(t,1.53),g.minus(g.times(x,.70),g.times(z,.24)))))
 n=g.node("GeometryNodeSetPosition","Original root at grade never moves")
 g.set(n.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(n.inputs["Offset"],g.c(px,py,0.));return g.finish(o,s,n.outputs["Geometry"])
def organ(o,s,wood,donor,spec,mode):
 g=G("Live seat, season and wind | "+o.name,True)
 a=g.a.outputs[AGE];yr=g.a.outputs[YEAR];p=g.M("FRACT",yr);t=g.tm()
 phase=g.attr("leaf_phase","FLOAT");sz=g.attr("leaf_scale","FLOAT");birth=g.attr("born_age","FLOAT")
 ori=g.attr("rest_angles","FLOAT_VECTOR");land=g.attr("ground_seat","FLOAT_VECTOR")
 rx,ry,rz=g.split(ori);seat_idx=g.attr("original_host","INT")
 n=g.node("GeometryNodeSampleIndex","Bark vertex on evaluated growing and moving wood")
 n.data_type="FLOAT_VECTOR";n.domain="POINT";n.clamp=False
 g.set(n.inputs["Geometry"],g.obj(wood));g.set(socket(n.inputs,"Value","VECTOR"),g.pos());g.set(n.inputs["Index"],seat_idx)
 seat=socket(n.outputs,"Value","VECTOR");z=g.split(seat)[2]
 enabled=g.times(g.smooth(a,birth,g.plus(birth,.071)),g.smooth(z,.055,.175))
 if mode=="nursery":
  enabled=g.invert(g.smooth(a,.30,.50))
 drop=g.plus(spec["fall_base"],g.times(phase,spec["fall_spread"]))
 dt=g.plus(spec["fall_time"]*.76,g.times(phase,spec["fall_time"]*.24))
 f=g.unit(g.divide(g.minus(p,drop),dt))
 theta=g.plus(g.times(t,5.75 if spec["kind"]=="ginkgo" else 4.25),g.times(phase,12.0))
 aw=.26 if spec["kind"]=="ginkgo" else .20
 crest=g.times(g.sin(g.times(pi,f)),g.sin(g.plus(g.times(f,10.3),g.times(phase,14.3))))
 r=(g.plus(rx,g.times(aw,g.sin(theta))),g.plus(ry,g.times(aw*.66,g.sin(g.plus(theta,.87)))),rz)
 pos=seat
 budtime=g.plus(spec["flush"],g.times(phase,spec["flush_spread"]))
 leaf=g.smooth(p,budtime,g.plus(budtime,.068))
 weight=leaf
 if mode in {"leaf","nursery"}:
  q=g.M("POWER",f,1.62)
  pos=g.V("ADD",g.mix(seat,land,q),g.c(g.times(.56,crest),g.times(.31,crest),0.))
  r=(g.plus(r[0],g.times(5.9,f)),g.plus(r[1],g.times(7.1,f)),g.plus(r[2],g.times(5.7,f)))
  weight=g.times(leaf,g.invert(g.smooth(f,.84,1.)))
 elif mode=="litter":
  # At adult autumn release the exact indexed falling-blade site becomes its rest site.
  # The preceding year's layer survives dormancy and fades only after spring wetting.
  old=g.times(g.M("GREATER_THAN",yr,.995),g.invert(g.smooth(p,.135,.32)))
  weight=g.times(g.M("MAXIMUM",old,g.smooth(f,.82,1.)),g.smooth(a,.28,.54))
  pos=land;r=(g.times(.14,g.sin(phase)),g.times(.12,g.sin(g.times(phase,13.))),g.times(phase,6.2831853))
  enabled=g.smooth(a,birth,g.plus(birth,.12))
 elif mode=="bud":
  weight=g.invert(g.smooth(p,g.minus(budtime,.040),g.plus(budtime,.018)))
  enabled=g.times(enabled,g.smooth(a,.13,.36))
 elif mode in {"pollen","raceme","pistil"}:
  en=g.times(g.smooth(a,.78,.96),g.smooth(p,.147,.213))
  weight=g.times(en,g.invert(g.smooth(p,.296,.362)))
  r=(g.times(.17,g.sin(theta)),0.,rz)
 elif mode=="capsule":
  # Brown heads from previous fruiting retain their actual twig stations through winter
  # and the following early spring, and overlap the first tiny new female heads briefly.
  prev=g.times(g.times(g.M("GREATER_THAN",yr,1.91),g.smooth(a,.78,.96)),g.invert(g.smooth(p,.135,.223)))
  now=g.times(g.smooth(a,.78,.96),g.smooth(p,.322,.61))
  weight=g.M("MAXIMUM",prev,now)
  r=(g.times(.11,g.sin(theta)),g.times(.08,g.sin(g.plus(theta,1.5))),rz)
 else: raise RuntimeError("Unknown living organ mode")
 fac=g.times(sz,g.times(enabled,weight));n=g.node("GeometryNodeSetPosition")
 g.set(n.inputs["Geometry"],g.a.outputs["Geometry"]);g.set(n.inputs["Position"],pos)
 rr=g.node("FunctionNodeEulerToRotation");g.set(socket(rr.inputs,"Euler"),g.c(*r))
 inst=g.node("GeometryNodeInstanceOnPoints","True outlined lamina and structure meshes; no realization")
 g.set(inst.inputs["Points"],n.outputs["Geometry"]);g.set(inst.inputs["Instance"],g.obj(donor))
 g.set(inst.inputs["Selection"],g.M("GREATER_THAN",fac,.018));g.set(inst.inputs["Scale"],g.c(fac,fac,fac))
 g.set(inst.inputs["Rotation"],socket(rr.outputs,"Rotation"))
 return g.finish(o,s,inst.outputs["Instances"])
from math import pi
