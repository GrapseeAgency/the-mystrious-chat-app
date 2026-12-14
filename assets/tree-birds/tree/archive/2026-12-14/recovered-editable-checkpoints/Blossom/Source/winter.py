"""Winter Wood / Yoshino. Restore the missing winter study on the published editable A Flower Opens.
blender -b INPUT.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/winter.py -- OUTPUT.blend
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
assert sha==('687f76ac6a309bea655eb609d2b7d2d90c2f45a12ec108efaa4b784e078a6f79' if portrait else '27a61105d71e2bead3035d611fe31ab5720b758c534f477b4db22efd50048d2d')
assert S['collar_sites']==12 and S['throat_revision']
S['main_base']='1478f3051fab09f2ac8391cddd7599f10ede77ed';S['previous_hash']=sha
S['revision']='Winter Wood | the first leaf beneath its scales'; S.name='Winter Wood / '+('Portrait' if portrait else 'Yoshino')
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
# Ten protective scales and two folded leaf primordia share the same cushion.
# Their sealed surfaces widen and recurve in four separate stages.
def blade_material(title,color,edge,rough):
 m,p=mat(title,color,rough)
 chart=attr('fold_map',True);u,t,w=components(chart)
 freckle=noise(scale3(chart,(2.4,.88,.21)),14,3.3)
 vein=noise(scale3(chart,(4,.52,.38)),5,4)
 f=add(mul(.39,freckle),mul(.59,vein))
 tint=mix(f,tuple([c*.48 for c in color]+[1]),tuple([c*1.64 for c in color]+[1]))
 border=mathop('MAXIMUM',abs_(u),t)
 col=mix(ramp(border,[(.83,0),(.985,.67)],'Thinned outer tissue'),tint,(*edge,1))
 mid=ramp(abs_(u),[(.0,1.),(.09,0.)],'Raised midline')
 finish(p,col,add(f,mul(mid,.52)),48);return m
husk=blade_material('Scale | chestnut',(.127,.027,.013),(.603,.273,.086),.378)
resin=blade_material('Scale | aged amber',(.212,.057,.022),(.671,.365,.179),.448)
silk=blade_material('Scale | pale underlayer',(.331,.165,.056),(.784,.541,.217),.519)
shoot=blade_material('Fold | bronze green',(.235,.32,.051),(.707,.509,.125),.421)
base=blade_material('Bud | leaf cushion',(.191,.074,.032),(.295,.149,.021),.521)
collection=D.collections.new('J | Dormant scales and first folds')
D.collections['90 | Editable organ library • unhide to edit'].children.link(collection)
def template(i):
 phase=i%4;year=1+i//4
 seed=np.random.default_rng(1729+i)
 tables=seed.uniform(-1,1,size=(12,5))
 X,Vn=12,20
 f=[];tags=[];matids=[];chart=[]
 def face(ids,tag,ma):
  f.append(tuple(ids));tags.append(tag);matids.append(ma)
 # The contact ring of each layer is inside the ellipsoidal bud base.
 # Boundary faces use a continuous top edge back onto the other side.
 for j in range(12):
  a=j*2*X*Vn;ma=(j%2 if j<7 else 2 if j<10 else 3)
  for k in range(Vn):
   for u in [*np.linspace(-1,1,X),*np.linspace(1,-1,X)]:chart.append((u,k/(Vn-1),j+.21*phase))
  for k in range(Vn-1):
   for t in range(2*X):
    s=a+k*2*X;v=s+t;w=s+(t+1)%(2*X);face([v,w,w+2*X,v+2*X],j+1,ma)
  face(range(a+2*X-1,a-1,-1),j+1,ma);b=a+2*X*(Vn-1);face(range(b,b+2*X),j+1,ma)
 a=12*2*X*Vn
 for k in range(23):
  for u in range(12):chart.append((cos(u*pi/6),k/22,13.))
 for k in range(22):
  for u in range(12):
   p=a+k*12+u;q=a+k*12+(u+1)%12
   if k*12+u<232:face((p,q,q+12),0,4);face((p,q+12,p+12),0,4)
   else:face((p,q,q+12,p+12),0,4)
 face(range(a+11,a-1,-1),0,4);face(range(a+264,a+276),0,4)
 assert len(f)==5994
 def geo(stage):
  swell,splay,show,spent=[(0,0,0,0),(1,.13,.04,0),(1,.56,.35,0),(1,1,1,.09),(.55,1,.49,1)][stage]
  pts=[]
  U=np.linspace(-1,1,X)
  t=np.linspace(0,1,Vn)[:,None];u=np.r_[U,U[::-1]][None,:];outer=np.r_[np.ones(X),-np.ones(X)][None,:]
  for j,(u0,u1,u2,u3,u4) in enumerate(tables):
   leaf=j>=10;w=j/10.;psi=j*2.399963+phase*.90+.16*u0
   if leaf:psi=9*2.399963+phase*.90+(j-10)*pi
   z0=.27+.038*j;L=(3.35+2.35*w+.15*u2)*(1+.11*swell)
   part=splay**(1.+w*.83)
   if not leaf:
    # The sides of each scale wrap around its neighbours. The free tip
    # bends back progressively while the embedded heel remains fixed.
    length=L*(1.-.17*part-.22*spent)
    shape=np.maximum(np.sin(t**.78*pi),.0)
    hoop=(1.41-.61*w+.06*u1)*(1+.21*swell)
    r=(.47-.34*w)*(1.-t)+hoop*shape**.76+.013
    r+=part*t**1.74*(2.18+.37*u3-.63*w)+spent*.56*t
    r=r+outer*.026+.024*np.cos(u*pi*2.9+.21*u3)*shape+.015*np.sin(t*9.+u*4.+j)*shape
    theta=psi+u*(1.18+.17*u0)*(.10+.9*shape**.39)/(1+1.32*t*part)+.11*u3*t+.11*t*t*u1
    z=z0+t*length-.195*u*u*shape-.44*part*t**7*(1+.63*u2)-1.65*spent*t**3
    x=r*np.cos(theta);y=r*np.sin(theta)
   else:
    # A small pair of folded blades, not a second set of mature leaves.
    b=np.maximum(np.sin(t*pi),.0)**.78
    a1=.12+.05*u0+.63*show*t+.34*spent*t
    width=(.19+.066*u1+.89*show)*b+.011
    r=.068+t**1.45*(.02+.84*show+.28*spent)+.023*outer+np.abs(u)*width*np.cos(a1)
    wing=u*width*np.sin(a1)
    x=r*cos(psi)-wing*sin(psi);y=r*sin(psi)+wing*cos(psi)
    z=z0+t*(4.05+1.14*swell+3.13*show-.27*(j-10))-.35*u**2*b-.52*show*t**5+.017*b*np.cos(u*17+18*t)
   q=np.stack((x,y,z),axis=2).reshape(-1,3)
   q[:,0]+=(.008*u4+.023)*(q[:,2]**1.55)
   pts.extend(q.tolist())
  for k in range(23):
   lat=-1.47+2.94*k/22
   for u in range(12):
    a=u*pi/6;r=.77*cos(lat)*(1+.067*swell+.059*cos(3*a+.5*i))
    pts.append((r*cos(a),r*sin(a),.373+.677*sin(lat)))
  q=np.array(pts)*.001
  assert len(q)==6036 and np.isfinite(q).all()
  return q
 label='Scale %02d | '%i+('spring shoot' if year==1 else 'second spring')
 m=D.meshes.new(label);ob=D.objects.new(label,m);collection.objects.link(ob)
 ob['origin']='A Flower Opens • Scale | resting leaf bud';ob['phase_days']=[0,-6,6,12][phase]
 m.from_pydata(geo(0).tolist(),[],f);m.update()
 for material in (husk,resin,silk,shoot,base):m.materials.append(material)
 m.polygons.foreach_set('use_smooth',np.ones(len(f),'?'));m.polygons.foreach_set('material_index',np.array(matids,'i'))
 prop(m,'fold_map','FLOAT_VECTOR','POINT',chart);prop(m,'sheath','INT','FACE',tags)
 ob.shape_key_add(name='Closed',from_mix=False)
 onset=(1387 if year==1 else 1629)+ob['phase_days']
 d=[-20,-6,0,5,11,20]
 for stage,name in enumerate(['Swelling','Edges lift','First folds','Spent scales'],1):
  q=ob.shape_key_add(name=name,from_mix=False);q.data.foreach_set('co',geo(stage).astype('f').ravel())
  for ix in range(stage-1,min(stage+2,5)):
   q.value=1. if ix==stage else 0.;q.keyframe_insert('value',frame=onset+d[ix])
 for fc in m.shape_keys.animation_data.action.fcurves:ease(fc)
 return ob
forms=[template(i)for i in range(8)]
def nearest(t,year):
 return int(np.argmin(np.abs(np.array([0,-6,6,12])+(1387 if year==1 else 1629)-t)))
def gattr(name,ty='FLOAT'):
 n=mk('GeometryNodeInputNamedAttribute',name);n.data_type=ty;n.inputs['Name'].default_value=name
 return n.outputs['Attribute']
def smooth(x,a,b):
 n=mk('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';put(n.inputs[0],x);put(n.inputs[1],a);put(n.inputs[2],b);return n.outputs[0]
for yr in (1,2):
 ob=D.objects['Renewal | resting tips '+str(yr)];m=ob.data
 # Long shoots and spur mothers are interleaved. Match the next spur's
 # first growth time to the leaf axil on the shoot that carries it.
 ax={(r[3],r[4]):r[8]for r in rows if r[2]<0}
 times=[];family=[]
 for i,(si,ni)in enumerate(zip(m.attributes['shoot_id'].data,m.attributes['node_id'].data)):
  ij=si.value,ni.value;row=rows[ij[0]]
  t=row[7] if yr==1 else ax.get(ij,row[8]);j=nearest(t,yr)
  times.append(t);family.append(j+4*(yr-1))
 prop(m,'scale_family','INT','POINT',family);prop(m,'budbreak','FLOAT','POINT',times)
 md=ob.modifiers[-1];nodes=md.node_group;seq=0
 assert len(times)==[282,754][yr-1]
 inst=next(n for n in nodes.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints')
 count=len(nodes.nodes)
 for j,n in enumerate(list(nodes.nodes)):n.location=(90+(j%3)*250,620-(j//3)*355)
 lib=mk('GeometryNodeCollectionInfo','Eight folded buds')
 lib.inputs['Collection'].default_value=collection
 lib.inputs['Separate Children'].default_value=True;lib.inputs['Reset Children'].default_value=True
 put(inst.inputs['Instance'],lib.outputs[0]);inst.inputs['Pick Instance'].default_value=True
 put(inst.inputs['Instance Index'],gattr('scale_family','INT'))
 val=nodes.nodes['Value'];val.label='Legacy envelope • retained for reference'
 # Match bud formation to old calendar; allow newly separated scales
 # to persist as the twig emerges instead of disappearing together.
 time=mk('GeometryNodeInputSceneTime').outputs['Frame']
 formation=add(mul(.77,smooth(time,1304 if yr==1 else 1468,1318 if yr==1 else 1554)),mul(.23,smooth(time,1328 if yr==1 else 1554,1364 if yr==1 else 1600)))
 elapsed=sub(time,gattr('budbreak'))
 quiet=sub(1.,smooth(elapsed,6.,19.))
 newscale=mul(formation,quiet)
 put(nodes.nodes['Math'].inputs[0],newscale)
 print('BUD SITES',yr,np.bincount(family).tolist(),min(times),max(times),flush=True)
# Work in ring-local millimetres. Coordinates are inherited axis IDs and
# texture fields in the final wood's rest pose, never screen projections.
m=wood.data;rest=xyz(m.shape_keys.key_blocks[-1].data).reshape(-1,6,3);center=rest.mean(1)
radial=unit(rest-center[:,None])
chart=np.zeros_like(rest);expansion=np.zeros_like(rest);windows=np.zeros_like(rest)
seams=np.zeros(rest.shape[:2]);seasons=np.zeros(rest.shape[:2])
leaf=D.objects['Renewal | petioles and blades'].data
oldLeaves={};fragments={}
for i,(id_,ix) in enumerate(zip(leaf.attributes['shoot_id'].data,leaf.attributes['node_id'].data)):
 k=id_.value,ix.value;fragments.setdefault(k,i)
 if rows[k[0]][2]>=0 and k[1]<=rows[k[0]][6]:oldLeaves.setdefault(k,i)
offsets={};tracks=[];bark=np.zeros((len(m.loops),3))
for j,(a,n,plant,axis,st,wide,first,break1,break2) in enumerate(rows):
 l=a//6;axispos=center[l:l+n];dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(axispos,axis=0),axis=1)*1000)]
 for i in range(n):
  k=l+i;basis=np.arange(6)*pi/3.+j*2.399963
  # Inclusions are positioned in the branch, with full-length grain.
  chart[k,:,0]=np.cos(basis)*1.2+j*3.17;chart[k,:,1]=np.sin(basis)*1.2+j*.17;chart[k,:,2]=dist[i]
  seams[k,:]=dist[i]-dist[first];seasons[k,:]=float(plant>=0 and i<=first)
  offsets[k]=(j,i,dist[i])
  if plant>=0 and i in (first,first+1):
   if i==first:
    expansion[k]=radial[k]*.00049;windows[k,:]=[break1+42,break1+65,break2+21]
   else:
    expansion[k]=radial[k]*.00041;windows[k,:]=[break2+.25,break2+5.,break2+14]
# Branch material attributes are loop-local where scars change from one
# node to the next. Their arc points up, underneath each old petiole.
az={}
for (j,i),p in oldLeaves.items():
 r=rows[j];k=r[0]//6+i
 v=np.array(Euler(leaf.attributes['natural_roll'].data[p].vector).to_matrix()@V((0,0,1)))
 tangent=unit(center[k]-center[k-1]);v=unit(v-tangent*np.dot(tangent,v))
 az[k]=[v,unit(np.cross(tangent,v))]
print('RINGS',len(offsets),len(fragments),len(oldLeaves),flush=True)
assert len(offsets)==4727 and len(fragments)==3973 and len(oldLeaves)==1957
for poly in m.polygons:
 indices=np.array(poly.vertices);top=int(indices.max()//6);a=poly.loop_start
 if top not in az or indices.min()//6==top:
  bark[a:a+len(indices),:]=[0,0,-25]
  continue
 x,y=az[top]
 for k,vi in enumerate(indices):
  r=vi//6
  bark[a+k]=[np.dot(radial[r,vi%6],x),np.dot(radial[r,vi%6],y),offsets[r][2]-offsets[top][2]]
prop(m,'young_skin','FLOAT_VECTOR','POINT',chart)
prop(m,'petiole_scar','FLOAT_VECTOR','CORNER',bark)
prop(m,'year_end','FLOAT','POINT',seams)
prop(m,'older_segment','FLOAT','POINT',seasons)
expansion-=expansion.mean(1,keepdims=True)
prop(m,'scale_seat','FLOAT_VECTOR','POINT',expansion)
prop(m,'growth_window','FLOAT_VECTOR','POINT',windows)
# Layer a reversible radial set on the existing, wind-bound cage. Within
# each of 564 rings the six vectors have zero sum; the pith does not move.
nodes=D.node_groups.new('Renewal | keep the neck of each bud','GeometryNodeTree');seq=0
nodes.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
nodes.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
inp=mk('NodeGroupInput',xy=(-1250,1280));output=mk('NodeGroupOutput',xy=(-420,1280))
mover=mk('GeometryNodeSetPosition','Cambial shoulder',xy=(-740,1280));put(mover.inputs[0],inp.outputs[0]);put(output.inputs[0],mover.outputs[0])
t=mk('GeometryNodeInputSceneTime').outputs['Frame'];a,b,c=components(gattr('growth_window','FLOAT_VECTOR'))
fac=mul(smooth(t,a,b),sub(1.,smooth(t,c,add(c,11.))))
shift=mk('ShaderNodeVectorMath');shift.operation='SCALE';put(shift.inputs[0],gattr('scale_seat','FLOAT_VECTOR'));put(shift.inputs['Scale'],fac);put(mover.inputs['Offset'],shift.outputs[0])
mod=wood.modifiers.new('Cambium | bud necks','NODES');mod.node_group=nodes
wood.modifiers.move(len(wood.modifiers)-1,0)
# Chestnut young wood. Veins and lenticels derive from the growing
# local chart; oxidation is strongest on last season's growth.
prev=m.materials[0];prev.use_fake_user=True
skin,p=mat('Renewal | new cork and petiole traces',(.127,.047,.021),.464);m.materials[0]=skin
v=attr('young_skin',True);z=attr('year_end')
bead=mk('ShaderNodeTexVoronoi','Horizontal lenticels');put(bead.inputs['Vector'],scale3(v,(.64,.64,2.3)));bead.inputs['Scale'].default_value=.72
freckles=ramp(bead.outputs['Distance'],[(.035,.84),(.11,.48),(.15,.04),(.19,0.)],'Young cork')
grain=noise(scale3(v,(1,1,.14)),5.2,4.5);g=noise(v,.9)
patina=mk('ShaderNodeValue','Maturing shoot');clock=patina.outputs[0]
for frame,value in [(1,0.),(1416,.12),(1480,.51),(1540,1.),(1702,1.)]:
 clock.default_value=value;clock.keyframe_insert('default_value',frame=frame)
patina=mul(clock,attr('older_segment'))
f=add(mul(.55,g),mul(.45,grain))
raw=mix(f,(.071,.052,.019,1),(.315,.184,.041,1));browned=mix(f,(.067,.013,.008,1),(.231,.060,.023,1));color=mix(patina,raw,browned)
h=add(mul(.32,grain),mul(.15,g))
color=mix(freckles,color,(.56,.31,.153,1));h=add(h,mul(.23,freckles))
sides,sweep,dist=components(attr('petiole_scar',True))
lower=sub(add(.64,dist),mul(.48,mul(sweep,sweep)))
inside=add(mul(mul(lower,lower),6.7),mul(mul(sweep,sweep),1.68))
scar=mul(ramp(sides,[(.48,0.),(.63,1.)],'Socket side'),ramp(inside,[(.51,.95),(.88,.46),(.99,.0)],'Crescent'))
age=mk('ShaderNodeValue','Leaf fall');age=age.outputs[0]
for frame,value in [(1,0.),(1516,.0),(1542,1.),(1702,.58)]:
 age.default_value=value;age.keyframe_insert('default_value',frame=frame)
scar=mul(age,scar)
color=mix(scar,color,mix(grain,(.255,.091,.037,1),(.684,.421,.219,1)));h=sub(h,mul(.32,scar))
s=add(z,mul(.14,grain))
band=abs_(sub(abs_(add(s,.85)),.69))
ridge=mul(patina,ramp(band,[(.023,.69),(.086,.31),(.159,0.)],'Bud-scale traces'))
color=mix(ridge,color,(.354,.148,.061,1));h=add(h,mul(ridge,.42));finish(p,color,h,121)
wood['winter_skin']=json.dumps(dict(rings=len(offsets),leaf_positions=len(fragments),first_year_leaf_positions=len(oldLeaves),two_year_seats=int((np.linalg.norm(expansion,axis=2).mean(1)>0).sum()),shape_controls=len(m.shape_keys.key_blocks)))
print('SKIN',wood['winter_skin'],flush=True)
if not portrait:
 # A measured living six-vertex patch, not a theatrical duplicate.
 frames=[1456,1490,1515,1522,1530,1542,1555,*range(1567,1703)]
 rig={}
 for tag,node,direction,span in [('winter terminal',7,(.36,-.89,.246),.014),('where a leaf was',3,None,.009),('axillary growth',6,(-.52,-.779,.277),.017),('a year boundary',7,(.21,-.81,-.27),.023)]:
  name='Yoshino | '+tag;data=D.cameras.new(name);lens=D.objects.new(name,data);D.collections['81 | Studio daylight and cameras'].objects.link(lens)
  lens['anchor_number']=node;lens['support_vertices']=json.dumps(list(range(6*node,6*node+6)))
  data.lens=110.;data.clip_start=.0002;data.dof.use_dof=True;data.dof.aperture_fstop=150.;data.dof.aperture_blades=9
  if direction is None:direction=az[node][0]
  vec=unit(np.array(direction));lens.rotation_euler=V(-vec).to_track_quat('-Z','Y').to_euler()
  rig[tag]=(lens,node,vec,span)
 def slide(f,a,b):
  t=max(0,min(1,(f-a)/(b-a)));return t*t*(3.-2.*t)
 forward=np.array(Euler(D.objects['Renewal | resting tips 2'].data.attributes['tip_rotation'].data[0].vector).to_matrix()@V((0,0,1)))
 for frame in frames:
  S.frame_set(frame);graph=bpy.context.evaluated_depsgraph_get()
  positions=xyz(wood.evaluated_get(graph).data.vertices).reshape(-1,6,3).mean(1)
  for tag,(lens,node,eye,width)in rig.items():
   anchor=positions[node];lift=np.zeros(3)
   if node==7 and tag=='winter terminal':
    a=slide(frame,1626,1643);b=slide(frame,1637,1695)
    width+=.017*a+.266*b
    lift=(.00194+.0011*slide(frame,1608,1634))*(1-b)*forward+.42*a*(positions[13]-positions[node])
   if node==6:
    lift=.0023*unit(positions[15]-positions[14]) if frame>=1632 else np.array([-.001,-.0016,.00153])
   dist=width*lens.data.lens/lens.data.sensor_width;lens.location=V(anchor+lift+eye*dist)
   lens.keyframe_insert(data_path='location',frame=frame)
   lens.data.dof.focus_distance=dist;lens.data.dof.keyframe_insert(data_path='focus_distance',frame=frame)
   lens.data.dof.aperture_fstop=160./(1+width*7.3);lens.data.dof.keyframe_insert(data_path='aperture_fstop',frame=frame)
 for lens,node,eye,width in rig.values():
  for block in (lens,lens.data):
   for fc in block.animation_data.action.fcurves:ease(fc)
 S.camera=rig['winter terminal'][0];S.render.resolution_x=1024;S.render.resolution_y=768;S.render.resolution_percentage=100
for f,title in [(1567,'Winter / dormant terminal'),(1623,'Flower return / vegetative scales'),(1629,'Green tissue between scales'),(1634,'First folds'),(1640,'Scales fall behind'),(1702,'New summer')]:S.timeline_markers.new(title,frame=f)
t=D.texts['READ ME • Yoshino'];prev=t.as_string();t.clear()
t.write("""WINTER WOOD / YOSHINO
Two sets of protected vegetative buds, inside J. Scale forms use their
own staggered shape keys. Inspect the winter terminal from 1567 to 1702
at 4:3. The framing widens to let the next shoot grow. Other lenses:
where a leaf was, axillary growth and a year boundary. The wood cage,
branching and wind retain their original keys beneath the new cambium.
This restores the winter study from surviving records, not the old draft
file. The prior edition and its original editable controls follow.

"""+prev)
S['winter_study']='Renewal | resting tips 1 and 2. Four winter bud families per spring, ten scales and two folded blades per bud.'
S.render.filepath='//Render/Yoshino-Winter-Wood-'
S.frame_set(1627);bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('SAVED',out.name,flush=True)

