"""Where the branches were. Native continuation of A Single Leaf, Blender 4.3.2.
blender -b INPUT.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/collar.py -- OUTPUT.blend
"""
import bpy,sys,hashlib,json,math
from pathlib import Path
from math import pi,sin,cos
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BV
import numpy as np
D=bpy.data;S=bpy.context.scene;old=Path(D.filepath).resolve();new=Path(sys.argv[sys.argv.index('--')+1]).resolve()
portrait=S.camera.name.startswith('Profile')
sha=hashlib.sha256(old.read_bytes()).hexdigest()
assert old!=new and new.suffix=='.blend'
assert sha==('b4991bf212305f3e11c72d7fd33e01351f4ae9bb39eb9194bd43dbb8f8898ed1' if portrait else '0a7f2bec523fbc8a8fa9988cfd06dd008528540171f84be78fb9672c527b9449')
S['main_base']='18242faec721ffe6f000a37cdbdf56e170c6befb';S['previous_hash']=sha
S.name='Bark and Wood / '+('Portrait' if portrait else 'Yoshino')
S['revision']='Bark and Wood | where the branches were'
T=D.objects['TRUNK'];G=D.objects['Nurse wood | annual extension and release']
assert T.matrix_world.is_identity and G.matrix_world.is_identity and S['field_members']==1557
clock=np.asarray(json.loads(S['annual_clock']));history=json.loads(S['old_branch_seats'])
def xyz(seq):
 v=np.empty((len(seq),3),'f');seq.foreach_get('co',v.ravel());return v.astype('d')
def unit(x):return x/np.maximum(1.e-11,np.linalg.norm(x,axis=-1,keepdims=True))
def smooth(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def art(t,prop,points):
 for f,v in points:setattr(t,prop,v);t.keyframe_insert(prop,frame=f)
def blend_lookup(t,x,v):
 j=int(np.clip(np.searchsorted(x,t,side='right')-1,0,len(x)-2))
 a=float(np.clip((t-x[j])/(x[j+1]-x[j]),0.,1.))
 return (1.-a)*v[j]+a*v[j+1]
def soft_axis(v):
 # Same pith interpolation the existing lower shoots use.
 for gain in (.042,.125,.125):
  a=np.empty((2*len(v)-1,v.shape[1]));a[::2]=v;a[1::2]=.5*(v[:-1]+v[1:])
  a[2:-1:2]+=gain*(v[2:]-2*v[1:-1]+v[:-2]);v=a
 return v
raw=T.data.shape_keys
knots=np.array([k.frame for k in raw.key_blocks])
rings=np.stack([xyz(k.data)[:110].reshape(10,11,3) for k in raw.key_blocks])
pith=rings.mean(2)
rad=np.linalg.norm(rings-pith[:,:,None],axis=3).mean(2)
shaft=np.concatenate([pith,rad[:,:,None]],axis=2)
time=raw.animation_data.action.fcurves.find('eval_time');assert time
def at(f):return soft_axis(blend_lookup(time.evaluate(float(f)),knots,shaft))
def section(p,z):
 return np.array([np.interp(z,p[:,2],col)for col in p.T])
def station(mesh):
 return BV.FromPolygons([v.co[:]for v in mesh.vertices],[tuple(p.vertices)for p in mesh.polygons])
# Locate actual exits in the already animated tree at the last intact pose.
# The detached branches have bent axes. An angle at their root isn't enough.
probe=T.copy();S.collection.objects.link(probe)
for m in list(probe.modifiers):
 if m.type=='LATTICE':probe.modifiers.remove(m)
 elif m.type=='SUBSURF':m.levels=m.render_levels
table=json.loads(G['site_table']);seats=[]
for j,(idx,mark,old_radius,prior) in enumerate(history):
 off,count,parent,slot,z,retire,birth,phases=table[idx]
 assert parent==-1 and abs(mark-float(np.interp(retire,clock[1],clock[0])))<.001
 f=max(1,int(mark))
 S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 bvh=station(probe.evaluated_get(dg).data)
 g=G.data.shape_keys.key_blocks['Nursery %03d'%retire]
 limb=xyz(g.data).reshape(-1,7,3)[off:off+count]
 c=limb.mean(1);radius=np.mean(np.linalg.norm(limb-c[:,None],axis=2),axis=1)
 for h in range(1,len(c)):
  e=c[h]-c[h-1];L=np.linalg.norm(e)
  if L<.00001:continue
  hit,n,_,dist=bvh.ray_cast(V(c[h-1]),V(e/L),float(L))
  if hit is not None:break
 assert hit is not None,(idx,mark,z)
 hit=np.array(hit);p=section(at(f),hit[2]);d=hit-p[:3];d[2]=0.
 aim=unit(d);r=float(radius[h-1]+(radius[h]-radius[h-1])*dist/L)
 r0=float(p[3]);h0=float(hit[2]);r=min(r,.425*r0)
 assert r>.0003 and r0>.001 and .15*r0<np.linalg.norm(d)<1.65*r0,(idx,r,r0,hit,p)
 slope=float(np.clip(abs(e[2]/L),.1,.72))
 seats.append(dict(site=idx,cut=mark,sample=f,old_key=int(retire),exit=hit.tolist(),axis=aim.tolist(),anchor_height=h0,radius=r,stem_radius=r0,slant=slope,interval=h-1))
 print('SEAT',idx,mark,round(1000*r,2),round(1000*r0,2),np.round(hit*1000,2),flush=True)
D.objects.remove(probe,do_unlink=True)
# A fan of rings for each cut. The permanent outer margin reaches into the
# trunk. The centre dries and is covered by the lip in growth periods only.
sample_times=sorted(set([1,49,72,96,*map(int,clock[0]),*range(1,1310,11),*range(1327,1703,17),1702,1382,1456,1567,1623]+[s['sample']+j for s in seats for j in (-2,-1,0,1,2,4,7,12)]))
sections=np.stack([at(f)for f in sample_times])
N=39;R=12;stride=2+N*R;tid=np.arange(N)*2*pi/N
tri=[];fields=[];heights=[];states=[]
for h,seat in enumerate(seats):
 d=np.array(seat['axis']);w=np.array([-d[1],d[0],0.]);up=np.array([0.,0.,1.])
 z=seat['anchor_height'];f0=seat['cut'];q=seat['radius'];r0=seat['stem_radius'];off=h*stride
 tissue=np.stack([section(v,z)for v in sections]);u=tid+0.071*cos(h)+.022*np.sin(3.*tid+h)
 lobe=np.cos(u)*(1.+.077*np.sin(4*u+2*h)+.045*np.sin(2*u-h)+.037*np.sin(9*u+1.7*h)+.019*np.cos(16*u-.83*h))
 long=np.sin(u)*(1.09+.49*seat['slant']**2+.118*np.sin(3*u-h)+.039*np.cos(7*u+h)+.015*np.sin(12*u+h))-.085*np.abs(lobe)**1.4
 theta=.115*np.cos(h*2.709);U=np.cos(theta)*lobe+np.sin(theta)*long;V0=-np.sin(theta)*lobe+np.cos(theta)*long
 def index(a,k):return off+1+a*N+(k%N)
 for k in range(N):
  tri.append([off,index(0,k),index(0,k+1)])
  for a in range(R-1):tri.append([index(a,k),index(a+1,k),index(a+1,k+1),index(a,k+1)])
 # The last vertex of each patch is a hidden datum inside the stem.
 for a in range(stride):
  i=(a-1)//N if 0<a<stride-1 else -1;j=(a-1)%N
  fields.append((d,off+stride-1,[float(i+1),sin(tid[j])if i!=-1 else 0.,(h+.5)/12.]))
 stack=[];age_now=0.;closed_at=None;measure=[]
 for f,p in zip(sample_times,tissue):
  live=float(smooth((f-f0+.13)/1.91))
  # Annual increments drive the inward roll. In winter nothing closes.
  grow=max(0.,p[3]-r0)
  if f>f0:age_now=max(age_now,grow/(2.25*q+.0032))
  t=float(smooth(age_now));older=float(smooth((age_now-.98)/2.6))
  if t>=.999 and closed_at is None:closed_at=f
  center=p[:3].copy();center[2]=min(z,max(.01,p[2]))
  gap=.93*(1-t)
  xs=gap**1.18+.019;ys=.424+.637*gap**.844
  outer=min(2.16+.37*t+.33*older,.718*p[3]/q)
  big=1.+.075*t+.075*older
  # Open centre, dark seam, rolled woundwood, outer bark, embedded hem.
  xx=np.array([.24*xs,.53*xs,.84*xs,.98*xs,xs, xs+.033, xs+.114, xs*.73+.43*big,1.25*big,1.415*big,1.67*big,1.96*big])
  yy=np.array([.24*ys,.53*ys,.84*ys,.98*ys,ys, ys+.093, ys+.202, ys*.72+.53*big,1.536*big,1.80*big,2.16*big,2.54*big])
  xx=np.maximum.accumulate(xx+np.arange(R)*.001);yy=np.maximum.accumulate(yy+np.arange(R)*.001)
  x=q*live*np.minimum(1.,outer/xx[-1])*xx[:,None]*U[None,:]
  y=q*live*yy[:,None]*V0[None,:]
  # The two incoming lips rarely meet on a straight pencil line.
  x+=t*(.068*y+q*.022*np.sin(y/q*2.4))
  if live>0.:
   # Keep the closing annuli convex in the probe plane even where the
   # aperture is a hairline. Both triangulation diagonals must face out.
   point=np.stack((x,y),axis=-1)
   def det(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]
   assert np.min(det(point[0],np.roll(point[0],-1,axis=0)))>0.
   edge=np.stack((point[:-1],point[1:],np.roll(point[1:],-1,axis=1),np.roll(point[:-1],-1,axis=1)))
   edge=np.roll(edge,-1,axis=0)-edge
   assert np.min(det(edge,np.roll(edge,-1,axis=0)))>0.,(h,f,live)
  # Keep the developing rim proud of the skin, then lower it into old bark.
  H=np.array([.09,.09,.09,.078,.043,.067,.087,.119,.071,.029,.006,-.051])
  H[:5]-=t*np.array([.064,.069,.066,.062,.039]);H[5:10]+=t*np.array([.02,.063,.076,.044,.019])
  lift=q*H[:,None]*(1.-.41*older)*(1.+.264*np.sin(3*u-3*h)+.127*np.sin(8*u+h)+.079*np.sin(13*u-h))[None,:]
  lift+=.014*y*np.exp(-abs(y)/q)
  lift[:4]=lift[:4]*.34+.66*q*H[:4,None]*(1.-.41*older)
  lift[-1]=-.038*q
  lift[:-1]=np.maximum(lift[:-1],.003*q)
  foot=q*(.09-.068*t)*(1.-.41*older)
  if live==0.:lift*=0.
  query=center+w*x[:,:,None]+up*y[:,:,None]+d*(lift*live)[:,:,None]
  points=np.vstack((center+d*foot*live,query.reshape(-1,3),center))
  assert len(points)==stride and np.isfinite(points).all()
  stack.append(points)
  if f>f0:measure.append([f,round(t,4),round(float(np.ptp(x[4]))*1000,3),round(float(lift[7].max())*1000,3)])
 heights.append(np.stack(stack))
 seat['closed_at']=closed_at;seat['gap_track']=measure
 print('ROLL',seat['site'],len(measure),closed_at,measure[3],measure[-1],flush=True)
poses=np.concatenate(heights,axis=1)
col=D.collections.new('14 | Where the branches were');S.collection.children.link(col)
m=D.meshes.new('Twelve seats | cambium and wood');m.from_pydata(poses[0].tolist(),[],tri);m.update()
o=D.objects.new('Bole | living branch collars',m);col.objects.link(o)
o['seat_history']=json.dumps(seats,separators=(',',':'));o['perimeter']=N;o['radial_rings']=R;o['stride']=stride
o['stage_keys']=json.dumps(sample_times)
m.polygons.foreach_set('use_smooth',np.ones(len(tri),'?'))
for name,field,t in [('cut_axis',0,'FLOAT_VECTOR'),('cut_origin',1,'INT'),('cut_chart',2,'FLOAT_VECTOR')]:
 a=m.attributes.new(name,t,'POINT');a.data.foreach_set('value'if t=='INT'else'vector',np.asarray([e[field]for e in fields],'i'if t=='INT'else'f').ravel())
for f,pos in zip(sample_times,poses):
 k=o.shape_key_add(name='Collars %04d'%f,from_mix=False)
 k.interpolation='KEY_LINEAR';k.data.foreach_set('co',np.ascontiguousarray(pos,'f').ravel())
ks=m.shape_keys;ks.use_relative=False;ks.keyframe_insert('eval_time',frame=1)
fc=ks.animation_data.action.fcurves[0];fc.keyframe_points.clear();fc.keyframe_points.add(len(sample_times))
fc.keyframe_points.foreach_set('co',np.column_stack([sample_times,[k.frame for k in ks.key_blocks]]).astype('f').ravel())
for pt in fc.keyframe_points:pt.interpolation='LINEAR'
fc.update()

# Store physical relief independently of lattice motion, then seat each rim on
# the actual, displaced, wind-bent bark via a live geometry query each frame.
def node(kind,label,x,y):
 a=ns.new(kind);a.location=(x,y);a.label=label;return a
def plug(x,p):
 if hasattr(x,'node'):link(x,p)
 else:p.default_value=x
def vop(op,a,b,label,x,y):
 q=node('ShaderNodeVectorMath',label,x,y);q.operation=op;plug(a,q.inputs[0]);plug(b,q.inputs[1])
 return q.outputs['Value'if op=='DOT_PRODUCT'else'Vector']
def attr(name,kind,x,y):
 q=node('GeometryNodeInputNamedAttribute',name,x,y);q.data_type=kind;q.inputs['Name'].default_value=name
 return q.outputs['Attribute']
def store(geo,x,name,kind,label,X,Y):
 w=node('GeometryNodeStoreNamedAttribute',label,X,Y);w.domain='POINT';w.data_type=kind
 link(geo,w.inputs['Geometry']);w.inputs['Name'].default_value=name;link(x,w.inputs['Value'])
 return w.outputs['Geometry']
def setup(title):
 global ns,link,gi,go
 md=o.modifiers.new(title,'NODES')
 tree=D.node_groups.new(title,'GeometryNodeTree');md.node_group=tree
 tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 ns=tree.nodes;link=tree.links.new
 gi=node('NodeGroupInput','Editable annuli',-1050,0).outputs[0]
 go=node('NodeGroupOutput','Attached collars',1080,40).inputs[0]
setup('Woundwood | measure the raised lip')
p=node('GeometryNodeInputPosition','Probe points before wind',-990,-280).outputs[0]
datum=node('GeometryNodeSampleIndex','Local pith',-669,0);datum.data_type='FLOAT_VECTOR';datum.domain='POINT'
link(gi,datum.inputs['Geometry']);link(p,datum.inputs['Value'])
link(attr('cut_origin','INT',-990,-453),datum.inputs['Index'])
alt=vop('SUBTRACT',p,datum.outputs['Value'],'Relative lift',-395,-29)
r=vop('DOT_PRODUCT',alt,attr('cut_axis','FLOAT_VECTOR',-620,-295),'Height over the bark',-155,-35)
geom=store(gi,r,'rolled_lip','FLOAT','Keep the signed height',121,0)
link(geom,go)
wind=o.modifiers.new('Wind at the branch seat','LATTICE');wind.object=D.objects['Wind | prevailing breeze and crown habit']
setup('Woundwood | follow the living bark')
target=node('GeometryNodeObjectInfo','The original TRUNK',-750,-720)
target.transform_space='RELATIVE';target.inputs['Object'].default_value=T
axis=attr('cut_axis','FLOAT_VECTOR',-965,-210)
pos=node('GeometryNodeInputPosition','Bark probe',-968,-451).outputs[0]
start=vop('ADD',pos,vop('MULTIPLY',axis,(.33,)*3,'Outside the skin',-708,-100),'Towards the trunk',-470,-128)
trace=node('GeometryNodeRaycast','Bark under this point',-224,-104)
link(target.outputs['Geometry'],trace.inputs['Target Geometry']);link(start,trace.inputs['Source Position'])
link(vop('MULTIPLY',axis,(-1.,)*3,'Inward',-471,-386),trace.inputs['Ray Direction'])
trace.inputs['Ray Length'].default_value=.56
trace.data_type='FLOAT_VECTOR';trace.mapping='INTERPOLATED'
link(attr('rest_bole','FLOAT_VECTOR',-448,-758),trace.inputs['Attribute'])
hit=store(gi,trace.outputs['Is Hit'],'on_bark','BOOLEAN','Record ray contacts',53,358)
hit=store(hit,trace.outputs['Attribute'],'rest_bole','FLOAT_VECTOR','Carry bark grain over the hem',333,330)
z=vop('MULTIPLY',axis,attr('rolled_lip','FLOAT',64,-445),'Return the raised edge',283,-351)
place=node('GeometryNodeSetPosition','A living collar',576,0)
link(hit,place.inputs['Geometry']);link(trace.outputs['Is Hit'],place.inputs['Selection'])
link(trace.outputs['Hit Position'],place.inputs['Position']);link(z,place.inputs['Offset']);link(place.outputs[0],go)
S['collar_sites']=len(seats);S['collar_deformation_members']=1
# A branch cut reveals the visible end of the old wood. New bark comes from the rim.
def mix(a,b,w,title,x,y,mode='MIX'):
 m=node('ShaderNodeMixRGB',title,x,y);m.blend_type=mode
 for i,v in enumerate((w,a,b)):plug(v,m.inputs[i])
 return m.outputs[0]
def ramp(v,tones,label,x,y):
 k=node('ShaderNodeValToRGB',label,x,y);plug(v,k.inputs[0]);q=k.color_ramp.elements
 first,last=tones[0],tones[-1]
 for a,(t,col0) in zip(q,[first,last]):a.position=t;a.color=(*col0,1.)
 for t,col0 in tones[1:-1]:q.new(t).color=(*col0,1.)
 return k.outputs['Color']
def noise(z,scale,detail,title,x,y):
 n=node('ShaderNodeTexNoise',title,x,y);link(z,n.inputs['Vector']);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.677
 return n.outputs['Fac']
def op(code,a,b,label,x,y):
 n=node('ShaderNodeMath',label,x,y);n.operation=code;plug(a,n.inputs[0]);plug(b,n.inputs[1]);return n.outputs[0]
def emboss(v,old,strength,depth,label,x,y):
 n=node('ShaderNodeBump',label,x,y);n.inputs['Distance'].default_value=depth;n.inputs['Strength'].default_value=strength;plug(v,n.inputs['Height'])
 if old:plug(old,n.inputs['Normal'])
 return n.outputs['Normal']
def timed(title,x,y,seq):
 k=node('ShaderNodeValue',title,x,y).outputs[0];art(k,'default_value',seq)
 return k
# Keep the old material graphs editable. Their former static painted seats
# are disconnected; only the new wood at the actual exits supplies a mark.
mat=T.active_material
ns=mat.node_tree.nodes;link=mat.node_tree.links.new
rest=next(q for q in ns if q.label=='Trunk | rest position').outputs['Vector']
co=vop('MULTIPLY',rest,(21.,21.,181.),'Lengthwise in the bark',-715,7730)
drift=noise(rest,64.,3.7,'Slight tearing',-1089,7395)
warp=vop('MULTIPLY',drift,(.283,.283,.701),'Warp the openings',-849,7290)
gr=vop('ADD',co,warp,'Uneven spacing',-618,7409)
src=node('ShaderNodeTexVoronoi','Separated lenticels',-349,7502)
src.voronoi_dimensions='3D';src.feature='F1';link(gr,src.inputs['Vector']);src.inputs['Scale'].default_value=1.
dst=src.outputs['Distance']
fm=ramp(dst,[(0.,(.012,.007,.004)),(.056,(.093,.029,.014)),(.11,(.218,.111,.052)),(.163,(.253,.161,.092)),(.24,(.147,.107,.082))],'Dark notch, lifted shoulders',-58,7600)
mask=ramp(dst,[(0.,(.85,)*3),(.109,(.754,)*3),(.154,(.66,)*3),(.219,(0.,)*3)],'Soft boundaries',-58,7170)
sub=ramp(dst,[(0.,(.084,)*3),(.082,(.278,)*3),(.145,(.918,)*3),(.22,(.48,)*3)],'Shallow crevice',-58,6780)
k=timed('Weathering of smooth bark',-23,6340,[(1,.08),(95,.16),(320,.44),(650,.671),(842,.79),(1327,.87),(1702,.901)])
cold=noise(rest,7.79,4.2,'Silvering between notches',-688,6520)
gray=ramp(cold,[(.20,(.043,.023,.012)),(.48,(.107,.071,.051)),(.583,(.191,.142,.121)),(.712,(.27,.214,.181)),(.878,(.14,.09,.067))],'Old grey and copper',-425,6520)
# Narrow striations break across the lenticels, while older wood flakes in larger scales.
finecoord=vop('MULTIPLY',rest,(114.,118.,711.),'Silver slivers',-220,9028)
flakes=noise(finecoord,1.,3.55,'Dry fibre ends',96,9004)
splits=ramp(flakes,[(.208,(.019,.009,.004)),(.38,(.047,.02,.008)),(.438,(.169,.111,.066)),(.568,(.103,.063,.04)),(.627,(.461,.32,.223)),(.69,(.398,.265,.159)),(.8,(.071,.043,.02))],'Thin horizontal flecks',360,9109)
secondary=noise(rest,412.,3.8,'Uneven flaking',185,8621)
grain=ramp(secondary,[(.18,(.029,)*3),(.392,(.13,)*3),(.464,(.451,)*3),(.553,(.91,)*3),(.702,(.213,)*3),(.862,(.14,)*3)],'Peppered fibre',427,8602)
for i,name in enumerate(('Principled BSDF','Principled BSDF.001')):
 b=ns[name];base=b.inputs['Base Color'];nrm=b.inputs['Normal']
 orig=base.links[0].from_node
 assert orig.label=='Living callus'
 original=orig.inputs[1].links[0].from_socket
 oldnorm=nrm.links[0].from_node.inputs['Normal']
 normal=oldnorm.links[0].from_socket if oldnorm.is_linked else None
 amount=op('MULTIPLY',k,.55 if i==0 else .18,'Oxidation',395,7250-820*i)
 layer=mix(original,gray,amount,'Aging brown bark',628,7260-815*i)
 twig=op('MULTIPLY',mask,k,'Pores open',404,7010-815*i)
 result=mix(layer,fm,twig,'Unequal lenticels',878,7260-815*i)
 result=mix(result,splits,.316,'Layered grain',1185,7260-815*i)
 result=mix(result,grain,.441,'Darker pockets',1427,7260-815*i,'MULTIPLY')
 link(result,base)
 shallow=emboss(sub,normal,.50,.00053,'Lenticular relief',872,6820-815*i)
 shallow=emboss(flakes,shallow,.64,.000713,'Broken ridges',1185,6820-815*i)
 link(emboss(grain,shallow,.657,.000487,'Open grain',1427,6820-815*i),nrm)
 if not b.inputs['Roughness'].is_linked:b.inputs['Roughness'].default_value=.713
# End grain and closing wood. The chart belongs to the moving margin.
pad=mat.copy();pad.name='Bark | the cut closes inwards'
ns=pad.node_tree.nodes;link=pad.node_tree.links.new
for k in ns:k.location.y-=3456
c=node('ShaderNodeAttribute','Radial field on the moving surface',-1746,700);c.attribute_name='cut_chart'
sep=node('ShaderNodeSeparateXYZ','Rings',-1520,684);link(c.outputs['Vector'],sep.inputs[0])
place=node('ShaderNodeAttribute','Bark pigment',-1746,264);place.attribute_name='rest_bole'
p=place.outputs['Vector'];fine=noise(p,791.,3.1,'End grain',-1483,154)
uneven=noise(p,224.,3.32,'Woundwood colour',-1481,-245)
t=op('MULTIPLY',sep.outputs['X'],1./12,'Distance across the cut',-1239,715)
delta=op('SUBTRACT',uneven,.5,'Irregularity',-1254,357)
t=op('ADD',t,op('MULTIPLY',delta,.128,'Ragged break',-1025,372),'Edge',-826,699)
palette=[(0.,(.32,.128,.043)),(.15,(.427,.223,.078)),(.19,(.34,.139,.056)),(.236,(.451,.194,.065)),(.31,(.397,.212,.097)),(.40,(.385,.215,.109)),(.432,(.115,.046,.017)),(.468,(.024,.006,.003)),(.502,(.098,.036,.011)),(.599,(.237,.112,.05)),(.654,(.165,.072,.031)),(.72,(.095,.036,.018)),(.782,(.119,.068,.031)),(.825,(.086,.034,.023)),(.928,(.115,.054,.031)),(1.,(.125,.075,.052))]
wood=ramp(t,palette,'End grain, crease, new lip and old wood',-621,698)
relief=ramp(t,[(0.,(.52,)*3),(.35,(.62,)*3),(.471,(.18,)*3),(.578,(.85,)*3),(.786,(.329,)*3),(1.,(.5,)*3)],'Edge ridges',-608,-267)
base=node('ShaderNodeBsdfPrincipled','Opening in the bark',537,595)
terminal=next(k for k in ns if k.type=='OUTPUT_MATERIAL' and k.is_active_output)
terminal.location=(1254,699);leaf=terminal.inputs['Surface'];prev=leaf.links[0].from_socket
rough=ramp(fine,[(.24,(.047,)*3),(.424,(.148,)*3),(.473,(.682,)*3),(.58,(1.,)*3),(.687,(.012,)*3),(.78,(.92,)*3)],'Shattered fibres',-577,234)
pigment=mix(wood,rough,.741,'Fibres',-292,692,'MULTIPLY')
pigment=mix(pigment,uneven,.412,'Mottling',-35,682,'MULTIPLY')
link(pigment,base.inputs['Base Color']);base.inputs['Roughness'].default_value=.785
link(emboss(relief,emboss(rough,None,.69,.00041,'Fibrous grain',-298,29),.563,.000298,'Raised rim',-56,95),base.inputs['Normal'])
# Use the real trunk shader and the interpolated host coordinates at the union.
cover=ramp(t,[(.30,(1.,)*3),(.464,(.987,)*3),(.52,(.862,)*3),(.627,(.44,)*3),(.746,(.203,)*3),(.824,(0.,)*3)],'Fade back to the same bark',176,163)
ms=node('ShaderNodeMixShader','Feather the junction',960,724)
link(cover,ms.inputs[0]);link(prev,ms.inputs[1]);link(base.outputs[0],ms.inputs[2]);link(ms.outputs[0],leaf)
m.materials.append(pad)

if not portrait:
 crew=D.collections['81 | Studio daylight and cameras']
 for site,label,turn,dist in [(1,'Yoshino | the first cut',.61,.121),(5,'Yoshino | a low branch',-.61,.195),(58,'Yoshino | a larger shoulder',.534,.466)]:
  h=next(j for j,t in enumerate(seats)if t['site']==site);s=seats[h]
  n=np.asarray(s['axis']);side=np.array([-n[1],n[0],0.]);view=unit(n+side*turn+np.array([0.,0.,-.083]))
  data=D.cameras.new(label);k=D.objects.new(label,data);crew.objects.link(k)
  data.lens=115.;data.clip_start=.008;data.dof.use_dof=True;data.dof.aperture_fstop=58.;data.dof.aperture_blades=8
  k.rotation_euler=V(-view).to_track_quat('-Z','Y').to_euler()
  group=o.vertex_groups.new(name='Historical node %d'%site);group.add([h*stride],1.,'REPLACE')
  con=k.constraints.new('COPY_LOCATION');con.target=o;con.subtarget=group.name;con.use_offset=True
  k['site']=site;k['support_index']=h*stride;k['support_mesh']=o.name
  f=s['sample'];near=dist
  for frame,a in [(1,1.625),(f-26,1.56),(f-6,1.19),(f+7,1.12),(f+43,1.097),(f+151,1.08),(f+287,1.39),(f+410,1.86),(1702,3.73 if site!=58 else 2.37)]:
   art(k,'location',[(frame,view*near*a)]);art(data.dof,'focus_distance',[(frame,near*a)])
  for obj in (k,data):
   for c in obj.animation_data.action.fcurves:
    for p in c.keyframe_points:p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
for frame,tag in [(82,'Early cuts | two low nodes'),(488,'Dormant crown lift'),(494,'The bark keeps the old sockets'),(540,'First roll of woundwood'),(639,'A narrowing face'),(907,'Upper cuts'),(974,'Larger shoulder begins to close'),(1189,'Older folds settle')]:
 S.timeline_markers.new(tag,frame=frame)
guide=D.texts['READ ME • Yoshino'];prior=guide.as_string();guide.clear()
guide.write('''BARK AND WOOD  /  YOSHINO
Follow a low branch near frame 485, then its living collar and the narrowing cut.
Try Yoshino | a low branch at 4:3, from 460 to 820. Try a larger shoulder at
890 to 1222. At the garden wall is the whole tree at 5:6.
Collection 14: twelve real branch seats with editable shape keys.
The source mesh has probe points. Its modifiers recover the height of
each rim, apply the inherited wind, then seat its vertices on TRUNK.
A Single Leaf and earlier notes follow.
\n'''+prior)
S['collar_revision']='The branches leave their positions on the original bole. New tissue grows inward during radial growth.'
S.render.filepath='//Render/Yoshino-Bark-and-Wood-'
S.frame_set(1382)
for f in [87,499,543,665,934,984,1189,1382,1702]:
 S.frame_set(f);v=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;co=xyz(v.vertices).reshape(len(seats),stride,3)
 assert len(v.vertices)==len(poses[0])
 valid=np.array([p.value for p in v.attributes['on_bark'].data]).reshape(len(seats),stride)
 bad=[]
 for j,s in enumerate(seats):
  if f>s['cut']+1 and not valid[j,:stride-1].all():bad.append([s['site'],int((~valid[j]).sum())])
 print('PROBE',f,bad,flush=True);assert not bad
S.frame_set(1382);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(new),compress=True,relative_remap=True)
print('SAVED',new.name,flush=True)
