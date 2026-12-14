"""After the Leaf / Yoshino. Attach the leaf-fall record to the actual preceding shoot.
blender -b INPUT.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/after.py -- OUTPUT.blend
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
assert sha==('fac366dc513a6107dc2ae4401372286978d8ea3e1d77514dd245d93524af61e3' if portrait else '572c12b00d0a7be4b3b674aa2de702605cdf340ed20ce19ea16f342f6e535815')
assert S['collar_sites']==12 and S['throat_revision']
S['winter_base']=S['main_base'];S['main_base']='7d86b5246d840a8dcbb67797738ef160a0c6ca60';S['previous_hash']=sha
S['revision']='After the Leaf | when the petiole leaves the branch'; S.name='After the Leaf / '+('Portrait' if portrait else 'Yoshino')
wood=D.objects['Renewal | wood retained over winter']
rows=json.loads(wood['ring_table'])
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


assert S['winter_base']=='1478f3051fab09f2ac8391cddd7599f10ede77ed' and S['twig_update']
assert not D.libraries and not out.is_relative_to(old.parent) and not out.exists()
limbs=D.collections['D | Serrate blades with petiole'].objects
carrier=D.objects['Renewal | petioles and blades']
assert len(limbs)==22 and len(carrier.data.vertices)==6347

# A smooth vascular stalk around its original three stations.
# Keep all 15 authored station vertices exactly. The first five are
# still at the branch end, the final five are still beside the glands.
u=np.array([0.,.028,.048,.068,.089,.112,.133,.15,.174,.21,.255,.32,.40,.50,.62,.72,.81,.88,.932,.968,1.])
R=len(u);C=15
def polar(t):
 return np.array([np.ones_like(t),np.cos(t),np.sin(t),np.cos(2*t),np.sin(2*t)]).T
angle=np.arange(C)*2*pi/C
interpolate=polar(angle)@np.linalg.inv(polar(angle[::3]))
loft=np.stack([(1.-u)*(1.-2.*u),4.*u*(1.-u),u*(2.*u-1.)],axis=-1)
def sections(q,start,j):
 stations=q[start:start+15].reshape(3,5,3)
 centers=stations.mean(axis=1);distance=np.linalg.norm(np.diff(centers,axis=0),axis=1).sum()
 assert distance>.0001
 base=loft@centers
 radial=np.einsum('ra,ck,akv->rcv',loft,interpolate,stations-centers[:,None,:])
 # The open side of the blade is local Y. Use its projected component
 # to round over two lips rather than drawing a stripe down the stalk.
 axis=unit(np.gradient(base,axis=0))
 top=unit(np.array([0.,1.,0.])-axis[:,1,None]*axis)
 cross=unit(np.cross(axis,top))
 a=(unit(radial)*top[:,None]).sum(axis=2)
 b=(unit(radial)*cross[:,None]).sum(axis=2)
 h=u[:,None]
 groove=np.exp(-np.square(b/.4))*np.clip(a,0.,1.)
 rib=np.cos(angle*5+.45*np.sin(h*pi*1.72+j))
 # Form a swollen proximal foot, a narrowing just above it and
 # a shallow channel facing the base of the lamina. Preserve all
 # original sections regardless of the active set of keys.
 collar=.289*np.exp(-np.square((h-.079)/.069))-.137*np.exp(-np.square((h-.154)/.027))
 ribs=np.sin(2*pi*h)**2*(.08*np.square(b)-.136*groove+.029*rib)
 offset=radial*(collar+ribs)[:,:,None]
 for k in [0,R//2,R-1]:offset[k]=0.
 result=base[:,None]+radial+offset
 result[::R//2,::3]=stations
 return result
def zipper(start,num):
 index=np.full((R,C),-1,dtype='i')
 index[::R//2,::3]=start+np.arange(15).reshape(3,5)
 keep=(index<0)
 index[keep]=np.arange(num,num+keep.sum())
 return index,keep

# Opacity, angle and organ size still come from the inherited carriers.
# The fork to blade colour follows the original repeating orchard clock.
petiole,p=mat('Cherry | sap and cork',(.138,.156,.044),.55)
year=mk('ShaderNodeValue','Maturing petiole').outputs[0]
for first,span in json.loads(S['annual_windows']):
 for time,value in [(0.,0.),(.27,.04),(.367,.302),(.554,.42),(.65,.512),(.724,.706),(.823,.95),(.932,1.),(1.,1.)]:
  year.default_value=value
  year.keyframe_insert(data_path='default_value',frame=first+time*span)
for fc in nodes.animation_data.action.fcurves:ease(fc)
v=attr('petiole_fibres',True);x,y,h=components(v)
fine=noise(scale3(v,(.84,.87,.48)),11.4,3.2)
swirl=noise(scale3(v,(1.07,.74,.34)),2.3,2.9)
layer=add(mul(fine,.37),mul(swirl,.63))
vein=ramp(layer,[(.207,.0),(.443,.113),(.59,.67),(.776,.92)],'Vascular strands')
side=add(mul(.48,sub(1.,y)),mul(sub(layer,.533),.59))
age=add(year,mul(sub(swirl,.485),.217))
blush=ramp(add(mul(side,.67),mul(swirl,.426)),[(.11,.0),(.518,.166),(.762,.842),(.989,.972)],'Sunned side')
green=mix(vein,(.066,.086,.011,1.),(.274,.376,.051,1.))
green=mix(blush,green,mix(swirl,(.082,.017,.008,1.),(.321,.078,.037,1.)))
yellow=mix(vein,(.157,.042,.012,1.),(.707,.29,.029,1.))
red=mix(swirl,(.124,.027,.011,1.),(.296,.094,.038,1.))
toned=mix(ramp(age,[(.16,.70),(.305,.042),(.584,.0)],'Spring'),green,red)
toned=mix(ramp(age,[(.536,0.),(.711,.45),(.836,.919)],'Amber before separation'),toned,yellow)
toned=mix(ramp(age,[(.838,0.),(.955,.357),(1.,.65)],'Dry cells'),toned,red)
edge=abs_(sub(h,add(.148,mul(.011,sub(swirl,.5)))))
line=ramp(edge,[(.001,.945),(.008,.78),(.024,0.)],'Separation line')
heal=mul(line,ramp(age,[(.38,.09),(.71,.27),(.937,.818)],'Cork line thickens'))
toned=mix(heal,toned,(.055,.009,.004,1.))
heels=ramp(h,[(.0,.77),(.041,.58),(.158,.0)],'Pale base')
toned=mix(mul(year,heels),toned,(.693,.365,.097,1.))
p.inputs['Specular IOR Level'].default_value=.234
finish(p,toned,sub(add(mul(.36,vein),mul(.61,fine)),mul(.67,heal)),63)

# The vascular stalk becomes a rounded midrib at the blade heel, not a
# second strip of detached leaf material. Keep the three original
# underside/shoulder landmarks on each of its eight sections.
def aged_surface(name,chart,pale,base,ripe,rose,dry,rough,relief):
 m,p=mat(name,base,rough)
 season=mk('ShaderNodeValue','Maturing tissue').outputs[0]
 for begin,span in json.loads(S['annual_windows']):
  for when,fraction in [(0.,0.),(.29,.1),(.468,.44),(.656,.59),(.782,.94),(.943,1.),(1.,1.)]:
   season.default_value=fraction
   season.keyframe_insert(data_path='default_value',frame=begin+span*when)
 for fc in nodes.animation_data.action.fcurves:ease(fc)
 v=attr(chart,True);x,y,z=components(v)
 pore=noise(scale3(v,(1.,1.,3.7)),6.1,3.4)
 stain=noise(scale3(v,(.78,.78,1.86)),1.21,3.)
 tint=add(season,mul(sub(stain,.5),.247))
 b=mix(stain,(*base,1.),(*pale,1.))
 b=mix(ramp(tint,[(.12,.82),(.397,.0)],'Young colour'),b,(*rose,1.))
 b=mix(ramp(tint,[(.5,.03),(.825,.84)],'Late season'),b,(*ripe,1.))
 b=mix(ramp(tint,[(.773,.0),(.99,.561)],'After leaf fall'),b,(*dry,1.))
 p.inputs['Specular IOR Level'].default_value=.27
 if 'nectary' in name:
  throat=ramp(z,[(.893,.0),(.939,.733),(.972,.844)],'Shallow opening')
  flecks=ramp(add(mul(.39,stain),mul(.61,pore)),[(.322,.91),(.477,.362),(.682,.057)],'Mottled cuticle')
  b=mix(mul(.68,flecks),b,(.103,.022,.004,1.))
  b=mix(throat,b,mix(pore,(.021,.004,.002,1.),(.192,.043,.004,1.)))
  b=mix(mul(.331,ramp(z,[(.0,.39),(.81,.096),(.897,.99),(.943,.0)],'Soft lip')),b,(.365,.107,.016,1.))
  p.inputs['Specular IOR Level'].default_value=.355
  put(p.inputs['Roughness'],sub(add(.291,mul(.224,pore)),mul(throat,.193)))
 finish(p,b,add(mul(.41,stain),mul(.59,pore)),relief);return m
rib=aged_surface('Cherry | thread through to the tip','petiole_fibres',(.31,.369,.084),(.081,.139,.021),(.56,.272,.044),(.209,.066,.022),(.213,.061,.013),.569,32)
gland=aged_surface('Cherry | nectary','petiole_fibres',(.315,.146,.021),(.132,.019,.008),(.164,.031,.014),(.157,.048,.015),(.071,.011,.004),.42,37)
rim=aged_surface('Cherry | amber nectary lip','petiole_fibres',(.235,.075,.016),(.152,.034,.005),(.171,.037,.008),(.295,.097,.017),(.053,.011,.002),.352,27)
down,p=mat('Cherry | down on the lower rib',(.398,.369,.187),.716)
p.inputs['Sheen Weight'].default_value=.45
def recut(oldN,newN):
 theta=2*pi*np.arange(newN)/newN
 basis=np.stack([np.ones_like(theta),np.cos(theta),np.sin(theta)],axis=1)
 return basis@np.linalg.pinv(basis[::newN//oldN])
def replace_strip(num,n,start,a,b):
 idx=np.full((num,n),-1,'i');idx[:,::n//a]=start+np.arange(num*a).reshape(num,a)
 keep=idx<0;idx[keep]=b+np.arange(keep.sum());return idx,keep
mid_table=recut(3,12);cup_table=recut(9,18)
def blade_detail(q,k,j,stations):
 # Interpolate around the existing moving stations, NOT across poses.
 v=q[k+15:k+39].reshape(8,3,3);ring=mid_table@v
 ring[:,::4]=v
 o=q[k+39:k+111].reshape(8,9,3);bowls=cup_table@o;bowls[:,::2]=o
 # Curled fine hairs anchored on the underside. Keep the root rings
 # just inside the changing vein, including when the blade is folded.
 mid=ring.mean(axis=1);hair=[]
 for a,c,d,w,t,length in stations:
  a=int(a);c=int(c)
  z=unit(mid[a+1]-mid[a])
  center=(1-d)*mid[a]+d*mid[a+1]
  foot=(1-d)*ring[a,c]+d*ring[a+1,c]
  lateral=unit(foot-center);e=unit(np.cross(z,lateral))
  root=center+.87*(foot-center)
  tip=foot+length*unit(lateral*.78+z*t+e*w)
  stem=.62*foot+.38*tip+length*(.128*lateral-.091*z)
  tri=2.*pi*np.arange(3)/3.
  f=e[None]*np.cos(tri)[:,None]+z[None]*np.sin(tri)[:,None]
  hair.extend([root+.0000131*f,stem+.0000074*f,tip[None]])
 return ring,bowls,np.concatenate(hair)
def tube(idx,ma,lip=False):
 # Every cap closes only its own section of material.
 n,c=idx.shape
 for a in range(n-1):
  for i in range(c):
   d=(i+1)%c
   faces.append(tuple(map(int,(idx[a,i],idx[a,d],idx[a+1,d],idx[a+1,i]))));mats.append(4 if lip and a==2 else ma)
 for cap in (idx[0,::-1],idx[-1]):
  hard.append(len(faces));faces.append(tuple(map(int,cap)));mats.append(ma)

# A gland’s earlier four landmark rings remain keyed. The intervals
# round over asymmetrically into a shallow, amber-lined central opening.
cup_extra=(1,2,4,5,6,8,9,11,12)
cup_kept=(0,3,7,10)
def upper_lip(bowls,j):
 phase=np.arange(18)*2.*pi/18.
 sections=[]
 for which,face in enumerate((bowls[:4],bowls[4:])):
  mid=face.mean(1);axis=unit(mid[3]-mid[0]);rise=(mid[1]-mid[0])
  length=np.linalg.norm(rise)
  directions=face[1]-mid[1]
  jitter=phase+.437*j+which*1.52
  wave=.67*np.sin(jitter)+.28*np.sin(jitter*2.-.57)+.15*np.sin(jitter*5.+1.22)
  side=unit(directions[3+which])
  for step,scale,osc in (
      (.316,.764,.038),(.777,.959,.062),
      (1.254,.993,.053),(1.54,.933,.091),(1.808,.824,.063),
      (2.023,.661,.023),(2.045,.512,.038),
      (1.889,.274,.079),(1.838,.152,.087)):
   h=step+wave*osc
   radius=scale*(1.+.033*np.cos(3.*jitter)+.045*np.sin(2.*jitter-.017*j))*np.ones(18)
   crown=mid[0]+rise*h[:,None]+directions*radius[:,None]
   crown+=length*side*(.069 if step>1.98 else .031)*wave[:,None]
   sections.append(crown)
 return np.stack(sections)
def nectary_shell(pattern):
 for c in range(len(pattern)-1):
  for k in range(18):
   nxt=(k+1)%18
   faces.append(tuple(map(int,(pattern[c,k],pattern[c,nxt],pattern[c+1,nxt],pattern[c+1,k]))))
   mats.append(4 if 7<=c<=9 else 3)
 for cap in (pattern[0,::-1],pattern[-1]):
  hard.append(len(faces));faces.append(tuple(map(int,cap)));mats.append(3)

old_pool=D.collections.new('L | Winter Wood leaf controls')
D.collections['90 | Editable organ library • unhide to edit'].children.link(old_pool)
for j,o in enumerate(sorted(limbs,key=lambda x:x.name)):
 orig=o.data;keys=orig.shape_keys;start=int(o['petiole_first'])
 assert len(keys.key_blocks)==5 and len(orig.vertices)==start+111
 source=D.objects.new('Winter | '+o.name,orig);old_pool.objects.link(source);source.hide_render=True
 o['winter_leaf']=source.name;o['retained_control_points']=len(orig.vertices)
 idx,keep=zipper(start,len(orig.vertices))
 faces=[];mats=[];hard=[]
 for f in orig.polygons:
  if f.material_index==0:
   assert max(f.vertices)<start
   faces.append(tuple(f.vertices));mats.append(f.material_index)
  else:assert min(f.vertices)>=start
 ri,rkeep=replace_strip(8,12,start+15,3,len(orig.vertices)+int(keep.sum()))
 gi,gkeep=replace_strip(8,18,start+39,9,len(orig.vertices)+int(keep.sum()+rkeep.sum()))
 lip_start=len(orig.vertices)+int(keep.sum()+rkeep.sum()+gkeep.sum())
 cups_index=np.full((2,13,18),-1,'i')
 cups_index[:,cup_kept,:]=gi.reshape(2,4,18)
 cups_index[:,cup_extra,:]=lip_start+np.arange(324).reshape(2,9,18)
 hair0=lip_start+324
 tube(idx,1);tube(ri,2);nectary_shell(cups_index[0]);nectary_shell(cups_index[1])
 rng=np.random.default_rng(63007+j)
 stations=[]
 for h0 in range(18+j%7):
  along=rng.uniform(.035,.96)**1.55*6.99
  stations.append([int(along),int(rng.integers(7,10)),float(along%1),float(rng.uniform(-.4,.4)),float(rng.uniform(.26,1.27)),float(rng.uniform(.000122,.000321))])
  ix=hair0+7*h0
  for k in range(3):
   n=(k+1)%3
   faces.extend([(ix+k,ix+n,ix+n+3,ix+k+3),(ix+3+k,ix+3+n,ix+6)])
   mats.extend([5,5])
  faces.append((ix+2,ix+1,ix));mats.append(5)
 o['vein_hair_count']=len(stations);o['vein_hair_start']=hair0
 o['vein_hair_bindings']=json.dumps(stations,separators=(',',':'))
 states=[]
 for key in keys.key_blocks:
  points=xyz(key.data)
  cut=sections(points,start,j)
  mid,cups,down_pts=blade_detail(points,start,j,stations)
  q=np.vstack([points,cut[keep],mid[rkeep],cups[gkeep],upper_lip(cups,j).reshape(-1,3),down_pts])
  assert np.allclose(q[ri],mid,rtol=0,atol=1.e-9) and np.allclose(q[gi],cups,rtol=0,atol=1.e-9)
  assert np.allclose(q[idx],cut,rtol=0,atol=1.e-9)
  states.append(q)
 skin=D.meshes.new(o.name+' | grooved petiole')
 skin.from_pydata(states[0].tolist(),[],faces);skin.update()
 for mat0 in orig.materials:skin.materials.append(mat0)
 skin.materials[1]=petiole;skin.materials[2]=rib;skin.materials[3]=gland;skin.materials[4]=rim;skin.materials.append(down)
 skin.polygons.foreach_set('material_index',np.asarray(mats,'i'))
 smooth_faces=np.ones(len(faces),'?');smooth_faces[hard]=False
 skin.polygons.foreach_set('use_smooth',smooth_faces)
 chart=np.zeros_like(q)
 chart[:len(orig.vertices)]=np.array([a.vector[:]for a in orig.attributes['Blade and petal chart'].data])
 prop(skin,'Blade and petal chart','FLOAT_VECTOR','POINT',chart)
 fibers=np.zeros_like(q)
 fibers[idx,0]=np.cos(angle)[None,:];fibers[idx,1]=np.sin(angle)[None,:];fibers[idx,2]=u[:,None]
 for pattern in [ri,gi]:
  yaw=np.arange(pattern.shape[1])*2*pi/pattern.shape[1]
  fibers[pattern,0]=np.cos(yaw);fibers[pattern,1]=np.sin(yaw);fibers[pattern,2]=np.linspace(0.,1.,8)[:,None]
 prop(skin,'petiole_fibres','FLOAT_VECTOR','POINT',fibers)
 for pattern in cups_index:
  yaw=(.3+j*.13)+np.arange(18)*pi/9
  fibers[pattern,0]=np.cos(yaw);fibers[pattern,1]=np.sin(yaw)
  fibers[pattern,2]=np.array([0.,.134,.33,.42,.514,.637,.758,.814,.85,.88,.914,.957,1.])[:,None]
 slot=np.full(len(q),-1,'i');slot[lip_start:hair0]=3000+np.arange(324);slot[idx]=np.arange(R*C).reshape(R,C)
 slot[ri]=1000+np.arange(96).reshape(8,12);slot[gi]=2000+np.arange(144).reshape(8,18)
 prop(skin,'petiole_vertex','INT','POINT',slot)
 o.data=skin
 for k,points in zip(keys.key_blocks,states):
  new=o.shape_key_add(name=k.name,from_mix=False)
  new.data.foreach_set('co',np.ascontiguousarray(points,'f').ravel())
  new.slider_min=k.slider_min;new.slider_max=k.slider_max;new.interpolation=k.interpolation
 skin.shape_keys.animation_data_create().action=keys.animation_data.action.copy()
 o['petiole_rings']=R;o['petiole_sides']=C
 print('JOINT',o.name,len(orig.vertices),len(o.data.vertices),len(faces),flush=True)

# Locate each year-one leaf on the preceding six-sided internode. Four
# corners of six adjoining quads share the same scar's clock. The chart
# itself, and every wood key, come unmodified from Winter Wood.
def channels(m,key):
 a=m.attributes[key]
 values=np.empty(len(a.data),'f' if a.data_type=='FLOAT' else 'i')
 a.data.foreach_get('value',values)
 return values
m=wood.data;pet=carrier.data
shoot=channels(pet,'shoot_id');nodeid=channels(pet,'node_id')
seats={}
for i,(j,k) in enumerate(zip(shoot,nodeid)):
 start,count,main,parent,seat,width,end,one,two=rows[j]
 if main<0 or k>end:continue
 assert k>0 and k<count
 ring=start//6+k
 if ring in seats:continue
 seats[ring]=i
assert len(seats)==1957
owner=np.full(len(m.loops),-1,'i')
for f in m.polygons:
 ids=f.vertices[:];ring=max(ids)//6
 if min(ids)//6==ring or ring not in seats:continue
 assert len(ids)==4 and min(ids)//6==ring-1
 owner[f.loop_start:f.loop_start+4]=seats[ring]
assert (owner>=0).sum()==1957*24
assert len(np.unique(owner[owner>=0]))==1957
prop(m,'petiole_station','INT','CORNER',owner)
seated=(owner>=0)
for key in ('salt','microclimate'):
 assert key not in m.attributes
 value=channels(pet,key)
 prop(m,key,'FLOAT','CORNER',np.where(seated,value[owner],0.))

# At the pith the petiole and branch share a vertex group, but individual
# stalks lean forward or back and *meet the bark* at different places.
# Project the first outward passage of each actual, curved stem through
# the tapered six-sided bark in its rest shape. Two loop charts meet at
# a node. This preserves a footprint that straddles both internodes.
def intersections(branch,roots,direct,spikes,sizes,limit):
 middle=branch.mean(1)
 width=np.linalg.norm(branch-middle[:,None,:],axis=2).mean(1)
 k=roots
 prior=middle[k]-middle[k-1];further=middle[k+1]-middle[k]
 before=np.linalg.norm(prior,axis=1);after=np.linalg.norm(further,axis=1)
 backward=unit(prior);forward=unit(further)
 axis=unit(backward+forward);axis[limit]=backward[limit]
 p=(spikes@np.swapaxes(direct,1,2))*sizes[:,None,None]
 z_above=(p*forward[:,None]).sum(2)
 z_below=(p*backward[:,None]).sum(2)
 upper=(z_above+z_below>=0)&~limit[:,None]
 tangent=np.where(upper[:,:,None],forward[:,None],backward[:,None])
 z=(p*tangent).sum(2)
 t=np.where(upper,z/after[:,None],-z/before[:,None]).clip(0,1.)
 wedge=p-z[:,:,None]*tangent
 radius=.924*((1-t)*width[k,None]+t*np.where(upper,width[k+1,None],width[k-1,None]))
 outside=np.linalg.norm(wedge,axis=2)-radius
 outer=outside>=0
 # Vigorously upright stems can pass the clamped local segment before
 # crossing that idealised sleeve. For those retain the closest station.
 m1=np.where(outer.any(axis=1),np.argmax(outer,axis=1),np.argmax(outside,axis=1)).clip(1,p.shape[1]-1)
 q=np.arange(len(k));m0=m1-1
 a=outside[q,m0];b=outside[q,m1]
 f=np.clip(-a/np.maximum(b-a,1.e-10),0.,1.)
 xyz=p[q,m0]*(1.-f[:,None])+p[q,m1]*f[:,None]
 reach=unit(xyz);length=(reach*axis).sum(1)
 radial=unit(xyz-axis*(axis*xyz).sum(1)[:,None])
 side=unit(np.cross(axis,radial))
 d=(xyz*axis).sum(1)
 width_at=.000678*sizes*(1.+.24*np.exp(-((m1-4.)/3.1)**2))
 width_at=np.minimum(width_at,width[k]*.885)
 depth=width_at/np.sqrt(np.maximum(1.-length*length,.248))
 lower=-.409*before;top=np.where(limit,-.37*depth,.408*after)
 z=np.clip(d,lower,top)
 center=axis*z[:,None]+radial*.924*width[k,None]
 return radial,side,width_at,depth,z,width[k],before,after,center,outer.any(1),abs(z-d)<1e-7

# Associate the two charts with the very same carrier's live abscission
# phase. Neither branch shape keys nor the older cylinder charts are reset.
first=np.array(sorted(seats.values()),'i')
roots=np.array([rows[shoot[i]][0]//6+nodeid[i] for i in first],'i')
line=xyz(m.shape_keys.key_blocks[-1].data).reshape(-1,6,3);point=line.mean(1)
rays=unit(line-point[:,None])
limit=np.asarray([rows[shoot[i]][6]==nodeid[i] for i in first])
sizes=channels(pet,'size_m')[first]
sku=channels(pet,'organ_index')[first].astype('i')
plants=list(limbs);stems=[]
for e in plants:
 ids=channels(e.data,'petiole_vertex')
 order=np.flatnonzero((ids>=0)&(ids<315));order=order[np.argsort(ids[order])]
 stems.append(xyz(e.data.shape_keys.key_blocks[0].data)[order].reshape(R,C,3).mean(1))
angles=np.asarray([np.asarray(Euler(pet.attributes['natural_roll'].data[i].vector).to_matrix()) for i in first])
slopes=intersections(line,roots,angles,np.array(stems)[sku],sizes,limit)
facing,transverse,span,depth,zcentre,body,behind,ahead,hit,reached,within=slopes
assert np.all(np.isfinite(hit)) and np.all(span>.0001)
cord=np.full(len(m.loops),-1,'i');m.loops.foreach_get('vertex_index',cord)
at_ring=cord//6;radial=rays[at_ring,cord%6]
next_cell=np.full(len(m.loops),-1,'i');first_corner=np.full(len(owner),-1,'i')
v,j=np.unique(owner[seated],return_index=True)
first_corner[v]=np.flatnonzero(seated)[j]
for f in m.polygons:
 ids=f.vertices[:];ring=min(ids)//6
 if max(ids)//6!=ring and ring in seats:
  next_cell[f.loop_start:f.loop_start+4]=seats[ring]
assert (next_cell>=0).sum()==len(first)*24
access=np.full(len(pet.vertices),-1,'i');access[first]=np.arange(len(first))
for cells,title in ((owner,'inward_socket'),(next_cell,'outward_socket')):
 sel=cells>=0;ix=access[cells[sel]];r0=at_ring[sel];origin_ring=roots[ix]
 assert np.max(np.abs(origin_ring-r0))==1
 chart=np.zeros((len(m.loops),3));chart[:,2]=-55.
 offset=np.where(r0<origin_ring,-behind[ix],np.where(r0>origin_ring,ahead[ix],0.))
 d=radial[sel]
 chart[sel,0]=np.einsum('ij,ij->i',d,facing[ix])
 chart[sel,1]=np.einsum('ij,ij->i',d,transverse[ix])*.577*body[ix]/span[ix]
 chart[sel,2]=(offset-zcentre[ix])*.247/depth[ix]-.56
 prop(m,title,'FLOAT_VECTOR','CORNER',chart)
prop(m,'from_leaf','INT','CORNER',np.where(next_cell>=0,first_corner[next_cell],-1))
stamp=dict(total=len(first),reached=int(reached.sum()),unclamped=int(within.sum()),apices=int(limit.sum()),outward=int((zcentre>0.).sum()),third_lean_mm=float(zcentre[2]*1e3),third_radius_mm=float(body[2]*1e3))
wood['after_footprint']=json.dumps(stamp)
print('BARK CONTACT',stamp,flush=True)

# The output socket is on the same annual group that already steers the
# blade. No second formula approximates its time or its position.
annual=carrier.modifiers['Annual rhythm'].node_group
calendar=annual.nodes['Map Range.004']
assert calendar.bl_idname=='ShaderNodeMapRange'
outgroup=next(n for n in annual.nodes if n.type=='GROUP_OUTPUT' and n.is_active_output)
annual.interface.new_socket(name='Petiole travel',in_out='OUTPUT',socket_type='NodeSocketFloat')
annual.links.new(calendar.outputs[0],outgroup.inputs['Petiole travel'])
nodes=D.node_groups.new('Renewal | after the leaf','GeometryNodeTree');seq=0
nodes.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
nodes.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
mesh_in=mk('NodeGroupInput',xy=(-2010,1280)).outputs[0]
mesh_out=mk('NodeGroupOutput',xy=(770,1280))
calendar_in=mk('GeometryNodeGroup','Use the actual blade clock');calendar_in.node_tree=annual
travel=calendar_in.outputs['Petiole travel']
time=mk('GeometryNodeInputSceneTime').outputs['Frame']
logged=mathop('GREATER_THAN',gattr('petiole_station','INT'),-.5)
adult=mul(logged,smooth(time,1448.,1460.))
retain=smooth(time,1555.,1560.)
# A narrow edge of fresh tissue registers as the stalk leaves. The
# surface dries to its quieter winter and following-spring colours.
exposed=mul(adult,mathop('MAXIMUM',retain,smooth(travel,.00016,.00112)))
sealed=mul(adult,mathop('MAXIMUM',retain,smooth(travel,.12,.98)))
colour=mul(exposed,sub(sub(1.,mul(.127,sealed)),mul(.327,smooth(time,1566.,1698.))))
flow=mesh_in
for key,value,k in [('blade_travel',travel,0),('bare_socket',exposed,1),('corked_socket',sealed,2),('petiole_mark',colour,3)]:
 n=mk('GeometryNodeStoreNamedAttribute',key,(-435+245*k,1280));n.data_type='FLOAT';n.domain='CORNER'
 n.inputs['Name'].default_value=key
 put(n.inputs['Geometry'],flow);put(n.inputs['Value'],value);flow=n.outputs['Geometry']
idx=gattr('from_leaf','INT')
n=mk('GeometryNodeSampleIndex','Read previous collar');n.domain='CORNER';n.data_type='FLOAT';n.clamp=False
put(n.inputs['Geometry'],flow);put(n.inputs['Value'],gattr('petiole_mark'));put(n.inputs['Index'],idx)
heel=mul(mathop('GREATER_THAN',idx,-.5),n.outputs['Value'])
n=mk('GeometryNodeStoreNamedAttribute','Cork on the far side',(1040,1280));n.domain='CORNER';n.data_type='FLOAT'
n.inputs['Name'].default_value='next_mark';put(n.inputs['Geometry'],flow);put(n.inputs['Value'],heel)
flow=n.outputs['Geometry'];mesh_out.location.x=1320
put(mesh_out.inputs[0],flow)
md=wood.modifiers.new('Loss of leaf | from its own carrier','NODES');md.node_group=nodes
wood.modifiers.move(len(wood.modifiers)-1,1)
skin=m.materials[0];nodes=skin.node_tree;seq=len(nodes.nodes)+3
master=next(n for n in nodes.nodes if n.label=='Leaf fall')
master.label='Winter Wood | older seasonal reference'
targets=[edge.to_socket for edge in list(master.outputs[0].links)]
assert len(targets)==2,len(targets)
coat=attr('petiole_mark')
# Resolve the nearest scar in a common chart on both halves of each
# internode. A narrow skirting of cork deepens as it dries. Coarse and
# fine variations break the perfect outlines of a flat stamp.
old_vecs=[edge.to_socket for n in nodes.nodes if n.type=='ATTRIBUTE' and n.attribute_name=='petiole_scar' for edge in n.outputs['Vector'].links]
assert len(old_vecs)>=2
a=attr('inward_socket',True);b=attr('outward_socket',True)
def nearest(chart):
 s,x,y=components(chart)
 return sub(abs_(add(y,.56)),mul(.045,s))
second=mathop('GREATER_THAN',nearest(a),nearest(b))
n=mk('ShaderNodeMix','Where the stalk breaks');n.data_type='VECTOR';n.factor_mode='UNIFORM'
put(n.inputs[0],second);put(n.inputs[4],a);put(n.inputs[5],b)
form=n.outputs[1]
cover=add(mul(sub(1.,second),coat),mul(second,attr('next_mark')))
for t in targets:put(t,cover)
uv=attr('young_skin',True)
patch=noise(scale3(uv,(2.12,2.12,.81)),6.3,4.7)
cork=noise(scale3(uv,(3.35,3.35,1.21)),37.,3.6)
lenticel=noise(scale3(uv,(1.,1.,.73)),2.35,4.1)
rough=add(mul(.71,patch),mul(.29,cork))
dither=mk('ShaderNodeCombineXYZ','Cork edge')
put(dither.inputs[1],mul(.119,sub(rough,.5)))
put(dither.inputs[2],mul(.132,sub(rough,.5)))
n=mk('ShaderNodeVectorMath','Trace the actual woody foot');n.operation='ADD'
put(n.inputs[0],form);put(n.inputs[1],dither.outputs[0])
stamp=n.outputs[0]
for t in old_vecs:put(t,stamp)
side,x,d=components(stamp);h=sub(add(d,.56),mul(.578,mul(x,x)))
dist=add(mul(2.3,mul(x,x)),mul(12.6,mul(h,h)))
skirt=mul(mul(cover,smooth(side,.46,.72)),ramp(dist,[(.41,0),(.771,.75),(.908,.81),(1.32,0.)],'Ragged closing seam'))
inside=mul(mul(cover,smooth(side,.46,.72)),ramp(dist,[(.20,.918),(.714,.79),(1.04,.0)],'Exposed cells'))
p=nodes.nodes['Principled BSDF'];c=p.inputs['Base Color'].links[0].from_socket;normal=p.inputs['Normal'].links[0].from_node
height=normal.inputs['Height'].links[0].from_socket
dry=mix(lenticel,(.094,.019,.003,1.),(.405,.112,.014,1.))
dry=mix(smooth(rough,.36,.635),dry,(.461,.233,.045,1.))
c=mix(mul(.773,skirt),c,dry)
c=mix(mul(inside,mul(.27,cork)),c,(.788,.461,.16,1.))
height=add(height,add(mul(skirt,.52),mul(inside,add(mul(rough,.47),mul(cork,.237)))))
put(p.inputs['Base Color'],c);put(normal.inputs['Height'],height)

wood['leaf_scar_slots']=len(seats)
print('SCARS',len(seats),int(seated.sum()),flush=True)

# Just before a leaf enters its original free-flight path, let the
# proximal end peel away along the living stalk instead of dragging
# vertically down through the twig. At 0 and beyond .009 of phase the
# original transform is returned exactly.
nodes=annual;seq=0
flight=nodes.nodes['Set Position'];original=flight.inputs['Offset'].links[0].from_socket
twist=nodes.nodes['Vector Math'].outputs[0]
phase=calendar.outputs[0]
def vscale(v,a):
 n=mk('ShaderNodeVectorMath','Lift at the heel');n.operation='SCALE'
 put(n.inputs[0],v);put(n.inputs['Scale'],a);return n.outputs[0]
e=mk('ShaderNodeVectorRotate','Projected leaf axis');e.rotation_type='EULER_XYZ'
put(e.inputs['Vector'],(0.,0.,1.));put(e.inputs['Rotation'],twist)
pull=mul(.0042,mul(smooth(phase,0.,.00132),sub(1.,smooth(phase,.00164,.009))))
lift=vscale(e.outputs[0],pull);fall=vscale(original,smooth(phase,0.,.0066))
n=mk('ShaderNodeVectorMath','Back to the inherited trajectory');n.operation='ADD'
put(n.inputs[0],lift);put(n.inputs[1],fall);put(flight.inputs['Offset'],n.outputs[0])
# Position the new nodes below the old rig, without disturbing the
# layout or names of its original sockets.
for widget in list(nodes.nodes)[-seq:]:
 widget.location.y-=4850
print('TRAVEL',calendar.interpolation_type,annual.name,flush=True)

# The old size gate closed 14 frames before the first cohort's end.
# Late leaves could shrink on the tree or disappear partway through
# a long descent. Keep their summer size up to the end of their own
# flight and then hand the transition back to the original winter.
seq=0
late=nodes.nodes['Math.024'].outputs[0]
sinks=[l.to_socket for l in list(late.links)]
assert len(sinks)>=2
cohort=mathop('LESS_THAN',abs_(sub(gattr('last_frame'),619.)),.002)
t=mk('GeometryNodeInputSceneTime','Orchard clock').outputs['Frame']
gate=mul(cohort,mul(smooth(t,1475.,1490.),sub(1.,smooth(t,1566.,1567.))))
dry=sub(nodes.nodes['Math.015'].outputs[0],nodes.nodes['Math.057'].outputs[0])
at_rest=sub(1.,smooth(dry,.00085,.024))
carry=mul(mul(gate,at_rest),nodes.nodes['Math.021'].outputs[0])
live=mathop('MAXIMUM',late,carry)
for q in sinks:put(q,live)
for widget in list(nodes.nodes)[-seq:]:
 widget.location.x+=1440;widget.location.y-=4850
annual['retention']='At first autumn, a leaf keeps its full attached size across its own descent. The winter boundary stays 1567.'

# The five macro lenses share the actual third attachment of last year's
# hero shoot. They read an existing six-vertex support group in the tree;
# the entire crown and its ground stay present for each view.
focus=2
assert int(shoot[focus])==0 and int(nodeid[focus])==3
times=channels(pet,'salt');bias=channels(pet,'microclimate')
onset=1327.+240.*(.81-float(bias[focus])-(float(times[focus])-.5)*.214)
assert 1528.42<onset<1528.50
S['petiole_first_departure']=onset
S['leaf_scar_study']='1,957 year-one renewal sockets share the same release field as the actual skin and blade. A bud does not become a fallen petal.'
if not portrait:
 crew=D.collections['81 | Studio daylight and cameras']
 ref=D.objects['Yoshino | third leaf from the fork']
 copy=next(x for x in ref.constraints if x.type=='COPY_LOCATION' and x.target==wood)
 assert list(json.loads(ref['support_vertices']))==list(range(18,24))
 final=xyz(m.shape_keys.key_blocks[-1].data).reshape(-1,6,3).mean(axis=1)
 tangent=unit(final[3]-final[2])
 rotation=np.asarray(Euler(pet.attributes['natural_roll'].data[focus].vector).to_matrix())
 stem=rotation[:,2];normal=rotation[:,1];radial=unit(stem-tangent*np.dot(stem,tangent))
 sideview=unit(np.cross(radial,tangent));root=final[3]
 # Retain a fixed azimuth. A sightline sampled only at summer obscured
 # the joint just before autumn release in the native lens trial.
 def macro(tag,eye,anchor,width,fstop,close=False):
  c=D.cameras.new('Yoshino | '+tag)
  o=D.objects.new(c.name,c);crew.objects.link(o)
  c.lens=106.;c.clip_start=.00021;c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.aperture_blades=9
  eye=unit(eye);o.rotation_euler=V(-eye).to_track_quat('-Z','Y').to_euler()
  hold=o.constraints.new('COPY_LOCATION');hold.target=wood;hold.subtarget=copy.subtarget;hold.use_offset=True
  o['site']=focus;o['surface']='Blade 10 | source leaf';o['support_vertices']=ref['support_vertices']
  o['winter_baseline']='7d86b5246d840a8dcbb67797738ef160a0c6ca60'
  if close:
   schedule=[(1380,.16,.63),(1419,.59,.812),(1449,1.,1.),(1502,1.,1.),(1520,.756,.77),(1527.7,.451,.572),(1529.4,.451,.572),(1533,.228,.422),(1546,.044,.377),(1567,.044,.377),(1623,.097,.52),(1702,.98,1.4)]
  else:schedule=[(1445,1.,1.)]
  for f,weight,q in schedule:
   distance=width*q*c.lens/c.sensor_width
   o.location=V(eye*distance+anchor*weight+(1.-weight)*hit[focus]*.865)
   c.dof.focus_distance=distance
   if close:
    o.keyframe_insert(data_path='location',frame=f)
    c.dof.keyframe_insert(data_path='focus_distance',frame=f)
  if close:
   for ob in (o,c):
    for curve in ob.animation_data.action.fcurves:
     for pt in curve.keyframe_points:pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
  return o
 primary=macro('a petiole parts',sideview+.57*radial-.115*tangent,stem*.0069+.00058*radial,.026,123.,True)
 macro('stem and gland',sideview+.196*radial-.24*tangent,stem*.00836-.00109*rotation[:,0],.029,133.)
 macro('trace below a petiole',.285*sideview+facing[focus]-.062*tangent,hit[focus],.0099,157.)
 macro('the underside',-.942*normal+sideview*.12+.14*stem,rotation@np.asarray([-.00236,-.0011,.0185]),.0138,151.)
 macro('nectary on the blade',.82*normal+.57*sideview+.056*stem,rotation@np.asarray([-.00224,-.0008,.0161]),.0113,156.)
 S.camera=primary;S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100
for f,t in [(1456,'Carrying the blade'),(1528,'Last contact | third station'),(1529,'Leaf frees itself'),(1534,'Cork forms'),(1567,'The marks stay over winter')]:
 S.timeline_markers.new(t,frame=f)
text=D.texts.new('After the Leaf | opening notes')
text.write("""Use A petiole parts at 4:3, frame 1456 to 1567 in the studio. At 1528.46 onward, step fractionally through the first, short movement; the blade then follows the previous path to grass. The tip was present all summer. Only after separation does its vascular scar become visible on the stem. D holds the moving surfaces and L inside the hidden editable organ library holds the twenty-two prior controls. Renewal | after the leaf reads the same travel output as Annual rhythm. New geometry retains every old leaf point, every original pose and its animation. The profile remains a separate mockup, not runtime.""")
S.frame_set(1528);bpy.context.view_layer.update()
g=bpy.context.evaluated_depsgraph_get()
test=wood.evaluated_get(g).data
idx0=channels(test,'petiole_station')
assert len(idx0)==len(owner) and np.array_equal(owner,idx0)
seat_ix=channels(test,'from_leaf');shown=seat_ix>=0
signals=channels(test,'petiole_mark');copied=channels(test,'next_mark')
assert np.allclose(copied[shown],signals[seat_ix[shown]],atol=.00001)
assert np.max(copied[~shown])<.0001
phase0=channels(test,'blade_travel')
bare=channels(test,'bare_socket')
print('TRACES',len(set(owner[bare>.95])),float(phase0[owner==focus].mean()),float(bare[owner==focus].mean()),flush=True)
assert 470<len(set(owner[bare>.95]))<1880 and float(bare[owner==focus].max())<.001
assert sha==hashlib.sha256(old.read_bytes()).hexdigest()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('SAVED',out.name,flush=True)
