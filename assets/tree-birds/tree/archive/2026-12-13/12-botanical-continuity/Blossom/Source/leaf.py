"""Yoshino | A single leaf
A continuation of the Two Summers scene. Original blade source cages are kept in H.
blender -b PARENT.blend --disable-autoexec -t 1 --python-exit-code 7 -P leaf.py -- NEW.blend
"""
from pathlib import Path
from math import sin,cos,pi,atan2
from mathutils import Matrix,Quaternion,Vector as V
import bpy,numpy as np,sys,json,hashlib,math
D=bpy.data;S=bpy.context.scene
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
sha=hashlib.sha256(src.read_bytes()).hexdigest()
profile=S.camera.name.startswith('Profile')
assert src!=dst and dst.suffix=='.blend'
assert sha==('f23e2be21d2ac50748223197386ae820927fe203a706d411b0f68606fc33ee29' if profile else 'e8f62506ef38f1ce15a8a6918743f32a694e6c219635845ed6dafa6c1b703010')
assert S['field_members']==1557 and S['retained_long_shoots']==282
S['main_base']='f1bfa2980d957c1f5ef6322f0b489488c4522b92';S['previous_hash']=sha
S.name='A Single Leaf / '+('Portrait' if profile else 'Yoshino')
S['revision']='A Single Leaf | Yoshino, from first light to leaf litter'
years=json.loads(S['annual_windows'])
cages=D.collections.new('H | Source blades from Two Summers')
D.collections['90 | Editable organ library • unhide to edit'].children.link(cages)
cages.hide_render=True;cages.hide_viewport=True
def xyz(seq):
 v=np.empty(len(seq)*3,'f');seq.foreach_get("co",v);return v.reshape(-1,3).astype('d')
def write(k,coords):k.data.foreach_set('co',np.ascontiguousarray(coords,'f').ravel())
def vec_attr(m,name,values):
 a=m.attributes.new(name,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.ascontiguousarray(values,'f').ravel())
def unit(v):return v/np.maximum(1.e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def clock(o,prop,vals):
 for f,x in vals:setattr(o,prop,x);o.keyframe_insert(prop,frame=f)
def timed(o,prop,series):
 for first,span in years:clock(o,prop,[(first+t*span,x)for t,x in series])
def cubic(x,t):
 p=np.concatenate([2*x[:1]-x[1:2],x,2*x[-1:]-x[-2:-1]])
 i=np.clip(t*(len(x)-1),0,len(x)-1);j=np.minimum(i.astype(int),len(x)-2)
 z=(i-j).reshape((-1,)+(1,)*(x.ndim-1));a,b,c,d=[p[j+k]for k in range(4)]
 return b+.5*z*((c-a)+z*(2*a-5*b+4*c-d+z*(3*(b-c)+d-a)))
def ease(t):
 a=np.clip(t,0.,1.);return a*a*(3.-2.*a)

# Use the same 22 extracted shapes, including each of their four hand-keyed poses.
# D stays linked to every existing leaf point. H holds the untouched, editable originals.
limbs=D.collections['D | Serrate blades with petiole'].objects
nectar=D.materials.new('Leaf | gold-green petiolar glands');nectar.use_nodes=True
gn=nectar.node_tree.nodes['Principled BSDF'];gn.inputs[0].default_value=(.199,.249,.025,1.);gn.inputs['Roughness'].default_value=.284
glandtop=D.materials.new('Leaf | amber edge to each gland');glandtop.use_nodes=True
gn=glandtop.node_tree.nodes['Principled BSDF'];gn.inputs[0].default_value=(.275,.083,.013,1.);gn.inputs['Roughness'].default_value=.37
for j,o in enumerate(list(limbs)):
 orig=o.data;keys=orig.shape_keys;assert len(orig.vertices)==148 and len(keys.key_blocks)==4
 source=D.objects.new('Cage | '+o.name,orig);cages.objects.link(source);source.hide_render=True
 R=np.random.default_rng(4702+j)
 # Recover the longitudinal shape of the original blade. Smooth between its stations
 # before adding a primary tooth, a smaller tooth and a sinus at each interval.
 nt=15+j%5;L=6*nt;W=9;M=W//2
 t=np.linspace(0,1,L+1)[1:-1];u=np.array([0.,.138,.263,.405,.5,.595,.737,.862,1.])
 a=(u-.5)*2
 blade=1+len(t)*W;start=blade+1
 cells=[];material=[]
 def face(f,s=0):cells.append(tuple(map(int,f)));material.append(s)
 for i in range(W-1):
  face([0,1+i,2+i]);face([blade,blade-W+i+1,blade-W+i])
 for k in range(1,len(t)):
  for i in range(W-1):
   b=1+(k-1)*W+i;face((b,b+W,b+W+1,b+1))
 for f in orig.polygons:
  if f.material_index in (1,2):
   assert all(57<=p<=95 for p in f.vertices)
   face([start+p-57 for p in f.vertices],f.material_index)
 # Two petiolar nectaries, seated on the distal petiole. Their caps are inset slightly.
 for side in range(2):
  p=start+39+side*36
  for k in range(3):
   for c in range(9):
    e=p+9*k+c;h=p+9*k+(c+1)%9;face([e,h,h+9,e+9],3 if k<2 else 4)
  face(list(range(p,p+9))[::-1],3);face(list(range(p+27,p+36)),3)
 # A gland cap must close only its own nine-sided ring, never span the blade.
 assert all(3<=len(c)<=9 for c in cells)
 assert all(min(c)>=start+39 and max(c)<start+111 and (min(c)-start-39)//36==(max(c)-start-39)//36 for c,mat in zip(cells,material)if mat>=3)
 T=np.repeat(t[:,None],W,axis=1); A=np.broadcast_to(a,T.shape)
 margin=np.maximum(np.abs(A)-.73,0)/.27
 m=np.sin(pi*T)**.815
 rib=2*pi*(T*(7.42+.35*cos(j*2.071))-.945*np.abs(A)-.262*A*A+.049*A+.05*np.sin(T*12+j))
 wave=.000277*np.cos(rib)*m*np.abs(A)**.665
 wave+=.000704*(np.sin(41*T+1.22*j+2.2*A)+.37*np.sin(57*T+j-5*A))*np.abs(A)**3*m
 # Preserve the reach of the old living margin between small irregularities.
 offset=np.zeros(T.shape)
 for h in [0,W-1]:
  val=np.tile(np.array([-.26,.06,.57,-.22,.27,1.]),nt)[1:]
  offset[:,h]=val*np.repeat(R.uniform(.00084,.00146,nt),6)[1:]*np.sin(pi*t)**.46
  T[:,h]+=np.tile(np.array([.0,.19,.49,.035,.243,.687]),nt)[1:]/L*np.sin(pi*t)**.31
 chart=np.zeros((start+39+72,3),'f');chart[blade]=(.5,1,0);chart[0]=(.5,0,0)
 chart[1:blade]=np.stack([.5+.5*A,T,np.full(T.shape,(j+.5)/22)],2).reshape(-1,3)
 def blade_pose(verts):
  # Stations 55/56 are the petiole and apex. Keep every original midrib station.
  cage=verts[:55].reshape(11,5,3).copy()
  for i in range(1,11,2):
   for h in (0,4):
    cage[i,h]=cage[i,2]+(cage[i,h]-cage[i,2])*.956
  poles=np.stack([np.repeat(verts[i:i+1],5,axis=0)for i in (55,56)])
  cage=np.concatenate([poles[:1],cage,poles[1:]],0)
  chart0=cubic(cage.transpose(1,0,2),u)
  q=np.stack([cubic(z,T[:,i])for i,z in enumerate(chart0)],axis=1)
  e=unit(q-q[:,M:M+1]);bend=unit(np.cross(np.gradient(q,axis=0),np.gradient(q,axis=1)))
  # Soft pleats cross each side of the midrib. The base never leaves the stalk.
  q+=wave[:,:,None]*bend+offset[:,:,None]*e
  levels=[verts[55:56],q.reshape(-1,3),verts[56:57],verts[57:96]]
  pp=verts[57:72].reshape(3,5,3).mean(1)
  for si,side in enumerate([-1,1]):
   center=pp[1]+(.825+.099*si+.017*cos(j))*(pp[2]-pp[1])
   axis=unit(pp[2]-pp[1]);out=unit(side*(verts[4]-verts[0]))
   tilt=unit(.47*axis+.73*out+np.array([0.,1.,0.]))
   ex=unit(np.cross(axis,tilt));ez=unit(np.cross(tilt,ex))
   # Positive and negative sides both stand just outside the stalk.
   s0=.00071+.000118*cos(2.4*j+si)
   c0=center+out*.000455
   theta=np.arange(9)*2*pi/9
   bowl=np.cos(theta)[:,None]*ex+1.08*np.sin(theta)[:,None]*ez
   for h,r in [(-.56,.54),(.14,1.),(.805,.72),(.82,.405)]:
    levels.append(c0+(tilt*h+bowl*r)*s0)
  return np.concatenate(levels)
 poses=[blade_pose(xyz(k.data))for k in keys.key_blocks]
 disk=D.meshes.new(o.name+' | paired teeth');disk.from_pydata(poses[0].tolist(),[],cells);disk.update()
 disk.polygons.foreach_set('use_smooth',np.ones(len(cells),'?'))
 for v in [*list(orig.materials)[:3],nectar,glandtop]:disk.materials.append(v)
 disk.polygons.foreach_set('material_index',np.asarray(material,'i'))
 vec_attr(disk,'Blade and petal chart',chart)
 o.data=disk
 for srcpose,v in zip(keys.key_blocks,poses):
  k=o.shape_key_add(name=srcpose.name,from_mix=False);write(k,v);k.slider_min=srcpose.slider_min;k.slider_max=srcpose.slider_max
 disk.shape_keys.animation_data_create().action=keys.animation_data.action.copy()
 k=o.shape_key_add(name='Edges roll as moisture is lost',from_mix=False)
 dry=poses[0].copy();basis=poses[0][1:blade].reshape(-1,W,3)
 w=unit(np.cross(np.gradient(basis,axis=0),np.gradient(basis,axis=1)))
 z=basis[:,M:M+1];dist=np.linalg.norm(basis-z,axis=2)
 delta=dist*(.248+.139*np.sin(T*12+j)+.119*np.sin(T*37-3*A))*np.abs(A)**1.55
 lift=(.62 if j%4==0 else -.94)*delta[:,:,None]*w
 dry[1:blade]=(basis+lift-.154*(basis-z)*np.abs(A[:,:,None])**3*m[:,:,None]).reshape(-1,3)
 write(k,dry)
 bias=.021*sin(j*2.266)
 timed(k,'value',[(0.,0.),(.598+bias,0.),(.685+bias,.036),(.79+bias,.571),(.884+bias,.946),(.95,.93),(1.,0.)])
 o['tooth_pairs_each_side']=nt;o['source_cage']=source.name;o['blade_tip']=blade;o['petiole_first']=start
 print('CUTICLE',j,len(disk.vertices),len(disk.polygons),nt,flush=True)

# Vein layout and ageing are expressed in each living surface's own chart,
# so the same patches follow it when it turns, rolls and falls.
def node(kind,label,x,y):
 z=N.new(kind);z.label=label;z.location=(x,y);return z
def plug(v,p):
 if hasattr(v,'node'):link(v,p)
 else:p.default_value=v
def mathop(name,a,b,label,x,y):
 m=node('ShaderNodeMath',label,x,y);m.operation=name
 plug(a,m.inputs[0]);plug(b,m.inputs[1]);return m.outputs[0]
def mix(a,b,w,label,x,y,mode='MIX'):
 m=node('ShaderNodeMixRGB',label,x,y);m.blend_type=mode
 for i,v in enumerate([w,a,b]):plug(v,m.inputs[i])
 return m.outputs[0]
def scale(a,lo,hi,x0,x1,label,x,y):
 m=node('ShaderNodeMapRange',label,x,y);m.clamp=True;m.interpolation_type='SMOOTHSTEP'
 for i,v in enumerate([a,lo,hi,x0,x1]):plug(v,m.inputs[i])
 return m.outputs[0]
def add(a,b,label,x,y):return mathop('ADD',a,b,label,x,y)
def mul(a,b,label,x,y):return mathop('MULTIPLY',a,b,label,x,y)
def sub(a,b,label,x,y):return mathop('SUBTRACT',a,b,label,x,y)
for i in range(10):
 mat=D.materials['Yoshino | leaf flush %02d'%i]
 nt=mat.node_tree;N=nt.nodes;link=nt.links.new
 v=N['Separate XYZ'].outputs['Y'];edge=mul(N['Math.001'].outputs[0],2.,'From midrib to margin',-1760,3650)
 curved=mul(edge,edge,'Curving toward a tooth',-1550,3550)
 pitch=add(mul(edge,.122,'Secondary veins',-1330,3690),mul(curved,.035,'Outward curve',-1330,3470),'Fan',-1100,3600)
 jitter=mul(N['Math'].outputs[0],.038,'Unpaired nodes',-1100,3330)
 plug(add(pitch,jitter,'Offset each side',-860,3530),N['Math.003'].inputs[1])
 N['Math.004'].inputs[1].default_value=47.8+2.33*cos(i*1.37)
 N['Math.005'].inputs[1].default_value=.877
 N['Math.009'].inputs[1].default_value=58.
 width=scale(edge,.053,1.,.503,.117,'Branching veins taper',-860,3200)
 link(width,N['Math.010'].inputs[1])
 N['Noise Texture'].inputs['Scale'].default_value=94.
 N['Math.011'].inputs[1].default_value=.229
 N['Bump'].inputs['Distance'].default_value=.000293
 N['Bump'].inputs['Strength'].default_value=.42
 N['Voronoi Texture'].inputs['Scale'].default_value=31.7+2.4*cos(i)
 N['Map Range'].inputs[3].default_value=.066
 vtx=N['Attribute'].outputs['Vector']
 grain=node('ShaderNodeTexNoise','Discrete speckle across cells',-1720,3050)
 link(vtx,grain.inputs['Vector']);grain.inputs['Scale'].default_value=13.+1.52*sin(i);grain.inputs['Detail'].default_value=4.34
 b=grain.outputs['Fac']
 cl=N['Noise Texture.001'].outputs[0]
 seed=node('ShaderNodeObjectInfo','Variations in exposure',-1710,2560).outputs['Random']
 diff=scale(seed,.04,.96,-.099,.062,'Individual blade timing',-1500,2560)
 variable=add(mul(cl,.733,'Living colour',-1440,2230),mul(b,.343,'Irregular surface',-1440,2070),'Dappling',-1240,2170)
 total=add(variable,add(mul(edge,.303,'Rim before centre',-1430,1870),diff,'Microclimate',-1230,1890),'Gradual pigments',-1040,2090)
 green=sub(total,mul(N['Math.009'].outputs[0],.133,'Stay green near veins',-1060,1710),'Patches',-820,1920)
 t=node('ShaderNodeValue','Growing season | loss of green',-1410,1460).outputs[0]
 shift=.0223*cos(1.39*i)
 timed(t,'default_value',[(0.,0.),(.602+shift,0.),(.681+shift,.378),(.753+shift,.733),(.843+shift,1.008),(.958,1.08),(1.,0.)])
 stain=add(green,t,'Loss of green advances',-610,1850)
 pigment=scale(stain,1.276,1.699,0.,.738,'Warm flecks spread',-390,1720)
 old=scale(stain,1.677,2.061,0.,.828,'Dry, brittle margin',-390,1360)
 wax=scale(b,.27,.69,.444,.619,'Waxy sheen varies',-160,1050)
 plug(add(wax,mul(old,.212,'Coarse dry cells',40,970),'Mature cuticle',280,1150),N['Principled BSDF'].inputs['Roughness'])
 underside=node('ShaderNodeNewGeometry','Upturned leaf',-410,980).outputs['Backfacing']
 light=mul(underside,.176,'Paler lower face',-110,771)
 rho=scale(cl,.243,.762,.054,.282,'Variation in the green blade',-150,530)
 warm=[(.76,.262,.028,1.),(.644,.134,.019,1.),(.864,.376,.028,1.),(.688,.247,.034,1.)][i%4]
 for band,shader in enumerate((N['Principled BSDF'],N['Translucent BSDF'])):
  prev=shader.inputs[0].links[0].from_socket;y=2030-534*band
  # Mix with the existing age palette, never a single procedural paint colour.
  x=mix(prev,(.45,.695,.212,1),rho,'Mottled chlorophyll',80,y,'MULTIPLY')
  x=mix(x,warm,pigment,'Carotenoids',286,y)
  x=mix(x,(.174,.054,.013,1.),old,'Dry margins',485,y)
  x=mix(x,(1.87,1.95,1.36,1),light,'Soft lower face',698,y,'MULTIPLY')
  plug(x,shader.inputs[0])
  shader.location=(1000,y)
 N['Mix Shader'].location=(1310,1760);N['Material Output'].location=(1590,1760)

# A fallen blade rests on its broad side. Older transforms left it on edge,
# and moved its footing with its source branch even after it had reached the grass.
# Freeze spring sites only as a reference. No live position is pinned before flight.
def source_groups(ob):
 return [m for m in ob.modifiers if m.type=='NODES' and any(n.label=='Settle lamina' for n in m.node_group.nodes)]
groups=[ob for ob in D.objects if ob.type=='MESH' and source_groups(ob)]
S.frame_set(1508);fixed=[]
for ob in groups:
 if ob.name not in ['04 • Leaf fans','Fan | alternate blades','Renewal | petioles and blades']:continue
 assert ob.matrix_world.is_identity
 mod=source_groups(ob)[0];mod.show_viewport=False
 bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 q=xyz(ob.evaluated_get(g).data.vertices)
 assert len(q)==len(ob.data.vertices)
 vec_attr(ob.data,'autumn_socket',q);mod.show_viewport=True
 fixed.append(mod.node_group)
print('LITTER GROUPS',len(groups),len(set(fixed)),flush=True)
assert len(set(fixed))==2
for ng in set(source_groups(o)[0].node_group for o in groups):
 N=ng.nodes;link=ng.links.new
 settle=N['Combine XYZ.003'];x,y=settle.location;hh=N['Named Attribute.003'].outputs['Attribute']
 assert N['Named Attribute.003'].inputs[0].default_value=='salt'
 settle.inputs['X'].default_value=pi*.5
 phi=mul(hh,71.83,'Rest on one of the two sides',x-1290,y-703)
 sign=mathop('GREATER_THAN',mathop('SINE',phi,0.,'Which side turned',x-1100,y-730),.254,'Face down',x-910,y-687)
 plug(sub(pi*.5,mul(sign,pi,'Turned over',x-709,y-765),'Rest across the grass',x-495,y-745),settle.inputs['X'])
 tilt=mathop('SINE',mul(hh,112.46,'Supporting grass',x-1035,y-987),0.,'Litter unevenness',x-850,y-987)
 plug(mul(tilt,.113,'Rest across blades',x-486,y-1023),settle.inputs['Y'])
 N['Math.033'].inputs[0].default_value=.0235;N['Math.032'].inputs[1].default_value=.023
 N['Map Range.009'].inputs[1].default_value=.736
 if ng not in fixed:continue
 # Use a frozen per-site position, not a frozen canopy. A leaf is free to drift
 # in x/y through the whole fall. Only the source term of that drift is stabilized.
 aim=N['Set Position'];x,y=aim.location
 pin=node('GeometryNodeInputNamedAttribute','Reference through the adult autumn',x-2380,y-3020)
 pin.data_type='FLOAT_VECTOR';pin.inputs['Name'].default_value='autumn_socket'
 release=N['Map Range.004'].outputs[0]
 easing=scale(release,.079,.965,0.,1.,'Carry the release forward',x-2170,y-2730)
 adult=scale(N['Scene Time'].outputs['Frame'],1326.,1327.,0.,1.,'Adult seasons',x-2170,y-2980)
 t=mul(easing,adult,'Do not drag fallen leaves',x-1930,y-2720)
 original=N['Position'].outputs['Position']
 blend=node('ShaderNodeMix','Leave the moving branch behind',x-1590,y-2780);blend.data_type='VECTOR'
 plug(t,blend.inputs[0]);plug(original,blend.inputs[4]);plug(pin.outputs['Attribute'],blend.inputs[5])
 q=blend.outputs[1]
 plug(q,aim.inputs['Position']);plug(q,N['Vector Math.003'].inputs[0]);plug(q,N['Separate XYZ'].inputs[0])
 ng['ground_reference']='Site positions at 1508 blend into flight; use the living branch until release. No late sliding in x/y.'
S['leaf_fall_revision']='Settled blades rest across the grass. The three active adult banks no longer skate with the crown.'
S['leaf_supports']=json.dumps([o.name for o in groups])

# Optics belong to the actual crown. Follow two rings on the first extension,
# not a duplicated or isolated leaf. The branch is allowed to move out after shed.
S.frame_set(1456);bpy.context.view_layer.update()
if not profile:
 crew=D.collections['81 | Studio daylight and cameras']
 axis=D.objects['Renewal | wood retained over winter']
 leaves=D.objects['Renewal | petioles and blades']
 def sample(*wanted):
  hits={}
  for t in bpy.context.evaluated_depsgraph_get().object_instances:
   if t.is_instance and t.parent and t.parent.name==leaves.name and t.persistent_id[0] in wanted:
    hits[t.persistent_id[0]]=t.object.name,np.array(t.matrix_world)
  assert set(hits)==set(wanted)
  return hits
 summer=sample(2,6)
 def camera(name,direction,lens=103.,f=36.):
  c=D.cameras.new(name);k=D.objects.new(name,c);crew.objects.link(k)
  c.lens=lens;c.clip_start=.012;c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.aperture_blades=9
  k.rotation_euler=V(-direction).to_track_quat('-Z','Y').to_euler()
  return c,k
 for site,title,dist,openby in [(6,'Yoshino | last leaf on the shoot',.359,1446),(2,'Yoshino | third leaf from the fork',.337,1423)]:
  tag,m=summer[site]; assert tag==('Blade 16 | source leaf'if site==6 else'Blade 10 | source leaf')
  aim=unit(m[:3,1]);z=unit(m[:3,2]);view=unit(aim+np.array([.04,-.068,-.039]))
  c,k=camera(title,view,136. if site==6 else 147.,46.)
  ids=list(range(6*(site+1),6*(site+2)))
  bind=axis.vertex_groups.new(name='Leaf study | ring %d'%(site+1));bind.add(ids,1.,'REPLACE')
  con=k.constraints.new('COPY_LOCATION');con.target=axis;con.subtarget=bind.name;con.use_offset=True
  k['site']=site;k['surface']=tag;k['on_shoot']=axis.name;k['support_vertices']=json.dumps(ids)
  for f,t,r in [(1304,.0,.9),(openby-19,.0,.85),(openby-12,.52,.928),(openby,.958,1.),(1502,1.,1.),(1518,1.,1.063),(1529,1.,1.317),(1544,.1,1.743)]:
   vec=view*dist*r+(.041*z-.0072*aim)*t
   clock(k,'location',[(f,vec)]);clock(c.dof,'focus_distance',[(f,dist*r-t*(.0042 if site==6 else .0057))])
  for obj in [k,c]:
   for curve in obj.animation_data.action.fcurves:
    for p in curve.keyframe_points:p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
 S.frame_set(1542);bpy.context.view_layer.update()
 tag,m=sample(2)[2];assert tag=='Blade 10 | source leaf' and m[2,3]<.09,(tag,m[:,3])
 pos=m[:3,3]+m[:3,2]*.045
 for title,distance,vec in [('Yoshino | settling on grass',.718,[.57,-.422,.92]),('Yoshino | under the autumn crown',2.67,[.624,-.668,.481])]:
  angle=unit(np.array(vec))
  c,k=camera(title,angle,86.,26.)
  k.location=V(pos+angle*distance);c.dof.focus_distance=distance
  k['site']=2;k['surface']=tag;k['focus_at']=1542
  print('LANDED PIN',tag,pos.round(5).tolist(),flush=True)
for f,t in [(1407,'Petioles at lower nodes'),(1429,'Last blade begins'),(1446,'Expanded teeth and veins'),(1498,'Green remains along veins'),(1518,'Curling lamina'),(1538,'Leaf fall in the grass'),(1545,'Final leaves come to rest')]:
 S.timeline_markers.new(t,frame=f)
g=D.texts['READ ME • Yoshino'];previous=g.as_string();g.clear()
g.write('''A SINGLE LEAF  /  YOSHINO
The same growing tree. Pause at 1456 to examine the outer leaves.
From 1403–1530 choose Yoshino | third leaf from the fork in 4:3. The lens stays
at that node while the blade opens, takes colour and falls. Last leaf on the
shoot follows the seventh node on the same branch. At 1542 try
Yoshino | settling on grass. The leaf now lies on its broad side.
D contains all 22 working blades. H preserves their original Two Summers cages.
The embedded portrait has the same tree and all leaf changes. The older guide follows.
\n'''+previous)
S.render.filepath='//Render/Yoshino-A-Single-Leaf-'
S.frame_set(1456);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True)
print('SAVED',dst.name,flush=True)
