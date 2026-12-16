"""An opt-in non-tiled foreground; the original meadow and its views stay intact."""
import math,random,collections,bpy
import numpy as np
from first_green_utils import D,new,attach,obj,group
from optics import NS,AZ
def shades():
 q=D.objects['Clearing | low grass between patches of moss']
 m=list(q.data.materials)
 assert [z.name for z in m]==['Clearing | distant moss','Clearing | grey moss','Clearing | gilt sedge','Clearing | cool tips','Clearing | sun grass','Clearing | spent stalks']
 return m
def grasses():
 T=D.collections.new(NS+'Eight native fringe tufts · template only, not a scene layer')
 names=[];m=shades()
 for j in range(8):
  g=random.Random(13041+j*3181);u=g.uniform;P=[];F=[];I=[]
  for k in range(g.randint(3,7)):
   r=u(.001,.023);a=u(0.,math.tau);x=r*math.cos(a);y=r*math.sin(a)
   h=u(.033,.091);width=u(.0015,.0041);s=u(.22,.64)
   t=(-math.sin(a),math.cos(a));b=(math.cos(a),math.sin(a))
   root=len(P);mo=g.choices(range(6),(29,18,8,20,14,4))[0]
   for j0,c in enumerate((0.,.31,.63,.85,1.)):
    z=h*(c-.31*s*c*c*c);lean=s*h*(.24*c+.91*c*c)
    w=width*(.05+.95*(1.-c)**.57)*(.57+.43*min(1,c*3.+.6))
    centre=(x+lean*b[0],y+lean*b[1])
    P.extend(((centre[0]-w*t[0],centre[1]-w*t[1],z),(centre[0],centre[1],z+width*.25*(1.-c)),
              (centre[0]+w*t[0],centre[1]+w*t[1],z)))
    if j0:
      a0=root+3*(j0-1)
      F.extend(((a0,a0+3,a0+4,a0+1),(a0+1,a0+4,a0+5,a0+2)));I.extend((mo,mo))
  q=obj(T,NS+'Fringe tuft %02d'%j,P,F,m,I)
  for p in q.data.polygons:p.use_smooth=True
  names.append(q.name)
 return T,names
def nodes(T):
 g,i,f=group(NS+'One irregular feathering of meadow', [('Anchored native point garden','Geometry')],[('Continuous procedural meadow','Geometry')],-1200,630)
 g.is_modifier=True
 v=new(g,'GeometryNodeMeshToPoints','Low fringe sites across the foreground',-990,620)
 v.mode='VERTICES';attach(g,v,'Mesh',i.outputs[0]);v.inputs['Radius'].default_value=.006
 C=new(g,'GeometryNodeCollectionInfo','Use the individual local grass geometries',-990,302)
 attach(g,C,'Collection',T);C.inputs['Separate Children'].default_value=True;C.inputs['Reset Children'].default_value=True
 I=new(g,'GeometryNodeInputNamedAttribute','Natural variation in blade bunch',-980,30);I.data_type='INT';I.inputs[0].default_value='front_variant'
 P=new(g,'GeometryNodeInputNamedAttribute','A different lean in each little tuft',-980,-177);P.data_type='FLOAT_VECTOR';P.inputs[0].default_value='front_attitude'
 R=new(g,'FunctionNodeEulerToRotation','Softly lean and turn the blades before any gust',-748,-178);attach(g,R,0,P.outputs[0])
 Z=new(g,'GeometryNodeInputNamedAttribute','Continuous height variation in the grass',-980,-383);Z.data_type='FLOAT';Z.inputs[0].default_value='front_size'
 N=new(g,'GeometryNodeInstanceOnPoints','Actual blades across the join, not a repeating tile',-520,550)
 for k,q in (('Points',v.outputs[0]),('Instance',C.outputs[0]),('Pick Instance',True),('Instance Index',I.outputs[0]),('Scale',Z.outputs[0]),('Rotation',R.outputs[0])):attach(g,N,k,q)
 attach(g,f,0,N.outputs[0]);f.location=(-264,550)
 return g
def lane(scene,layer_id,old,c):
 oldlayer=scene.view_layers[old];Q=scene.view_layers.new(layer_id);Q.use=False
 def deep(oldl,newl):
  for a in newl.children:
   if a.collection==c:continue
   b=oldl.children.get(a.name)
   if b is None:continue
   deep(b,a)
   for attr in ('exclude','hide_viewport','holdout','indirect_only'):
    setattr(a,attr,getattr(b,attr))
 deep(oldlayer.layer_collection,Q.layer_collection)
 for a in Q.layer_collection.children:
  if a.collection==c:a.exclude=False
  elif a.name.startswith('Still Under the Sky | ')and a.name.endswith('floor extension'):a.exclude=True
 for b in scene.view_layers:
  if b==Q:continue
  b.layer_collection.children[c.name].exclude=True
 return Q
def make(S,O):
 base=D.objects['Unbroken soil, distant woodland blur'];src=base.data.materials[0]
 assert src.name=='Grove gradient from soil | no horizon splice'
 print('CLEARING FLOOR SOURCE',[(x.name,x.bl_idname)for x in src.node_tree.nodes][:20],flush=True)
 # The original meadow finishes before the lower rays of a tall frame.
 # This thin connected continuation lies just under the actual soil surface.
 # Its shared native shader retains the same object-space coordinates.
 collection=D.collections.new(NS+'Connected outer meadow · opt-in portrait only')
 r=58.;z=-.01345
 fill=obj(collection,NS+'Broad ground extends under the original edge',[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)],[(0,1,2,3)],[src])
 fill['approximate_elevation_m']=z
 T,names=grasses();N=nodes(T);s=math.sin(AZ);c=math.cos(AZ)
 P=[];A=[];J=[];H=[]
 U=random.Random(117873);u=U.uniform
 smooth=lambda t:max(0.,min(1.,t))**2*(3.-2.*max(0.,min(1.,t)))
 # Exactly one field. Low-density irregular overlap begins inside the native
 # lawn; taller foreground tips conceal the finite old soil silhouette.
 for j in range(117000):
  side=u(-7.95,7.95);front=u(3.35,30.5)
  f=smooth((front-3.6+.41*math.sin(1.9*side)+.21*math.cos(4.3*side))/3.2)
  d=.57+.19*math.sin(side*.73+front*.49)*math.cos(side*.52-front*.58)+.11*math.sin(4.21*side+1.73*front)
  d*=f*(1.-.26*smooth((front-17.5)/11.))
  if u(0.,1.)>d:continue
  x=side*c+front*s;y=side*s-front*c
  low=z+.0009+.0013*math.sin(x*2.3-y*2.5)*math.cos(x*.73+y*.64)
  P.append((x,y,low));A.append((u(-.18,.18),u(-.17,.17),u(0.,math.tau)));J.append(U.randrange(8))
  H.append(u(.70,1.33)*(.76+.23*math.cos(.30*x-.54*y)**2))
 q=obj(collection,NS+'Unbroken meadow tips through the old bank',P,[],[])
 for k,d,f,n in (('front_attitude','FLOAT_VECTOR','vector',A),('front_variant','INT','value',J),('front_size','FLOAT','value',H)):
  x=q.data.attributes.new(k,d,'POINT');v=np.asarray(n,'i' if d=='INT' else 'f');x.data.foreach_set(f,v.ravel())
 q.modifiers.new(NS+'Unbroken procedural meadow','NODES').node_group=N
 assert len(P)>40000
 names0={}
 for scene,old,t in ((O,'Whole origin portrait','Maple portrait · wing to first fork'),(S,'Whole maple portrait','Maple portrait · first fork to crown')):
  scene.collection.children.link(collection)
  a=lane(scene,t,old,collection);names0[scene.name]=a.name
 return dict(collection=collection.name,floor=fill.name,plant=q.name,grass_sites=len(P),grass_templates=names,shader=src.name,layers=names0,
             low_z=z,no_copied_tiles=True,unchanged_old_meadow=True)
