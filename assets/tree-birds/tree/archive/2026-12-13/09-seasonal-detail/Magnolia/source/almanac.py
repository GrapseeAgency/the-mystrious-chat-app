"""Magnolia × soulangeana / A Year at a Time. Add a seasonal lifetime to Annual Rings.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='34619dbf9611a775d239499bdc3dc74e324b3134768da230456effd2f0770a32'
REF='13fe43e468a02f878b3b6c1e486ab0d1660fdeb8'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('Annual Rings')
t0=time.time()
def log(*a): print('YEARS',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(249003)
def ar(v,field='co'):
 q=np.empty(len(v)*3,dtype='f');v.foreach_get(field,q);return q.reshape(-1,3).astype('d')
def put(v,q,field='co'):
 assert np.isfinite(q).all(); v.foreach_set(field,np.asarray(q,dtype='f').ravel())
def attr(ob,k):
 a=ob.data.attributes[k].data;x=np.empty(len(a),dtype='f');a.foreach_get('value',x);return x.astype('d')
def xyz(ob,k):return ar(ob.data.attributes[k].data,'vector')
def add(ob,k,x):
 v=np.ndim(x)==2
 if k not in ob.data.attributes:ob.data.attributes.new(k,'FLOAT_VECTOR' if v else 'FLOAT','POINT')
 ob.data.attributes[k].data.foreach_set('vector' if v else 'value',np.asarray(x,dtype='f').ravel())
def bind(t,node,i,x):
 if isinstance(x,bpy.types.NodeSocket):t.links.new(x,node.inputs[i])
 else:node.inputs[i].default_value=x
def node(t,typ,title,x,y,*inputs):
 n=t.nodes.new(typ);n.label=n.name=title;n.location=(x,y)
 for i,v in inputs:bind(t,n,i,v)
 return n
def mathn(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeMath',title,x,y,(0,a),(1,b));n.operation=op;return n.outputs[0]
def vec(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeVectorMath',title,x,y,(0,a),(3 if op=='SCALE' else 1,b));n.operation=op
 return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
def att(t,key,x,y,vector=False):
 n=node(t,'GeometryNodeInputNamedAttribute',key,x,y,('Name',key))
 n.data_type='FLOAT_VECTOR' if vector else 'FLOAT';return n.outputs['Attribute']
def ramp(t,a,L,H,A,B,title,x,y):
 n=node(t,'ShaderNodeMapRange',title,x,y,(0,a),(1,L),(2,H),(3,A),(4,B));n.interpolation_type='SMOOTHSTEP';return n.outputs[0]
def mix(t,f,a,b,name,x,y,mode='MIX'):
 n=node(t,'ShaderNodeMixRGB',name,x,y,(0,f),(1,a),(2,b));n.blend_type=mode;return n.outputs[0]
def newgeom(name):
 t=bpy.data.node_groups.new(name,'GeometryNodeTree')
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 return t
def keyed(socket,values):
 for f,v in values:socket.default_value=v;socket.keyframe_insert(data_path='default_value',frame=f)
def pad(fc,pairs,eased=False):
 if not pairs:return
 n=len(fc.keyframe_points);fc.keyframe_points.add(len(pairs))
 for j,(fr,val) in enumerate(pairs):
  k=fc.keyframe_points[n+j];k.co=(fr,val)
  k.interpolation='BEZIER' if eased else 'LINEAR'
  if eased:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 fc.update()
def calendar(year,day):return 1144+(year-2)*365+day
END=calendar(25,365)
def seasons(fc):
 # Repeat the existing, complete day-of-year curve; do not sample every frame.
 # Each organ form keeps its own opening and senescence dates.
 shape={float(k.co[0]-414):float(k.co[1]) for k in fc.keyframe_points if 415<k.co[0]<779}
 shape[1.]=fc.evaluate(415.);shape[365.]=fc.evaluate(779.)
 pairs=[(calendar(y,d),v) for y in range(2,26) for d,v in sorted(shape.items())]
 if fc.keyframe_points[-1].co[0]<1144: pairs.insert(0,(1144,fc.evaluate(1144)))
 pad(fc,pairs)
def advance(fc):
 # Each summer key is held through the fall, winter and the next flower cycle.
 # Old wood remains at its existing insertion while the new shoots extend in leaf.
 old=lambda y: fc.evaluate(1+10*(y-2))
 pairs=[(1144,fc.evaluate(1144)),(1145,old(2))]
 for y in range(3,26):
  pairs.extend([(calendar(y,96),old(y-1)),(calendar(y,182),old(y))])
 pad(fc,pairs,True)
def date_curve(t):
 n=node(t,'ShaderNodeValue','Advance • shoot years',-1354,1259)
 keyed(n.outputs[0],[(1,1.),(231,231.)])
 return n.outputs[0]
def life_curve(t):
 n=node(t,'ShaderNodeValue','Age • years',-1858,-1912)
 keyed(n.outputs[0],[(1,2.),(231,25.)])
 return n.outputs[0]
def keymatch(ob,source,index=None,off=None):
 # Map the editable flower centres, fruiting sites and released petals directly
 # to the extant keyed bud cages; use their exact native action.
 src=source.data.shape_keys
 for v in src.key_blocks:
  q=ar(v.data)
  if index is not None:q=q[index]
  if off is not None:q+=off
  k=ob.shape_key_add(name=v.name,from_mix=False);k.interpolation='KEY_LINEAR';put(k.data,q)
 ks=ob.data.shape_keys;ks.use_relative=False;ks.animation_data_create().action=src.animation_data.action
 put(ob.data.vertices,q);ob.data.update()
def carrier(template,name,points):
 me=bpy.data.meshes.new(name+' • points');me.from_pydata(points.tolist(),[],[]);me.update()
 o=bpy.data.objects.new(name,me);template.users_collection[0].objects.link(o);o.parent=template.parent
 return o
def putgn(ob,t,title):ob.modifiers.new(title,'NODES').node_group=t
def on_day(t):
 out=node(t,'ShaderNodeValue','Season • day of year',-1860,409).outputs[0]
 keyed(out,[(1,182.),(231,182.),(414,365.),(415,1.),(779,365.),(780,1.),(1144,365.)]);return out
# A common, editable deformation in specimen coordinates. Carry all wood and
# attachment points with one moving pressure field; ground and the lowest trunk
# stay pinned. No order-dependent simulation, no cache and no Python handler.
def breeze():
 t=newgeom('Wind • through the crown')
 now=node(t,'GeometryNodeInputSceneTime','Now',-2330,78).outputs['Frame']
 pos=node(t,'GeometryNodeInputPosition','Growing wood',-2335,461).outputs[0]
 z=node(t,'ShaderNodeSeparateXYZ','Above soil',-2096,848,(0,pos)).outputs['Z']
 weight=mathn(t,'MAXIMUM',0,mathn(t,'SUBTRACT',z,.144,'Pin root flare',-1890,851),'Height',-1700,855)
 def wave(vec0,speed,y,title):
  u=vec(t,'DOT_PRODUCT',pos,vec0,title+' • front',-2080,y)
  v=mathn(t,'MULTIPLY',now,speed,title+' • pace',-2080,y-208)
  phase=mathn(t,'ADD',u,v,title+' • phase',-1819,y)
  return mathn(t,'SINE',phase,0.,title,-1600,y)
 a=wave((.207,-.078,.076),.042,336,'Deep flex')
 b=wave((.71,.276,-.19),.118,-212,'Crown ripple')
 c=wave((-.43,-.16,.39),.069,-741,'Recoil')
 d=wave((.117,.041,.075),.016,-1279,'Lull')
 gate=mathn(t,'ADD',.79,mathn(t,'MULTIPLY',d,.255,'Pulse',-1311,-1266),'Strength',-1074,-1197)
 u=vec(t,'SCALE',(.0067,.0013,0.),a,'Main flex',-1337,313)
 v=vec(t,'SCALE',(.0028,-.0015,0.),b,'Travelling ripple',-1337,-204)
 w=vec(t,'SCALE',(-.0012,.0031,0.),c,'Local recovery',-1337,-693)
 q=vec(t,'ADD',vec(t,'ADD',u,v,'Wave',-1007,247),w,'Curve',-758,-61)
 dial=node(t,'ShaderNodeValue','Wind • strength',-857,648).outputs[0];dial.default_value=1.
 h=mathn(t,'MULTIPLY',mathn(t,'MULTIPLY',weight,dial,'Stem flex',-650,583),gate,'Local force',-394,537)
 move=vec(t,'SCALE',q,h,'Sway',-174,223)
 src=node(t,'NodeGroupInput','Rooted geometry',-235,891).outputs[0]
 n=node(t,'GeometryNodeSetPosition','Bend',98,760,('Geometry',src),('Offset',move))
 node(t,'NodeGroupOutput','Wind',400,760,(0,n.outputs[0]))
 return t
wind=breeze()
def putfield(t):
 inst=next(n for n in t.nodes if n.type=='INSTANCE_ON_POINTS')
 inp=inst.inputs['Points'].links[0].from_socket
 n=node(t,'GeometryNodeGroup','Bend with branch',inst.location.x-300,inst.location.y+449);n.node_tree=wind
 bind(t,n,0,inp);bind(t,inst,'Points',n.outputs[0])
# Shared season, age, and precise release controls. Nonselected dissipation and
# existing organ counts at maturity are retained.
flowers=s.objects['Flower • before leaves'].modifiers[0].node_group
leaves=s.objects['Leaf • living calendar'].modifiers[0].node_group
drops=s.objects['Falling tepals • spring'].modifiers[0].node_group
def year_gate(t,age,target,slot):
 # Each station is available only between establishment and retirement.
 prior=att(t,'first spring',-1892,1813);last=att(t,'last spring',-1893,1519)
 onset=mathn(t,'SUBTRACT',age,prior,'After establishment',-1636,1753)
 till=mathn(t,'SUBTRACT',last,age,'Before retirement',-1636,1481)
 light=ramp(t,onset,0.,.41,0.,1.,'Branch can flower',-1388,1810)
 leave=ramp(t,till,0.,.41,0.,1.,'Living support',-1388,1481)
 v=mathn(t,'MULTIPLY',light,leave,'On flowering wood',-1137,1767)
 bind(t,target,slot,v)
year_gate(flowers,flowers.nodes['Age • years'].outputs[0],flowers.nodes['Math.003'],1)
# A shed organ must share the age of its own cup, then settle at grade even
# when the originating twig is still metres below its final elevation.
old=drops.nodes['Shedding'].outputs[0];scaled=mathn(drops,'MULTIPLY',old,1.,'Available petals',-837,1677)
year_gate(drops,life_curve(drops),scaled.node,1)
bind(drops,drops.nodes['Visible'],0,scaled);bind(drops,drops.nodes['Tepals in flight'],'Scale',scaled)
for t,kind,socket,lab in [(leaves,'drift','Vector Math','Leaf'),(drops,'petal drift','Descent','Tepal')]:
 src=t.nodes[kind].outputs['Attribute']
 xy=node(t,'ShaderNodeSeparateXYZ','Leeward movement',-1691,-2114,(0,src))
 h=node(t,'ShaderNodeSeparateXYZ','Release elevation',-1711,-2410,(0,t.nodes['Canopy position'].outputs[0])).outputs['Z']
 z=mathn(t,'SUBTRACT',att(t,'rest height',-1503,-2552),h,'Ground the '+lab,-1284,-2358)
 q=node(t,'ShaderNodeCombineXYZ','Flight from this year’s height',-1056,-2122,(0,xy.outputs[0]),(1,xy.outputs[1]),(2,z))
 bind(t,t.nodes[socket],0,q.outputs[0])
# A blade that has landed no longer rocks on the breeze. Attached leaves
# twist in still air as well as nodding on the larger travelling wave.
end=leaves.nodes['Detach'].outputs[0]
live=mathn(leaves,'SUBTRACT',1.,end,'Settle on the grass',1063,-715)
base=leaves.nodes['Pendulum'].outputs[0]
u=mathn(leaves,'MULTIPLY',leaves.nodes['Frame time'].outputs['Frame'],.373,'Surface flutter',77,-2028)
phase=mathn(leaves,'ADD',u,mathn(leaves,'MULTIPLY',leaves.nodes['wind phase'].outputs['Attribute'],4.5,'Leaf offset',315,-2227),'Local ripple',502,-2083)
beat=mathn(leaves,'SINE',phase,0.,'Torsion',716,-1795)
j=vec(leaves,'SCALE',(.121,-.046,.024),beat,'Local roll',970,-1671)
k=vec(leaves,'ADD',leaves.nodes['Wind at the insertion'].outputs[0],j,'Petiole and blade',1192,-1453)
gate=vec(leaves,'SCALE',k,live,'Anchored wind',1458,-1200)
bind(leaves,leaves.nodes['Attached rotation'],1,gate)
for t in (leaves,drops,flowers):putfield(t)
log('Native field ready')

# Add phenology to the same tagged buds rather than building another tree.
def legato(sc):
 estate=sc==s;pre='Field / ' if estate else 'Profile / ';stem='' if estate else 'P / '
 obj=sc.objects
 for o in obj:
  if o.get('V67 ID') or 'Healed •' in o.name or o.name.startswith((pre+'Spur wood',pre+'Feather shoots')):
   putgn(o,wind,'Living wood • shared breeze')
 # Keep the thinner tertiary supports defined in raking light. Existing late
 # shoots still start small and gain radius through their own lignify curves.
 young=obj[pre+'Feather shoots'];q=attr(young,'wood radius')
 add(young,'wood radius',q+.00194*(1.-np.exp(-q/.00085))*np.exp(-q/.012))
 t=young.modifiers[0].node_group;t.nodes['Thicken the shoot'].inputs[3].default_value=.431
 add(young,'lignify',np.clip(attr(young,'lignify')*.76,5.,24.))
 side=obj[pre+'Spur wood'];r=attr(side,'wood radius')
 add(side,'wood radius',r+.00239*(1-np.exp(-r/.00085))*np.exp(-r/.011))
 for o in [obj[stem+'Leaf • living calendar'],obj[pre+'Soft terminal leaves'],obj[pre+'Nursery flush']]:
  n=len(o.data.vertices);spin=xyz(o,'spin');angles=xyz(o,'axis')
  # Each litter blade rolls to a different face and lies nearly flat at rest.
  for k in [0,1]:
   unit=(1 if k==0 else 2)*pi
   q=np.round((spin[:,k]+angles[:,k])/unit)*unit-angles[:,k]
   spin[:,k]=q+g.normal(0.,.053,n)
  add(o,'spin',spin);add(o,'rest height',g.uniform(.018,.033,n))
 # Curl and rotation in flight must not remain at maximum angle after landing.
 def falling(o,parent,first,last,ids=None):
  if o is None:return
  ids=attr(o,'source index').astype(int) if ids is None else ids
  offset=ar(o.data.vertices)-ar(parent.data.vertices)[ids]
  keymatch(o,parent,ids,offset)
  add(o,'first spring',first[ids]);add(o,'last spring',last[ids])
  add(o,'rest height',g.uniform(.014,.039,len(ids)))
  rot=xyz(o,'petal spiral')
  rot[:,:2]=np.round(rot[:,:2]/pi)*pi+g.normal(0.,.12,(len(ids),2))
  add(o,'petal spiral',rot)
 for pair in [(stem+'Flower • before leaves',stem+'Bud • winter casing',stem+'Falling tepals • spring'),(pre+'Side flowers',pre+'Spur casings',pre+'Outermost tepals')]:
  F,B,T=obj[pair[0]],obj[pair[1]],obj.get(pair[2])
  keymatch(F,B);first=attr(B,'tip year');last=np.full(len(first),31.)
  # A whole season on the shoot before the first bud can flower.
  first=np.minimum(24.39,first+.025+g.uniform(0.,.38,len(first)))
  add(F,'first spring',first);add(F,'last spring',last)
  putfield(B.modifiers[0].node_group)
  falling(T,B,first,last)
  # Allow the least-developed supporting twigs only modest cups. Group the
  # oldest and youngest opening ranks with their local bud dates.
  if pair[0].startswith(pre):
   forms=attr(F,'form');on=attr(F,'start')
   start=np.clip(np.rint((on-49.)*.60+forms*.067+g.normal(.18,1.3,len(on))),0,15)
   add(F,'form',start)
 # Earlier, sparse blooms form on the extant temporary growth. Only sites
 # reaching their previous summer's tip and surviving spring are eligible.
 T=obj[pre+'Young tips'];putfield(T.modifiers[0].node_group)
 b=attr(T,'born');e=attr(T,'retire')
 first=np.maximum(4.33,b+.2+g.uniform(0.,.39,len(b)))
 ids=np.flatnonzero((e>first+.43)&(g.uniform(size=len(b))<.75))
 q=ar(T.data.vertices)[ids];n=len(ids)
 yr=first[ids];late=e[ids]-.10
 axis=xyz(T,'axis')[ids];axis[:,:2]*=.49;axis[:,2]+=g.uniform(0,2*pi,n)
 start=attr(T,'start')[ids];day=attr(T,'end')[ids]
 kw={'start':start,'end':day,'size':g.uniform(.52,.87,n),'axis':axis,
  'form':np.clip(np.rint((start-49)*.57+g.normal(0,1.,n)),0,15),
  'wind phase':g.uniform(-1.5,1.5,n),'first spring':yr,'last spring':late,'young tip':ids}
 f=carrier(T,pre+'Early cups',q)
 for k,v in kw.items():add(f,k,v)
 keymatch(f,T,ids);putgn(f,flowers,'Spring • before the permanent crown')
 ii=np.arange(0,n,2,dtype=int);N=len(ii)
 tip=q[ii]+g.uniform([-.02,-.02,.011],[.02,.02,.057],(N,3))
 t=carrier(T,pre+'First fallen tepals',tip)
 for k,v in [('source index',ii),('release',day[ii]-g.uniform(1.,5.,N)),('petal drift',g.uniform([-.31,-.41,0],[.63,.32,.05],(N,3))),('petal spiral',g.uniform(-5.,5.,(N,3))),('wind phase',g.uniform(-1.2,1.2,N))]:add(t,k,v)
 falling(t,f,yr,late);putgn(t,drops,'Early spring • release')
 log('Temporary terminals',pre,len(ids))
for sc in (s,p):legato(sc)
# The handoff between the old 961-frame study and the new calendar is a
# deliberate cut at 1145 after a final autumn. Real scene-time stays unbroken
# for the wind. Freeze the old seedling growth channels until each new flush.
for t in list(bpy.data.node_groups):
 if t.name.startswith(('Cambium •','Field / Small wood','Profile / Small wood','Field / Spur wood','Profile / Spur wood')):
  clock=t.nodes.get('Annual growth') or t.nodes.get('Clock')
  out=date_curve(t)
  for lk in list(clock.outputs['Frame'].links):t.links.new(out,lk.to_socket)
# Every day in this calendar is editable. Native keys only; no driver strings.
def relay():
 counts=collections.Counter()
 for act in list(bpy.data.actions):
  for fc in act.fcurves:
   path=fc.data_path
   annual=path in ('eval_time','location','rotation_euler','dof.focus_distance','dof.aperture_fstop') or any(q in path for q in ['Periderm • first summers','Near-surface relief','Age • years','Advance • shoot years'])
   if act.name.startswith("Raking daylight") or 'nodes["Atmosphere' in path:
    seasons(fc);counts['season']+=1;continue
   if path=='location' and not act.name.startswith('Years •'):continue
   if 'Season • day of year' in path:
    for k in fc.keyframe_points:k.interpolation='LINEAR'
    fc.update()
   if annual:
    if "Advance • shoot years" in path or "Age • years" in path:
     for k in fc.keyframe_points:k.interpolation="LINEAR"
     fc.update()
    advance(fc); counts['age']+=1
   elif path.startswith(('key_blocks["Tightly furled"','key_blocks["Spent','key_blocks["Opening blade','key_blocks["Drying margins','nodes["Annual pigment"','nodes["Season • day of year"','nodes["Bronze flush"','nodes["Fruit •','nodes["Seed •','key_blocks["Opening follicles"','key_blocks["Falling husk"','key_blocks["Perule parting"','key_blocks["Inner whorl"','key_blocks["Outer flare"','nodes["Spring • edge')):
    seasons(fc);counts['season']+=1
   else:log('Unmapped curve',act.name,path)
 log('Rekeyed channels',dict(counts))
 return counts

# Fine detail is applied to the old organ library, including all shape keys.
def relief(tbs,height,strength,distance,label):
 t=tbs.id_data;n=node(t,'ShaderNodeBump',label,1279,-521,('Height',height),('Strength',strength),('Distance',distance))
 if tbs.inputs['Normal'].links:bind(t,n,'Normal',tbs.inputs['Normal'].links[0].from_socket)
 bind(t,tbs,'Normal',n.outputs[0])
def tint(mat,pigment,glow=False):
 t=mat.node_tree
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):bind(t,n,0,pigment)
  if glow and n.type=='BSDF_PRINCIPLED':bind(t,n,'Emission Color',pigment)
def noise(t,co,scale,detail,label,x,y):
 q=node(t,'ShaderNodeTexNoise',label,x,y,('Vector',co),('Scale',scale),('Detail',detail))
 return q.outputs['Fac']
def value(t,title,pts,x,y):
 k=node(t,'ShaderNodeValue',title,x,y).outputs[0]
 keyed(k,[(f+cycle,v)for cycle in (0,365) for f,v in pts])
 return k
def mat(name,col,r=.5,sheen=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF']
 bs.inputs['Roughness'].default_value=r;bs.inputs[0].default_value=(*col,1)
 bs.inputs['Sheen Weight'].default_value=sheen;return m
def leaf_texture():
 # Side veins arc forward as they approach the margin. Branching reticulation
 # is finer between them and rolls over the margins with the UVs.
 t=bpy.data.node_groups.new('Leaf • anastomosing veins','ShaderNodeTree')
 for name in ['Vein','Network','Blemish']:t.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocketFloat')
 tc=node(t,'ShaderNodeTexCoord','Blade coordinates',-2668,123).outputs['UV']
 u=node(t,'ShaderNodeSeparateXYZ','Midrib to edge',-2326,100,(0,tc))
 v=mathn(t,'SUBTRACT',u.outputs[1],.5,'Two halves',-2077,-77)
 x=mathn(t,'ABSOLUTE',v,0.,'Offset',-1841,-56)
 q=mathn(t,'MULTIPLY',x,x,'Bow',-1608,-329)
 bow=mathn(t,'ADD',mathn(t,'MULTIPLY',q,.101,'Turn',-1421,-277),mathn(t,'MULTIPLY',x,.236,'Ribs',-1392,19),'Arc',-1188,-38)
 index=mathn(t,'SUBTRACT',u.outputs[0],bow,'Intersection',-970,87)
 scatter=noise(t,tc,4.,3.,'Pucker',-1814,-696)
 drift=mathn(t,'MULTIPLY',scatter,.024,'Vein offsets',-1142,-486)
 h=mathn(t,'ADD',index,drift,'Junction',-746,-104)
 w=mathn(t,'MULTIPLY',h,12.,'Rib number',-526,-32)
 dist=mathn(t,'PINGPONG',w,.50,'Rib field',-306,-43)
 taper=ramp(t,x,.24,.474,1.,0.,'Vanish in margin',-228,-322)
 a=ramp(t,dist,.0,.034,.78,0.,'Nerve',-109,78)
 rib=mathn(t,'MULTIPLY',taper,a,'Folds',136,-42)
 mid=ramp(t,x,.002,.012,1.,0.,'Midrib',93,258)
 core=mathn(t,'MAXIMUM',rib,mid,'Primary and secondary',368,74)
 uv=vec(t,'MULTIPLY',tc,(1.65,1.,.0),'Surface scale',-1437,-899)
 nt=node(t,'ShaderNodeTexVoronoi','Tertiary net',-1104,-818)
 nt.voronoi_dimensions='2D';nt.feature='DISTANCE_TO_EDGE';bind(t,nt,'Vector',uv);bind(t,nt,'Scale',35.)
 micro=ramp(t,nt.outputs['Distance'],.009,.064,1.,0.,'Web',-608,-828)
 fleck=noise(t,uv,43.,2.,'Dry margins',-1069,-1416)
 s0=mathn(t,'ADD',fleck,mathn(t,'MULTIPLY',x,.21,'Older margins',-1053,-1739),'Weathering',-608,-1544)
 sun=ramp(t,s0,.763,.851,0.,1.,'Pinpricks',-296,-1419)
 node(t,'NodeGroupOutput','Contacts',705,-216,(0,core),(1,micro),(2,sun))
 return t
veins=leaf_texture()
for m in list(bpy.data.materials):
 if not m.use_nodes:continue
 t=m.node_tree;bs=t.nodes.get('Principled BSDF')
 if not bs:continue
 if m.name.startswith('Blade '):
  base=bs.inputs[0].links[0].from_socket
  k=int(m.name.split()[1])
  new=value(t,'Bronze flush',[(415,0.),(519+k*.39,.98),(533+k*.37,.83),(549+k*.48,.35),(566+k*.35,0.),(779,0.)],-14,1022)
  bronze=mix(t,new,base,(.297+.068*sin(.59*k),.111+.031*cos(k),.029,1.),'New blade • warm bronze',236,980)
  v=node(t,'ShaderNodeGroup','Fine venation',-139,635);v.node_tree=veins
  a=mathn(t,'MULTIPLY',v.outputs['Network'],.093,'Interveinal web',111,593)
  u=mathn(t,'ADD',v.outputs['Vein'],a,'Branch veins',342,513)
  sap=mix(t,u,bronze,(1.94,1.57,1.35,1.),'Raised lamina',586,844,'MULTIPLY')
  body=mix(t,v.outputs['Blemish'],sap,(.53,.35,.19,1.),'Edge patina',815,796,'MULTIPLY')
  blot=node(t,'ShaderNodeObjectInfo','Each blade',380,284).outputs['Random']
  range_=mix(t,blot,(.77,.81,.85,1.),(1.22,1.115,.957,1.),'Vary wax',626,272)
  whole=mix(t,.79,body,range_,'Tonal separation',1025,753,'MULTIPLY')
  tint(m,whole,True);relief(bs,u,.39,.00027,'Vascular relief')
  bs.inputs['Roughness'].default_value=.462
 if m.name.startswith('Tepal •'):
  outer='reverse' in m.name
  base=bs.inputs[0].links[0].from_socket
  rnd=node(t,'ShaderNodeObjectInfo','A different blush',157,-803).outputs['Random']
  tinct=mix(t,rnd,(1.104,.432,.615,1.)if outer else (1.03,.894,.911,1.),(1.057,1.247,1.11,1.),'Individual colour',394,-718)
  fuller=mix(t,.813,base,tinct,'Separate flowers',668,-539,'MULTIPLY')
  lip=t.nodes['Root to lip'].outputs['X']
  tip=ramp(t,lip,.66,.992,.0,.92,'Lip',47,877)
  cells=noise(t,t.nodes['Texture Coordinate'].outputs['UV'],15.,5.,'Dry edges',-204,667)
  spots=ramp(t,cells,.41,.67,.0,.91,'Speckling',23,642)
  heat=mathn(t,'MULTIPLY',tip,spots,'Dry tissue',271,802)
  age=value(t,'Spring • edge',[(415,0.),(488,.01),(502,.26),(516,.83),(532,.88),(691,0.)],50,1186)
  edge=mathn(t,'MULTIPLY',heat,age,'Spent ends',490,888)
  dye=mix(t,edge,fuller,(.442,.191,.093,1.),'Bruising',891,611)
  bs.inputs['Coat Weight'].default_value=.081;bs.inputs['Coat Roughness'].default_value=.43
  bs.inputs['Emission Strength'].default_value=.147 if outer else .19
  tint(m,dye,True)
 if m.name=='Bark • cinnamon shoot':
  coord=node(t,'ShaderNodeTexCoord','Skin',-1388,1503).outputs['Object']
  u=vec(t,'MULTIPLY',coord,(1.0,1.0,2.2),'Small pore spacing',-1057,1593)
  dots=node(t,'ShaderNodeTexVoronoi','Lenticels',-773,1658,('Vector',u),('Scale',112.))
  spot=ramp(t,dots.outputs['Distance'],.08,.224,.66,.0,'Corked pores',-467,1580)
  base=bs.inputs[0].links[0].from_socket
  tint(m,mix(t,spot,base,(.69,.537,.338,1.),'Twig freckles',819,1383))
  relief(bs,spot,.23,.00035,'Young lenticels')
# Each blade keeps its own midline, margins and vein attachments as it twists.
def blade(o,i):
 for rank,k in enumerate(o.data.shape_keys.key_blocks):
  a=ar(k.data);t=np.clip((a[:,0]-.0265)/.154,0.,1.)
  m=np.interp(t,np.linspace(0,1,13),a[:91].reshape(13,7,3)[:,3,1])
  x=a[:,1]-m;w=np.minimum(1.,np.abs(x)/.032)
  a[:,1]+=x*(.083*np.sin(2*pi*(t-.51))+.08*(t-.38))
  a[:,2]+=w*(.00127*np.sin(t*25+i*.56+x*11)-.00063*np.cos(t*39+i+x*24))+.0067*sin(i*2.36)*t**2
  a[:,2]+=.0119*w*w*t**1.2*(.16+sin(i*.82))-.0061*t**8
  a[:,1]+=.0053*t**2*sin(i*1.22)
  put(k.data,a)
  if rank==0:put(o.data.vertices,a)
 o.data.update()
ivory=mat('Anthers • old cream',(.971,.722,.281),.581,.21)
rose=mat('Stamens • coral filaments',(.641,.122,.110),.53,.13)
pith=mat('Carpels • new centre',(.456,.489,.121),.44,.2)
def shape(ob,name,coords,dates):
 key=ob.shape_key_add(name=name,from_mix=False);put(key.data,coords)
 for base in [0,365]:
  for fr,v in dates:key.value=v;key.keyframe_insert('value',frame=fr+base)
 return key
def cup(o,i):
 # Re-articulate three ranks over the existing double-sided tepal topology.
 # A change in opening angle at the base is different from shrinking the cup.
 ks=o.data.shape_keys.key_blocks
 spread=np.zeros_like(ar(ks[0].data));late=spread.copy()
 for rank,k in enumerate(ks):
  a=ar(k.data);petals=a[:1134].reshape(9,2,9,7,3)
  origin=a[1152:1160].mean(0);t=np.arange(9)[None,:,None]/8.;x=np.linspace(-1,1,7)[None,None,:]
  for j,T in enumerate(petals):
   phase=j*2.4+i*1.836
   aim=T[0,5,3,:2]-origin[:2];aim/=np.linalg.norm(aim)
   side=np.array([-aim[1],aim[0]])
   base=T[:,0:1,3:4].copy()
   w=T-base;u=w[:,:,:,:2]@aim;across=w[:,:,:,:2]@side
   factor=.40 if rank==1 else 1.
   # Soften the oblique bevel at each broad tip. Preserve a spoon-like rim.
   v=w[:,:,:,2].copy()
   v+=factor*(.00235*np.sin(5*x+phase)*t**5+.0072*sin(phase)*t**3+.0069*x*sin(i*.954+j)*t**2)
   v[:,-1,:]=.56*v[:,-1,:]+.44*v[:,-1,3:4]-.0050*x[:,0,:]**2
   u+=factor*(.0021*np.cos(4.4*x+phase)*t**4+.0041*np.sin(7*t+phase)*x**2)
   # The outer whorl is lower. Alternating flowers hold a taller goblet.
   angle=factor*(.029+.076*sin(i*1.64)+.078*cos(phase)+.093*(1-j%3))
   angle=angle*(.16+.84*t**1.8)
   uu=u*np.cos(angle)+v*np.sin(angle);vv=v*np.cos(angle)-u*np.sin(angle)
   across*=(1.+.082*np.sin(phase+t*4.)+.028*x)
   across+=.0055*t**2*sin(phase*.79)
   # Round a spade-shaped tip from axial width before the final smoothing.
   across[:,-1,:]=.87*across[:,-1,3:4]+.13*across[:,-1,:]+x[:,0,:]*np.ptp(across[:,-2,:],axis=1)[:,None]*.253
   uu[:,-1,:]=.71*uu[:,-1,3:4]+.29*uu[:,-1,:]-.0029*x[:,0,:]**2
   uu[:,-2,:]=.83*uu[:,-2,:]+.085*(uu[:,-1,:]+uu[:,-3,:])
   vv[:,-1,:]=.76*vv[:,-1,3:4]+.24*vv[:,-1,:]-.0041*x[:,0,:]**2
   T[:,:,:,:2]=base[:,:,:,:2]+uu[...,None]*aim+across[...,None]*side
   T[:,:,:,2]=base[:,:,:,2]+vv
   if rank==0:
    delta=spread if j%3!=2 else late
    slot=delta[:1134].reshape(9,2,9,7,3)[j]
    ang=(.218 if j%3==0 else .121 if j%3==1 else .086)*(.71+.284*sin(phase))*(.25+.75*t)
    slot[:,:,:,:2]=((np.cos(ang)-1)*uu+vv*np.sin(ang))[...,None]*aim
    slot[:,:,:,2]=(np.cos(ang)-1)*vv-uu*np.sin(ang)
  # Sweep the pollen-bearing outer stamens away from the green centre.
  stem=a[1176:].reshape(37,3,4,3)
  for j,w in enumerate(stem):
   d=w[1,:,:2].mean(0)-origin[:2];d/=np.linalg.norm(d)
   w[1:,:,:2]+=np.array([.0049,.0088])[:,None,None]*(1.-j/42.)*d
   w[2,:,2]+=.0021*sin(j*.76+i*.61)
  put(k.data,a)
  if rank==0:put(o.data.vertices,a)
 o.data.materials.append(ivory);o.data.materials.append(rose);o.data.materials.append(pith)
 for poly in o.data.polygons:
  j=min(poly.vertices)
  if j>=1176:poly.material_index=4 if (j-1176)%12>=4 else 5
  elif j>=1152:poly.material_index=6
 a=ar(ks[0].data)
 shape(o,'Outer flare',a+spread,[(415,0.),(474+i*1.37,0.),(485+i*1.17,1.),(525,1.),(553,0.)])
 shape(o,'Inner whorl',a+late,[(415,0.),(481+i*1.32,0.),(494+i*1.14,1.),(526,1.),(553,0.)])
 o.data.update()
# A split, downy cap over the existent spur. Keep original vertices and faces
# intact on one side; duplicate just the two seam columns on the opposite edge.
import bmesh
felt=mat('Perule • backlit fibres',(.433,.352,.248),.87,.677)
pearl=mat('Perule • silver hairs',(.671,.556,.387),.93,.7)
shell=bpy.data.materials['Bud • soft silver casing']
bt=shell.node_tree;bs0=bt.nodes['Principled BSDF']
skin=node(bt,'ShaderNodeTexCoord','Fogged surface',-1174,-844).outputs['Generated']
q=vec(bt,'MULTIPLY',skin,(5.3,5.3,1.),'Fine longitudinal scales',-946,-817)
mottle=noise(bt,q,9.,3.4,'Silvery scales',-717,-828)
coat=mix(bt,mottle,(.123,.058,.027,1.),(.465,.366,.216,1.),'Buff and silver',-377,-812)
bind(bt,bs0,'Base Color',coat);bs0.inputs['Sheen Weight'].default_value=.41
def perule(o,i):
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();o.data.materials.append(felt);o.data.materials.append(pearl)
 vv=list(bm.verts);a=np.array([v.co[:]for v in vv[:50]]).reshape(5,10,3)
 mid=a.mean(axis=1,keepdims=True)
 # Individually tilted, plump terminal buds, not uniformly shaped capsules.
 a=mid+(a-mid)*np.array([1.17,1.17,1.0])
 phase=i*.943
 for j in range(5):
  for k in range(10):
   a[j,k,:2]+=.00069*sin(j*.47+k*.63+i)*np.array([cos(phase),sin(phase)])
   vv[j*10+k].co=a[j,k]
 normals=np.cross(a[0,0]-a[0,5],mid[-1,0]-mid[0,0]);normals/=np.linalg.norm(normals)
 if np.dot(a[1,3]-mid[1,0],normals)<0:normals*=-1
 mapping={}
 for j in range(5):
  for k in (0,5):
   mapping[vv[10*j+k]]=bm.verts.new(a[j,k])
 # Duplicate seam before preserving the two open half shells.
 halves={}
 gone=[];new=[]
 for f in list(bm.faces):
  if f.material_index!=0:continue
  slots=[v.index%10 for v in f.verts]
  neg=any(k>5 for k in slots)
  if len(slots)>6:
   # The old top and lower cap used one ten-sided face. Split each on
   # the same seam to keep it from stretching between the two halves.
   gone.append(f)
   new.append([v for v in f.verts if v.index%10<=5])
   new.append([mapping.get(v,v)for v in f.verts if v.index%10>=5 or v.index%10==0])
   continue
  if neg:
   r=[mapping.get(v,v)for v in f.verts]
   if r!=list(f.verts):gone.append(f);new.append(r)
  for v in f.verts:
   halves[mapping.get(v,v) if neg else v]=-1 if neg else 1
 for f in gone:bm.faces.remove(f)
 for vs in new:
  f=bm.faces.new(vs);f.material_index=0
 for f in bm.faces:
  f.smooth=True
 # Short, uneven guard hairs lean up towards the point. Fine silhouette detail
 # lives in the shared library itself and therefore appears in the actual tree.
 growth=mid[-1,0]-mid[0,0];growth/=np.linalg.norm(growth)
 for _ in range(981):
  along=g.uniform(.09,3.97);u=int(along);r=along-u
  az=g.uniform(0,10);v=int(az);q=az-v
  pnt=(a[u]*(1-r)+a[u+1]*r);base=pnt[v]*(1-q)+pnt[(v+1)%10]*q
  d=base-pnt.mean(0);d/=np.linalg.norm(d);wing=np.cross(growth,d)
  h=g.uniform(.00052,.00165)
  root=base-d*.000095;tip=root+(d*.54+growth*.84+wing*g.normal(0.,.19))*h
  span=wing*g.uniform(.000073,.000165)
  tri=[bm.verts.new(q)for q in [root-span,root+span,tip]]
  for z in tri:halves[z]=1. if v<5 else -1.
  f=bm.faces.new(tri);f.material_index=3 if g.random()<.31 else 2
 bm.verts.index_update();bm.verts.ensure_lookup_table()
 delta=np.zeros((len(bm.verts),3))
 for v,h in halves.items():
  z=np.clip((v.co.z-.009)/.024,0.,1.)
  delta[v.index]=normals*(.014*h*z**1.5)-growth*.005*z**2
 bm.to_mesh(o.data);bm.free();o.data.update()
 o.shape_key_add(name='Closed perule',from_mix=False)
 day=49+4.5*i
 shape(o,'Perule parting',ar(o.data.vertices)+delta,[(415,0.),(414+day-5,0.),(414+day+2,1.),(525,1.),(545,0.)])
for ob in list(bank.objects):
 if ob.name.startswith(('Blade ','Cup ','Bud ')):
  i=int(ob.name.split()[1])
  if ob.name.startswith('Blade '):blade(ob,i)
  elif ob.name.startswith('Cup '):cup(ob,i)
  else:perule(ob,i)
for sc in (s,p):
 for ob in sc.objects:
  if ob.type=='MESH' and 'start' in ob.data.attributes and ('casing' in ob.name or 'Young tips' in ob.name):
   add(ob,'form',np.clip(np.rint((attr(ob,'start')-49.)/4.5),0,5))
flowers.nodes['Spring opening'].inputs[1].default_value=-2.45
log('Detail on old organ bank')

# A small proportion of successful flowers keep a fruiting spur through the
# summer. Irregular follicles carry a slit, two lips and an exposed aril.
def aggregate():
 bankfruit=bpy.data.collections.new('Fruit • knobbly follicles');bank.collection.children.link(bankfruit)
 shell=mat('Pericarp • green changing to russet',(.19,.26,.047),.612,.36)
 shell2=mat('Pericarp • ochre cheek',(.28,.34,.056),.67,.22)
 core=mat('Core • cork seam',(.131,.059,.026),.72)
 scarlet=mat('Seeds • orange-red sarcotesta',(.693,.034,.007),.341)
 for j,m in enumerate([shell,shell2,scarlet]):
  t=m.node_tree;bs=t.nodes['Principled BSDF']
  co=node(t,'ShaderNodeTexCoord','Skin',-1452,132).outputs['Generated']
  grit=noise(t,co,31.,4.2,'Pitted skin',-1146,144)
  if j<2:
   flush=value(t,'Fruit • ripening',[(415,0.),(589,.074),(642,.58),(668,.93),(705,1.),(779,1.)],-1069,556)
   mature=mix(t,flush,bs.inputs['Base Color'].default_value[:],(.318,.087,.051,1.)if j==0 else (.462,.195,.087,1.),'Ripening',-771,559)
   spots=ramp(t,grit,.37,.668,.832,.182,'Bloom flecks',-773,270)
   col=mix(t,spots,mature,(.68,.505,.44,1.),'Small scales',-442,638,'MULTIPLY')
   bind(t,bs,'Base Color',col);relief(bs,grit,.49,.00075,'Cuticle')
  else:
   bs.inputs['Coat Weight'].default_value=.38;bs.inputs['Coat Roughness'].default_value=.32
 # Each model's two poses are authored together, from the same material rings.
 def fruit(j):
  vr=[];op=[];faces=[];mats=[]
  def tube(loops,material,opened=None,cap=True):
   start=len(vr);n=len(loops[0]);m=len(loops)
   for a,b in zip(loops,opened if opened is not None else loops):vr.extend(a);op.extend(b)
   for k in range(m-1):
    for h in range(n):
     i=start+k*n+h;l=start+k*n+(h+1)%n
     faces.append((i,l,l+n,i+n));mats.append(material)
   if cap:
    faces.extend([tuple(range(start+n-1,start-1,-1)),tuple(range(start+(m-1)*n,start+m*n))]);mats.extend([material,material])
  def ring(center,X,Y,N=8):
   angles=np.arange(N)[:,None]*(2*pi/N)
   return center+np.cos(angles)*X+np.sin(angles)*Y
  def pt(t):
   return np.array([.006*sin(2.1*t+j)*t+.005*t,.009*sin(3.7*t+j)*t,.014+.100*t])
  z=np.array([0.,0.,1.])
  stem=[ring([.0,0.,-.004],np.array([.003,.0,0]),np.array([0,.003,0.]))]
  for u in np.linspace(0,1.0,17):
   r=(.0056+.0046*math.sin(u*pi))*(1.-.67*u**5)
   stem.append(ring(pt(u),np.array([r,0.,0]),np.array([0.,r,0.])))
  tube(stem,2)
  for k in range(31):
   a=2.39996*k+j+g.uniform(-.19,.19);u=(k+.7)/32.
   radial=np.array([cos(a),sin(a),0.]);side=np.array([-sin(a),cos(a),0.])
   b=pt(u);r=(.0045+.0057*sin(pi*u)**.7)*g.uniform(.72,1.12)
   fertile=(k+2*j)%5==0 or k in (9,21)
   if fertile:r*=1.13
   for side_ in (-1,1):
    loops=[];flared=[];amp=(.007 if fertile else .0022)
    for t in np.linspace(-.98,.98,8):
     size=(max(.0,1.-t*t)**.46)
     m=b+radial*(r*(1.055+.43*t))+side*side_*r*.374*size+z*(.009*t+.0039)
     flap=ring(m,radial*size*r*.82,side*r*.399*size,7)
     loops.append(flap)
     flared.append(flap+(side*side_*amp+radial*.0014)*(size**.54))
    tube(loops,(k//2)%2,flared)
   if fertile:
    loops=[];flared=[]
    for t in np.linspace(-.99,.99,9):
     size=(1.-t*t)**.5
     m=b+radial*(.0089+.0017*t)+z*(.0052*t+.003)
     seed=ring(m,radial*size*.00328,side*size*.00363,9)
     loops.append(seed);flared.append(seed+radial*(r*1.18)+z*(-.0036+.001*sin(k)))
    tube(loops,3,flared)
  me=bpy.data.meshes.new(f'Aggregate • {j}')
  me.from_pydata(np.array(vr).tolist(),[],faces);me.update()
  ob=bpy.data.objects.new(f'Fruit {j:02} • split follicles',me);bankfruit.objects.link(ob)
  ob.location=(1.48,j*.17,0.)
  for m in [shell,shell2,core,scarlet]:me.materials.append(m)
  me.polygons.foreach_set('material_index',np.array(mats,dtype='i'))
  me.polygons.foreach_set('use_smooth',np.ones(len(mats),dtype=bool))
  ob.shape_key_add(name='Immature fruit',from_mix=False)
  shape(ob,'Opening follicles',np.array(op),[(415,0.),(633+7*j,0.),(651+7*j,.67),(666+7*j,1.),(755,1.),(777,0.)])
  me.update()
 for j in range(3):fruit(j)
 t=newgeom('After the cup • sparse fruits')
 inp=node(t,'NodeGroupInput','Fertile terminals',-1343,1943)
 year=life_curve(t);day=on_day(t)
 d=mathn(t,'SUBTRACT',day,att(t,'formed',-1822,109),'Days after flower',-1572,407)
 rise=ramp(t,d,0.,80.,0.,1.,'Expanding aggregate',-1353,497)
 drop=ramp(t,day,286.,314.,1.,0.,'Husk shed',-1322,-77)
 a=mathn(t,'MULTIPLY',rise,drop,'Attached fruit',-1058,478)
 grown=mathn(t,'MULTIPLY',a,att(t,'size',-903,737),'Fertility',-583,790)
 size=mathn(t,'MULTIPLY',grown,0.,'Established',-311,987)
 year_gate(t,year,size.node,1)
 visible=mathn(t,'GREATER_THAN',size,.001,'Visible',-32,1073)
 coll=node(t,'GeometryNodeCollectionInfo','Fruiting organs',-614,382,('Collection',bankfruit),('Separate Children',True),('Reset Children',True))
 slope=vec(t,'SCALE',att(t,'lean',-800,-506,True),rise,'Seasonal weight',-577,-414)
 axis=vec(t,'ADD',slope,att(t,'axis',-725,-134,True),'Weighted pedicel',-315,-31)
 z=node(t,'GeometryNodeInstanceOnPoints','Receptacle',549,1470,('Points',inp.outputs[0]),('Instance',coll.outputs[0]),('Pick Instance',True),('Instance Index',att(t,'form',-201,559)),('Selection',visible),('Scale',size),('Rotation',axis))
 node(t,'NodeGroupOutput','Field fruit',914,1471,(0,z.outputs[0]))
 putfield(t)
 for sc in [s,p]:
  F=sc.objects[('' if sc==s else 'P / ')+'Flower • before leaves'];birth=attr(F,'first spring')
  pool=np.flatnonzero(birth<22.75);g.shuffle(pool)
  ids=np.unique(np.r_[np.array([1643,558,542,594],dtype=int) if sc==s else np.empty(0,dtype=int),pool[:24 if sc==s else 12]])
  n=len(ids);a=carrier(F,('Field / ' if sc==s else 'Profile / ')+'Fruit set',ar(F.data.vertices)[ids])
  keymatch(a,F,ids)
  for k,q in [('axis',xyz(F,'axis')[ids]),('form',np.arange(n)%3),('size',g.uniform(.84,1.19,n)),
   ('first spring',np.maximum(13.,np.ceil(birth[ids])+.54)),('last spring',np.full(n,38.)),('formed',np.maximum(105.,attr(F,'end')[ids]+.8)),('lean',g.uniform([-.24,-.21,0],[.29,.26,.17],(n,3))),('terminal index',ids)]:add(a,k,q)
  putgn(a,t,'Late summer • original flower sites')
  log('Fruit set',sc.name,n)
aggregate()

# Follow the season in the existing meadow without replacing the sky, grass
# or ground. The camera sees the original 2K HDRI; this is an animated
# scattering and daylight colour study, not a second sky plate.
def weather():
 def dates(curve):
  midsummer=next(v for d,v in curve if d==182)
  return [(1,midsummer),(231,midsummer)]+[(49+d,v)for d,v in curve if d>182]+[(414+d,v)for d,v in curve]+[(779+d,v)for d,v in curve]
 def channel(t,label,vals,x,y):
  n=node(t,'ShaderNodeValue','Atmosphere • '+label,x,y)
  keyed(n.outputs[0],dates(vals))
  return n.outputs[0]
 def cold(t,x,y):return channel(t,'Cold season',[(1,1.),(38,.89),(66,.48),(98,.38),(131,.11),(182,0.),(231,.0),(264,.12),(287,.26),(315,.71),(365,1.)],x,y)
 def amber(t,x,y):return channel(t,'Dry season',[(1,.14),(51,.17),(98,.058),(154,.0),(182,0.),(234,.092),(266,.47),(294,.79),(315,.64),(350,.18),(365,.14)],x,y)
 t=s.world.node_tree;sky=t.nodes['Meadow 2 • Sergej Majboroda'].outputs[0]
 chilled=cold(t,-1255,-571);dusk=amber(t,-1257,-908)
 veil=node(t,'ShaderNodeHueSaturation','Winter meadow',-1006,-465,('Saturation',.22),('Value',.975),('Fac',chilled),('Color',sky))
 shift=mix(t,chilled,veil.outputs[0],(.83,.9,1.19,1.),'Low blue light',-754,-573,'MULTIPLY')
 sep=node(t,'ShaderNodeSeparateColor','Leaf tones',-1013,-1170,(0,sky))
 canopy=mathn(t,'SUBTRACT',sep.outputs[1],sep.outputs[2],'Meadow green',-781,-989)
 drift=ramp(t,canopy,.002,.079,0.,1.,'Keep the blue sky',-567,-1013)
 change=mathn(t,'MULTIPLY',dusk,drift,'Along the orchard',-344,-1002)
 rays=mix(t,change,shift,(1.38,.88,.616,1.),'Warm thicket',-128,-798,'MULTIPLY')
 bind(t,t.nodes['Clearing'],0,rays)
 bind(t,t.nodes['Diffuse sky ceiling'],0,rays)
 for m in bpy.data.materials:
  if not m.name.startswith(('Damp bank','Meadow •')):continue
  t=m.node_tree;stem=m.name.startswith('Damp bank');b=t.nodes['Principled BSDF']
  a=b.inputs['Base Color'];base=a.links[0].from_socket if a.links else a.default_value[:]
  warm=mix(t,amber(t,-553,-1384),base,(1.29,.95,.61,1.),'Brushed gold',-298,-1203,'MULTIPLY')
  cool=cold(t,-533,-1794)
  faded=node(t,'ShaderNodeHueSaturation','Winter sward',-41,-1223,('Saturation',.39),('Value',.833),('Fac',cool),('Color',warm))
  straw=mix(t,cool,faded.outputs[0],(1.08,.91,.84,1.),'Dry thatch',201,-1039,'MULTIPLY')
  tint(m,straw,stem)
 sun=s.objects['Raking daylight'];rot=sun.rotation_euler.copy()
 for y0,tilt,warm,radiance in [
  (1,1.185,(1.,.935,.827),2.84),(45,1.11,(1.,.916,.793),3.25),(77,.932,(1.,.892,.799),3.88),
  (121,.855,(1.,.93,.879),4.08),(182,float(rot.x),(1.,.89,.735),3.75),
  (247,1.02,(1.,.877,.692),3.34),(287,1.16,(1.,.779,.522),3.68),
  (318,1.218,(1.,.839,.727),3.29),(365,1.185,(1.,.935,.827),2.84)]:
  for f in ([1,231] if y0==182 else [])+([49+y0] if y0>182 else [])+[414+y0,779+y0]:
   sun.rotation_euler.x=tilt;sun.keyframe_insert('rotation_euler',index=0,frame=f)
   sun.data.color=warm;sun.data.energy=radiance
   sun.data.keyframe_insert('color',frame=f);sun.data.keyframe_insert('energy',frame=f)
weather()

# A few macro cameras study the very same scion at actual scale. The offsets
# are keyed every third day, with slight residual wind in frame. They follow
# a mature branch in the first survey, not a separately staged organ.
def region(name,site,bearing,span,centre,stop,focus=0.,start=414,finish=779):
 F=s.objects['Flower • before leaves'];a=ar(F.data.vertices)[site];pos=F.matrix_world@V(a)
 c=s.camera.copy();c.data=s.camera.data.copy()
 c.animation_data_clear();c.data.animation_data_clear()
 c.name=c.data.name=name;s.camera.users_collection[0].objects.link(c)
 for k in list(c.keys()):del c[k]
 c['station']=site;c['source']=F.name;c['area']='Mature survey, frames 414–779'
 c.data.type='PERSP';c.data.sensor_width=36.;c.data.sensor_fit='HORIZONTAL'
 c.data.lens=101;c.data.clip_start=.004;c.data.clip_end=320.;c.data.dof.use_dof=True
 v=V(bearing).normalized();distance=span*c.data.lens/c.data.sensor_width
 c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 c.data.dof.focus_distance=distance+focus;c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
 for t in range(start,finish+4,3):
  w=sin(a@np.array([.207,-.078,.076])+t*.042)*V((.0067,.0013,.0))
  w+=sin(a@np.array([.71,.276,-.19])+t*.118)*V((.0028,-.0015,.0))
  w+=sin(a@np.array([-.43,-.16,.39])+t*.069)*V((-.0012,.0031,.0))
  w*=max(.0,a[2]-.144)*(.79+.255*sin(a@np.array([.117,.041,.075])+t*.016))
  c.location=pos+V(centre)+v*distance+F.matrix_world.to_3x3()@w*.91
  c.keyframe_insert('location',frame=t)
 return c
region('Silk • 558 / bud',558,(.58,-.94,.27),.108,(.005,-.006,.019),15.)
region('First light • 558 / flower',558,(.58,-.94,.34),.476,(.028,-.024,.115),8.5,-.018)
region('Anthers • 558 / heart',558,(.54,-.72,1.35),.361,(.017,-.012,.115),13.,.0)
region('Embers • 558 / fruit',558,(.58,-.94,.27),.226,(.019,-.011,.058),12.,-.008)
region('August • 1643 / fruit',1643,(.044,-.93,.23),.229,(-.008,.013,.059),12.,-.005)
region('Crown • 1643 / flower',1643,(-.27,-.92,.54),.423,(-.022,.029,.097),8.2,-.011)
# Keep annual playback on the original Years camera, wherever it was active.

counts=relay()
# Locate each season by year in both views. These markers never change camera.
for sc in (s,p):
 sc['Edition']='A Year at a Time / Magnolia • 01'
 sc['Previous native SHA256']=CHECK;sc['Git source']=REF
 sc['Annual season clock']='1–961 previous survey. 1145–9904: Jan 1 of summer 2 to Dec 31 of summer 25. Frame = 1144 + (year − 2) × 365 + day.'
 sc['Calendar channels']=json.dumps(counts)
 sc.frame_end=END;sc.render.filepath='//renders/'+('Years-' if sc==s else 'Mirror-')
 for y in range(2,26):
  for d,k in [(1,'Midwinter'),(77,'Cup season'),(182,'Summer'),(287,'Turn')]:
   sc.timeline_markers.new(f'{y:02} · {k}',frame=calendar(y,d))
 sc.frame_set(485)
text=bpy.data.texts['00  READ ME'];notes=text.as_string();text.clear();text.write("""MAGNOLIA × SOULANGEANA    /    A Year at a Time
01  The same open-grown specimen.  04  The trained companion.  03  Editable organs.
Start at 1 for summer-only comparisons, then the mature seasonal studies, as before.
For youth WITH the seasons, jump to 1145, the first of 24 full 365-day years. Scrub or
type 1144 + 365 × (year−2) + day, using years 02...25 and day 1...365. The seasonal
growth clock holds last year's wood through bloom, then releases the next flush in leaf.
During the first mature survey (frames 414–779): Silk, First light, Anthers and Embers
are cameras following one flower site (index 558) in Scene 01. Crown and August follow a
second site (1643). The camera does not affect tree geometry. See README.md for camera suggestions, controls, sampled measurements and limitations.
__________________________________________________________________________________
"""+notes)
bpy.context.window.scene=s
log('Saving',END)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Almanac.blend'),compress=True)
log('Done')

