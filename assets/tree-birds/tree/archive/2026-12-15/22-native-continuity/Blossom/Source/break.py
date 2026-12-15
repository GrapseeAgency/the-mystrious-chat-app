"""A Bud Becomes a Branch. Direct child of the saved Petals in Flight master.
blender -b INPUT.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/break.py -- NEW.blend
"""
import bpy, sys, json, hashlib, math
import numpy as np
from mathutils import Vector as V
from math import pi,sin,cos,sqrt,exp
from pathlib import Path
D=bpy.data; S=bpy.context.scene; old=Path(D.filepath).resolve()
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
portrait=S.camera.name.startswith('Profile')
sha=hashlib.sha256(old.read_bytes()).hexdigest()
assert sha==('b5611447e24d1fd9ceeb3ebcda178f654b4d0105a19e93e7099083d021f95f01' if portrait else 'd196e55f3da62a79576517cd543061691313d0d0a2b71f723aa77bd04458ccb8')
assert out!=old and out.suffix=='.blend' and not out.exists() and not out.is_relative_to(old.parent)
assert S['main_base']=='d1ab9f290fb7532cb394b61cb466499e16b25972' and not D.libraries
S['flower_base']=S['main_base'];S['main_base']='a7d6eda4f1647b82d38507cc7c0ced56223a5131';S['previous_hash']=sha
S['revision']='A Bud Becomes a Branch';S.name='Fork / '+('Portrait' if portrait else 'Yoshino')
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
 elif i.type=='RGBA' and isinstance(x,(list,tuple)) and len(x)==3:i.default_value=(*x,1.)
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
# Locate each existing growth trajectory in the actual shape sequence, not the
# old design years: many stored origins never produce a shoot.
o=D.objects['Nurse wood | annual extension and release'];ctrl=o.data.shape_keys
assert [m.type for m in o.modifiers]==['LATTICE'] and not ctrl.use_relative
assert len(ctrl.key_blocks)==202 and len(o.data.vertices)==5313
axes=json.loads(o['site_table']);keys=np.array([xyz(k.data)for k in ctrl.key_blocks])
Z=keys.reshape(len(keys),759,7,3);P=Z.mean(-2);R=np.linalg.norm(Z-P[:,:,None],axis=-1).mean(-1)
F=ctrl.animation_data.action.fcurves[0];assert F.data_path=='eval_time'
marks=np.array([k.co[:] for k in F.keyframe_points])
# Renderable active side forks only. Keep any design placeholders exactly as they were.
def age(q):return float(np.interp(q*10.,marks[:,1],marks[:,0]))
def arrive(x,v):
 inds=np.flatnonzero(x>=v);i=int(inds[0]);j=max(0,i-1)
 return age(j+max(0.,v-x[j])/max(1.e-9,x[i]-x[j]))
def chain(d):return np.linalg.norm(d,axis=-1)
def normalized(u):return u/max(1.e-12,np.linalg.norm(u))
def clone_mesh(name,v,f,collection):
 mesh=D.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update();obj=D.objects.new(name,mesh)
 collection.objects.link(obj);obj.hide_render=True;obj.display_type='WIRE'
 return obj
plans=[]
for i,(start,count,parent,r,_,cut,_,__) in enumerate(axes):
 if parent<0:continue
 hub=axes[parent][0]+r;reach=chain(P[:,start+1]-P[:,start]);outer=R[:,hub]
 if max(reach)<.003:continue
 # A real seat, not an origin stranded at a still-collapsed tip.
 pri=chain(P[:,hub]-P[:,hub-1]);nxt=chain(P[:,hub+1]-P[:,hub])
 setf=arrive(np.minimum(np.minimum(pri,nxt),.01),.003)
 # Target the point at which the true shoot comes through its parent.
 k=int(np.argmax(reach));d=normalized(P[k,start+1]-P[k,start]);a=normalized(np.cross(Z[k,hub,0]-P[k,hub],Z[k,hub,1]-P[k,hub]))
 if a@(P[k,hub+1]-P[k,hub-1])<0:a=-a
 c0=max(.27,np.linalg.norm(np.cross(d,a)))
 if max(reach*c0-outer)<.003:continue
 adv=arrive(reach*c0-outer,.00006);full=arrive(reach*c0-outer,.003)
 if adv-setf<2.1:continue
 formed=max(setf+.6,adv-155)
 side=normalized(np.cross(a,d));idx=int(np.argmax(reach>.002));u=normalized(P[idx,start+1]-P[idx,start])
 plans.append(dict(axis=i,carrier=parent,node=r,s=start*7,hub=hub*7,first=round(setf,5),set=round(formed,5),through=round(adv,5),opens=round(full,5),towards=u.tolist(),adult=d.tolist(),side=side.tolist(),up=a.tolist(),sign=1 if a@np.cross(Z[k,hub,0]-P[k,hub],Z[k,hub,1]-P[k,hub])>0 else -1))
print('SHOOTS',len(plans),[x['axis']for x in plans],flush=True)
assert {3,6}.issubset({p['axis']for p in plans})
# Normalized bark charts on every annual shoot. The coordinate is branch-local.
# An emerged twig keeps its chart when the branch sways or thickens.
chart=np.zeros((759,7,3));born=np.zeros((759,7))
for i,(s,count,*_)in enumerate(axes):
 v=P[:,s:s+count];L=chain(v[:,1:]-v[:,:-1]);delta=L.max(0);t=np.r_[0.,np.cumsum(delta)]
 for j in range(count):
  born[s+j]=arrive(R[:,s+j],.00013) if max(R[:,s+j])>.00013 else 1.e4
  for r in range(7):
   phase=r*(2*pi/7)
   chart[s+j,r]=[(i%11)*3+cos(phase)*.8,(i//11)*3+sin(phase)*.8,t[j]*880.+i*.83]
prop(o.data,'fibre_space','FLOAT_VECTOR','POINT',chart)
prop(o.data,'twig_begins','FLOAT','POINT',born)
prop(o.data,'raw_owner','INT','POINT',np.arange(5313,dtype='i')//7*7)
prop(o.data,'raw_cage','INT','POINT',np.arange(5313,dtype='i')+1)
# Explicit lineage for contact readback. Every original polygon belongs
# to one axis, and the new points interpolate within that same branch.
owners=np.full(5313,-1,'i')
for i,(start,count,*_)in enumerate(axes):owners[start*7:(start+count)*7]=i
assert np.all(owners>=0)
prop(o.data,'source_branch','INT','POINT',owners)
# The same skin moves between the moist flush, a later bronze shell,
# and the greying lenticels of retained wood. No coordinates in world metres.
def edge(u,a,b):return smooth(u,a,b)
def surface(name,paper):
 global nodes,seq
 m,p=mat(name,(.15,.063,.024),.53 if paper else .61)
 if paper:
  u,t,layer=components(attr('overlap',True))
  v=attr('overlap',True);open_=attr('unzipped');spent=attr('spent')
  band=abs_(u);edge_=edge(band,.74,.996);small=abs_(sub(band,.026))
  hue=noise(scale3(v,(2.1,.55,7.)),5)
  fibrils=noise(scale3(v,(18.5,2.,6.)),3.2,2.6)
  patch=noise(scale3(v,(4.,2.,4.)),3.35)
  crease=mul(sub(1.,edge(small,.006,.071)),.68)
  old=mix(hue,(.027,.005,.0019),(.175,.037,.008))
  amber=mix(hue,(.113,.017,.005),(.309,.094,.018))
  verdigris=mix(hue,(.027,.046,.008),(.36,.384,.063))
  hedge=mix(hue,(.155,.074,.013),(.37,.452,.087))
  c=mix(edge(layer,.08,.56),old,amber)
  c=mix(mul(edge(layer,.36,.82),add(.33,mul(.66,open_))),c,verdigris)
  c=mix(edge(layer,.82,.94),c,hedge)
  c=mix(mul(crease,.31),c,(.317,.144,.037));c=mix(mul(edge_,add(.25,mul(.66,patch))),c,(.39,.15,.059))
  c=mix(mul(.58,edge(t,.85,.998)),c,(.183,.047,.0078));c=mix(mul(spent,.71),c,(.124,.031,.0068))
  c=mix(mul(.48,edge(fibrils,.32,.81)),c,scale3(c,(1.8,1.65,1.48)))
  high=add(add(mul(.24,fibrils),mul(.27,hue)),add(mul(.45,crease),mul(.25,edge_)))
  p.inputs['Subsurface Weight'].default_value=.018
  p.inputs['Subsurface Scale'].default_value=.00038
  p.inputs['Coat Weight'].default_value=.085
  p.inputs['Coat Roughness'].default_value=.36
  finish(p,c,high,61.)
 else:
  v=attr('fibre_space',True);delta=sub(clock([(1,1),(1702,1702)],'Bark age'),attr('twig_begins'))
  skin=edge(delta,3.5,26.);washed=edge(delta,62.,181.)
  # Long longitudinal washes under a crossed, younger skin. The cork marks
  # run across each stem, not along it. Keep narrow interruptions on the lips.
  blush=noise(scale3(v,(.63,.73,.066)),3.3,3.)
  fleck=noise(scale3(v,(2.35,2.4,.48)),3.64,3.)
  grain=noise(scale3(v,(5.2,5.2,1.81)),4.4,2.1)
  ribs=noise(scale3(v,(9.,9.,.22)),3.2,2.1)
  warp=noise(scale3(v,(1.3,1.27,.158)),3.8,2.)
  rain=noise(scale3(v,(1.3,1.2,.11)),1.8,3.4)
  pox=noise(scale3(v,(2.3,2.3,1.55)),1.9,2.)
  q=scale3(v,(.93,.93,1.19))
  q=va(q,vpack(mul(.055,grain),mul(.12,blush),add(mul(.302,warp),mul(.086,pox))))
  def lent(q,s):
   cell=mk('ShaderNodeTexVoronoi','Cork lip in the branch chart')
   put(cell.inputs['Vector'],q);cell.inputs['Scale'].default_value=s
   return cell.outputs['Distance']
  z=lent(q,1.13)
  mottle=lent(va(scale3(v,(1.68,1.82,1.69)),q),1.21)
  rim=ramp(z,[(0.,.14),(.029,.22),(.082,.98),(.147,.88),(.197,.0),(.22,.0)],'Lenticel lip')
  core=sub(1.,edge(z,.029,.078))
  contrast=mul(edge(rain,.29,.535),add(.063,mul(.926,skin)))
  pale=mul(contrast,mul(sub(1.,edge(mottle,.03,.131)),edge(fleck,.42,.603)))
  fresh=mix(blush,(.029,.036,.005),(.183,.25,.035))
  copper=mix(blush,(.023,.005,.003),(.17,.047,.018))
  aged=mix(blush,(.031,.0095,.008),(.113,.063,.056))
  c=mix(skin,fresh,mix(washed,copper,aged))
  c=mix(mul(.32,edge(fleck,.296,.78)),c,(.152,.066,.028))
  c=mix(mul(.57,edge(ribs,.377,.724)),c,scale3(c,(.62,.48,.4)))
  c=mix(mul(contrast,rim),c,(.379,.184,.067))
  c=mix(mul(core,contrast),c,(.042,.011,.0048))
  c=mix(mul(.61,pale),c,(.426,.233,.109))
  c=mix(mul(mul(washed,.53),edge(warp,.48,.713)),c,(.158,.134,.132))
  c=mix(mul(.58,edge(grain,.334,.69)),c,scale3(c,(1.64,1.43,1.42)))
  p.inputs['Coat Weight'].default_value=.039
  p.inputs['Coat Roughness'].default_value=.545
  put(p.inputs['Roughness'],add(mul(.45,rain),.342))
  high=add(add(mul(.16,ribs),add(mul(.29,grain),mul(.17,pox))),add(mul(.38,pale),mul(contrast,sub(mul(.56,rim),mul(.42,core)))))
  finish(p,c,high,89.)
 return m
mat_bark=surface('Nurse | Copper to silver',False);mat_shell=surface('Nurse | Folded scales',True)
o.data.materials[0]=mat_bark
# The dormant and open surfaces are two poses of each blade. Their roots
# remain inside a single base which also carries the older scale scars.
verts=[];faces=[];mats=[];records=[];dates=[];chart2=[];ranks=[];positions=[];co0=[];co1=[];joints=[];stamp=[];sig=[];sites=[];pose=[];traits=[];origin=[];throat=[];bind=[];refdir=[]
def row(count,width,start,shut=False,bark=False):
 for j in range(count-1):
  for i in range(width-1+int(shut)):
   a=start+j*width+i;b=start+j*width+(i+1)%width
   faces.append((a,b,b+width,a+width));mats.append(int(not bark))
def push(q,u,c,w,tag,uv,delay,fossil,jbase,rank):
 verts.append((u[0],u[1],u[2]+.018*q['axis']))
 sites.append(q['axis']);bind.append((q['hub'],q['s'],q['sign']));ranks.append(rank)
 pose.append(q['towards']);refdir.append(q['up'])
 dates.append((q['set'],q['through'],q['opens']))
 co0.append(u);co1.append(c);joints.append(w);throat.append(tag)
 chart2.append(uv);stamp.append(delay);traits.append(fossil);origin.append(jbase)
 sig.append((q['axis']%11*3+fossil[0]*.8, q['axis']//11*3+fossil[1]*.8, q['axis']*.83+fossil[2]*8.2))
for q in plans:
 i=q['axis'];seed=np.random.default_rng(1897+13*i);phi=seed.uniform(0,2*pi)
 size=seed.uniform(.86,1.12)
 q['scale']=round(size,7);q['begin']=len(verts)
 vtx=len(verts);N=22
 # Last two small nested rolls stay at the base of the new wood.
 course=[(-.26,.41),(-.075,.78),(.036,1.05),(.125,1.12),(.207,.99),(.242,1.085),(.285,.993),(.32,1.065),(.355,.976),(.401,1.021),(.45,.93),(.6,.89),(.96,.76)]
 for j,(z,rr) in enumerate(course):
  for k in range(N):
   a=k*2*pi/N
   indent=1.+.052*sin(3*a+phi+z)+.026*sin(a*5-phi*3)+.017*sin(a*7-2*z)
   r=rr*indent
   dist=z+.017*sin(2*a+phi+z*4)+.012*sin(5*a-phi)
   state=[cos(a)*r,sin(a)*r,dist]
   push(q,state,state,state,0.,(0.,z,0.),0.,state,[z,rr,size],0)
 row(len(course),N,vtx,True,True)
 # Vary sky-side and lower-side scale lengths. Overlapping lower sheaths,
 # a longer pair inside, then two folded green points.
 for j in range(10):
  st=len(verts);H=12;W=9;rank=j/9.;side=phi+j*2.39996+seed.uniform(-.11,.11)
  level=[0,.078,.15,.27,.425,.545,.65,.78,.89,.955][j]
  height=[.411,.485,.536,.609,.698,.777,.864,.929,.861,.81][j]*seed.uniform(.955,1.04)
  turn=seed.uniform(-.21,.21)
  phase=seed.uniform(0.,.85)
  for y in range(H):
   l=y/(H-1);t=height*l
   for k in range(W):
    u=k*2./(W-1)-1.;theta=(1.07-.32*level)*(.81+.21*sin(pi*l)-.77*l**4.1)*(1+.07*phase)
    a=side+theta*u+.18*l+turn*l*l+.067*math.sin(4*l+phi)
    flare=.08*sin(u*3+phase)*sin(l*pi)
    # Outer scales wear concave ridges; the innermost forms are folded.
    furrow=.025*abs(u)+.015*cos(8*u+side)+.029*abs(u)**5
    r=(.382+.61*(max(0,sin(pi*(.13+t)))**.76)-.54*level-.091*t)
    r=r*(1.-.34*l**3)+furrow+.027*math.cos(phi+7*l+u)*l+.47*flare
    r=max(r,.035+.013*phase)
    z=.077+.741*t-.022*abs(u)**2*l+.011*u*l*phase
    close=(r*cos(a),r*sin(a),z)
    oa=side+theta*u*(.95-.64*l)+.16*l+1.3*turn*l*l+.48*flare
    spread=(1.-.50*level)*l**1.27
    if j<8:
     ro=.646+.133*sin(l*pi)+spread*(1.25+.57*phase)+.10*abs(u)*l+furrow
     zo=.07+.76*t-(.22-.15*level)*l*l-.035*abs(u)**2*l+.03*sin(l*3+phase)*l
    else:
     ro=.37+.19*sin(pi*l)+l*(.73+.23*phase)+.28*abs(u)*l-.22*l**6+furrow
     zo=.074+(1.31+.22*phase)*t-.04*abs(u)*l+.019*u*l*phase
    # A slight uneven edge and a shallow twist; no floating bracts.
    rim=.017*abs(u)**3*l*sin(11*l+side)
    ro+=rim+.63*flare
    zo+=.18*rim+.22*flare
    opened=(ro*cos(oa),ro*sin(oa),zo)
    rest=(.60*cos(a),.60*sin(a),.019+.035*l)
    push(q,close,opened,rest,1.,(u,l,rank),.29*level+phase*.014,rest,[0.,0.,size],j+1)
  row(H,W,st)
 q['end']=len(verts)
print('BUD SURFACES',len(verts),len(faces),flush=True)
pool=D.collections.new('M | Bud scales on an extending shoot')
meshname='Tender forks | scales and folded points'
template=clone_mesh(meshname,verts,faces,pool)
# The datablock is referenced, but not linked in the visible scene.
mesh0=template.data
for v in (mat_bark,mat_shell):mesh0.materials.append(v)
mesh0.polygons.foreach_set('material_index',np.array(mats,'i'));mesh0.polygons.foreach_set('use_smooth',np.ones(len(mats),bool))
for name,data in [('shoe',bind),('scale_dates',dates),('twig_normal',refdir),('direction_when_asleep',pose),('inside',co0),('outside',co1),('remnant',joints),('overlap',chart2),('fibre_space',sig),('base_setting',origin)]:
 prop(mesh0,name,'FLOAT_VECTOR','POINT',data)
for name,data in [('wait',stamp),('paper',throat),('twig_begins',np.array(dates)[:,0])]:prop(mesh0,name,'FLOAT','POINT',data)
for name,data in [('fork_id',sites),('scale_no',ranks),('atom',np.arange(1,len(verts)+1))]:prop(mesh0,name,'INT','POINT',data)
mesh0.update()
g=D.node_groups.new('Breaking bud | from the moving cambium','GeometryNodeTree')
g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
g.is_modifier=True
nodes=g;seq=0
raw=mk('NodeGroupInput','The actual nursery wood').outputs['Geometry']
pos=mk('GeometryNodeInputPosition','Current pose after wind').outputs['Position']
def store(name,typ,value):
 global mesh
 n=mk('GeometryNodeStoreNamedAttribute',name);n.domain='POINT';n.data_type=typ
 put(n.inputs['Geometry'],mesh);put(n.inputs['Name'],name);put(n.inputs['Value'],value);mesh=n.outputs[0]
 return gattr(name,typ)
def sv(key,val):return store(key,'FLOAT_VECTOR',val)
def sf(key,val):return store(key,'FLOAT',val)
def vd(op,a,b=None):
 n=mk('ShaderNodeVectorMath',op);n.operation=op;put(n.inputs[0],a)
 if b is not None:put(n.inputs[1],b)
 return n.outputs['Value'if op in('DISTANCE','DOT_PRODUCT','LENGTH') else 'Vector']
def length(a):return vd('LENGTH',a)
def direction(a):return vd('NORMALIZE',a)
def dot(a,b):return vd('DOT_PRODUCT',a,b)
def cross(a,b):return vd('CROSS_PRODUCT',a,b)
def div(a,b):return mathop('DIVIDE',a,b)
def lo(a,b):return mathop('MINIMUM',a,b)
def hi(a,b):return mathop('MAXIMUM',a,b)
def fade(a,b,c):return add(a,mul(c,sub(b,a)))
def keep(a):
 global mesh
 n=mk('GeometryNodeDeleteGeometry','Omit sleeping placeholders');n.domain='POINT'
 put(n.inputs['Geometry'],mesh);put(n.inputs['Selection'],mathop('LESS_THAN',a,.5));mesh=n.outputs['Geometry']
def move(value):
 global mesh
 n=mk('GeometryNodeSetPosition','Use the current radial section')
 put(n.inputs['Geometry'],mesh);put(n.inputs['Position'],value);mesh=n.outputs[0]
def sample(k):
 n=mk('GeometryNodeSampleIndex','Index in the actual support');n.data_type='FLOAT_VECTOR';n.domain='POINT'
 put(n.inputs['Geometry'],raw);put(n.inputs['Value'],pos);put(n.inputs['Index'],k)
 return n.outputs['Value']
def centre(i):
 q=sample(i)
 for k in range(1,7):q=va(q,sample(add(k,i)))
 return vs(q,1/7)
# Refine angular nurse rings without smoothing their knots away. Every original
# inter-ring chord and every shape key remain. Only the new edge points round.
mesh=raw
c=sv('medulla',centre(gattr('raw_owner','INT')))
radius=sf('stem_gauge',length(vm(pos,c)))
n=mk('GeometryNodeSubdivideMesh','Between, never instead of, the seven corners');put(n.inputs['Mesh'],mesh);n.inputs['Level'].default_value=2;mesh=n.outputs['Mesh']
q=vm(pos,c);expansion=div(length(q),hi(radius,1.e-7))
correction=mul(sub(radius,length(q)),mul(.96,smooth(expansion,.77,.898)))
move(va(pos,vs(direction(q),correction)))
n=mk('GeometryNodeSetShadeSmooth','The original cross sections');n.domain='FACE';put(n.inputs['Geometry'],mesh);mesh=n.outputs[0]
wood=mesh
ref=mk('GeometryNodeObjectInfo','Folded and unfurled poses');ref.inputs['Object'].default_value=template
ref.transform_space='ORIGINAL';ref.inputs['As Instance'].default_value=False;mesh=ref.outputs['Geometry']
time=mk('GeometryNodeInputSceneTime','Through the old growth windows').outputs['Frame']
hub,child,orient=components(gattr('shoe','FLOAT_VECTOR'))
setf,ready,through=components(gattr('scale_dates','FLOAT_VECTOR'))
keep(mathop('GREATER_THAN',time,setf))
base=sv('fork_anchor',centre(hub))
R=sf('base_radius',length(vm(sample(hub),base)))
keep(mathop('GREATER_THAN',R,.00005))
tan=direction(cross(vm(sample(hub),base),vm(sample(add(hub,1)),base)))
T=sv('inherited_axis',vs(tan,orient))
origin_=sv('origin_at_clock',centre(child))
C=sf('side_radius',length(vm(sample(child),origin_)))
tip=sv('first_wood',centre(add(child,7)))
ext=vm(tip,origin_);h=sf('fresh_length',length(ext))
D_=sv('growing_along',direction(vblend(gattr('direction_when_asleep','FLOAT_VECTOR'),direction(ext),smooth(h,.0001,.0005))))
X=sv('fork_cross',direction(cross(T,D_)));Y=sv('fork_up',direction(cross(D_,X)))
sa=hi(.29,length(cross(T,D_)));ca=dot(D_,T)
emerged=sf('past_bark',sub(h,div(R,sa)))
span=sub(ready,setf)
built=sf('set_fraction',smooth(time,setf,add(setf,lo(13.,mul(.35,span)))))
# Below three thousandths of a set bud, a nominal 5 mm bud would
# have less than 15 microns of surface. Do not emit degenerate shells.
keep(mathop('GREATER_THAN',built,.003))
j=sf('waiting',smooth(time,sub(ready,lo(14.,mul(.464,span))),add(ready,1.26)))
# A small separation before the points emerge, then driven by true extension
# rather than a single global budburst control.
separation=add(mul(.32,j),mul(.68,smooth(emerged,-.0007,.0046)))
opening=sf('unzipped',smooth(separation,gattr('wait'),add(.69,gattr('wait'))))
spent=sf('spent',mul(smooth(emerged,.002,.006),smooth(time,add(through,2.),add(through,26.))))
scale=gattr('paper')
keep(sub(1.,mul(scale,mathop('GREATER_THAN',spent,.998))))
bx,by,seed=components(gattr('base_setting','FLOAT_VECTOR'))
# A shoulder extends from inside the parent into the original growing lateral.
# Its asymmetric saddle follows the two sides of the junction.
radius_b=mul(mul(built,seed),mul(.00111,add(.85,mul(.29,j))))
rr=lo(mul(.805,R),mul(radius_b,.85))
root=add(rr,mul(C,.49))
rh=fade(root,C,smooth(emerged,.00025,.009))
rbase=hi(root,mul(1.16,C))
rneck=fade(rbase,hi(mul(.74,C),mul(.42,radius_b)),smooth(bx,.245,.96))
shell=vblend(vblend(gattr('inside','FLOAT_VECTOR'),gattr('outside','FLOAT_VECTOR'),opening),gattr('remnant','FLOAT_VECTOR'),spent)
x,y,z=components(shell)
rad=fade(rneck,add(radius_b,mul(.8,C)),scale)
rx=mul(x,rad);ry=mul(y,rad)
# Use a slightly buried root and roll the ridge onto the emerging stem.
saddlex=lo(abs_(rx),mul(R,.84))
run=mathop('SQRT',hi(sub(mul(R,R),mul(saddlex,saddlex)),0.),0.)
saddle=div(add(run,mul(ca,ry)),sa)
standing=div(R,sa)
seat=fade(saddle,standing,smooth(z,-.055,.45))
soft=mul(mul(seed,built),add(.00497,mul(.00145,j)))
firm=add(mul(2.96,C),mul(.83,radius_b))
heel=fade(mul(1.32,radius_b),firm,smooth(emerged,0.,.008))
depth=fade(heel,soft,scale)
rz=add(seat,mul(z,depth))
# The proximal edge is buried, not left open. After emergence a slight cuff
# remains even as the filmy scales have dried.
edgepull=mul(sub(1.,smooth(z,.056,.16)),lo(mul(.47,R),mul(.61,hi(radius_b,C))))
rz=sub(rz,mul(add(.55,mul(.62,scale)),edgepull))
# Seat the first ring inside the actual parent even on stems emerging
# obliquely, where a purely local tangent can overestimate the surface.
# The first row of each individual sheath runs into the same buried ring;
# on later rows retain the curved saddle and independent opening motion.
_,l_,_=components(gattr('overlap','FLOAT_VECTOR'))
tucks=mul(scale,sub(1.,smooth(l_,.00,.112)))
tuck=hi(mul(sub(1.,scale),sub(1.,smooth(bx,-.25,.02))),tucks)
pinch=lo(1.,div(mul(.275,R),hi(length(vpack(rx,ry,0.)),.0000001)))
rx=fade(rx,mul(rx,pinch),tuck);ry=fade(ry,mul(ry,pinch),tuck)
rz=fade(rz,mul(.31,standing),tuck)
dir_=va(va(vs(X,rx),vs(Y,ry)),vs(D_,rz))
move(va(base,dir_))
cover=mesh
join=mk('GeometryNodeJoinGeometry','The buds and their own source branches')
put(join.inputs[0],wood);put(join.inputs[0],cover)
put(mk('NodeGroupOutput','The living nursery branches').inputs[0],join.outputs[0])
for n in nodes.nodes:n.width=204.
mod=o.modifiers.new('Fork | the bud becomes a branch','NODES');mod.node_group=nodes
S['lateral_study']=json.dumps(plans,separators=(',',':'))
S['lateral_cells']=len(verts);S['lateral_scales']=10
print('STUDY NODES',seq,flush=True)
# Copy only the centroid courses, including every original time sample and
# the same wind after the shape. The lens does not index into a changing list.
if not portrait:
 crew=D.collections['81 | Studio daylight and cameras']
 anchors={}
 for i in [3,6,57]:
  q=next(t for t in plans if t['axis']==i)
  coords=P[:,q['hub']//7]
  anchor=clone_mesh('Sight | nursery %02d'%i,[coords[0].tolist()],[],crew)
  anchor['lateral_sight']=i;anchor['source']=o.name;anchor['station']=q['hub'];anchor['camera_aim_only']=True
  anchor.vertex_groups.new(name='Centre').add([0],1.,'REPLACE')
  for p,k in zip(coords,ctrl.key_blocks):
   a=anchor.shape_key_add(name=k.name,from_mix=False)
   a.data[0].co=p.tolist();a.interpolation=k.interpolation
  sk=anchor.data.shape_keys;sk.use_relative=False
  sk.animation_data_create().action=ctrl.animation_data.action
  wind=anchor.modifiers.new('As the branch moves','LATTICE');wind.object=o.modifiers[0].object;wind.strength=o.modifiers[0].strength
  anchors[i]=anchor
 def camera(i,title,width,offset,opposite=False,travel=False):
  q=next(t for t in plans if t['axis']==i)
  data=D.cameras.new('Yoshino | '+title)
  obj=D.objects.new(data.name,data);crew.objects.link(obj)
  data.lens=84.;data.clip_start=.00012;data.clip_end=150.;data.dof.use_dof=True;data.dof.aperture_blades=9
  obj['lateral']=i;obj['source']=o.name;obj['seat']=q['hub']
  tip=V(q['towards']).normalized();side=V(q['side']);up=V(q['up']).normalized()
  if opposite:side.negate()
  sight=(side+(.17 if not opposite else .33)*tip+(.108 if not opposite else -.16)*up).normalized()
  obj.rotation_euler=(-sight).to_track_quat('-Z','Y').to_euler()
  hook=obj.constraints.new('COPY_LOCATION');hook.target=anchors[i];hook.subtarget='Centre';hook.use_offset=True
  def do(w,c,extra,frame=None):
   depth=w*data.lens/data.sensor_width
   obj.location=sight*depth+tip*c+up*extra
   data.dof.focus_distance=depth;data.dof.aperture_fstop=min(330.,max(25.,3.2/w))
   if frame:
    obj.keyframe_insert('location',frame=frame)
    for key in ('focus_distance','aperture_fstop'):data.dof.keyframe_insert(key,frame=frame)
  if not travel:do(width,offset,0.)
  else:
   for fr,width,target,off in [(1,.0167,.0049,0.),(162,.0167,.0049,0.),(193,.0172,.0052,0.),(201,.018,.0054,0.),(204,.019,.0056,0.),(205,.024,.0056,0.),(207,.033,.008,0.),(209,.047,.012,0.),(211,.088,.018,0.),(213,.117,.025,0.),(216,.173,.037,0.),(220,.224,.054,.006),(225,.301,.068,.011),(234,.358,.084,.014),(298,.405,.088,.017),(384,.42,.085,.014),(478,.458,.082,.012)]:do(width,target,off,fr)
   for thing in (obj,data):
    for fc in thing.animation_data.action.fcurves:
     for key in fc.keyframe_points:key.handle_left_type='AUTO_CLAMPED';key.handle_right_type='AUTO_CLAMPED'
     fc.update()
  return obj
 glimpse=camera(3,'from a single bud',.0176,.0055)
 camera(3,'the other side of the shoot',.026,.0051,True)
 camera(3,'length of a new branch',.37,.077)
 camera(3,'out into the light',.018,.0045,False,True)
 camera(6,'the early lateral',.021,.0048)
 camera(57,'a higher fork',.022,.0046)
 S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100;S.camera=glimpse
for f,title in [(63,'A bud sets low on branch 2'),(115,'Lateral 6, another spring'),(173,'Winter at the lower fork'),(197,'The scales part'),(203,'Wood pushes through'),(220,'The new branch lengthens'),(394,'The same fork has thickened')]: S.timeline_markers.new(title,frame=f)
note=D.texts.new('A Bud Becomes a Branch | where to look')
note.write("""The original 202 nursery shapes remain on Nurse wood | annual extension and release. Turn off its last modifier to see the seven-sided source sections. Every pose samples that branch’s own moving parent ring and side shoot to carry the bud to the growing fork. The ring, pulled-back scales and fading folds are in Tender forks | scales and folded points. Studio: choose Yoshino | out into the light, then study 173, 196 and 200 to 211 in quarter frames, then 224 and 307. For the tiny details choose Yoshino | from a single bud. The original nursery branches are temporary, not part of the final silhouette. Later mature flowering and leaf cameras are retained.""")
S.frame_set(203);bpy.context.view_layer.update()
ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());v=ev.data
ids=scalar(v,'fork_id');mask3=ids==3
print('READ',len(v.vertices),np.unique(ids),mask3.sum(),len(v.polygons),[m.name for m in v.materials],flush=True)
assert mask3.sum()==len(verts)//len(plans)
assert len(v.materials)>=2 and 'unzipped' in v.attributes and np.isfinite(xyz(v.vertices)).all()
print('HUB',vectors(v,'fork_anchor')[mask3][0],xyz(v.vertices)[mask3].mean(0),scalar(v,'unzipped')[mask3].mean(),flush=True)
assert hashlib.sha256(old.read_bytes()).hexdigest()==sha
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('SAVED',out.name,flush=True)
