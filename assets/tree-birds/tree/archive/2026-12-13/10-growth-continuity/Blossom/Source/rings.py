"""The Orchard Years | only on an approved Late Light master; creates a separate, portable .blend.
Blender 4.3.2: blender -b old.blend --disable-autoexec -t 2 --python-exit-code 7 -P Source/rings.py -- new.blend
"""
from pathlib import Path
import bpy,sys,json,math,hashlib
from math import pi,sin,cos
from mathutils import Vector as V,Quaternion
import numpy as np
D=bpy.data; S=bpy.context.scene
src=Path(D.filepath).resolve(); dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert src!=dest and dest.suffix=='.blend' and sha in (
 '4a1dfbab4c992e0e176888c5fbfba496234456f9903d082a4fae3fdcf6453265',
 '0096be5c01ba6f4c4a0e185092d4bd120b5bed6b4b3dc7a2f2ae43c48540bec0')
profile=S.camera.name.startswith('Profile')
assert S['nurse_axes']==94 and S.get('pedicel_hubs') and len(D.collections['01 Woody organs'].objects)==1503
S['main_base']='2e162a54bc3330a9ad9715634eeebb4b3f2eb4b8';S['previous_hash']=sha
S.name='Orchard Years / '+('Profile'if profile else 'Yoshino')
S['revision']='The Orchard Years | one tree, successive annual extensions'
S.frame_start=1;S.frame_end=1702
def xyz(q):
 v=np.empty(len(q)*3,'f');q.foreach_get('co',v);return v.reshape(-1,3)
def write(k,v):
 k.data.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
def curves(o):
 return list(o.animation_data.action.fcurves)if o.animation_data and o.animation_data.action else []
def replace(c,x,y,how='LINEAR'):
 k=c.keyframe_points;k.clear();k.add(len(x));k.foreach_set('co',np.column_stack([x,y]).astype('f').ravel())
 for p in k:p.interpolation=how
 c.update()
def smooth(v):
 t=np.clip(v,0,1);return (3-2*t)*t*t
def setf(o,n,v,f):
 setattr(o,n,v);o.keyframe_insert(n,frame=f)
def fetch(att):
 v=np.empty(len(att.data),'f');att.data.foreach_get('value',v);return v
def bucket(k):return next(g for g in D.node_groups if g.name.startswith('Yoshino • '+k+' •'))
wind=D.objects['Wind | prevailing breeze and crown habit']
# The inserted growth/rest passages are not duplicates of an enlarged tree.
# Two clocks: absolute woody age in Late Light units and repeating annual bud phase.
# Each age knot is a continuously evaluated position in the old keys, not a frozen year's mesh.
# Ages 66–94,149–199,257–301 also contain the older nursery cuts. They stay in leafless spans.
starts=[-38]+[67+105*i for i in range(12)]+[1327,1568]
durations=[104]*13+[240,240]
phases=[(94,109),(109,123),(123,136),(136,149),(199,212),(212,225),(225,240),(240,257),(301,317),(317,332),(332,347),(347,376)]
clock={1:1.,49:49.,66:66.,67:67.,94:94.}
for j,(a,b) in enumerate(phases):
 start=starts[j+1]
 speed=[.46,.53,.62,.58,.529,.624,.59,.48,.545,.589,.64,.46][j]
 # Expanding spring bud, a fast leader extension, summer lateral flush, then hardening.
 for dt,u in [(27,0),(31,.026),(38,.242),(45,speed),(52,.719),(58,.771),(65,.936),(72,1.)]:
  clock[start+dt]=a+(b-a)*u
 clock[start+87]=b
 if j==3:
  for dt,v in [(92,157),(101,173),(113,190),(126,199)]:clock[start+dt]=v
 if j==7:
  for dt,v in [(93,270),(100,275),(117,293),(125,301)]:clock[start+dt]=v
 if j==11:
  clock[start+98]=382;clock[1327]=385
clock[1702]=760
X=np.array(sorted(clock),'d');A=np.array([clock[f]for f in X],'d')
assert np.all(np.diff(A)>=0)
def age(f):return np.interp(f,X,A)
def show(t):return np.interp(t,A,X)
S['annual_clock']=json.dumps([X.tolist(),A.tolist()],separators=(',',':'))
S['annual_windows']=json.dumps(list(zip(starts,durations)))
S['parent_clock']=S['source_clock']
# Continuous composition of display -> Late Light -> source scaffold development.
x0,a0=json.loads(S['source_clock'])
full=np.unique(np.r_[X,show(x0)])
S['source_clock']=json.dumps([full.tolist(),np.interp(age(full),x0,a0).tolist()])
def aging(c):
 # Include every old knot + bends in the new time map. Retain absolute keys unchanged.
 pts=np.array([p.co.x for p in c.keyframe_points],'d')
 if not len(pts):return
 first,last=min(pts),max(pts)
 if first>=385:
  for p in c.keyframe_points:
   l,h=p.handle_left.x,p.handle_right.x;p.co.x+=942.;p.handle_left.x=l+942.;p.handle_right.x=h+942.
  c.update();return
 if c.data_path=='dof.use_dof':
  return replace(c,show(pts),[p.co.y for p in c.keyframe_points],'CONSTANT')
 times=np.unique(np.round(np.r_[X[(A>=first)&(A<=last)],show(pts)],4))
 if c.data_path in ('dof.aperture_fstop','rotation_euler','delta_location') or 'Mix Shader' in c.data_path:
  times=np.unique(np.r_[times,show(np.arange(first,last,1))])
 replace(c,times,[c.evaluate(t)for t in age(times)])
def calendar(c):
 # Sample the old authored annual actions. The exact previous mature two seasons are last.
 # Subdivision of the time axis leaves the energetic opening/colour curves continuous.
 t=np.unique(np.r_[np.arange(1,1703,2),starts,np.array(starts)+durations,1702]);t=t[(t>=1)&(t<=1702)]
 j=np.searchsorted(starts,t,side='right')-1
 source=np.where(j==0,t,np.where(j>=13,t-942,172+t-np.array(starts)[j]))
 replace(c,t,[c.evaluate(x)for x in source])
def gust(c):
 # No dead stop at dormancy: blend successive windows of the prior live wind fields.
 t=np.arange(1,1704,2);source=t-942
 u=(source-1)%636+1
 fall=smooth((u-1)/109.)
 # At the last two displayed cycles use the previous absolute gust phases.
 def breeze(i):
  if source[i]>=119:return c.evaluate(source[i])
  w=fall[i]
  raw=c.evaluate(u[i])*w+c.evaluate(min(u[i]+636,759))*(1-w)
  if source[i]>=1:
   mix=smooth((source[i]-1)/118.);raw=(1-mix)*raw+mix*c.evaluate(source[i])
  return raw
 if '08 |' in c.data_path:
  vals=[(1.-smooth((a-70.)/182.))*(.59*sin(f*.212)+.205*sin(f*.079+.8)+.08*cos(f*.393))for f,a in zip(t,age(t))]
 else:vals=[breeze(k)for k in range(len(t))]
 replace(c,t,vals)
# Dispatch motion by anatomy rather than stretching the entire file. The tree keeps
# moving in air during the pauses of the woody age clock.
for k in D.shape_keys:
 for c in curves(k):
  tag=c.data_path
  if tag=='eval_time' or 'Collar growth' in tag:aging(c)
  elif '06 |' in tag:
   t=np.arange(1,1705,3);j=np.searchsorted(starts,t,side='right')-1
   y=[c.evaluate(385+240*(f-starts[h])/durations[h])*smooth((a-90)/176)for f,h,a in zip(t,j,age(t))]
   replace(c,t,y)
  elif k==wind.data.shape_keys or 'Rib torsion' in tag:gust(c)
  else:calendar(c)
for o in list(D.objects)+list(D.cameras):
 for c in curves(o):aging(c)
seen=set()
for ma in D.materials:
 if not ma.use_nodes:continue
 for c in curves(ma.node_tree):
  if c.as_pointer() in seen:continue
  seen.add(c.as_pointer())
  if 'Mix Shader' in c.data_path:aging(c)
  else:calendar(c)
for sun in D.lights:
 for c in curves(sun):calendar(c)
# Apply age only to growth/lifetime decisions. Leaf roll, gusts, and windfall keep scene time.
for code in ['01','02','03','04','05','06','07']:
 group=bucket(code);ns=group.nodes;wire=group.links.new
 cycle=ns['Value'].outputs[0];cycle_path=cycle.path_from_id('default_value')
 for c in curves(group):
  assert c.data_path==cycle_path
  y=np.column_stack([starts,np.array(starts)+durations]).ravel()
  replace(c,y,[0.,1.]*len(starts))
 timer=next(q for q in ns if q.bl_idname=='GeometryNodeInputSceneTime')
 b=ns.new('ShaderNodeValue');b.location=timer.location+V((-20,-375)).to_2d();b.label='Wood age | extension and rest'
 channel=b.outputs[0]
 for f,a in zip(X,A):setf(channel,'default_value',float(a),float(f))
 for c in curves(group):
  if c.data_path==channel.path_from_id('default_value'):replace(c,X,A)
 for link in list(timer.outputs['Frame'].links):
  n=link.to_node
  if getattr(n,'operation','')=='SUBTRACT' or n.label=='Established crown only':
   wire(channel,link.to_socket)
 # A nursery cutting carries no flowers, buds, or cherries after retirement.
 # Remove retired stations before all downstream branches, including the new fruit path.
 if code in ('02','03','05'):
  start=ns['Group Input'];exist=list(start.outputs[0].links)
  def nd(kind,label,j,t):
   n=ns.new(kind);n.location=(start.location.x+230*j,start.location.y+740+255*t);n.label=label;return n
  attr=nd('GeometryNodeInputNamedAttribute','Saved life of the support',-3,1);attr.data_type='FLOAT';attr.inputs['Name'].default_value='last_frame'
  after=nd('ShaderNodeMath','Retire with supporting wood',-2,1);after.operation='GREATER_THAN'
  wire(channel,after.inputs[0]);wire(attr.outputs['Attribute'],after.inputs[1])
  prune=nd('GeometryNodeDeleteGeometry','No flowers from retired cuttings',-.62,1);prune.domain='POINT'
  wire(start.outputs[0],prune.inputs['Geometry']);wire(after.outputs[0],prune.inputs['Selection'])
  for link in exist:wire(prune.outputs[0],link.to_socket)
print('AGE CLOCK',len(X),'DURATION',S.frame_end,flush=True)
# New juvenile wood. Every short shoot starts on an actual side branch in the
# inherited nursery bank. A shoot uses that parent ring's position at every inherited
# knot and has exactly the same interpolation between knots and deformation lattice.
rng=np.random.default_rng(2026121303)
orig=D.objects['Nurse wood | annual extension and release']
ks=orig.data.shape_keys;table=json.loads(orig['site_table'])
frames=np.array([int(k.name.split()[-1])for k in ks.key_blocks])
rows=np.asarray([xyz(k.data).reshape(-1,7,3).mean(1) for k in ks.key_blocks],'d')
young=D.collections.new('11 | Spurs in the young crown');S.collection.children.link(young)
edges=[];center=[];axes=[];sites=[];budsites=[];leafpos=[];budpos=[]
def unit(u):
 return u/np.maximum(.000000001,np.linalg.norm(u,axis=-1,keepdims=True))
def direction(a,h):
 return np.array([cos(a)*cos(h),sin(a)*cos(h),sin(h)])
def euler(v,roll):
 return np.array((V(v).to_track_quat('Z','Y')@Quaternion((0,0,1),roll)).to_euler()[:])
def add_sites(sites,coords,path,station,az,el,born,end,sz,lim=22):
 index=len(axes)-1
 sites.append([index,station,euler(direction(az,el),rng.uniform(-1.13,1.13)),born,end,sz,rng.uniform(-.036,.035),rng.random(),int(rng.integers(lim))])
 coords.append(path[:,station])
for ai,(a,n,par,slot,height,end,birth,flushes) in enumerate(table):
 # The opening whip retains its two small laterals; most new buds open the following year.
 if ai<=1 or n<5:continue
 j=int(np.searchsorted(frames,end-1));j=min(len(frames)-1,j)
 leader=rows[j,a:a+n];span=np.linalg.norm(np.diff(leader,axis=0),axis=1).sum()
 if span<.15:continue
 branches=(6 if span>.76 else 4 if span>.46 else 3) if par<0 else (2 if span>.26 else 1)
 nodes=np.unique(np.clip(np.rint(np.linspace(.19,.857,branches)*(n-1)+rng.uniform(-.27,.27,branches)),1,n-2).astype(int))
 for num,node in enumerate(nodes):
  root=rows[:,a+node]
  # Use the appearance of the actual parent internode instead of a timer relative to the root.
  travel=np.linalg.norm(root-rows[:,a+node-1],axis=1);actual=np.flatnonzero(travel>=.97*travel[j])
  if len(actual)==0 or travel[j]<.002:continue
  origin=float(frames[actual[0]])
  start=max(94.23,origin+rng.uniform(2.,8.7))
  if 145.<start<199:start=rng.uniform(199.,205.)
  if start+14>end:continue
  length=rng.uniform(.225,.515)*span**.77*(1.02-.336*node/n)
  length=float(np.clip(length,.069,.388))
  lateral=leader[node+1]-leader[node-1];az0=math.atan2(lateral[1],lateral[0])
  az=az0+(1 if (num+ai)%2 else -1)*rng.uniform(.61,1.42)
  elev=rng.uniform(.15,.79)+.102*(1-node/n)
  m=int(np.clip(round(length/.043)+1,4,10));u=np.linspace(0,1,m)
  trace=[np.zeros(3)];phase=rng.uniform(-pi,pi)
  for l in range(m-1):
   arc=az+.205*sin(phase+u[l]*4.9)+rng.uniform(-.119,.119)
   step=elev+.143*cos(phase+u[l]*4.2)+.339*u[l]**3+rng.uniform(-.106,.106)
   trace.append(trace[-1]+length/(m-1)*direction(arc,step))
  p=np.array(trace)
  tangent=unit(np.gradient(p,axis=0));e=unit(np.cross(tangent,[0,0,1]));v=np.cross(tangent,e)
  finish=min(149. if start<149 else 255.,start+rng.uniform(9.,19.))
  # Some outer shoots make a second extension after a rest; no extra cylinders at the tip.
  if start<=137 and end>262 and rng.random()<.59:
   mid=rng.uniform(.51,.74);growth=mid*smooth((frames-start)/(finish-start))+(1.-mid)*smooth((frames-201.)/rng.uniform(9,22))
  else:growth=smooth((frames-start)/max(1.,finish-start))
  stopped=1-smooth((frames-end-1)/7.)
  q=np.minimum(u[None,:],growth[:,None])*(m-1)
  lo=np.minimum(q.astype(int),m-2)
  cen=root[:,None,:]+stopped[:,None,None]*(p[lo]+(p[lo+1]-p[lo])*(q-lo)[:,:,None])
  ang=np.arange(5)*2*pi/5
  rim=e[:,None,:]*np.cos(ang)[None,:,None]+v[:,None,:]*np.sin(ang)[None,:,None]
  base=min(.0031,length*.0091)*rng.uniform(.87,1.15)
  radius=base*(1.-.89*u[None,:])*(.61+.39*smooth((frames[:,None]-start)/54))
  radius*=stopped[:,None]*smooth(growth[:,None]*3.8)
  # No unreleased stations form disconnected floating rings.
  radius*=smooth((growth[:,None]-u[None,:])*(m-1)+.08)
  radius[:,0]*=1.28
  vertex=sum(g.shape[1]for g in center)
  center.append((cen[:,:,None,:]+rim[None,:,:,:]*radius[:,:,None,None]).reshape(len(frames),-1,3))
  for l in range(m-1):
   for h in range(5):
    i=vertex+5*l+h;b=vertex+5*l+(h+1)%5
    edges.append((i,b,b+5,i+5))
  edges.extend([tuple(reversed(range(vertex,vertex+5))),tuple(range(vertex+5*(m-1),vertex+5*m))])
  axes.append([vertex,m,ai,int(node),round(start,4),end,round(length,5)])
  for l in range(1,m):
   reached=np.flatnonzero(growth>=u[l]-.0005)
   if len(reached)==0:continue
   born=float(frames[reached[0]])
   if born>=end-8:continue
   opening=az+(1 if l%2 else -1)*rng.uniform(.62,1.482)
   tip=.48*(l/(m-1))**2
   add_sites(sites,leafpos,cen,l,opening,rng.uniform(-.36,.41)+tip,born-2.2,end+.5,rng.uniform(.781,1.125))
   if l==m-1:
    add_sites(sites,leafpos,cen,l,az+rng.uniform(-.38,.38),rng.uniform(.53,1.18),born-.6,end+.5,rng.uniform(.714,.961))
   # Flower-bearing tips appear only on the older wood that survives the first crown lift.
   if end>262 and born<145 and l>1 and (l==m-1 or l%4==1):
    add_sites(budsites,budpos,cen,l,opening+.46,rng.uniform(.19,.88),172,end-1,rng.uniform(.751,1.091),21)
def branch_object(name,points,faces,bank=ks,collection=young):
 mesh=D.meshes.new(name);mesh.from_pydata(points[0].tolist(),[],faces);mesh.update()
 ob=D.objects.new(name,mesh);collection.objects.link(ob)
 for old,p in zip(bank.key_blocks,points):
  k=ob.shape_key_add(name=old.name,from_mix=False);k.interpolation=old.interpolation;write(k,p)
 keys=ob.data.shape_keys;keys.use_relative=False
 keys.animation_data_create();keys.animation_data.action=bank.animation_data.action.copy()
 md=ob.modifiers.new('Common pressure | bud to branch','LATTICE');md.object=wind
 return ob
def carry(name,code,groups,pts,bank=ks,collection=young):
 o=branch_object(name,np.stack(pts,axis=1),[],bank,collection);m=o.data
 for ix,tag in [(0,'young_spur_index'if collection==young else'fan_axis'),(1,'internode'),(3,'first_frame'),(4,'last_frame'),(5,'size_m'),(6,'microclimate'),(7,'salt'),(8,'organ_index')]:
  flag=ix in [0,1,8];attr=m.attributes.new(tag,'INT' if flag else 'FLOAT','POINT')
  val=np.array([x[ix]for x in groups],'i'if flag else'f')
  if ix==8 and code in ['02','05']:val%=4 if code=='02' else 6
  attr.data.foreach_set('value',val)
 attr=m.attributes.new('natural_roll','FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',np.array([x[2]for x in groups],'f').ravel())
 md=o.modifiers.new('Yoshino | same calendar and leaf bank','NODES');md.node_group=bucket(code)
 return o
ob=branch_object('Short shoots | nursery forks',np.concatenate(center,axis=1),edges)
ob.data.materials.append(D.materials['One-year wood | cinnamon'])
ob.data.polygons.foreach_set('use_smooth',np.ones(len(edges),'?'))
ob['support_table']=json.dumps(axes,separators=(',',':'))
carry('Short shoots | alternate foliage','06',sites,leafpos)
for tag,title in [('02','winter tips'),('03','axillary flowers'),('05','scatter')]:
 carry('Short shoots | '+title,tag,budsites,budpos)
S['short_shoot_axes']=len(axes);S['short_shoot_leaf_sites']=len(sites);S['short_shoot_corymb_sites']=len(budsites)
# Emerging fan leaves on living internodes, before the long-lived terminal umbel bank.
# A copied age curve drives each carrier exactly like its parent. Its points are the
# centroids of the real wood rings in every one of that parent's shape keys.
outer=D.collections.new('12 | First leaves on reaching boughs');S.collection.children.link(outer)
nleaf=0
def late(t):return float(np.interp(t,a0,x0))
for fan in sorted(D.collections['06 | Sweeping lateral fans'].objects,key=lambda o:o.name):
 bank=fan.data.shape_keys;traces=np.asarray([xyz(k.data)for k in bank.key_blocks],'d')
 tab=json.loads(fan['axis_table']);head=tab[0][0];stems=[];anchors=[]
 for ix,start,width,count,parent,slot,birth,span in tab:
  rank=0 if parent<0 else (1 if parent==head else 2)
  stations=range(1,count) if rank==0 else range(2,count) if rank==1 else (3,7)
  for node in stations:
   t=birth+span*node/(count-1)
   # First green is carried by the elongating tip. As the terminal sprays take over,
   # the original shoot loses its own leaves gradually and remains an exposed bough.
   emerges=late(t+1.25)
   retires=late(min(350.,t+rng.uniform(*[(70.,106.),(44.,82.),(24.,45.)][rank])))
   if retires-emerges<3.75: continue
   loc=start+node*width
   points=traces[:,loc:loc+width].mean(axis=1)
   tilt=ix*.814+node*2.4
   many=3 if rank==0 else (2 if rank==1 or node==7 else 1)
   for k in range(many):
    roll=tilt+2*pi*k/many+rng.uniform(-.26,.26)
    elevation=rng.uniform(-.54,.59)+.28*(node/(count-1))**3
    orient=euler(direction(roll,elevation),rng.uniform(-1.,1.))
    stems.append([ix,node,orient,emerges+rng.uniform(-1.15,.14),retires+rng.uniform(-2.1,2.1),rng.uniform(.846,1.26),rng.uniform(-.036,.032),rng.random(),int(rng.integers(22))])
    anchors.append(points)
 o=carry('Pioneer | '+fan.name,'06',stems,anchors,bank,outer)
 o['support_fan']=fan.name
 # Exclude these seasonal helpers entirely before the long shoots emerge and after
 # the last juvenile winter. Actual leaf size and release remain driven by the graph.
 for f,val in [(1,True),(766,True),(767,False),(1317,False),(1318,True)]:
  setf(o,'hide_render',val,f)
 nleaf+=len(stems)
S['pioneer_sites']=nleaf
print('REACHING BOUGHS',nleaf,flush=True)

S['field_members']=sum(any(m.type=='LATTICE'and m.object==wind for m in o.modifiers)for o in S.objects)
print('NEW',len(axes),len(sites),len(budsites),'MEMBERS',S['field_members'],flush=True)
# A broad, young light-seeking crown relaxes upward as the low tier loses light.
# Real growth keys under the field do not change. A last, lighter radial increment
# occurs after the detailed adult winter rather than repeating a motionless copy.
basis=xyz(wind.data.shape_keys.key_blocks[0].data).astype('d')
world=basis*np.array(wind.scale)+np.array(wind.location)
right=V((cos(math.radians(41)),sin(math.radians(41)),0.));up=V((0.,0.,1.));front=right.cross(up)
x,y,z=[world@np.array(v)for v in [right,front,up]]
r=np.hypot(x,y)
def habit(label,delta,fx,fy):
 k=wind.shape_key_add(name=label,from_mix=False)
 shift=np.column_stack(delta)@np.array([right[:],front[:],up[:]])
 write(k,basis+shift/np.array(wind.scale))
 k.value=0.;k.keyframe_insert('value',frame=1)
 fc=next(c for c in curves(wind.data.shape_keys)if label in c.data_path)
 replace(fc,fx,fy)
opening=smooth((r-.19)/.68)*smooth((z-.24)/.95)*(1.-smooth((z-3.91)/1.77))
habit('11 | Juvenile reach',(
 opening*(.197*x+.073*np.sin(z*2.91+x*1.57+y*.38)),
 opening*(.112*y+.069*np.cos(z*2.22+y*2.45)),
 opening*(.088*np.sin(x*2.65-z*2.05)-.072*r+.06)),
 X,np.interp(A,[1,49,94,110,127,149,199,217,239,257,301,321],[0,.314,.314,.83,1.,1.,1.,.94,.562,.48,.186,0]))
sc=smooth((z-.16)/1.2)
habit('12 | After the adult winter',(
 sc*(.014*x+.016*smooth(r/1.84)*x),
 sc*(.017*y+.009*smooth(r/1.97)*y),
 smooth((z-3.1)/4.2)*(.072+.022*np.sin(2.47*x)+.012*np.cos(2.14*y))),
 [1,1568,1625,1642,1653,1663,1685,1702],[0,0,0,.061,.217,.53,.84,1.])
# Late Light's three close lenses now follow the final increment as well.
if not profile:
 branch=D.objects['Fan | clustered flowers'];mod=branch.modifiers[-1]
 mod.show_viewport=False
 lenses=[o for o in D.objects if 'focus_station' in o]
 S.frame_set(1382);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 vv=branch.evaluated_get(g).data.vertices
 offsets={o.name:o.location.copy()-vv[o['focus_station']].co for o in lenses}
 for f in sorted({round(p.co.x)for o in lenses for fc in curves(o)for p in fc.keyframe_points if p.co.x>=1625}):
  S.frame_set(f);g=bpy.context.evaluated_depsgraph_get();vv=branch.evaluated_get(g).data.vertices
  for o in lenses:setf(o,'location',vv[o['focus_station']].co.copy()+offsets[o.name],f)
 mod.show_viewport=True
# An additional ground-anchored observer. The old full-size camera is untouched, and
# the old following lens still works for the smallest shoots and near-lens growth.
wide=D.objects['Yoshino | whole specimen'];follow=D.objects['Yoshino | growing leader']
lens=wide.data.copy();cam=D.objects.new('Yoshino | at the garden wall',lens);D.collections['81 | Studio daylight and cameras'].objects.link(cam)
cam.rotation_euler=wide.rotation_euler.copy()
vertical=wide.rotation_euler.to_matrix()@V((0,1,0));horizontal=wide.rotation_euler.to_matrix()@V((1,0,0))
scale=next(c for c in curves(follow.data)if c.data_path=='ortho_scale')
stop=wide.data.ortho_scale
for f in sorted(set(list(range(1,1328,3))+[int(a)for a in X]+[1327,1702])):
 power=np.clip(scale.evaluate(f)/stop,.06,1.)
 span=stop*power**.674
 # Keep the origin where it was in the late tree; maintain a little extra lateral
 # air on the side of the juvenile lean.
 cam.location=wide.location-vertical*((stop-span)*.434)+horizontal*((stop-span)*.024)
 lens.ortho_scale=span
 cam.keyframe_insert('location',frame=f);lens.keyframe_insert('ortho_scale',frame=f)
for c in curves(cam)+curves(lens):
 for k in c.keyframe_points:k.interpolation='LINEAR'
for marker in list(S.timeline_markers):S.timeline_markers.remove(marker)
for n,f in enumerate(starts):
 if n<13:
  if f>=0:S.timeline_markers.new('Season %02d • bud break'%(n+1),frame=f+14)
  S.timeline_markers.new('Season %02d • leaf crown'%(n+1),frame=f+60)
for f,tag in [(1,'Two side shoots'),(49,'First autumn'),(93,'First winter cut'),(306,'Upper forks'),(463,'Before first lift'),(510,'First flowers'),(750,'Framing the crown'),(907,'Last nursery shoots'),(962,'Crown released'),(1294,'Established structure'),(1327,'Dormancy'),(1362,'Opening cups'),(1382,'Full bloom'),(1403,'Petal fall'),(1456,'Dark summer cherries'),(1522,'Golden leaf fall'),(1567,'Winter outline'),(1623,'Return of flower'),(1702,'One more increment')]:
 S.timeline_markers.new(tag,frame=f)
S['calendar_note']='Ages are authored developmental passes. The first is already in leaf. The garden-wall camera follows slowly; full and near shots are available.'
S['previous_growth_samples']=S['growth_samples']
S['growth_samples']=json.dumps({str(int(round(show(int(t))))):v for t,v in json.loads(S['previous_growth_samples']).items()})
doc=D.texts['READ ME • Yoshino'];old=doc.as_string();doc.clear()
doc.write('''THE ORCHARD YEARS / Yoshino
Frames 1–1702. One established Late Light tree, not a set of size variants.
Scrub through 22, 127, 232, 337, 442, 547, 652, 757, 862, 967, 1072, 1177, 1282,
then 1382 bloom / 1403 drift / 1456 fruit / 1522 fall / 1567 rest / 1623 bloom / 1702.
Camera at the garden wall allows the tree to grow into the frame. Whole specimen
is a constant lens. Growing leader is the old tight follow. Portrait is a separate Blender study.
Age in the old Late Light clocks is stored in annual_clock; seasonal knots are in annual_windows.
Collection 11 carries the developing side shoots. Collection 12 carries temporary leaf sites
on growing lateral shoots before the terminal foliage takes over. Keys 11–12 in the wind lattice are age postures.
The former support graph, flower library, nursery, close optics and old bark are retained.
The source-age labels below describe prior versions; use the new timeline markers for this edition.

'''+old)
if not profile:S.camera=cam
S.render.filepath='//Render/Yoshino-Orchard-Years-';S.frame_set(1382);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
print('SAVE',dest.name,flush=True)
