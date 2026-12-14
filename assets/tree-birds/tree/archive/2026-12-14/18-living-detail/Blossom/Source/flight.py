"""Petals in Flight. Select the actual Yoshino cluster on the prior Fan, with its
own changing position, stalks, its own petals, and the moving wind field.
blender -b INPUT.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/flight.py -- OUTPUT.blend
"""
import bpy, sys, json, hashlib, math
import numpy as np
from mathutils import Vector as V, Euler
from math import pi,sin,cos,sqrt,exp
from pathlib import Path
D=bpy.data; S=bpy.context.scene; old=Path(D.filepath).resolve()
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
portrait=S.camera.name.startswith('Profile')
sha=hashlib.sha256(old.read_bytes()).hexdigest()
assert out!=old and out.suffix=='.blend'

assert sha==('625017029c23dceeed3c2d8c57841843417d93900d64909a8daac9dcea760703' if portrait else 'fdf77f2fbc4a30765718b948d57d3ba65b4cd4e16ffbe5daeb51798aa0e8a9bd')
assert not D.libraries and not out.exists() and not out.is_relative_to(old.parent)
assert S['main_base']=='7d86b5246d840a8dcbb67797738ef160a0c6ca60' and S['petiole_first_departure']>1528.4
S['leaf_base']=S['main_base'];S['main_base']='d1ab9f290fb7532cb394b61cb466499e16b25972';S['previous_hash']=sha
S['revision']='Petals in Flight | the flower stays on the branch';S.name='Petals in Flight / '+('Portrait' if portrait else 'Yoshino')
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


def scalar(m,k):
 a=m.attributes[k];v=np.empty(len(a.data),'f' if a.data_type=='FLOAT' else 'i')
 a.data.foreach_get('value',v);return v
def vectors(m,k):
 a=m.attributes[k];v=np.empty(len(a.data)*3,'f');a.data.foreach_get('vector',v);return v.reshape(-1,3)
def clock(poses,name='Bloom'):
 n=mk('ShaderNodeValue',name);out=n.outputs[0]
 for f,v in poses:out.default_value=float(v);out.keyframe_insert(data_path='default_value',frame=f,group='Yoshino | '+name)
 ease(nodes.animation_data.action.fcurves.find(out.path_from_id("default_value")))
 return out
def mask(v,a,b):return mul(mathop('GREATER_THAN',v,a),mathop('LESS_THAN',v,b))
def vmath(k,a,b):
 n=mk('ShaderNodeVectorMath',k.capitalize());n.operation=k;put(n.inputs[0],a);put(n.inputs['Scale' if k=='SCALE'else 1],b);return n.outputs[0]
def vs(v,q):return vmath('SCALE',v,q)
def va(v,u):return vmath('ADD',v,u)
def vm(v,u):return vmath('SUBTRACT',v,u)
def vblend(a,b,t):return va(a,vs(vm(b,a),t))
def turn(q,axis,x):
 n=mk('ShaderNodeVectorRotate','Pivot and air');n.rotation_type='AXIS_ANGLE';put(n.inputs['Vector'],q);put(n.inputs['Axis'],axis);put(n.inputs['Angle'],x);return n.outputs['Vector']
def info(g):
 return next(n for n in g.nodes if n.type=='GROUP_OUTPUT' and n.is_active_output)
def fold(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def clamp(t):return np.maximum(0.,np.minimum(t,1.))
def vpack(x,y,z):
 n=mk('ShaderNodeCombineXYZ')
 for i,c in enumerate([x,y,z]):put(n.inputs[i],c)
 return n.outputs['Vector']
def wave(f,phase,omega):return mathop('SINE',add(phase,mul(f,omega)),0.)
def inverse(a,b,c):
 return smooth(a,min(b,c),max(b,c)) if c>b else sub(1.,smooth(a,c,b))
flowers=D.collections['C | Pedicel and flower templates']
fan=D.objects['Fan | clustered flowers']
assert len(flowers.objects)==21
calendar=json.loads(S['annual_windows'])
assert calendar[-2:]==[[1327,240],[1568,240]]

# The red at the foot deepens as pollen is spent. An open, recently
# unfolded petal should not already have the colour of a shedding flower;
# the timing follows the individual opening offset, not a single switch.
def timing():
 keys=[]
 for start,period in calendar:
  fc=period/240.
  for f,x in [(7.,-17.),(42.,-9.),(62.,11.),(93.,42.)]:
   keys.append((start+fc*f,x))
 return keys
plumes=0
for ob in flowers.objects:
 m=ob.data;plans=json.loads(ob['floret_map'])
 d=np.zeros((len(m.vertices),3),'f')
 for b in plans:
  a,h=b['begin'],b['end']
  d[a:h,0]=b['delay']
  d[a:h,1]=(float(ob.name.split()[1])*.1731+b['head']*.1977)%1.
  d[a:h,2]=1.
  plumes+=1
 prop(m,'flower_time','FLOAT_VECTOR','POINT',d)
assert plumes==62
ref=D.objects['Cluster 05 | 3 flowers']
mem={}
def narrow(i,name,process):
 global nodes,seq
 for o in sorted(flowers.objects,key=lambda o:o.name):
  source=o.data.materials[i]
  if source not in mem:
   mat=mem[source]=source.copy();mat.name='Falling | '+name
   nodes=mat.node_tree;seq=0
   old=set(nodes.nodes)
   a,j,v=components(attr('flower_time',True))
   f=clock(timing(),'Rose in the throat')
   turn=mul(v,smooth(sub(f,a),-.46,17.71))
   process(mat,turn,j)
   for obj in nodes.nodes:
    if obj not in old:obj.location.y-=3540.
  o.data.materials[i]=mem[source]
def heart(mat,turn,j):
 p=nodes.nodes['Principled BSDF'].inputs['Base Color']
 initial=p.links[0].from_socket if p.links else list(p.default_value)
 stain=noise(scale3(mk('ShaderNodeTexCoord','Local surface').outputs['Generated'],(4.,8.,4.)),21.,3.5)
 red=mix(j,(.201,.017,.022,1.),(.381,.024,.031,1.))
 tone=mix(stain,red,(.188,.0094,.011,1.))
 put(p,mix(mul(.747,turn),initial,tone))
def pollen(mat,turn,j):
 p=nodes.nodes['Principled BSDF'].inputs['Base Color']
 initial=p.links[0].from_socket if p.links else list(p.default_value)
 saffron=mix(j,(.198,.045,.012,1.),(.504,.142,.021,1.))
 put(p,mix(mul(.759,turn),initial,saffron))
def branch_chart(x,y,z,turn,j,root,grain):
 # Coordinates follow the bent 9 × 9 petal net even after release. Read
 # this map from the narrow end, not the bounding box of the whole tree.
 # Each division starts at the PARENT trace. No unmatched line near a fork.
 soft=noise(scale3(root,(2.1,.91,1.)),2.36,2.)
 p=add(sub(x,.5),mul(add(.022,mul(.047,y)),sub(soft,.5)))
 p=add(p,mul(.011,sub(grain,.5)))
 space=add(.093,mul(.118,smooth(y,.024,.904)))
 u=mathop('DIVIDE',p,space)
 stem=mathop('ROUND',u,.0)
 cross=sub(u,stem)
 asym=add(mul(.068,wave(stem,mul(z,5.24),4.37)),mul(.113,sub(j,.5)))
 dist=add(y,asym)
 left=mul(.203,smooth(dist,.212,.865))
 right=mul(.247,smooth(dist,.312,.996))
 nearest=mathop('MINIMUM',abs_(add(cross,left)),abs_(sub(cross,right)))
 # Two less prominent, terminating laterals rise off the daughter channels.
 offset=mul(.135,smooth(add(y,mul(.81,asym)),.527,.933))
 pair=mathop('MINIMUM',abs_(add(cross,sub(left,offset))),abs_(sub(cross,sub(right,offset))))
 taper=sub(1.,smooth(y,.674,.996))
 gauge=add(.023,mul(.038,sub(1.,smooth(y,.165,.835))))
 primary=sub(1.,smooth(nearest,.003,gauge))
 secondary=mul(.47,mul(smooth(dist,.476,.633),sub(1.,smooth(pair,.001,.023))))
 axon=mathop('MAXIMUM',primary,secondary)
 axon=mul(axon,mul(add(.13,mul(.87,taper)),add(.55,mul(.71,soft))))
 # Rose-coloured lines become more conspicuous in the lower half as
 # the tissue ages. Shallow, asymmetric relief persists on the outer lobes.
 chroma=add(.216,mul(.147,turn))
 return mul(chroma,axon),axon,soft

def cheeks(mat,turn,j):
 root=attr('Blade and petal chart',True)
 x,y,z=components(root)
 # Veins fan towards the edge. Distal tissue remains ivory as the throat
 # reddens. The vein map is part of the blade even while it tumbles.
 fleck=noise(scale3(root,(1.4,2.7,1.)),9.4,2.)
 pore=noise(scale3(root,(1.62,.94,1.)),62.,2.1)
 channel=wave(mul(sub(x,.5),add(.5,mul(.36,y))),add(mul(fleck,3.),z),117.)
 pencil=mathop('POWER',mathop('MAXIMUM',channel,.0),7.2)
 lip=add(y,mul(.08,sub(fleck,.5)))
 throat=ramp(lip,[(.015,.98),(.18,.83),(.31,.444),(.44,.108),(.64,.0)],'Diffuse blush')
 throat=mul(turn,add(mul(.807,throat),mul(.168,mul(pencil,sub(1.,y)))))
 f=mix(add(mul(.64,pore),mul(.36,j)),(.281,.007,.031,1.),(.742,.095,.175,1.))
 enamel,vein,soft=branch_chart(x,y,z,turn,j,root,fleck)
 ink=mix(soft,(.565,.138,.231,1.),(.756,.383,.463,1.))
 translucence=nodes.nodes['Mix Shader'].inputs[0]
 put(translucence,sub(add(.254,mul(.14,smooth(y,.17,.899))),mul(.074,vein)))
 for n,v,amount in [('Principled BSDF','Base Color',.901),('Translucent BSDF','Color',.784)]:
  p=nodes.nodes[n].inputs[v]
  before=p.links[0].from_socket
  shade=mix(mul(amount,throat),before,f)
  put(p,mix(enamel,shade,ink))
 bump=nodes.nodes['Bump'].inputs['Height']
 put(bump,add(bump.links[0].from_socket,add(mul(.117,vein),add(mul(.042,pencil),mul(.101,pore)))))
for i,n,f in [(2,'Blush from within',cheeks),(3,'Deepening receptacle',heart),(9,'Fading pollen',pollen),(10,'Bronze dust',pollen)]:
 narrow(i,n,f)
print('COLOUR',len(mem),plumes,flush=True)
S['flower_colour']=json.dumps(sorted([m.name for m in mem.values()]))

from mathutils import Matrix
# Real identifiers, in the original mesh, before spring culling. All three
# correspond to existing macro viewpoints. None is a fruit-bearing socket.
spots=[450,464,513];outside=D.objects['Fan | falling petals']
count=len(fan.data.vertices);org=scalar(fan.data,'organ_index')
size=scalar(fan.data,'size_m');micro=scalar(fan.data,'microclimate').astype('d')
assert count==len(outside.data.vertices)==4486 and list(org[spots])==[5,12,6]
assert np.allclose(xyz(fan.data.vertices),xyz(outside.data.vertices))
assert np.all((scalar(fan.data,'salt')[spots]*183.423)%1.>.069)
assert np.all((scalar(fan.data,'salt')[spots]*137.)%1.<.57)
assert np.all(scalar(fan.data,'last_frame')[spots]>1702)
# Sample the actual wind-bound carrier in each spring. Day, direction
# and landing are independently editable; raveling the whole crown into
# a mesh is neither required nor desirable.
def pick():
 md=fan.modifiers[-1];base=md.node_group;g=base.copy();md.node_group=g
 n=g.nodes.new('GeometryNodeStoreNamedAttribute')
 n.data_type='FLOAT_VECTOR';n.domain='POINT';n.inputs['Name'].default_value='launch_rotation'
 g.links.new(g.nodes['Group Input'].outputs[0],n.inputs['Geometry'])
 g.links.new(g.nodes['Vector Math'].outputs['Vector'],n.inputs['Value'])
 g.links.new(n.outputs[0],info(g).inputs[0])
 tracks={}
 for f in (1394,1411,1635,1652):
  S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  m=fan.evaluated_get(dg).data
  assert len(m.vertices)==count
  p=xyz(m.vertices);r=vectors(m,'launch_rotation')
  tracks[f]={i:(p[i],np.asarray(Euler(r[i]).to_matrix())) for i in spots}
 md.node_group=base;D.node_groups.remove(g)
 return tracks
sampled=pick()
# A point placed on a petal’s control net receives that petal’s own
# release clock. The petal is NOT substituted by an anonymous falling
# card. The carrier still reads the original instance rotation below.
def clock_pose(m,head,f):
 keys=m.shape_keys.key_blocks
 group=m.shape_keys.animation_data.action.fcurves
 a=xyz(keys[0].data)
 for k in list(keys)[1+2*head:3+2*head]:
  cv=group.find(k.path_from_id('value'))
  a+=cv.evaluate(f)*(xyz(k.data)-xyz(keys[0].data))
 return a
def world(m,s,h,at,i,year):
 base,R=sampled[1394+year][s]
 q=clock_pose(m,h,at)[i:i+81]
 p=(q@R.T)*size[s]+base
 mean=np.mean(p,axis=0)
 along=unit(p[76]-p[4])
 face=unit(np.cross((p[44]-p[36]),along))
 cross=unit(np.cross(along,face))
 frame=np.column_stack([cross,along,face])
 assert np.linalg.det(frame)>.99999
 return mean,p,frame,np.array(Matrix(frame).to_euler('XYZ'))
rows=[];supports=[]
for k,slot in enumerate(spots):
 source=next(o for o in flowers.objects if o.name.startswith('Cluster %02d |'%org[slot]))
 m=source.data
 stamps={key:np.zeros((len(m.vertices),3),'d')for key in ('fall_timing','fall_center','fall_center_next','fall_form','fall_form_next','fall_axes','fall_axes_next','fall_aim','fall_air','fall_litter')}
 roles=np.zeros(len(m.vertices),'i')
 plans=json.loads(source['floret_map'])
 for h,plan in enumerate(plans):
  net=plan['petals'];assert len(net)==5
  rng=np.random.default_rng(99000+slot*51+h*1189)
  hint=1394.05+plan['delay']*.724-187.*micro[slot]
  # Stagger across and within each flower, so that a bare flower and
  # one still holding its corolla may share the same stalk.
  order=rng.permutation(5); second=rng.permutation(5)
  for j,i in enumerate(net):
   band=slice(i,i+81);assert np.all(scalar(m,'floral_vertex')[band]==100*(h+1)+1+j)
   serial=(1+h)*100+1+j
   a=round(hint+[0.,.72,1.91,2.29,3.63][order[j]]+rng.uniform(-.052,.052),4)
   b=round(hint+[-.14,.52,1.31,2.74,3.12][second[j]]+rng.uniform(-.052,.052),4)
   duration=float(np.round(rng.uniform(25.35,32.136),4))
   roles[band]=serial
   stamps['fall_timing'][band]=(a,b,duration)
   center,p,orient,rot=world(m,slot,h,a,i,0)
   other,w,axes,spin=world(m,slot,h,b+241.,i,241)
   # Pose at shedding, expressed in its own anatomical axes. The raised
   # edges, the notch, surface chart, original control topology and root
   # positions survive the entire flight, including at the litter plane.
   local=(p-center)@orient;more=(w-other)@axes
   assert np.linalg.norm(center-other)<.20
   stamps['fall_center'][band]=center;stamps['fall_center_next'][band]=other
   stamps['fall_form'][band]=local;stamps['fall_form_next'][band]=more
   stamps['fall_axes'][band]=rot;stamps['fall_axes_next'][band]=spin
   stamps['fall_aim'][band]=orient[:,1]
   jitter=rng.uniform(.0,6.26)
   stamps['fall_air'][band]=(jitter,rng.uniform(.79,1.33),(-1 if j%2 else 1)*rng.uniform(.66,1.08))
   # Ground heights use the established litter range, not a hidden
   # target plane or a collision claim. A low arc comes to rest.
   dest=np.r_[.865*center[:2]+rng.uniform([-.08,-.245],[.342,.245]),rng.uniform(.026,.038)]
   if slot==450 and serial==105:dest[2]=.0356
   stamps['fall_litter'][band]=dest
   rows.append(dict(socket=slot,template=source.name,head=1+h,petal=j+1,serial=int(1000*slot+serial),begin=i,spring=a,returning=b+241.,duration=duration,rest=dest.tolist(),origin=center.tolist(),span_mm=float(1000.*np.linalg.norm(p[76]-p[4]))))
 # Keep the tenures separate. For these three non-fruiting corymbs
 # the remaining floral cup leaves later with its own pedicel, then
 # the common central stalk releases last. No success/failure of
 # pollination is inferred from the petal state.
 for h,plan in enumerate([*plans,None]):
  j=(h+1) if plan else 0
  if plan:
   idx=np.r_[15*j:15*j+15, plan['begin']:plan['end']]
   idx=idx[roles[idx]==0]
   assert len(idx)==2441
   base=1410.05+plan['delay']*.89-122.*micro[slot]
   a=round(base+.31*cos(slot*.72+j*2.01),4)
   b=round(base+.49*sin(slot*.54+j*1.59),4)
  else:
   idx=np.arange(15)
   a=round(1420.68-122.*micro[slot],4);b=round(a+.266*cos(slot),4)
  serial=j*100+90
  assert np.all(roles[idx]==0)
  roles[idx]=serial
  curves=[]
  for lag,start in [(0,a),(241,b)]:
   home,rot=sampled[1411+lag][slot]
   pose=clock_pose(m,h,start+lag) if plan else xyz(m.shape_keys.key_blocks[0].data)
   worldpos=pose[idx]@rot.T*size[slot]+home
   center=worldpos.mean(0)
   ax=unit(worldpos[10:15].mean(0)-worldpos[:5].mean(0))
   side=unit(np.cross(ax,[.211,-.941,.41]))
   normal=unit(np.cross(side,ax))
   orient=np.column_stack([side,ax,normal])
   assert np.linalg.det(orient)>.99999
   local=(worldpos-center)@orient
   suffix='_next' if lag else ''
   stamps['fall_center'+suffix][idx]=center
   stamps['fall_axes'+suffix][idx]=np.asarray(Matrix(orient).to_euler('XYZ'))
   stamps['fall_form'+suffix][idx]=local
   curves.append([center,ax])
  sky,axis=curves[0]
  duration=float(np.round(18.2+1.37*cos(slot*.533+3.*h),4))
  stamps['fall_timing'][idx]=(a,b,duration)
  stamps['fall_aim'][idx]=axis
  stamps['fall_air'][idx]=(slot%6+h*1.44,.712,.352 if j%2 else -.377)
  dest=np.r_[.892*sky[:2]+rng.uniform([-.066,-.113],[.172,.136]),rng.uniform(.028,.038)]
  stamps['fall_litter'][idx]=dest
  supports.append(dict(socket=slot,template=source.name,head=j,serial=int(1000*slot+serial),spring=a,returning=b+241.,duration=duration,rest=dest.tolist(),origin=sky.tolist(),part='pedicel and bare flower' if j else 'common peduncle'))
 assert np.all(roles>0)
 for name,v in stamps.items():prop(m,name,'FLOAT_VECTOR','POINT',v)
 prop(m,'petal_stamp','INT','POINT',roles)
 print('SITE',slot,len(plans),len(rows),flush=True)
assert len(rows)==45 and len(set(x['serial']for x in rows))==45
S['petal_lineage']=json.dumps(rows,separators=(',',':'))
assert len(supports)==12 and len(set(x['serial']for x in rows+supports))==57
S['later_supports']=json.dumps(supports,separators=(',',':'))

# The former field represented each of these by ONE airborne, anonymous
# petal in the distance. Exclude just these three proxies in mature years.
# All other fields, including the separate fruit field, remain in use.
def assign_support(o):
 global nodes,seq
 tab=np.zeros(count,'i');tab[spots]=spots
 prop(o.data,'flight_socket','INT','POINT',tab)
 md=o.modifiers[-1];oldgroup=md.node_group
 nodes=oldgroup.copy();nodes.name='Flight | '+o.name
 md.node_group=nodes;seq=0
 inst=nodes.nodes['Instance on Points']
 f=nodes.nodes['Scene Time'].outputs['Frame']
 year=mathop('GREATER_THAN',f,1567.5)
 t=sub(f,mul(241.,year))
 active=mul(mask(t,1376.1,1468.9),mathop('GREATER_THAN',gattr('flight_socket','INT'),.5))
 prior=inst.inputs['Selection'].links[0].from_socket
 put(inst.inputs['Selection'],mul(prior,sub(1.,active)))
 return t,year,active,inst
def arrange(base):
 for n in list(nodes.nodes)[-seq:]:
  n.location.y-=base
  n.width=193.
assign_support(outside);arrange(5120)
t,year,active,existing=assign_support(fan)
# Use the very same collection field and gust on the same original site.
# All geometry downstream comes from THAT cluster. Its scale reaches the
# parent peak, but it no longer shrinks in lieu of dropping petals.
select=mk('GeometryNodeInstanceOnPoints','Three original bloom stations')
for label in ('Points','Instance','Instance Index','Rotation'):
 put(select.inputs[label],existing.inputs[label].links[0].from_socket)
select.inputs['Pick Instance'].default_value=True
put(select.inputs['Selection'],active)
put(select.inputs['Scale'],nodes.nodes['Math.003'].outputs['Value'])
stage=mk('GeometryNodeRealizeInstances','Only these three corymbs')
put(stage.inputs['Geometry'],select.outputs['Instances'])
mesh=stage.outputs['Geometry']
def vec(k):return gattr(k,'FLOAT_VECTOR')
def pair(k):return vblend(vec(k),vec(k+'_next'),year)
begin,second,duration=components(vec('fall_timing'))
release=add(begin,mul(year,sub(second,begin)))
elapsed=sub(t,release)
age=mathop('MAXIMUM',elapsed,0.)
travel=smooth(age,.134,duration)
leave=smooth(age,.29,1.73)
serial=gattr('petal_stamp','INT')
part=mathop('MODULO',serial,100.)
is_petal=mathop('LESS_THAN',part,10.)
flight=add(mul(gattr('flight_socket','INT'),1000.),serial)
jitter,tempo,sense=components(vec('fall_air'))
dest=vec('fall_litter')
# Second spring, same corymb, a fresh gust from the left.
dest=va(dest,vs(vpack(add(.062,mul(.122,sense)),mul(.071,wave(jitter,.717,1.)),0.),year))
anchor=pair('fall_center')
body=pair('fall_form')
aim=vec('fall_aim')
theta,phi,psi=components(pair('fall_axes'))
q=mathop('DIVIDE',age,duration)
w=mul(age,tempo)
# Feathering twists the free petals as they descend. The stalks are
# longer, slower to turn, and do not flutter like loose petals.
flat=sub(1.,smooth(q,.776,1.))
tilt=mul(flat,smooth(age,.28,1.29))
pulse=mul(tilt,wave(w,jitter,1.13))
twist=mul(tilt,wave(w,add(jitter,.416),1.97))
angle=mul(travel,mul(2.*pi,add(2.,mul(1.1,is_petal))))
pitch=add(mul(theta,flat),add(mul(.672,pulse),mul(.123,twist)))
bank=add(mul(phi,flat),add(mul(.72,mul(twist,sense)),mul(2*pi,mul(travel,sub(mul(2.,mathop('GREATER_THAN',sense,.0)),1.)))))
yaw=add(psi,add(mul(sense,angle),mul(.28,pulse)))
r=mk('ShaderNodeVectorRotate','Air and tumble')
r.rotation_type='EULER_XYZ';put(r.inputs['Vector'],body);put(r.inputs['Rotation'],vpack(pitch,bank,yaw))
# At rest align the petal with this litter plane. Do not collapse
# the blade as it leaves the tree or as it approaches the grass.
body=r.outputs['Vector'];dry=smooth(sub(age,duration),7.4,16.3)
body=vs(body,sub(1.,dry))
airpose=va(body,anchor)
pos=mk('GeometryNodeInputPosition','Attached petal • actual surface').outputs['Position']
# The initial curve uses the moving head as a boundary condition.
# Hand over to a free world-space trajectory, not a parent transform.
mobile=vblend(pos,airpose,leave)
drift=vs(vm(dest,anchor),travel)
lateral=mul(add(.208,mul(.792,is_petal)),mul(4.,mul(travel,sub(1.,travel))))
wiggle=vpack(mul(.077,wave(w,jitter,.486)),mul(.042,wave(w,add(jitter,.9),.821)),mul(.015,wave(w,add(jitter,1.73),1.25)))
drift=va(drift,vs(wiggle,lateral))
# The claw must lift out of the rim before gravity takes over. Give it
# a short arc out along its own vein. No release starts at the stalk origin.
first=add(mul(.00536,smooth(age,0.,.235)),mul(.01843,smooth(age,.142,1.03)))
peel=mul(first,mul(sub(1.,smooth(age,1.46,4.19)),add(.40,mul(.60,is_petal))))
airpose=va(mobile,va(drift,vs(aim,peel)))
# Keep native readback fields on the released geometry itself.
def store(name,typ,value):
 global mesh
 n=mk('GeometryNodeStoreNamedAttribute',name)
 n.domain='POINT';n.data_type=typ;put(n.inputs['Geometry'],mesh);put(n.inputs['Name'],name);put(n.inputs['Value'],value)
 mesh=n.outputs[0]
store('petal_id','INT',flight)
store('seconds_in_frames','FLOAT',elapsed)
store('distance_phase','FLOAT',travel)
store('attached_surface','FLOAT_VECTOR',pos)
store('bed','FLOAT_VECTOR',dest)
n=mk('GeometryNodeSetPosition','Release and return to earth');put(n.inputs['Geometry'],mesh)
put(n.inputs['Position'],airpose);mesh=n.outputs['Geometry']
n=mk('GeometryNodeDeleteGeometry','After the petals have weathered');n.domain='POINT'
put(n.inputs['Geometry'],mesh);put(n.inputs['Selection'],mathop('GREATER_THAN',dry,.9999))
final=n.outputs[0]
join=mk('GeometryNodeJoinGeometry','Crown and tagged releases')
put(join.inputs[0],info(nodes).inputs[0].links[0].from_socket)
put(join.inputs[0],final);put(info(nodes).inputs[0],join.outputs[0])
nodes['scope']='Socket 450 (three flowers), 464 (two), 513 (four). In each, five original petal nets per head, then the cup on its own stalk, then the last common stalk. Other stations retain canopy-scale shedding.'
arrange(5350)
print('MOTION',seq,len(rows),len(supports),flush=True)

# The macro aim is a one-point, non-rendering copy of the actual fan
# station, including the same lattice, gust, size and opening fields. It
# cannot swap to a neighbouring flower when the visible list changes.
if not portrait:
 name='Flight lens | station 450'
 carrier=fan.copy();carrier.name=name
 carrier.data=D.meshes.new(name)
 carrier.data.from_pydata([fan.data.vertices[450].co[:]],[],[])
 carrier.data.update()
 for a in ('first_frame','size_m','salt','microclimate'):
  prop(carrier.data,a,'FLOAT','POINT',[scalar(fan.data,a)[450]])
 prop(carrier.data,'natural_roll','FLOAT_VECTOR','POINT',vectors(fan.data,'natural_roll')[450:451])
 carrier['camera_aim_only']=True;carrier['station']=450;carrier.hide_render=True
 carrier.display_type='WIRE';carrier.hide_viewport=False
 crew=D.collections['81 | Studio daylight and cameras'];crew.objects.link(carrier)
 follow=carrier.vertex_groups.new(name='This cluster');follow.add([0],1.,'REPLACE')
 nodebody=carrier.modifiers[-1];nodes=D.node_groups['Yoshino • 03 • Axillary clusters'].copy()
 nodes.name='Flight | sight on the opening';nodebody.node_group=nodes;seq=0
 b=json.loads(ref['floret_map'])[0];neck=np.array(b['tip']);axis=np.array(b['axis'])
 rotation=nodes.nodes['Vector Math'].outputs['Vector'];v=mk('ShaderNodeVectorRotate','Follow wind on stamen bed');v.rotation_type='EULER_XYZ'
 local=neck+.0019*axis
 put(v.inputs['Rotation'],rotation);put(v.inputs['Vector'],local.tolist())
 point=mk('GeometryNodeSetPosition','The third stalk is not the first')
 put(point.inputs['Geometry'],nodes.nodes['Group Input'].outputs[0])
 put(point.inputs['Offset'],vs(v.outputs['Vector'],nodes.nodes['Math.003'].outputs[0]))
 put(info(nodes).inputs[0],point.outputs[0]);arrange(4850)
 def glass(name,eye,width,aperture,attached=True):
  data=D.cameras.new('Yoshino | '+name)
  obj=D.objects.new(data.name,data);crew.objects.link(obj)
  data.lens=98.;data.clip_start=.00035;data.dof.use_dof=True;data.dof.aperture_fstop=aperture;data.dof.aperture_blades=9
  sight=V(eye).normalized();obj.rotation_euler=(-sight).to_track_quat('-Z','Y').to_euler()
  depth=width*data.lens/data.sensor_width;data.dof.focus_distance=depth
  obj['anchor_index']=450;obj['source']='Fan | clustered flowers';obj['template']=ref.name;obj['head_index']=1
  obj.location=sight*depth
  if attached:
   hook=obj.constraints.new('COPY_LOCATION');hook.target=carrier;hook.subtarget=follow.name;hook.use_offset=True
  return obj
 normal=[-.907203,-.265981,-.32594]
 face=glass('last white petals',normal,.0518,88.)
 rim=glass('after the corolla',[-.007552,-.718123,.695876],.069,88.)
 fork=glass('one corymb',[-.535,-.838,.159],.151,99.)
 lens=glass('one petal in the breeze',[-.76,-.592,.477],.058,94.,False)
 pickrow=next(q for q in rows if q['serial']==450105)
 stamp=scalar(ref.data,'petal_stamp');id0=int(np.flatnonzero(stamp==105)[0])
 jitter,tempo,sense=vectors(ref.data,'fall_air')[id0]
 aim=vectors(ref.data,'fall_aim')[id0]
 lens['serial']=450105;lens['spring']=pickrow['spring']
 lens['release_key']='The first petal to go from socket 450, flower one, first full spring.'
 c=lens.location.copy();offset=c.normalized()
 def target(t):
  a=max(0.,t-pickrow['spring']);q=fold((a-.134)/(pickrow['duration']-.134));w=a*tempo
  drag=np.array([.077*sin(.486*w+jitter),.042*sin(.821*w+jitter+.9),.015*sin(1.25*w+jitter+1.73)])*(4.*q*(1.-q))
  lift=(.00536*fold(a/.235)+.01843*fold((a-.142)/.888))*(1.-fold((a-1.46)/2.73))
  center=(1.-q)*np.array(pickrow['origin'])+q*np.asarray(pickrow['rest'])
  lead=fold((a-.21)/.82)
  return V(center+drag+lift*aim),.055+.025*lead+.015*fold((q-.78)/.216),float(fold((q-.70)/.29))
 for f in np.arange(1392.,1428.51,.125):
  v,width,reach=target(float(f));distance=width*lens.data.lens/lens.data.sensor_width
  tilt=offset.lerp(V((-.31,-.241,.92)).normalized(),reach).normalized()
  lens.rotation_euler=(-tilt).to_track_quat('-Z','Y').to_euler('XYZ',lens.rotation_euler)
  lens.keyframe_insert('rotation_euler',frame=float(f))
  lens.location=v+tilt*distance;lens.data.dof.focus_distance=distance
  lens.keyframe_insert('location',frame=float(f))
  lens.data.dof.keyframe_insert('focus_distance',frame=float(f))
  lens.data.dof.aperture_fstop=59.-51.7*reach
  lens.data.dof.keyframe_insert('aperture_fstop',frame=float(f))
 for ctrl in (lens,lens.data):
  for fc in ctrl.animation_data.action.fcurves:ease(fc)
 S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100;S.camera=face
for f,n in [(1373,'White, still opening'),(1393,'Petal five at the rim'),(1397,'First cup still present'),(1409,'A pedicel comes away'),(1420,'Under the tree'),(1634,'A different petal goes first')]:
 S.timeline_markers.new(n,frame=f)
note=D.texts.new('Petals in Flight | study notes')
note.write("""The three studied clusters are vertices 450, 464 and 513 of Fan | clustered flowers. Each flower has its five former surfaces, now with a separate shedding time and trajectory. The central cup and pedicel have a later fate; the common stalk stays last. Fan | falling petals omits the three old proxies during this interval. All other stations keep the canopy-wide treatment. The original petals, their floret controls and opening schedules are still in C.
Studio only: choose Yoshino | last white petals, frame 1362 onward; for exact separation advance in fractions from 1393.1151. For petal five, frames 1393.1–1419.2 use Yoshino | one petal in the breeze. That optic is for the first mature spring, not the next. For context use Yoshino | one corymb, then two summers or at the garden wall. This is an authored animation, not a weather simulation or a device preview.
""")
S.frame_set(1394);dg=bpy.context.evaluated_depsgraph_get()
evaluated=fan.evaluated_get(dg).data
u=scalar(evaluated,'petal_id');keyed=np.asarray([q['serial'] for q in rows+supports])
assert set(np.unique(u))==set(keyed),(len(u),len(np.unique(u)),np.unique(u)[:80])
assert abs(float(scalar(evaluated,'seconds_in_frames')[u==450105].mean())-.8849)<.00035
if not portrait:
 cam=face.evaluated_get(dg);view=cam.matrix_world@V((0.,0.,-cam.data.dof.focus_distance))
 ctr,R=sampled[1394][450];expected=ctr+R@local*size[450]
 diff=(view-V(expected)).length
 print('AIM',diff*1000,flush=True);assert diff<.00005
print('SAMPLED',len(u),len(keyed),flush=True)
assert hashlib.sha256(old.read_bytes()).hexdigest()==sha
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('SAVED',out.name,flush=True)
