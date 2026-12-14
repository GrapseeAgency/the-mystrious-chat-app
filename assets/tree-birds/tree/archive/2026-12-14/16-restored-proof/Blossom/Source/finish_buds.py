"""Finish Winter Wood's twig and scale surfaces on a copy of its saved authoring checkpoint.
One input scene, one new output .blend. Do not set output equal to the input.
"""
import bpy,sys,json,hashlib
import numpy as np
from math import pi,sin,cos
from pathlib import Path
from mathutils import Vector as V
D=bpy.data;S=bpy.context.scene
prior=Path(D.filepath).resolve();out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert prior!=out and out.suffix=='.blend'
assert S.get('winter_study') and not S.get('emerging_fold')
assert S['main_base']=='1478f3051fab09f2ac8391cddd7599f10ede77ed'
S['restored_checkpoint_sha']=hashlib.sha256(prior.read_bytes()).hexdigest()
wood=D.objects['Renewal | wood retained over winter'];rows=json.loads(wood['ring_table'])
assert len(rows)==754
def xyz(vs):
 a=np.empty(3*len(vs),'f');vs.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def ease(fc):
 for p in fc.keyframe_points:p.interpolation='LINEAR'
 fc.update()
def prop(m,k,s,where,v):
 a=m.attributes.new(k,s,where);a.data.foreach_set('vector' if s=='FLOAT_VECTOR' else 'value',np.array(v,'i' if s=='INT' else 'f').ravel())
def put(i,x):
 if isinstance(x,bpy.types.NodeSocket):nodes.links.new(x,i)
 else:i.default_value=x
def mk(typ,t='',xy=None):
 global seq
 n=nodes.nodes.new(typ)
 if xy:n.location=xy
 else:n.location=( -2000+(seq//7)*240,880-(seq%7)*310 )
 n.label=t;seq+=1;return n
def mathop(op,a,b):
 n=mk('ShaderNodeMath');n.operation=op;put(n.inputs[0],a);put(n.inputs[1],b);return n.outputs[0]
def mul(a,b):return mathop('MULTIPLY',a,b)
def add(a,b):return mathop('ADD',a,b)
def sub(a,b):return mathop('SUBTRACT',a,b)
def abs_(a):return mathop('ABSOLUTE',a,0.)
def attr(nam,vec=False):
 n=mk('ShaderNodeAttribute',nam);n.attribute_name=nam;return n.outputs['Vector' if vec else 'Fac']
def components(v):
 n=mk('ShaderNodeSeparateXYZ');put(n.inputs[0],v);return n.outputs[:]
def scale3(v,c):
 n=mk('ShaderNodeVectorMath');n.operation='MULTIPLY';put(n.inputs[0],v);put(n.inputs[1],c);return n.outputs[0]
def ramp(a,stops,label):
 n=mk('ShaderNodeValToRGB',label);put(n.inputs[0],a);r=n.color_ramp;r.interpolation='EASE'
 for i,(x,c)in enumerate(stops):
  el=r.elements[i] if i<2 else r.elements.new(x);el.position=x
  el.color=(*((c,c,c)if type(c)in(float,int)else c),1)
 return n.outputs[0]
def mix(f,a,b):
 n=mk('ShaderNodeMixRGB');n.use_clamp=False;put(n.inputs[0],f);put(n.inputs[1],a);put(n.inputs[2],b);return n.outputs[0]
def noise(v,s,d=3.5):
 n=mk('ShaderNodeTexNoise');put(n.inputs[0],v);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d
 return n.outputs['Fac']
def mat(name,color,rough):
 global nodes,seq
 m=D.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1.)
 nodes=m.node_tree;seq=0
 p=nodes.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
 return m,p
def finish(p,c,h,microns):
 n=mk('ShaderNodeBump','Surface relief');put(n.inputs['Height'],h);n.inputs['Distance'].default_value=microns/1e6;n.inputs['Strength'].default_value=.46
 put(p.inputs['Base Color'],c);put(p.inputs['Normal'],n.outputs['Normal'])
 p.location=(440+(-2000+(seq//7)*240),440);nodes.nodes['Material Output'].location=(p.location.x+330,440)
def gattr(name,ty='FLOAT'):
 n=mk('GeometryNodeInputNamedAttribute',name);n.data_type=ty;n.inputs['Name'].default_value=name
 return n.outputs['Attribute']
def smooth(x,a,b):
 n=mk('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';put(n.inputs[0],x);put(n.inputs[1],a);put(n.inputs[2],b);return n.outputs[0]

# Macro surfaces: darker dried anthocyanin bases, a few translucent
# worn edges and longitudinal fluting rather than a clear coat.
for idx,(name,tone,rough)in enumerate([
 ('Scale | chestnut',(.062,.012,.009),.607),
 ('Scale | aged amber',(.135,.029,.009),.588),
 ('Scale | pale underlayer',(.263,.096,.029),.64),
 ('Fold | bronze green',(.19,.263,.032),.48),
 ('Bud | leaf cushion',(.078,.031,.015),.575)]):
 m=D.materials[name];nodes=m.node_tree;seq=23;p=nodes.nodes['Principled BSDF']
 p.inputs['Roughness'].default_value=rough
 p.inputs['Specular IOR Level'].default_value=.196
 c=p.inputs['Base Color'].links[0].from_socket
 chart=attr('fold_map',True);u,t,lay=components(chart)
 stripe=noise(scale3(chart,(3.8,.68,.73)),1.37,3.7)
 broad=noise(scale3(chart,(1.4,1.1,.51)),1.71,3.)
 pore=noise(scale3(chart,(9,2.2,.31)),1.27,3.)
 grain=add(mul(stripe,.65),mul(broad,.35))
 age=ramp(grain,[(.20,.03),(.46,.27),(.58,.75),(.76,.94)],'Longitudinal bands')
 dye=mix(age,(*[k*.27 for k in tone],1.),(*[k*1.94 for k in tone],1.))
 rim=ramp(add(mathop('MAXIMUM',abs_(u),t),mul(.133,sub(.46,pore))),[(.8,.18),(.91,.42),(.986,.79)],'Weathered edge')
 col=mix(rim,dye,c)
 h=add(mul(.37,age),add(mul(.45,pore),mul(stripe,.18)))
 finish(p,col,h,112 if idx!=3 else 63)
for i,ob in enumerate(sorted(D.collections['J | Dormant scales and first folds'].objects,key=lambda o:o.name)):
 for key in ob.data.shape_keys.key_blocks:
  pts=xyz(key.data)
  # Vary the leading edges and paper-thin side folds. Do not move the
  # bases, the cushion, or the first two embedded courses of any scale.
  for j in range(10):
   v=pts[j*480:(j+1)*480].reshape(20,24,3)
   axis=np.linspace(0,1,20)[:,None];side=np.r_[np.linspace(-1,1,12),np.linspace(1,-1,12)][None,:]
   mask=np.clip((axis-.08)*1.1,0,1)
   rip=mask*(np.sin(16*side+1.43*j+3.67*i+axis*3.3)+np.cos(7*side-.937*j+axis))
   v[:,:,2]+=.000045*rip*(.15+.55*(side**4)+axis**3)
   v[:,:,:2]+=unit(v[:,:,:2])*(rip*.000023*mask)[:,:,None]
  key.data.foreach_set('co',pts.astype('f').ravel())
# The small vascular marks and cork lips lie under the previous year's
# real petiole axes, not in a separate plate.
m=wood.data.materials[0];nodes=m.node_tree;seq=len(nodes.nodes)+3;p=nodes.nodes['Principled BSDF']
p.inputs['Roughness'].default_value=.561;p.inputs['Specular IOR Level'].default_value=.218
c=p.inputs['Base Color'].links[0].from_socket;previous=p.inputs['Normal'].links[0].from_socket.node
h=previous.inputs['Height'].links[0].from_socket
uv=attr('young_skin',True);mottle=noise(scale3(uv,(1.4,1.4,.37)),1.24,4);split=noise(scale3(uv,(2.6,2.6,.44)),7.5,4.)
dark=ramp(add(mul(.61,mottle),mul(.39,split)),[(.26,.67),(.54,.178),(.74,.02)],'Fine cork mottling')
c=mix(dark,c,(.033,.006,.004,1.))
side,x,d=components(attr('petiole_scar',True));y=sub(add(d,.56),mul(.655,mul(x,x)))
mask=mul(nodes.nodes[next(n.name for n in nodes.nodes if n.label=='Leaf fall')].outputs[0],ramp(side,[(.55,0),(.695,1)],'Old petiole'))
lips=add(mul(mul(y,y),14.),mul(mul(x,x),2.26))
c=mix(mul(mask,ramp(lips,[(.07,.67),(.72,.8),(.95,0.)],'Raised lip')),c,mix(split,(.233,.094,.036,1),(.499,.267,.108,1)))
veins=[]
for i,x0 in enumerate([-.35,.0,.35]):
 dx=sub(x,x0);dy=add(y,[.025,-.08,.053][i]);v=add(mul(mul(dx,dx),124),mul(mul(dy,dy),178))
 veins.append(ramp(v,[(.09,1.),(.69,.57),(.99,0.)],'Bundle'))
dents=mul(mask,add(veins[0],add(veins[1],veins[2])))
finish(p,mix(dents,c,(.053,.016,.008,1)),sub(add(h,mul(.39,split)),mul(dents,.52)),137)
# The former apex was a moving flat-ended cylinder in extreme macro.
# Keep the rigid vertex cage: an ephemeral folded growing point follows
# the leading ring as the next internodes uncurl.
pool=D.collections.new('K | Young growing point')
D.collections['90 | Editable organ library • unhide to edit'].children.link(pool)
verts=[];faces=[];indices=[];chart=[]
def face(quad,matidx):faces.append(quad);indices.append(matidx)
for i,(height,width,angle,lean,colour) in enumerate([(4.3,.56,1.43,.15,0),(3.66,.83,4.49,.73,0),(2.45,.86,.51,.85,1),(2.8,.69,2.81,.67,1),(1.61,.47,4.15,.60,2)]):
 num=18;steps=18;base=len(verts)
 for r in range(steps):
  t=r/(steps-1);sw=max(sin(pi*(t**.83)),.0)**.72;az=angle+.28*t
  for q in range(num):
   ph=q*2*pi/num;u=cos(ph);v=sin(ph);a=width*(.019+.32*(1-t)+.73*sw)
   x=u*a*(.83+.07*sin(9*t+i));y=lean*t**1.62+(.026+.39*sw)*v*a+.25*abs(u)*a+.078*(1-t)
   z=-.19+(height+.19)*t+.034*u*t-.086*sw*u*u
   verts.append(((x*cos(az)-y*sin(az))*.001,(x*sin(az)+y*cos(az))*.001,z*.001));chart.append((u,t,i+.7))
 for r in range(steps-1):
  for q in range(num):
   a=base+r*num+q;b=base+r*num+(q+1)%num
   face((a,b,b+num,a+num),colour)
 face(tuple(range(base+num-1,base-1,-1)),colour);face(tuple(range(base+num*(steps-1),base+num*steps)),colour)
title='Folded tip | emerging copper leaves';mesh=D.meshes.new(title);tip=D.objects.new(title,mesh);pool.objects.link(tip);mesh.from_pydata(verts,[],faces);mesh.update()
for name in ('Fold | bronze green','Scale | pale underlayer','Scale | aged amber'):mesh.materials.append(D.materials[name])
mesh.polygons.foreach_set('material_index',np.array(indices,'i'));mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
prop(mesh,'fold_map','FLOAT_VECTOR','POINT',chart)
cage=wood.data;final=xyz(cage.shape_keys.key_blocks[-1].data).reshape(-1,6,3).mean(1)
slots=np.zeros((len(cage.vertices),3));rotations=np.zeros((2,len(cage.vertices),3))
for row in rows:
 a,n,plant,axis,st,width,first,one,two=row
 if plant<0:continue
 k=a+6*(n-1);slots[k]=[one,two,1.+.096*cos(a*.61)]
 centers=final[a//6:a//6+n]
 for gy,(start,end) in enumerate(((0,first),(first,n-1))):
  z=unit(centers[end]-centers[start])
  rotations[gy,k]=V(z).to_track_quat('Z','Y').to_euler()[:]
prop(cage,'apex_clock','FLOAT_VECTOR','POINT',slots)
for idx in range(2):prop(cage,'apex_axis_'+str(idx),'FLOAT_VECTOR','POINT',rotations[idx])
nodes=D.node_groups.new('Yoshino | growing point on the last internode','GeometryNodeTree');seq=0
nodes.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
nodes.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
source=mk('NodeGroupInput',xy=(-1220,1250)).outputs[0];outlet=mk('NodeGroupOutput',xy=(300,1250));join=mk('GeometryNodeJoinGeometry',xy=(40,1250))
put(join.inputs[0],source);put(outlet.inputs[0],join.outputs[0])
obj=mk('GeometryNodeObjectInfo','Two leaf folds and their scales');obj.inputs['Object'].default_value=tip;obj.inputs['As Instance'].default_value=False
time=mk('GeometryNodeInputSceneTime').outputs['Frame']
f1,f2,site=components(gattr('apex_clock','FLOAT_VECTOR'))
for yr,start in enumerate((f1,f2)):
 t=sub(time,start)
 scale=mul(site,mul(smooth(t,1.2,6.3),sub(1.,smooth(t,45.,66.))))
 inst=mk('GeometryNodeInstanceOnPoints','Growing point / '+str(yr+1),xy=(-390,840-yr*425))
 put(inst.inputs['Points'],source);put(inst.inputs['Selection'],mathop('GREATER_THAN',scale,.003))
 put(inst.inputs['Instance'],obj.outputs['Geometry']);put(inst.inputs['Scale'],scale);put(inst.inputs['Rotation'],gattr('apex_axis_'+str(yr),'FLOAT_VECTOR'))
 put(join.inputs[0],inst.outputs[0])
md=wood.modifiers.new('Emerging folds | last vertex course','NODES');md.node_group=nodes
S['emerging_fold']=str(tip.name);S['twig_update']='Matte scales and finely broken edges, visible bundle traces and temporary folds at the leading rings.'
S.frame_set(1627);bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('SAVED',out.name,flush=True)

