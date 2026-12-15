"""A small, reversible shoulder refit on the original Yoshino.
blender -b Rootflare.blend --disable-autoexec -t 3 --python-exit-code 7 -P union.py -- NEW.blend SourceLedger.json
"""
import bpy,numpy as np,sys,json,hashlib,re,math
from pathlib import Path
D=bpy.data;S=bpy.context.scene;source=Path(D.filepath).resolve()
new,report=[Path(k).resolve() for k in sys.argv[sys.argv.index('--')+1:]]
he=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=he(source);phone='-Profile'in source.name
assert old==('9a3e87983787035992f9b821cdaf3acc2c53c8654d716ad732831fb324091f5a' if phone else '29b6d8b7a804c20baf5c41376d668a670bff006f6057a3f961d1a7adb25e58bc')
assert S['revision']=='Rootflare' and new!=source and new.suffix=='.blend' and not new.exists() and not new.is_relative_to(source.parent)
for obj in D.objects:
 assert not obj.name.startswith('Union Study')
stem=D.objects['TRUNK']
def coords(vs):
 a=np.empty(len(vs)*3,'f');vs.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def valid(o):
 m=o.data
 if not m.shape_keys:return False
 if len(m.vertices)<18:return False
 f={tuple(sorted(p.vertices))for p in m.polygons}
 return all(tuple(sorted((r*6+i,r*6+(i+1)%6,(r+1)*6+i,(r+1)*6+(i+1)%6)))in f for r in (0,1) for i in range(6))
choices=sorted([o for o in D.collections['01 Woody organs'].objects if o.get('parent_id')=='TRUNK' and re.fullmatch(r'B(0[1-9]|1[0-9])',o.name)],key=lambda o:o.name)
assert len(choices)>=6
members=[];skipped=[]
for o in choices:
 if not valid(o):skipped.append(dict(id=o.name,reason='Does not have two conventional original six-vertex shoulder segments'));continue
 m=o.data
 q=coords(m.shape_keys.key_blocks[-1].data)
 pts=q[:18].reshape(3,6,3)
 centers=pts.mean(1);rad=np.linalg.norm(pts-centers[:,None,:],axis=2).mean(1)
 l=np.linalg.norm(np.diff(centers,axis=0),axis=-1)
 if l[0]<.02 or rad[1]<.008:
  skipped.append(dict(id=o.name,reason='Tiny terminal or collapsed old attachment'));continue
 # Store a controlled difference at the first exposed rings only. Preserve
 # the proximal ring0 and everything from ring3 outward, including all old
 # split/weld perimeters and branch and organ stations farther along.
 m.attributes.new('yd_union_weight','FLOAT','POINT').data.foreach_set('value',np.r_[np.zeros(6),np.ones(6),np.full(6,.095),np.zeros(len(q)-18)].astype('f'))
 m.attributes.new('yd_union_row','FLOAT','POINT').data.foreach_set('value',np.r_[np.zeros(12),np.ones(6),np.zeros(len(q)-18)].astype('f'))
 sign=float(math.sin(.71*len(members)+q[0,0]*1.36+q[0,1]*.83))
 m.attributes.new('yd_union_inside','FLOAT','POINT').data.foreach_set('value',np.r_[np.ones(6),np.zeros(len(q)-6)].astype('f'))
 m.attributes.new('yd_union_bias','FLOAT','POINT').data.foreach_set('value',np.full(len(q),sign,dtype='f'))
 m.attributes.new('yd_union_reference','FLOAT_VECTOR','POINT').data.foreach_set('vector',q.astype('f').ravel())
 m.attributes.new('yd_union_wood_seed','FLOAT','POINT').data.foreach_set('value',np.r_[np.full(6,.94),np.full(6,.66),np.full(6,.12),np.zeros(len(q)-18)].astype('f'))
 members.append(dict(id=o.name,host='TRUNK',verts=len(q),rings=[0,1,2],moving_control_points=18,original_proximal_vertices=6,
    permanent_first_segment_mm=float(l[0]*1000),rest_radii_mm=(rad*1000).round(4).tolist(),bias=sign))
assert {a['id']for a in members}>={'B01'} and len(members)>=5
G=D.node_groups.new('Living Forks | same scaffold shoulder','GeometryNodeTree');N=G.nodes;L=G.links
G.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
G.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
j=0
def node(t,label):
 global j
 o=N.new(t);o.label=label;o.width=210;o.location=(239*(j//9),-204*(j%9));j+=1;return o
def put(i,x):
 if isinstance(x,bpy.types.NodeSocket):L.new(x,i)
 else:i.default_value=x
i=node('NodeGroupInput','Original saved branch and animations').outputs[0]
o=node('NodeGroupOutput','Only the two closest rings altered').inputs[0]
P=node('GeometryNodeInputPosition','Actual original branch point').outputs[0]
def calc(op,a,b,label):
 n=node('ShaderNodeMath',label);n.operation=op;put(n.inputs[0],a)
 if len(n.inputs)>1:put(n.inputs[1],b)
 return n.outputs[0]
def vec(op,a,b,label):
 n=node('ShaderNodeVectorMath',label);n.operation=op;put(n.inputs[0],a)
 if op=='SCALE':put(n.inputs['Scale'],b)
 elif op not in ('LENGTH','NORMALIZE'):put(n.inputs[1],b)
 return n.outputs['Value' if op in ('DOT_PRODUCT','LENGTH')else 'Vector']
def vp(a,b):return vec('ADD',a,b,'Add same-frame control positions')
def vm(a,b):return vec('SUBTRACT',a,b,'Subtract same-frame positions')
def scale(a,b):return vec('SCALE',a,b,'Scale this ring only')
def f(a,b):return calc('MULTIPLY',a,b,'Multiply local extent')
def a(a,b):return calc('ADD',a,b,'Combine')
def s(a,b):return calc('SUBTRACT',a,b,'Difference')
def dot(a,b):return vec('DOT_PRODUCT',a,b,'Angle of actual branch')
def norm(a):return vec('NORMALIZE',a,0.,'Current unit direction')
def length(a):return vec('LENGTH',a,0.,'Current metric length')
def attr(k):
 q=node('GeometryNodeInputNamedAttribute',k);q.data_type='FLOAT';q.inputs['Name'].default_value='yd_union_'+k;return q.outputs['Attribute']
def sample(k):
 n=node('GeometryNodeSampleIndex','Read current original cage vertex')
 n.data_type='FLOAT_VECTOR';n.domain='POINT';put(n.inputs['Geometry'],i);put(n.inputs['Value'],P);put(n.inputs['Index'],k);return n.outputs[0]
def center(r):
 v=[sample(r*6+j) for j in range(6)]
 return scale(vp(vp(v[0],v[3]),vp(vp(v[1],v[4]),vp(v[2],v[5]))),1./6)
def fit(v,lo,hi,label):
 q=node('ShaderNodeMapRange',label);q.interpolation_type='SMOOTHERSTEP';q.clamp=True
 put(q.inputs['Value'],v);put(q.inputs['From Min'],lo);put(q.inputs['From Max'],hi)
 return q.outputs[0]
weight=attr('weight');r=attr('row');bias=attr('bias');deep=attr('inside')
c0,c1,c2=[center(r)for r in range(3)]
u=norm(vm(c1,c0));axis=vm(c1,c0);L1=length(axis)
# Positive up in each moving branch's cross-section, not world Z projected
# down its shaft. This puts the smaller bark ridge on the true upper side.
up=norm(vm((0.,0.,1.),scale(u,dot(u,(0.,0.,1.)))))
side=vec('CROSS_PRODUCT',u,up,'Two sides of the attached old shoulder')
c=vp(c1,scale(vm(c2,c1),r))
rad=vm(P,c);radius=length(rad)
sign=dot(norm(rad),up)
ridge=calc('POWER',calc('MAXIMUM',sign,0.,'Along the top only'),3.2,'Thin upper bark ridge')
cheek=calc('POWER',calc('MAXIMUM',f(-1.,sign),0.,'Under the branch'),1.65,'Broader under collar')
direction=dot(norm(rad),side)
dry=fit(L1,.057,.177,'The existing branch must be visibly extended')
age=fit(radius,.01,.045,'No forced collar on immature wood')
mature=f(age,dry)
petite=f(f(bias,direction),.035)
widen=a(a(.145,f(.355,cheek)),a(f(.064,ridge),petite))
spread=scale(rad,f(widen,mature))
inset=f(f(radius,mature),a(a(.83,f(.20,cheek)),f(-.16,ridge)))
profile=vp(spread,scale(u,f(-1.,inset)))
# The raw first cage is kept. On the evaluated branch, sink its rounded
# cap inward by the actual branch thickness once mature, so its outer
# lip cannot look like a tube laid on top of the trunk. The first visible
# sleeve expands asymmetrically into that base, not as a second shell.
r0=vm(P,c0)
d0=length(r0);z0=dot(norm(r0),up)
tray=calc('POWER',calc('MAXIMUM',f(-1.,z0),0.,'Under the original attachment'),1.5,'Asymmetric core inward support')
ready=fit(L1,.058,.176,'Only when the original branch has separated')
ramp=f(ready,fit(d0,.012,.04,'No shift in the small emergent branch'))
capshift=scale(u,f(-1.,f(d0,f(ramp,a(1.13,f(.22,tray))))))
caprim=scale(r0,f(ramp,a(.16,f(.13,tray))))
adj=vp(scale(profile,weight),scale(vp(capshift,caprim),deep))
n=node('GeometryNodeSetPosition','Original collars retained; local convex shoulder only')
put(n.inputs['Geometry'],i);put(n.inputs['Offset'],adj)
store=node('GeometryNodeStoreNamedAttribute','A shared, gradually maturing patch of bark');store.domain='POINT';store.data_type='FLOAT';store.inputs['Name'].default_value='yd_union_wood_blend'
put(store.inputs['Geometry'],n.outputs[0]);put(store.inputs['Value'],f(attr('wood_seed'),fit(L1,.055,.180,'No material seam on a collapsed branch')))
put(o,store.outputs[0])
for v in members:
 o=D.objects[v['id']]
 x=o.modifiers.new('Living Forks | shoulder thickening','NODES');x.node_group=G;o.modifiers.move(len(o.modifiers)-1,0)
# Native evaluators for each branch, with precisely the same old absolute
# shape clock and shared wind. These meshes contain only three control
# points (no polygons, no image geometry), so they cannot obscure the trunk.
collection=D.collections.new('Living Forks | exact branch seats and wind')
S.collection.children.link(collection)
o_guides=[]
for v in members:
 src=D.objects[v['id']]
 source_keys=src.data.shape_keys
 assert not source_keys.use_relative and source_keys.animation_data and source_keys.animation_data.action
 def sample_cage(k):
  p=coords(k.data)
  return [p[:6].mean(0).tolist(),p[6:12].mean(0).tolist(),p[6].tolist()]
 p=sample_cage(source_keys.key_blocks[0])
 name='Union Study | '+src.name
 m=D.meshes.new(name);m.from_pydata(p,[(0,1)],[])
 guide=D.objects.new(name,m);collection.objects.link(guide);guide.hide_select=True;guide.display_type='WIRE'
 guide['source_axis']=src.name;guide['camera_geometry']=False;guide['seat_only']=True
 for k in source_keys.key_blocks:
  key=guide.shape_key_add(name=k.name,from_mix=False)
  for a0,z in zip(key.data,sample_cage(k)):a0.co=z
  key.interpolation=k.interpolation
 assert all(abs(k.frame-ti.frame)<1e-5 for k,ti in zip(guide.data.shape_keys.key_blocks,source_keys.key_blocks))
 ks1=m.shape_keys;ks1.use_relative=False;ks1.animation_data_create();ks1.animation_data.action=source_keys.animation_data.action
 wind=next(x for x in src.modifiers if x.type=='LATTICE')
 mod=guide.modifiers.new('The original scaffold wind','LATTICE');mod.object=wind.object;mod.strength=wind.strength
 o_guides.append(guide)
# Append one localized host modifier after the original aged bark and
# deformation stack. The existing trunk mesh and graft modifier remain.
W=D.node_groups.new('Living Forks | parent wood meets each seat','GeometryNodeTree')
Gorig=G
G=W;N=G.nodes;L=G.links;j=0
G.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
G.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
raw=node('NodeGroupInput','Original wind-deformed trunk').outputs[0]
out=node('NodeGroupOutput','Original bark and continuous seat rise').inputs[0]
p=node('GeometryNodeInputPosition','Native aged trunk surface').outputs[0]
normal_=node('GeometryNodeInputNormal','Only the side facing the branch').outputs[0]
delta=(0.,0.,0.);gates=0.
stem_reference=coords(stem.data.shape_keys.key_blocks[-1].data).astype('f')
stem.data.attributes.new('yd_union_reference','FLOAT_VECTOR','POINT').data.foreach_set('vector',stem_reference.ravel())
for guide in o_guides:
 n=node('GeometryNodeObjectInfo',guide.name);n.transform_space='RELATIVE';n.inputs['Object'].default_value=guide
 shape=n.outputs['Geometry']
 def gpoint(index):
  st=node('GeometryNodeSampleIndex',guide.name+' — seat')
  st.data_type='FLOAT_VECTOR';st.domain='POINT';put(st.inputs['Geometry'],shape);put(st.inputs['Index'],index)
  put(st.inputs['Value'],p);return st.outputs[0]
 o0,o1,o2=[gpoint(i)for i in range(3)]
 axis=vm(o1,o0);d=norm(axis);u=norm(vm((0.,0.,1.),scale(d,dot(d,(0.,0.,1.)))))
 rad=length(vm(o2,o1));span=length(axis)
 use=f(fit(rad,.018,.061,'Large established branches only'),fit(span,.092,.218,'Wait until the original branch emerges'))
 rr=vm(p,o0);ax=dot(rr,d);r0=vm(rr,scale(d,ax))
 rho=length(r0);vertical=dot(norm(r0),u)
 cheeks=a(.73,f(.28,fit(f(-1.,vertical),.05,.88,'Broaden more beneath the attachment')))
 around=s(1.,fit(rho,f(.38,rad),f(2.10,rad),'Fade to the existing trunk within two branch radii'))
 width=f(fit(ax,f(-.55,rad),f(.03,rad),'Only around the actual attachment'),s(1.,fit(ax,f(.58,rad),f(2.58,rad),'Return into untouched stem')))
 facing=fit(dot(normal_,d),.05,.54,'Do not bulge the far side of the stem')
 grow=f(f(.43,rad),f(f(f(use,around),f(cheeks,width)),facing))
 delta=vp(delta,scale(d,grow))
 gates=calc('MAXIMUM',gates,f(f(use,around),f(width,facing)),'Merge only the blooming-side patches')
s1=node('GeometryNodeSetPosition','Small living shoulder rise, no geometry replacement')
put(s1.inputs['Geometry'],raw);put(s1.inputs['Offset'],delta)
store=node('GeometryNodeStoreNamedAttribute','Cork over the same host-side shoulder')
store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='yd_union_wood_blend'
put(store.inputs['Geometry'],s1.outputs[0]);put(store.inputs['Value'],gates);put(out,store.outputs[0])
t=stem.modifiers.new('Living Forks | host-side shoulder','NODES');t.node_group=W
# Two source materials share a physical-space reference around the seats.
# Free branches and all lower bark use their exact prior material output.
A=D.node_groups.new('Living Forks | shared wood at the union','ShaderNodeTree');j=0;N=A.nodes;L=A.links
for name,ty,io in [('Earlier colour','Color','INPUT'),('Earlier normal','Vector','INPUT'),('Colour','Color','OUTPUT'),('Normal','Vector','OUTPUT')]:
 A.interface.new_socket(name=name,in_out=io,socket_type='NodeSocket'+ty)
I=node('NodeGroupInput','The original Cork Lines bark').outputs
O=node('NodeGroupOutput','Seated branch and host bark').inputs
u=node('ShaderNodeAttribute','Rest-space coordinates across the whole living join');u.attribute_name='yd_union_reference'
coeff=node('ShaderNodeAttribute','Only above original branch seats');coeff.attribute_name='yd_union_wood_blend'
p=u.outputs['Vector'];factor=calc('MULTIPLY',coeff.outputs['Fac'],.65,'Do not replace the earlier bark')
def no(scale_v,detail,label):
 q=node('ShaderNodeTexNoise',label);q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=detail
 put(q.inputs['Vector'],vec('MULTIPLY',p,scale_v,'Reference metres along each old surface'))
 return q.outputs['Fac']
def mix(k,c,d,label):
 q=node('ShaderNodeMixRGB',label);put(q.inputs[0],k);put(q.inputs[1],c);put(q.inputs[2],d);return q.outputs[0]
tone=no((15.,16.,8.),3.4,'Shared soft cork undertone')
grain=no((1600.,1600.,2150.),2.2,'Subtle transverse relief')
verd=no((326.,332.,164.),2.1,'Uneven mature bark fibres')
skin=mix(tone,(.076,.053,.035,1.),(.179,.140,.108,1.),'Grey brown and a little copper')
skin=mix(calc('MULTIPLY',verd,.28,'Fine movement of darker fibres'),skin,(.061,.045,.031,1.),'Darker pores')
B=node('ShaderNodeBump','Subtle shared texture at the collar')
put(B.inputs['Normal'],I['Earlier normal']);put(B.inputs['Strength'],calc('MULTIPLY',factor,.49,'Reduced from existing cork'))
B.inputs['Distance'].default_value=.00049;put(B.inputs['Height'],grain)
put(O['Normal'],B.outputs[0]);put(O['Colour'],mix(factor,I['Earlier colour'],skin,'Keep both old barks around the adjoining skin'))
for n in ('Stem | scars of the first shoots','Cherry warm gray bark'):
 m=D.materials[n];ns=m.node_tree.nodes;ls=m.node_tree.links
 for bsdf in [p for p in ns if p.type=='BSDF_PRINCIPLED']:
  q=ns.new('ShaderNodeGroup');q.node_tree=A;q.label='Bark joins at the same scaffold';q.width=255;q.location=(bsdf.location.x-285.,bsdf.location.y-1320.)
  for prev,dest,render_out in [('Earlier colour','Base Color','Colour'),('Earlier normal','Normal','Normal')]:
   sock=bsdf.inputs[dest]
   if sock.is_linked:ls.new(sock.links[0].from_socket,q.inputs[prev])
   elif dest=='Normal':ls.new(ns.new('ShaderNodeNewGeometry').outputs['Normal'],q.inputs[prev])
   else:q.inputs[prev].default_value=sock.default_value
   ls.new(q.outputs[render_out],sock)
S['union_base']='7c5eff79817848ebec3f6b01451dea31e7901f28'
S['revision']='Living Forks'
S['union_count']=len(members)
S['union_guide']='Original stored basal and distal controls remain intact. The evaluated basal cap on the mature branch sits farther into its original attachment, with a small associated rise of the parent bark. An editable modifier gradually broadens the lower shoulder and small upper ridge only where that actual branch is already well established.'
D.texts.new('Living Forks | one crown on the same trunk').write(S['union_guide'])
assert he(source)==old
r=dict(source=source.name,sha256=old,output=new.name,base=S['union_base'],members=members,skipped=skipped,guide_helpers=[x.name for x in o_guides],host_modifier='Living Forks | host-side shoulder',shared_cork='Continuous branch-and-trunk reference on the affected seats only',
 purpose='Independent shoulder growth on the original first-order axes, with a recessed mature cap, preserved original cage and an asymmetric upper ridge and lower collar.',
 scope='Old source faces, positions, shapes and bark charts are never rewritten; local native Set Position before the existing roundover and lattice controls.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(new),compress=True,relative_remap=True)
report.write_text(json.dumps(r,indent=2,ensure_ascii=False))
print('FORKS saved',new.name,[v['id']for v in members],flush=True)
