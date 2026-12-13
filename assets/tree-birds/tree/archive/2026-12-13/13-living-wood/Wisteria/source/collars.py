"""After a branch is headed back, remember its insertion in the growing wood.
The middle of the cut darkens. Uneven lips of new tissue rise, roll in and
leave only a trace of the former branch on the fluted stem."""
from mathutils import Euler
wounds=D.collections.new('18  /  Kioku • wood of eight training cuts')
P.children.link(wounds)
def shaft(x):return x/np.maximum(1e-11,np.linalg.norm(x))
def facing(name,level):
 m=D.materials.new(name);m.use_nodes=True
 tree=m.node_tree;n=tree.nodes;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.815
 g=n.new('ShaderNodeObjectInfo');g.location=(-830,300)
 q=n.new('ShaderNodeTexNoise');q.location=(-865,-45);q.inputs['Scale'].default_value=12;q.inputs['Roughness'].default_value=.642;q.inputs['Detail'].default_value=6.
 c=n.new('ShaderNodeMath');c.operation='MULTIPLY_ADD';c.location=(-464,0);c.inputs[1].default_value=level*1.067;c.inputs[2].default_value=level*.533
 tree.links.new(q.outputs[0],c.inputs[0])
 v=n.new('ShaderNodeMixRGB');v.blend_type='MULTIPLY';v.location=(-210,295);v.inputs[0].default_value=1.
 tree.links.new(g.outputs['Color'],v.inputs[1]);tree.links.new(c.outputs[0],v.inputs[2]);tree.links.new(v.outputs[0],bs.inputs[0])
 return m
cutstock=[facing('Kioku • exposed growth',1.036),facing('Kioku • pith',.594),facing('Kioku • late band',.787)]
class Wood:
 def __init__(self,o,n):
  self.n=n;self.o=o;self.v=stages(o,n);self.c=self.v[0].mean(1)
  self.keys=peaks(o)
 def locate(self,height):
  j=int(np.where(self.c[:,2]>=height)[0][0])
  return j-1+(height-self.c[j-1,2])/(self.c[j,2]-self.c[j-1,2])
 def sample(self,f,station):
  i=int(station);a=station-i;q=pose(self.o,self.v,f)
  return (1-a)*q[i]+a*q[i+1]
A=Wood(stem,24);B=Wood(extension,18)
cuts=[]
for number in range(8):
 tip=D.objects['Training lateral • %02d'%number];height=tip['Attachment height (m)'];day=int(tip['Head back'])
 o=A if height<A.c[-1,2] else B
 station=o.locate(height);j=int(station);T=shaft(o.c[j+1]-o.c[j])
 first=o.sample(day,station);c=first.mean(0)
 # The insertion and angle come from this specific moving branch, not a
 # preset decorative cut site. No change to the live part of the shoot.
 coords0=coords(tip.data.vertices).reshape(45,9,3)
 origin=coords0[0].mean(0)
 d=shaft(coords0[2].mean(0)-origin)
 axis=shaft((np.array(Euler([fc(tip,'rotation_euler',k).evaluate(day) for k in range(3)]).to_matrix())@d))
 ray=shaft(axis-(axis@T)*T)
 # Actual ray through the section polygon at this attachment.
 aa=np.argmax((first-c)@ray)
 radial=shaft(first[aa]-c);N=shaft(.84*radial+.46*axis)
 side=shaft(np.cross(T,N));up=shaft(np.cross(N,side))
 thick=np.linalg.norm(coords0[0]-origin,axis=1).mean()
 # Retire the old pointed stub below the surface of the new collar.
 # This shape was zero-weight while the side branch was alive.
 k=next(q for q in tip.data.shape_keys.key_blocks if q.name.startswith('Dormant cut'))
 sh=coords(k.data).reshape(45,9,3).astype('d')
 ring0=(coords0[:1]-origin)*.565
 u=np.arange(45)[:,None,None]/44.
 head=origin[None,None,:]+d[None,None,:]*u*min(.0022,.22*np.linalg.norm(first[aa]-c))+ring0*(1.-.97*u**1.8)
 write(k.data,head);tip.data.update()
 diameter=thick*(.948+.077*cos(number))
 n=29
 ts=np.arange(n)*2*pi/n;angle=number*2.31+ts
 bend=.113*np.cos(2*angle)+.052*np.cos(6*angle)+.044*np.sin(9*angle)
 off=.065*np.sin(3*angle)+.034*np.sin(5*angle+.21)
 def form(f):
  hosts=o.sample(f,station);ctr=hosts.mean(0);q=hosts[aa];reach=q-ctr
  r=np.linalg.norm(reach)
  age=soft((f-day-3)/(82+5*(number%4)))
  swell=soft((f-day)/(41+9*(number%3)))
  length=max(.00021,.767*diameter*(1-age))
  rad=diameter*(1+.161*swell+.076*age)
  # Deep socket centres retain the original position through radial expansion.
  bands=[]
  for ix,(at,sz,b,shift) in enumerate([
     (.214,.321,.453,-.13),(.623,.885,1.225,.03),(.872,1.276,1.552,.054),
     (.985,1.141,1.258,.17),(1.,1.008,1.026,.396),(1.,.97,.737,.45),
     (1.,.908,.411,.422),(1.,.86,.12,.308),(1.,.837,.068,.12),
     (1.,.633,.053,.102),(1.,.573,.044,.084),(1.,.267,.031,.091),(1.,.085,.016,.085)]):
   span=rad*((1.-age)*sz+age*b)
   if ix>=7:span=diameter*((1.-age)*sz+age*b)
   if ix==0:span=min(.172*r,.39*diameter)
   margin=((min(1.,ix/5)*length)+shift*rad*(.227+.803*swell)) if ix else 0.
   wr=((.141 if ix<7 else .051)*np.sin(angle+number)+off)*(.13+.83*swell)
   X1=np.cos(ts)*span*(1+bend+age*.073*np.sin(angle))
   Y1=np.sin(ts)*span*(1.08+bend+.279*age+.078*np.sin(5*angle+.59))
   if ix==0:
    X1=np.cos(ts)*span;Y1=np.sin(ts)*span
   depth=margin+(rad*wr if ix and ix<8 else .0*ts)
   b0=(ctr+at*reach+side*(age*diameter*.098*min(ix/6,1)) +up*(age*diameter*.116*min(ix/6,1))) if ix else ctr+at*reach
   bands.append(b0[None,:]+X1[:,None]*side+Y1[:,None]*up+depth[:,None]*N)
  return np.stack(bands,axis=0)
 frames=sorted(set([day,day+2,day+7,day+11,day+21,day+31,day+47,day+59,day+72,day+84,day+97,day+114,527]+[float(t) for t in o.keys if t>day]))
 vs=form(527)
 fs=[];mi=[]
 for jj in range(12):
  for h in range(n):
   a=jj*n+h;b=jj*n+(h+1)%n;fs.append((a,b,b+n,a+n));mi.append([0,0,0,0,0,0,0,2,1,3,1,2][jj])
 fs.append(tuple(range(12*n,13*n)));mi.append(2)
 cl=new('Branch mark • %02d'%number,wounds)
 cl['Previous branch']=tip.name;cl['Cut frame']=day;cl['Attachment height']=height
 cl['Living parent']=o.o.name;cl['Axial station']=station;cl['Rim side']=int(aa)
 cl['Normal']=N.tolist()
 cl.data.from_pydata(vs.reshape(-1,3).tolist(),[],fs)
 cl.data.materials.append(woodmat)
 paint(cl,vs,day-112.,.942)
 for m in cutstock:cl.data.materials.append(m)
 cl.data.polygons.foreach_set('material_index',np.array(mi,dtype='i'))
 cl.data.polygons.foreach_set('use_smooth',np.full(len(fs),True,dtype=bool))
 cl.data.update();show(cl,[(1,False),(day-.5,True)])
 each(cl,'color',[(day,(.61,.33,.126,1)),(day+12,(.365,.164,.064,1)),(day+38,(.13,.062,.021,1)),(day+96,(.076,.041,.025,1))])
 cl.shape_key_add(name='Quiet scar',from_mix=False)
 for kk,f in enumerate(frames[:-1]):
  qq=cl.shape_key_add(name='Rolling edge %07.2f'%f,from_mix=False)
  write(qq.data,form(f));key(qq,'value',[(f,1),(frames[kk+1],0)]+([(frames[kk-1],0)] if kk else []))
 for cu in action(cl.data.shape_keys).fcurves:
  for p in cu.keyframe_points:p.interpolation='LINEAR'
 cuts.append((cl,vs,form(day),form(day+48),N))
 log('Cut',number,tip.name,day,height,'mm',round(thick*2000.,3),len(frames))
