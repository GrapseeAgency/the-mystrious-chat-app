"""Two Summers. Continue a verified Orchard Years file in Blender 4.3.2, never overwrite it.
blender -b PARENT.blend --disable-autoexec --python-exit-code 7 -P shoots.py -- TARGET.blend
"""
import bpy,sys,math,hashlib,json
from pathlib import Path
from math import sin,cos,pi,atan2
from mathutils import Vector as V, Quaternion, Matrix
from mathutils.bvhtree import BVHTree as BV
import numpy as np
d=bpy.data;s=bpy.context.scene
source=Path(d.filepath).resolve()
target=Path(sys.argv[sys.argv.index('--')+1]).resolve()
sha=hashlib.sha256(source.read_bytes()).hexdigest()
portrait=s.camera.name.startswith('Profile')
assert sha==('a6c4c950b04b8b6884c43952fd280177c8055df98e059e6fc8f47a8518fb4059' if portrait else '71af2a4e01f629b84bb21af652ed8929c3a4ada924ad6caeb5ac00f91b63c99c')
assert source!=target and target.suffix=='.blend' and s['field_members']==1550
s['main_base']='c63437e31f7863de7fc8cdbc82f38324b8c98b43';s['previous_hash']=sha
s.name='Two Summers / '+('Portrait'if portrait else 'Yoshino')
s['revision']='Two Summers | new buds on old wood'
s.frame_set(1382)
old=d.collections['01 Woody organs'].objects
wind=d.objects['Wind | prevailing breeze and crown habit']
fans=sorted(d.collections['06 | Sweeping lateral fans'].objects,key=lambda o:o.name)
col=d.collections.new('13 | Shoots across two summers');s.collection.children.link(col)
lenscol=d.collections['81 | Studio daylight and cameras']
r=math.radians(41.)
right=np.array([cos(r),sin(r),0.]);front=np.array([sin(r),-cos(r),0.]);up=np.array([0.,0.,1.])
R=np.random.default_rng(7133823)
def unit(v):
 return v/np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))
def ease(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2*t)
def xyz(v):
 a=np.empty(len(v)*3,'f');v.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def write(k,v):
 k.data.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
def pose(o,prop,val,f):
 setattr(o,prop,val);o.keyframe_insert(prop,frame=f)
def fc(o):return list(o.animation_data.action.fcurves)
def orient(direction,roll):
 return np.array((V(direction).to_track_quat('Z','Y')@Quaternion((0.,0.,1.),roll)).to_euler()[:])
def mesh(name,verts,faces,collection=col):
 m=d.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
 ob=d.objects.new(name,m);collection.objects.link(ob)
 if faces:m.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
 return ob
def attr(m,n,x,t='FLOAT'):
 a=m.attributes.new(n,t,'POINT')
 a.data.foreach_set('vector'if t=='FLOAT_VECTOR'else'value',np.ascontiguousarray(x,'i'if t=='INT'else'f').ravel())
def keypoint(n,prop,values):
 for f,v in values:pose(n,prop,v,f)
def age(f):return f-942.
def connect(o):
 md=o.modifiers.new('Same wind as permanent wood','LATTICE');md.object=wind
 for prop in ['hide_render','hide_viewport']:
  keypoint(o,prop,[(1,True),(1303,True),(1304,False)])
def template(name):return next(n for n in d.node_groups if n.name.startswith('Yoshino • '+name+' •'))
# The growth lines in the earlier scaffold are left untouched. Real new annual
# layers start after the last permanent growth key, following the cambial surface.
for n in ['TRUNK']+['B%02d'%i for i in range(1,9)]:
 o=old[n];tr=n=='TRUNK'
 group=o.vertex_groups.new(name='Annual wood | two outer increments')
 rr=[.92,.97,1.,.932,.86,.77,.63,.48,.29,.0] if tr else [.22,.66,.82,.79,.65,.49,.22,.02]
 span=11 if tr else 6
 for i,w in enumerate(rr):group.add(list(range(i*span,(i+1)*span)),w,'REPLACE')
 p=xyz(o.data.shape_keys.key_blocks[-1].data)
 for i in range(len(rr)*span,len(p)):
  group.add([i],float(np.interp(p[i,2],[.001,.082,.174,3.],[.0,.91,.92,.43])if tr else .14),'REPLACE')
 m=o.modifiers.new('Annual wood | spring and summer','DISPLACE');m.direction='NORMAL';m.mid_level=0.;m.vertex_group=group.name
 o.modifiers.move(len(o.modifiers)-1,len(o.modifiers)-2)
 factor=1. if tr else .244+.043*cos(int(n[1:]))
 for f,v in [(1,0.),(1388,0.),(1404,.00113),(1437,.00443),(1478,.00635),(1511,.00666),(1628,.00666),(1648,.00783),(1672,.01045),(1702,.01248)]:pose(m,'strength',factor*v,f)
 for c in fc(o):
  if 'Annual wood' in c.data_path:
   for pt in c.keyframe_points:pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
# Old branch junctions do not vanish when the low shoots retire. A binding
# attribute on the trunk deforms with its original control cage. Retired nurse
# sockets are projected onto the smoothed skin in that same coordinate system.
trunk=old['TRUNK'];nurse=d.objects['Nurse wood | annual extension and release']
bind=xyz(trunk.data.shape_keys.key_blocks[-1].data);attr(trunk.data,'rest_bole',bind,'FLOAT_VECTOR')
probe=trunk.copy();s.collection.objects.link(probe)
for m in list(probe.modifiers):
 if m.type!='SUBSURF':probe.modifiers.remove(m)
bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
surface=probe.evaluated_get(g).data
bvh=BV.FromPolygons([v.co[:] for v in surface.vertices],[tuple(p.vertices)for p in surface.polygons])
d.objects.remove(probe,do_unlink=True)
rings=bind[:110].reshape(10,11,3).mean(1)
clock=json.loads(s['annual_clock'])
base=trunk.active_material.copy();base.name='Stem | scars of the first shoots';trunk.data.materials[0]=base
nt=base.node_tree;ns=nt.nodes;wire=nt.links.new
def node(kind,name,x,y):
 n=ns.new(kind);n.location=(x,y);n.label=name;return n
def mathop(op,name,x,y,a,b):
 n=node('ShaderNodeMath',name,x,y);n.operation=op
 for i,v in enumerate([a,b]):
  if isinstance(v,(float,int)):n.inputs[i].default_value=v
  else:wire(v,n.inputs[i])
 return n.outputs[0]
ref=node('ShaderNodeAttribute','Trunk | rest position',-3440,4410);ref.attribute_name='rest_bole'
history=[];field=None
for k,(ix,n,pa,slot,z,retired,birth,flushes)in enumerate(json.loads(nurse['site_table'])):
 if pa!=-1:continue
 frames=nurse.data.shape_keys.key_blocks
 key=min(frames,key=lambda x:abs(int(x.name.split()[-1])-retired+4))
 pts=xyz(key.data)[7*ix:7*(ix+n)].reshape(-1,7,3)
 mid=pts.mean(1);axis=(mid[2]-mid[0]);axis[2]=0.;axis=unit(axis)
 co=V((np.interp(z,rings[:,2],rings[:,0]),np.interp(z,rings[:,2],rings[:,1]),z))
 hit,nor,_,rad=bvh.ray_cast(co,V(axis),.44);assert hit
 at=float(np.interp(retired,clock[1],clock[0]));size=.012+min(.021,.021*sum(p[2]for p in flushes))
 history.append([k,round(at,3),round(size,5),[round(x,6)for x in hit]])
 y=5580-230*len(history)
 dist=node('ShaderNodeVectorMath','Whorl %02d | former branch'%k,-3000,y)
 dist.operation='DISTANCE';wire(ref.outputs['Vector'],dist.inputs[0]);dist.inputs[1].default_value=hit
 u=mathop('DIVIDE','Scale by former reach',-2790,y,dist.outputs['Value'],size)
 fade=mathop('ADD','Callus closes over exposed tissue',-2580,y,u,1.)
 keypoint(fade.node.inputs[1],'default_value',[(1,1.21),(at,1.21),(at+14,0.),(at+119,.14),(at+500,.28),(1702,.41)])
 if field is None:field=fade
 else:field=mathop('MINIMUM','Old junctions',-2370+135*len(history),y,field,fade)
s['old_branch_seats']=json.dumps(history)
def ramp(title,v,palette,x,y):
 n=node('ShaderNodeValToRGB',title,x,y);wire(v,n.inputs[0]);a=n.color_ramp.elements
 a[0].position=palette[0][0];a[0].color=(*palette[0][1],1.)
 a[1].position=palette[-1][0];a[1].color=(*palette[-1][1],1.)
 for t,h in palette[1:-1]:a.new(t).color=(*h,1.)
 return n.outputs[0]
scar=ramp('Old cut, rolled edge and lenticel',field,[(0.,(.36,.203,.099)),(.31,(.181,.077,.033)),(.49,(.039,.012,.006)),(.61,(.079,.027,.016)),(.78,(.168,.092,.049)),(1.,(.112,.044,.018))],-300,2840)
mask=ramp('Feather the bark lip',field,[(.26,(.86,)*3),(.65,(.71,)*3),(1.,(0.,)*3)],-300,2480)
ridge=ramp('Soft healed ridge',field,[(.0,(.24,)*3),(.51,(.03,)*3),(.72,(1.,)*3),(1.,(.5,)*3)],-300,2130)
for j,title in enumerate(('Principled BSDF','Principled BSDF.001')):
 bs=ns[title];col_in=bs.inputs['Base Color'];old_colour=col_in.links[0].from_socket
 mi=node('ShaderNodeMixRGB','Living callus',180,2850-400*j);wire(mask,mi.inputs[0]);wire(old_colour,mi.inputs[1]);wire(scar,mi.inputs[2]);wire(mi.outputs[0],col_in)
 bump=node('ShaderNodeBump','Furrow above an old wound',510,2850-400*j);bump.inputs['Strength'].default_value=.63;bump.inputs['Distance'].default_value=.0022
 if bs.inputs['Normal'].is_linked:wire(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 wire(ridge,bump.inputs['Height']);wire(bump.outputs[0],bs.inputs['Normal'])
for c in fc(nt):
 if 'default_value' in c.data_path and c.data_path.startswith('nodes["Math'):
  for pt in c.keyframe_points:pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
print('OLD JUNCTIONS',len(history),flush=True)
# Select vigorous old outer boughs, not all of the crowded short fruiting spurs.
# A population of narrow renewal shoots continues from their measured rings. Its
# first year's wood persists; the next year's shoot extends past the terminal and
# leaves rosettes on one-year-old nodes. Flowers, where present, are basal.
T=np.array([1304,1317,1327,1348,1362,1371,1378,1381,*range(1384,1466,3),1477,1491,1509,1524,1535,1547,1559,1567,1585,1605,1615,1620,*range(1624,1703,3)],'d')
assert T[-1]==1702
T1=T[:,None]
sites=[];arms=[];blades=[];flowers=[];tips=[];nodes=[];ramets=[];tip2=[]
traces=[];shapes=[];faces=[];offset=0
def entry(table,rows,p,turn,a,b,size,bias=0.,limit=22):
 table.append([len(arms)-1,p,turn,float(a),float(b),float(size),float(R.uniform(-.028,.028)+bias),float(R.random()),int(R.integers(limit))])
 rows.append(traces[-1][:,p])
anchors=[];potential=[]
for idx,o in enumerate(fans):
 data=xyz(o.data.shape_keys.key_blocks[-1].data);tab=json.loads(o['axis_table']);parent=tab[0][0]
 for ix,start,w,n,host,slot,born,span in tab:
  if host<0:continue
  rank=1 if host==parent else 2
  if rank==2 and R.random()>.248:continue
  if born+span>318:continue
  node_index=min(n-2,int(R.integers(5,10))if rank==1 else int(R.integers(2,6)))
  vv=data[start:start+w*n].reshape(n,w,3)
  axis=vv.mean(1);p=axis[node_index]
  if np.linalg.norm(p[:2])<.8:continue
  tangent=unit(axis[node_index+1]-axis[node_index-1])
  thickness=np.linalg.norm(vv[node_index]-p,axis=1).mean()
  if thickness<.00075:continue
  potential.append((idx,ix,start+node_index*w,w,rank,p,tangent,thickness))
# Follow an exposed, outward-facing node for the two close lenses. Distribute
# neighboring leaders in three dimensions; leave breathing room around this tip.
scores=[p[5]@front-.12*abs(p[5]@right)-.025*abs(p[5][2]-5)-.13*(p[4]-1) for p in potential]
pick=int(np.argmax(scores))
potential.insert(0,potential.pop(pick))
def cycle(t0,delta,stop):
 u=1.-ease((T1-stop-1.)/12.)
 return ease((T1-t0)/delta)*u
def trace(n,heading,l,power,down):
 drift=unit(np.cross(up,heading));j=np.arange(n)
 phase=R.uniform(0,2*pi)
 step=(heading[None,:]+(.109*np.sin(j*5.13/n+phase)+R.normal(0,.065,n))[:,None]*drift[None,:]+(power*(j/n)**1.8-down*np.sin(pi*j/n)+R.normal(0,.091,n))[:,None]*up[None,:])
 nodes=np.clip(R.normal(1,.12,n),.64,1.25);nodes[0]*=.55;nodes[-1]*=.79
 return np.cumsum(unit(step)*nodes[:,None]/nodes.sum()*l,axis=0)
def partial(points,fraction):
 length=len(points);q=np.minimum(np.arange(1,length+1),np.clip(fraction,0,1)*length)
 j=np.minimum(q.astype(int),length-1)
 v=np.vstack([np.zeros(3),points])
 return v[j]+(v[j+1]-v[j])*(q-j)[:,:,None]
def branch(curve,tangent,radii,metadata):
 global offset
 # The circle normal is tied to the final true shoot. Unreleased internodes
 # collapse at the advancing point, never as disconnected sections in space.
 w=6;n=curve.shape[1]
 u=unit(np.cross(tangent,np.array([.403,-.091,.829])))
 v=np.cross(tangent,u);angles=np.arange(w)*2*pi/w
 rim=u[:,None,:]*np.cos(angles)[None,:,None]+v[:,None,:]*np.sin(angles)[None,:,None]
 vert=curve[:,:,None,:]+rim[None,:,:,:]*radii[:,:,None,None]
 shapes.append(np.ascontiguousarray(vert.reshape(len(T),-1,3),'f'))
 for i in range(n-1):
  for j in range(w):
   a=offset+i*w+j;b=offset+i*w+(j+1)%w;faces.append((a,b,b+w,a+w))
 faces.extend([tuple(reversed(range(offset,offset+w))),tuple(range(offset+w*(n-1),offset+w*n))])
 arms.append([offset,n,*metadata]);offset+=n*w
 traces.append(curve)
def direction(a,h):return np.array([cos(a)*cos(h),sin(a)*cos(h),sin(h)])
def birth(i,k,u):
 return float(np.interp(k,u[:,0],T))
def light(v):
 horiz=right*(v@right)+front*(v@front)
 return float(np.clip(.3*np.linalg.norm(horiz)-.397+.15*(v[2]-4.),0.,1.))
leafrows=[];budrows=[];twigrows=[]
for counter,(obj,ix,start,w,rank,p,tangent,thick)in enumerate(potential):
 hero=counter==0
 if any(np.linalg.norm(k-p)<(.19 if j==0 else .074)for j,k in enumerate(anchors)):continue
 anchors.append(p)
 outward=unit(p*np.array([1.,1.,0.]))
 lit=light(p)
 if hero:
  heading=unit(right*.895+front*.34+up*.51);first=7;second=6;length=.171;length2=.153
 else:
  # New wood turns towards light. Lower tips are weighed down, while the
  # high, lit leaders reach upward, especially after the second bud break.
  offsetxy=np.cross(up,outward)
  heading=unit(tangent*.472+outward*.518+offsetxy*R.uniform(-.81,.81)+up*(R.uniform(-.374,.411)+.285*(p[2]-5.43)))
  if abs(p@right)>2.67:heading=unit(heading-.72*(heading@right)*right+.127*up)
  first=int(R.integers(5,10));second=int(R.integers(4,8))
  length=R.uniform(.133,.336)*(.732+.432*lit)*(1. if rank==1 else .676)
  length2=length*R.uniform(.54,1.022)
 envelope=np.clip((3.68-abs(p@right))/(length+length2+.01),.33,1.)
 overhead=np.clip((7.87-p[2])/(length+length2+.01),.32,1.)
 length*=min(overhead,envelope);length2*=min(overhead,envelope)
 if not hero and length<.073:continue
 u=trace(first,heading,length,R.uniform(.24,.71),R.uniform(.057,.27))
 nextdir=unit(.31*unit(u[-1]-u[-2])+.65*heading+.213*up+.19*np.cross(up,heading))
 v=trace(second,nextdir,length2,R.uniform(.085,.566),R.uniform(-.09,.26))
 t0=1387. if hero else R.uniform(1385,1404)-7.4*lit
 t1=1629. if hero else R.uniform(1625,1645)-6.7*lit
 dur1=47. if hero else R.uniform(29,55)
 dur2=45. if hero else R.uniform(34,52)
 g1=ease((T1-t0)/dur1);g2=ease((T1-t1)/dur2)
 curve=np.empty((len(T),first+second+1,3));curve[:,0]=p
 curve[:,1:first+1]=p+partial(u,g1);curve[:,first+1:]=curve[:,first,None,:]+partial(v,g2)
 # Leaf load bends flexible wood; the same actual positions are used for new
 # petioles and year-two spurs. The first annual unit never collapses again.
 reach=np.linalg.norm(curve-p,axis=2)
 load=.247*ease((T1-t0)/54.)*(1.-ease((T1-1510.)/44.))+.30*ease((T1-t1)/46.)
 gust=.057*np.sin((T1-1377.)*.16+ix*.793)
 curve-=((load+.047)*reach**1.6)[:,:,None]*up
 curve+=(gust*reach**1.6)[:,:,None]*np.cross(heading,up)
 tangent0=unit(np.gradient(curve[-1],axis=0))
 strength=min(.00224,thick*.885)*(.85+.29*lit)
 radius=np.column_stack([strength*(1.-np.arange(first+1)[None,:]/first*.75)*ease((g1*first-np.arange(first+1)[None,:]+.15)*.94)*(.54+.46*ease((T1-t0)/129.))+strength*g2*.45,
  strength*.59*(1.-np.arange(1,second+1)[None,:]/second*.75)*ease((g2*second-np.arange(1,second+1)[None,:]+.12)*.83)])
 radius[:,0]*=1.45*ease(g1[:,0]*first*1.1);radius[:,first]*=1.21;radius[:,first+1]*=1.16
 branch(curve,tangent0,radius,[obj,ix,start,w,first,round(t0,2),round(t1,2)])
 link=len(arms)-1
 az=atan2(heading[1],heading[0]);stance=R.uniform(0.,6.28)
 # One-year basal flowering and vegetative nodes are distinct.
 floral=1 if hero or R.random()<.62 else -1
 if floral==1:
  aim=unit((-.145 if not hero else .083)*up+front*.84-right*.59) if hero else direction(az+1.39,R.uniform(-.52,.57))
  entry(flowers,budrows,1,orient(aim,.156 if hero else R.uniform(-1.75,1.75)),age(1544),1500.,1.08 if hero else R.uniform(.82,1.046),-.009,21)
 for j in range(1,first+second+1):
  at=birth(j,j/first,g1) if j<=first else birth(j,(j-first)/second,g2)
  # A season's leaves belong to that internode. At the next budbreak they
  # are replaced by growth from a vegetative spur, not replayed on the bare wood.
  if j==first:at=t0+dur1
  if j==first+second:at=t1+dur2
  aim=az+stance+j*2.399+R.uniform(-.19,.19)
  pitch=R.uniform(-.47,.53)+.16*(j==first)
  if hero:aim=atan2(front[1],front[0])+(1 if j%2 else -1)*1.16;pitch=.58 if j%3==2 else -.48
  entry(blades,leafrows,j,orient(direction(aim,pitch),R.uniform(-.873,.873)),age(at-4.),age(1561.) if j<=first else 1400.,R.uniform(.818,1.166))
 # A pointed winter bud at each extension tip. It opens before growth and sheds its scales.
 for j,when,turn in [(0,0,heading),(first,1,nextdir)]:
  tips.append([link,j,orient(turn,R.uniform(0.,3.14)),when,R.uniform(.79,1.18)])
  twigrows.append(curve[:,j])
 # A rosette replaces a subset of the old leaf axils. It remains short while
 # its terminal above continues to extend. No flower growing out of a new leaf.
 choices=[max(2,first-1),max(2,first-3)]
 if not hero and R.random()<.35:choices=choices[:1]
 for k,j in enumerate(choices):
  a=az+(-1 if k else 1)*R.uniform(1.02,1.89)
  if hero:a=atan2(front[1],front[0])+(1 if k else -1)*1.231
  direction0=direction(a,R.uniform(.15,1.03))
  start0=t1+R.uniform(-5.,5.)
  h=ease((T1-start0)/R.uniform(7.,15.))
  end=curve[:,j]+direction0*R.uniform(.012,.027)*h
  short=np.stack([curve[:,j],end],axis=1)
  rr=.541*strength*h*np.array([[1.,.72]])
  branch(short,np.stack([direction0,direction0]),rr,[-1,link,j,-1,0,0.,round(start0,2)])
  tips.append([link,j,orient(direction0,0.),1,R.uniform(.66,.93)]);twigrows.append(curve[:,j])
  for z in range(int(R.integers(5,8))):
   turn=direction(a+(z-2.5)*.985,R.uniform(-.49,.55)+.572*(z/7.))
   entry(blades,leafrows,1,orient(turn,R.uniform(-.762,.762)),age(start0+2.+z*1.62),1500.,R.uniform(.56,.965))
print('RENEWAL',len(arms),len(blades),len(flowers),len(tips),len(T),flush=True)
# Compact, editable shape banks rather than one animated Blender object per leaf.
def bank(name,points,polys=()):
 a=np.asarray(points,'f');m=mesh(name,a[0].tolist(),polys)
 for i,t in enumerate(T):
  k=m.shape_key_add(name='Growth %04d'%int(t),from_mix=False);k.interpolation='KEY_LINEAR';write(k,a[i])
 keys=m.data.shape_keys;keys.use_relative=False
 keys.keyframe_insert('eval_time',frame=1)
 c=fc(keys)[0];kp=c.keyframe_points;kp.clear();kp.add(len(T))
 kp.foreach_set('co',np.column_stack([T,[k.frame for k in keys.key_blocks]]).astype('f').ravel())
 for q in kp:q.interpolation='LINEAR'
 c.update();connect(m);return m
stem=bank('Renewal | wood retained over winter',np.concatenate(shapes,axis=1),faces)
stem['ring_table']=json.dumps(arms,separators=(',',':'))
stem.data.materials.append(d.materials['One-year wood | cinnamon'])
s['retained_long_shoots']=sum(a[2]!=-1 for a in arms);s['young_spurs']=len(arms)-s['retained_long_shoots'];s['annual_leaves']=len(blades)
s['year_two_clusters']=len(flowers)
# Fresh blades start folded along the actual midrib. Existing wind, changing colour
# and windfall are kept. The local birth date, not only the global spring, unfolds it.
leaves=template('06').copy();leaves.name='Renewal | blades unfolding with the growing shoot'
ns=leaves.nodes;wire=leaves.links.new
ref=ns['Instance on Points'];scale=ref.inputs['Scale'].links[0].from_socket
annual=next(n for n in ns if n.label.startswith('Wood age'))
att=ns['Named Attribute']
x,y=ref.location
diff=mathop('SUBTRACT','This blade, not the whole season',x-1160,y-900,annual.outputs[0],att.outputs['Attribute'])
unfold=node('ShaderNodeMapRange','Blade uncurls above the petiole',x-905,y-900);unfold.clamp=True;unfold.interpolation_type='SMOOTHSTEP';wire(diff,unfold.inputs[0])
for i,val in enumerate((1.,12.,.214,1.),1):unfold.inputs[i].default_value=val
curl=node('ShaderNodeCombineXYZ','Open across the midrib',x-640,y-900)
wire(unfold.outputs[0],curl.inputs[0]);curl.inputs[1].default_value=1.;curl.inputs[2].default_value=1.
mul=node('ShaderNodeVectorMath','Growing leaf',x-320,y-800);mul.operation='MULTIPLY';wire(scale,mul.inputs[0]);wire(curl.outputs[0],mul.inputs[1]);wire(mul.outputs[0],ref.inputs['Scale'])
def carry(name,rows,table,ng,mod=0):
 o=bank('Renewal | '+name,np.stack(rows,axis=1));m=o.data
 attr(m,'natural_roll',[q[2]for q in table],'FLOAT_VECTOR')
 for i,tag in [(0,'shoot_id'),(1,'node_id'),(3,'first_frame'),(4,'last_frame'),(5,'size_m'),(6,'microclimate'),(7,'salt'),(8,'organ_index')]:
  attr(m,tag,[(q[i]%mod if i==8 and mod else q[i]) for q in table],'INT'if i in [0,1,8]else'FLOAT')
 o.modifiers.new('Annual rhythm','NODES').node_group=ng;return o
carry('petioles and blades',leafrows,blades,leaves)
for code,name,mm in [('02','basal flower buds',4),('03','flowers on last year’s wood',0),('05','their petal fall',6)]:
 carry(name,budrows,flowers,template(code),mm)
# Vegetative buds: individual amber scales opening around a folded green tip.
# Two sets of growing tips share one design, but bud break is a year apart.
lib=d.collections.new('G | Vegetative winter bud')
d.collections['90 | Editable organ library • unhide to edit'].children.link(lib)
vv=[];ww=[];ff=[];labels=[]
for j in range(8):
 a=j*2.4
 level=j//3;key=j>=6
 h=[.0068,.0082,.0107][level]
 dr=[.00278,.00214,.00132][level]
 for i in range(6):
  t=i/5.;r=dr*(.46+.69*sin(t*2.94)-.43*t)
  for n in range(-2,3):
   angle=a+n*.475*(1.-t**5*.88);z=h*t+.0002*level
   u=direction(angle,0);vv.append(u*r+up*z)
   ww.append(u*(r+t**1.33*(.00205 if key else .00642))+up*(z*(1.35 if key else 1.-t*.561)))
   ix=len(vv)-1
   if n>-2 and i:ff.append((ix-6,ix-5,ix,ix-1));labels.append(level)
basebud=mesh('Scale | resting leaf bud',[v.tolist()for v in vv],ff,lib)
basebud.shape_key_add(name='Dormant')
kk=basebud.shape_key_add(name='Parting amber scales');write(kk,ww)
keypoint(kk,'value',[(1,0.),(1364,0.),(1380,.35),(1391,1.),(1440,0.),(1607,0.),(1623,.35),(1633,1.),(1680,0.)])
for i,c in enumerate([(.158,.034,.007),(.365,.131,.029),(.215,.327,.036)]):
 ma=d.materials.new('Bud scale | '+['Paper','Amber','Unfolding blade'][i]);ma.use_nodes=True
 spec=ma.node_tree.nodes['Principled BSDF'];spec.inputs[0].default_value=(*c,1.);spec.inputs['Roughness'].default_value=.343
 basebud.data.materials.append(ma)
basebud.data.polygons.foreach_set('material_index',np.array(labels,'i'))
basebud.hide_render=True;basebud.hide_set(True)
for year in range(2):
 members=[i for i,t in enumerate(tips)if t[3]==year]
 tip=bank('Renewal | resting tips %d'%(year+1),np.stack([twigrows[i] for i in members],axis=1))
 attr(tip.data,'shoot_id',[tips[i][0]for i in members],'INT');attr(tip.data,'node_id',[tips[i][1]for i in members],'INT')
 attr(tip.data,'tip_rotation',[tips[i][2]for i in members],'FLOAT_VECTOR')
 attr(tip.data,'bud_size',[tips[i][4]for i in members])
 ng=d.node_groups.new('Renewal | bud break %d'%(year+1),'GeometryNodeTree')
 for side in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
 ns=ng.nodes;wire=ng.links.new
 inp=node('NodeGroupInput','Nodes on the shoot',-740,100);out=node('NodeGroupOutput','Vegetative scales',590,100)
 obj=node('GeometryNodeObjectInfo','Winter bud',-520,-140);obj.inputs['Object'].default_value=basebud
 inst=node('GeometryNodeInstanceOnPoints','One pointed bud per site',285,100)
 wire(inp.outputs[0],inst.inputs[0]);wire(obj.outputs['Geometry'],inst.inputs['Instance']);wire(inst.outputs[0],out.inputs[0])
 sense=node('GeometryNodeInputNamedAttribute','Position at the growing tip',-450,-390);sense.data_type='FLOAT_VECTOR';sense.inputs['Name'].default_value='tip_rotation';wire(sense.outputs[0],inst.inputs['Rotation'])
 sz=node('GeometryNodeInputNamedAttribute','Bud size',-720,-610);sz.data_type='FLOAT';sz.inputs['Name'].default_value='bud_size'
 value=node('ShaderNodeValue','Bud swell',-720,-790)
 motion=[(1.,0.),(1304,0.),(1318,.71),(1337,.78),(1364,.855),(1385,1.26),(1392,.62),(1402,0.)]if not year else [(1.,0.),(1468,0.),(1515,.42),(1554,.734),(1607,.842),(1628,1.2),(1637,.527),(1644,0.)]
 keypoint(value.outputs[0],'default_value',motion)
 drive=mathop('MULTIPLY','Overall size',-360,-623,value.outputs[0],sz.outputs[0]);wire(drive,inst.inputs['Scale'])
 select=mathop('GREATER_THAN','After scale shed',-120,-560,drive,.003);wire(select,inst.inputs['Selection'])
 tip.modifiers.new('Pointed buds','NODES').node_group=ng
 for c in fc(ng):
  for pt in c.keyframe_points:pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
s['field_members']=sum(any(m.type=='LATTICE' and m.object==wind for m in o.modifiers)for o in s.objects)
print('FIELD',s['field_members'],flush=True)
# Camera position is a live constraint on two rings of a real shoot in the outer crown.
# No staged cut branch. Both words on the time strip and measured targets remain editable.
if not portrait:
 def glass(title,obj,ids,direction,series,focus=26.,lens=135.):
  optical=d.cameras.new(title);camera=d.objects.new(title,optical);lenscol.objects.link(camera)
  optical.lens=lens;optical.clip_start=.018;optical.dof.use_dof=True;optical.dof.aperture_fstop=focus;optical.dof.aperture_blades=7
  toward=V(direction).normalized()
  camera.rotation_euler=(-toward).to_track_quat('-Z','Y').to_euler()
  pin=obj.vertex_groups.new(name='Study | '+title);pin.add(list(ids),1.,'REPLACE')
  land=camera.constraints.new('COPY_LOCATION');land.target=obj;land.subtarget=pin.name;land.use_offset=True
  for f,q in series:
   pose(camera,'location',toward*q,f);pose(optical.dof,'focus_distance',q,f)
  for c in fc(camera)+fc(optical):
   for pt in c.keyframe_points:pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
  camera['same_wood']=obj.name;camera['support_vertices']=json.dumps(list(ids));return camera
 n=arms[0][1]
 glass('Yoshino | two summers',stem,[*range(6),*range(6*n-6,6*n)],front-.17*right+.218*up,
  [(1304,.48),(1378,.49),(1391,.72),(1406,1.04),(1428,1.36),(1456,1.47),(1523,1.45),(1559,1.08),(1604,1.04),(1622,1.24),(1644,1.59),(1684,2.05),(1702,2.11)],27.)
 glass('Yoshino | spur at the fork',stem,range(6,12),front-.393*right+.176*up,[(1304,.315),(1375,.329),(1390,.467),(1416,.569),(1443,.691),(1547,.645),(1567,.385),(1600,.393),(1623,.693),(1655,.73),(1702,.83)],19.5)
 # This wider fixed optic sees the low old branch junctions as the bole fills out.
 near=history[5];axis=np.asarray(near[3]);axis=(axis-np.array([.033,-.003,0.]))*np.array([1.,1.,0.])
 camera=d.objects.new('Yoshino | carrying the old rings',d.cameras.new('Annual wood | old wounds'));lenscol.objects.link(camera)
 camera.data.lens=125.;camera.data.dof.use_dof=True;camera.data.dof.aperture_fstop=28.
 aim=V((.015,-.01,1.194));vec=V(unit(front+.146*right+.023*up))
 camera.location=aim+vec*3.03;camera.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
 camera.data.dof.focus_distance=2.907
print('HERO',arms[0],traces[0][0,0].tolist(),traces[0][-1,-1].tolist(),flush=True)
for f,n in [(1304,'First buds on the old boughs'),(1368,'Bud scales swell'),(1391,'First green tip'),(1428,'First shoot in leaf'),(1482,'Wood thickens beneath the bark'),(1567,'Young wood retained'),(1607,'Next flower buds'),(1623,'Flowers on last year’s basal nodes'),(1646,'Axillary spurs in leaf'),(1684,'New leader extends')]:
 s.timeline_markers.new(n,frame=f)
guide=d.texts['READ ME • Yoshino'];parent=guide.as_string();guide.clear()
guide.write('''TWO SUMMERS / YOSHINO    ·    AN INTERIOR VIEW OF ONE LIVING CROWN
Keep the previous growing tree. New wood and leaves occupy collection 13.
The original bank of 1,550 attached objects is retained. The stem keeps old branch
marks. The new Annual wood modifiers allow a further radial increment in each
adult growing period. The common age clock, all lower growth and wind are intact.
STUDIO  /  At 1327–1702 use “Yoshino | two summers” and “Yoshino | spur at the fork”
in landscape 4:3. These cameras are tied to the first axis of the Renewal wood.
An actual shoot opens in the first season. Its wood remains without leaves
through winter. A flower forms near its base; leafy short shoots follow and
the tip continues the next summer. First leaves and the return are not copies.
The older guide follows.
\n'''+parent)
s.render.filepath='//Render/Yoshino-Two-Summers-'
s.frame_set(1382);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)
print('SAVED',target.name,flush=True)

