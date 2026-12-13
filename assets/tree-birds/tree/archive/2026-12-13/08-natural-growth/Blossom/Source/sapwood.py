"""Yoshino / First Branches. Apply only to one of the two approved Wind inputs.
Does not build a new tree. Run on Blender 4.3.2 with -- path/to/new.blend
"""
import bpy,sys,math,hashlib,json
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from mathutils import Vector,Euler,Quaternion
D=bpy.data;S=bpy.context.scene
src=Path(bpy.data.filepath).resolve()
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert dest.suffix=='.blend' and src!=dest
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert sha in {'5ae4963e6f46ef467539f3aeb3b7a5aa4db553a92f7b76ad656fdc1da305456d','e6f9c998fe5c83b4982f7cb1e275a549159e732e1c7eb480f71f34fb36255e6d'},'Apply to original fourth pass only.'
W=D.collections['01 Woody organs'].objects;T=W['TRUNK']; ids=json.loads(S['source_wood_ids'])
assert len(W)==1503
leaders=D.collections['02 | Nursery leaves'].objects
scion=next(ob for ob in leaders if ob.name.startswith('Scion'))
flush=next(ob for ob in leaders if ob.name.startswith('06 '))
terminal=next(ob for ob in leaders if ob.name.startswith('07 '))
wind=flush.modifiers[0].object
assert wind.type=='LATTICE'
R=np.random.default_rng(138844)
def xyz(k):
 v=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',v);return v.reshape(-1,3).astype('d')
def write(k,v):
 k.data.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
def basis(ob):
 ob.data.vertices.foreach_set('co',xyz(ob.data.shape_keys.key_blocks[0]).astype('f').ravel());ob.data.update()
def prop(a):
 b=np.empty(len(a.data),'i' if a.data_type=='INT' else 'f');a.data.foreach_get('value',b);return b
def put(a,v):
 a.data.foreach_set('value',np.ascontiguousarray(v,'i' if a.data_type=='INT' else 'f'))
def smooth(u):
 u=np.clip(u,0,1);return u*u*(3-2*u)
def curve(o):return o.animation_data.action.fcurves
def linear(c,x,y):
 c.keyframe_points.clear();c.keyframe_points.add(len(x));c.keyframe_points.foreach_set('co',np.column_stack([x,y]).astype('f').ravel())
 for kp in c.keyframe_points:kp.interpolation='LINEAR'
 c.update()
# A second clock: growth can pause for winter without stopping weather or the seasonal material graphs.
# Preserve absolute times and topology inside each shape-key bank. The new horizontal segments are rests.
ref=np.array([1,13,13,25,37,49,49,61,73,85,97,121,145,169,169,193,229,277,325,349,373,373,385],float)
now=np.array([1,49,94,114,135,149,199,207,214,221,228,239,249,257,301,310,324,341,359,367,376,382,385],float)
def clock(t):return np.interp(t,now,ref)
def at(t):
 x=np.asarray(t)
 return np.where((x<1)|(x>385),x,np.interp(x,ref,now))
def retime(c,sample=False):
 k=c.keyframe_points
 if not len(k):return
 lo,hi=k[0].co.x,k[-1].co.x
 if hi<=1 or lo>385:return
 # Include the exact original knots and both ends of every rest, even where the old channel skipped keys.
 times=sorted({round(float(at(p.co.x)),5) for p in k}|{n for x,n in zip(ref,now) if lo<=x<=hi})
 if sample:times=sorted(set(times)|set(range(int(times[0]),int(times[-1])+1)))
 linear(c,times,[c.evaluate(clock(t)) for t in times])
def morph(ob,sample=False):
 ks=ob.data.shape_keys
 if ks and ks.animation_data and ks.animation_data.action:
  for c in curve(ks):retime(c,sample)
def soft_axis(v):
 # Interpolate the longitudinal creases of the smoothed cage for seats on a curved thin stem.
 for weight in (.042,.125,.125):
  b=np.empty((2*len(v)-1,3));b[::2]=v;b[1::2]=(v[:-1]+v[1:])*.5
  b[2:-1:2]+=weight*(v[2:]-2*v[1:-1]+v[:-2]);v=b
 return v
def at_ring(pts,z):
 return np.array([np.interp(z,pts[:,2],pts[:,i])for i in range(3)])
# Juvenile trunk. The pith follows the SAME bent wood and original ten rings; the old whip was an
# almost uniform cylinder. Limit radius at a new extension, not height. Restore the exact old
# surface by its final two keys. Also delay the central bole's former 13–27 cm sudden girth gain.
tk=T.data.shape_keys.key_blocks
centers=[];ts=[];tips=[];radii=[]
target_mm=[5.5,10.8,17.3,24.6,34.9,45.7,55.,65.,74.,83.,91.,97.,103.,108.,112.,116.,120.,124.,128.,133.,137.,141.,145.,149.,153.,159.,171.,181.8]
for j,k in enumerate(tk):
 a=xyz(k);rings=a[:110].reshape(10,11,3);p=rings.mean(1);z=p[:,2];L=(z-z[0])/(z[-1]-z[0]);width=np.linalg.norm(rings-p[:,None,:],axis=2).mean(1)
 early=1-smooth((j-4)/9)
 adult=smooth((j-24)/3)
 basal=(1-adult)*target_mm[j]/1000+adult*width[0]
 tip=np.interp(j,[0,1,2,3,4,5,6,9,14],[.002,.0023,.00275,.0032,.0039,.0044,.0051,.009,.019])
 taper=tip+(basal-tip)*(1-L)**.78
 # Preserve the ancestral swelling at the root and allow terminal bud rings to remain welded.
 taper[1:3]*=np.array([1.062,1.027])
 target=taper*early+width*(basal/width[0])*(1-early)
 if j>=26:target=width
 radial=target/width
 if j<26:
  rings[:]=p[:,None,:]+(rings-p[:,None,:])*radial[:,None,None]
  a[110:,:2]=p[0,:2]+(a[110:,:2]-p[0,:2])*radial[0]
  write(k,a)
 centers.append(p);ts.append(1+12*j);tips.append(target[-1]);radii.append(target)
basis(T)
def section(f):
 a=float(np.clip((clock(f)-1)/12,0,len(centers)-1));i=int(a);j=min(i+1,len(centers)-1)
 return centers[i]*(1-(a-i))+centers[j]*(a-i)
# Carry the tip over the actual narrower end, never leave a second thicker cap on top.
for j,k in enumerate(scion.data.shape_keys.key_blocks):
 a=xyz(k).reshape(6,11,3);p=a.mean(1);r=np.linalg.norm(a[0]-p[0],axis=1).mean()
 if r>0:
  a[:]=p[:,None,:]+(a-p[:,None,:])*min(1,.98*tips[j]/r)
  write(k,a)
basis(scion)
# Taper the ends of the first scaffolds. Only alter wood before welded collars become established.
for i in range(1,9):
 ob=W[f'B{i:02d}']
 for k in ob.data.shape_keys.key_blocks:
  if not k.name.startswith('Station'):continue
  f=int(k.name.split()[1])
  if f>73:continue
  a=xyz(k);v=a[:48].reshape(8,6,3);p=v.mean(1);l=np.cumsum(np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1)])
  if l[-1]<.0001:continue
  r=np.linalg.norm(v-p[:,None,:],axis=2).mean(1)
  end=np.interp(f,[37,49,61,73],[.0016,.0021,.00265,.0031])
  frac=l/l[-1];kfac=1-.25*(1-smooth((f-37)/36))
  scale=np.minimum(kfac,np.maximum(end,r[0]*kfac*(1-frac)**1.35+end*frac)/np.maximum(.00001,r))
  v[:]=p[:,None,:]+(v-p[:,None,:])*scale[:,None,None]
  if i==1 and f in (37,49):
   # Re-seat B01 in the smooth young pith before its collar matures.
   v[0]+=np.array([.0128,.0021,0.])*(1 if f==37 else .54)
  write(k,a)
 basis(ob)
# Revise all plant-age channels together; leave the independent native annual curves untouched.
for ob in list(W)+list(leaders)+list(D.collections['06 | Sweeping lateral fans'].objects):
 morph(ob)
 if ob.animation_data and ob.animation_data.action:
  for c in curve(ob):
   if 'Uneven cambium' in c.data_path:
    retime(c,True)
    if ob.name in ['B06','B07','B08']:
     for kp in c.keyframe_points:kp.co.y*=smooth((kp.co.x-(199 if ob.name=='B06' else 207))/14)
     c.update()
for ob in D.collections['08 | Root collar'].objects:morph(ob,True)
for ob in D.objects:
 if ob.type!='MESH' or 'first_frame' not in ob.data.attributes:continue
 attrs=ob.data.attributes
 for n in ['first_frame','last_frame']:
  if n in attrs:
   old=prop(attrs[n]);put(attrs[n],at(old))
# The old whip put many stations at one basal ring, sized as mature leaflets on a moving pole.
# Place its 42 existing blades in alternate order at fixed nodes reached by the elongating stem.
# They retire during dormancy instead of marching up the trunk as the new rings spread.
attrs=flush.data.attributes
whip=np.where(prop(attrs['parent_index'])==ids.index('TRUNK'))[0];assert len(whip)==42
nodes=np.r_[np.linspace(.214,.533,8),np.linspace(.582,1.57,16),np.linspace(1.68,2.825,9),np.linspace(3.0,5.23,9)]
a=prop(attrs['first_frame']);b=prop(attrs['last_frame']);ratio=prop(attrs['size_m'])
for i,(j,z) in enumerate(zip(whip,nodes)):
 a[j]=(-15+i*1.60 if z<.54 else np.interp(z,[x[-1,2] for x in centers[:6]], [1,49,114,135,149,207])-2)
 b[j]=np.interp(z,[.2,.81,1.68,2.,4.],[74,79,184,186,284])
 ratio[j]=R.uniform(.93,1.24)
put(attrs['first_frame'],a);put(attrs['last_frame'],b);put(attrs['size_m'],ratio)
# In-between samples keep each station on the narrow, bending leader, not on
# a chord cutting across two positions of the tip. Preserve the original moving scaffold sites.
orig=flush.data.shape_keys;fc=curve(orig)[0];before=[xyz(k) for k in orig.key_blocks]
knots=sorted(set([round(x.co.x,5)for x in fc.keyframe_points]+list(range(1,253,2))))
lens=[]
for f in knots:
 u=np.clip(fc.evaluate(f)/10,0,len(before)-1);a=int(u);b=min(a+1,len(before)-1)
 v=before[a]*(1-u+a)+before[b]*(u-a);p=soft_axis(section(f))
 v[whip]=[at_ring(p,z) for z in nodes];lens.append(v)
for j,(f,v) in enumerate(zip(knots,lens)):
 k=orig.key_blocks[j]if j<len(orig.key_blocks)else flush.shape_key_add(name='Leader',from_mix=False)
 k.name='Alternate %06.2f'%f;k.interpolation='KEY_LINEAR';write(k,v)
linear(fc,knots,[k.frame for k in orig.key_blocks]);basis(flush)
for x in (D.objects['Yoshino | growing leader'],D.objects['Yoshino | growing leader'].data):
 for c in curve(x):retime(c,True)
# A young green-red stem with narrow horizontal pores. Older gray-brown bark is the
# original material, reached via an animated mix rather than replacing the mature shader.
mat=T.active_material;nt=mat.node_tree
def mk(kind,label,x,y):
 n=nt.nodes.new('ShaderNode'+kind);n.label=label;n.location=(x,y);return n
output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
adult_link=output.inputs['Surface'].links[0].from_socket
x=output.location.x;y=output.location.y-520
seed=mk('TexCoord','Woody surface',x-1220,y)
scale=mk('VectorMath','Horizontal lenticels',x-1020,y);scale.operation='MULTIPLY';scale.inputs[1].default_value=(98,98,535)
pores=mk('TexNoise','Young pores',x-830,y);pores.inputs['Scale'].default_value=1;pores.inputs['Detail'].default_value=1.8
colors=mk('ValToRGB','Olive / red-brown juvenile wood',x-580,y)
ramp=colors.color_ramp;ramp.elements[0].position=.35;ramp.elements[0].color=(.057,.031,.013,1)
ramp.elements[1].position=.705;ramp.elements[1].color=(.37,.21,.10,1)
ramp.elements.new(.659).color=(.148,.086,.039,1)
stem=mk('BsdfPrincipled','Smooth young wood',x-285,y);stem.inputs['Roughness'].default_value=.46
replace=mk('MixShader','Bark matures with age',x+90,y+490);output.location.x+=340
link=nt.links.new
for u,v in [(seed.outputs['Object'],scale.inputs[0]),(scale.outputs[0],pores.inputs['Vector']),(pores.outputs['Fac'],colors.inputs[0]),(colors.outputs[0],stem.inputs['Base Color']),(stem.outputs[0],replace.inputs[1]),(adult_link,replace.inputs[2]),(replace.outputs[0],output.inputs['Surface'])]:link(u,v)
for f,m in [(1,0.),(49,.06),(94,.06),(150,.30),(199,.30),(253,.68),(301,.68),(360,1.)]:
 replace.inputs[0].default_value=m;replace.inputs[0].keyframe_insert('default_value',frame=f)
# Temporary low wood common to young crown-raised ornamental trees. Each new axis develops from
# one existing node; higher shoots feel more light. The lower tier loses light and retires in
# successive dormant seasons. This is an authored nursery lifecycle, not a horticultural forecast.
nursery=D.collections.new('10 | Transient nurse branches');S.collection.children.link(nursery)
axes=[]; leaves=[];buds=[];edges=[]
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True).clip(.000000001)
def forward(a,h):return np.array([cos(a)*cos(h),sin(a)*cos(h),sin(h)])
def euler(v,r):
 q=Vector(v).to_track_quat('Z','Y') @ Quaternion((0,0,1),r);return q.to_euler('XYZ')[:]
def shape(f,pulses):return sum(smooth((f-b)/(e-b))*s for b,e,s in pulses)
def axis(z,deg,tilt,radius,phases,retire,par=-1,slot=0):
 # Make internodes of uneven length; a lengthening terminal node and age-dependent radius.
 a=deg*pi/180;h=tilt*pi/180
 b=phases[0][0];M=sum(m for _,_,m in phases);idx=len(axes)
 order=1 if par<0 else axes[par]['order']+1
 count=max(5,int(round(M/.046))+1);s=np.linspace(0,1,count);s[1:-1]+=R.uniform(-.21,.21,count-2)/(count-1)
 phi=R.uniform(-pi,pi);u=(s[:-1]+s[1:])*.5
 heading=a+.145*np.sin(5*u+phi)+R.uniform(-.107,.107,len(u))+.125*np.sin(13*u+phi)
 climb=h+.139*np.cos(5.1*u+phi)+R.uniform(-.078,.078,len(u))+.23*(u**4)
 dirs=np.stack([np.cos(heading)*np.cos(climb),np.sin(heading)*np.cos(climb),np.sin(climb)],1)
 p=np.vstack((np.zeros(3),np.cumsum(dirs*(np.diff(s)*M)[:,None],axis=0)))
 t=unit(np.gradient(p,axis=0));uu=unit(np.cross(t,[0,0,1]));vv=np.cross(t,uu)
 ang=np.arange(7)*2*pi/7
 rim=uu[:,None,:]*np.cos(ang)[None,:,None]+vv[:,None,:]*np.sin(ang)[None,:,None]
 s=s*M;births=np.empty(count)
 # Linear inverse at the end of a flush so the terminal buds do not wait until the following spring.
 for j,k in enumerate(s):births[j]=next(l for l in range(-21,302) if shape(l,phases)>=k-1e-6)
 ax=dict(order=order,z=z,deg=deg,r=radius,par=par,slot=slot,phase=phases,retire=retire,M=M,s=s,p=p,rim=rim,birth=b,offset=sum(len(x['s'])for x in axes),n=count)
 axes.append(ax)
 for j in range(1,count):
  q=a+(-1 if j%2 else 1)*R.uniform(.7,1.56)+R.uniform(-.17,.17)
  # Alternate short-petioled leaves; as extension advances, earlier leaves spread and tips point up.
  hleaf=R.uniform(-.24,.35)+.65*(j/(count-1))**3
  rot=euler(forward(q,hleaf),R.uniform(-1.07,1.07))
  leaves.append([idx,j,rot,births[j]-3.75,retire+2,R.uniform(1.,1.36),R.uniform(-.042,.037),R.random(),int(R.integers(22))])
  if j==count-1 or j%6==4:
   rot=euler(forward(a+R.uniform(-1.24,1.24),R.uniform(.64,1.27)),R.uniform(-.92,.92))
   leaves.append([idx,j,rot,births[j]-1.,retire+1,R.uniform(.79,1.11),R.uniform(-.04,.045),R.random(),int(R.integers(22))])
  if retire>230 and births[j]<148 and j>1 and R.random()<.35:
   rot=euler(forward(q,R.uniform(.39,1.28)),R.uniform(-1.21,1.21))
   buds.append([idx,j,rot,172,retire+2,R.uniform(.81,1.04),R.uniform(-.026,.022),R.random(),int(R.integers(4))])
 return idx
spec=[
 (.322,204,33,3.6,[(-12,19,.241)],74),
 (.438,28,24,4.1,[(-9,24,.291)],82),
 (.657,133,41,5.3,[(10,37,.337),(100,125,.211)],176),
 (.848,257,23,5.1,[(18,44,.416),(101,126,.235)],180),
 (1.093,53,37,7.3,[(26,48,.353),(95,123,.48)],184),
 (1.371,194,28,8.6,[(36,49,.198),(98,132,.676)],188),
 (1.52,323,39,8.3,[(95,125,.621)],191),
 (1.758,96,33,11,[(100,136,.747),(202,224,.398)],276),
 (1.951,235,17,13.1,[(102,135,.847),(197,223,.492)],280),
 (2.178,10,21,12.8,[(104,139,.735),(199,224,.516)],284),
 (2.411,165,33,14.4,[(110,142,.715),(202,226,.525)],287),
 (2.702,34,27,13.8,[(115,144,.716),(202,227,.523)],291)]
for args in spec:
 i=axis(*args);x=axes[i];f=x['birth'];ret=x['retire']
 if i<2:continue
 for slot,sign in [(.24,1),(.49,-1),(.67,1),(.89,-1)]:
  if i<4 and slot>.6:continue
  j=int(np.argmin(abs(x['s']-x['M']*slot)))
  start=next(u for u in range(f,252) if shape(u,x['phase'])>=x['s'][j]-1.e-7)+int(R.integers(3,9))
  if start<94:start=96+int(R.integers(0,14))
  if start>142 and start<197:start=202+int(R.integers(0,9))
  if start>ret-29:continue
  length=R.uniform(.255,.47)*x['M']*(1-.36*slot);delta=R.uniform(31,76)*sign
  sub=axis(0,x['deg']+delta,R.uniform(14,50),x['r']*.435,[(start,min(150 if start<150 else 245,start+int(R.integers(13,28))),length)],ret,i,j)
  if i>6 and start<150:
   for direction,ratio in [(-1,.43),(1,.73)]:
    y=axes[sub];b=int(R.integers(198,213))
    axis(0,y['deg']+direction*R.uniform(41,67),R.uniform(21,64),2.6,[(b,b+14,R.uniform(.119,.264))],ret,sub,int((y['n']-1)*ratio))
for x in axes:
 off=x['offset']*7
 for i in range(x['n']-1):
  for j in range(7):
   a=off+i*7+j;b=off+i*7+(j+1)%7;edges.append((a,b,b+7,a+7))
 edges.append(tuple(off+j for j in reversed(range(7))));edges.append(tuple(off+7*(x['n']-1)+j for j in range(7)))
print('LATERALS',len(axes),len(edges),len(leaves),len(buds),flush=True)
def pose(f):
 p=soft_axis(section(f));paths=[];limbs=[]
 for x in axes:
  s=x['s'];q=x['p'];M=x['M'];end=x['retire']
  base=at_ring(p,x['z']) if x['par']<0 else paths[x['par']][x['slot']]
  L=shape(f,x['phase']);t=np.minimum(s,L)
  # Same persistent nodal positions. Only the active internode extends. Age then adds radial wood.
  a=np.column_stack([np.interp(t,s,v) for v in q.T])
  age=smooth((f-x['birth'])/(end-x['birth']-.01))
  thick=(.59+.41*age)*x['r']*min(1.,L/max(.04,.48*M))*.001
  r=np.minimum(thick,.00062+thick*np.clip((L-t)/M,0,1)**1.18)
  r=r*(1+.22*(s==0));rim=x['rim'].copy()
  j=max(0,int(np.searchsorted(s,L,'right'))-1)
  if j+1<len(s):rim[j+1:]=rim[j] if abs(L-s[j])<.00001 else rim[j+1]
  # A dormant cut in the nursery sequence. The severed tips drop to ground and settle
  # under turf over the next few beats, never grow back into the trunk in reverse.
  if f>end:
   u=smooth((f-end)/6.);v=smooth((f-end-6)/6.)
   a[:,2]*=1-.91*u
   a*=(1-.96*v)
   if x['par']<0:
    base[2]+=(.044-base[2])*u
    base[0]+=.135*u*cos(x['deg']*pi/180);base[1]+=.135*u*sin(x['deg']*pi/180)
   r*=(1-v)
   if f>=end+12:a[:]=0
  centers0=a+base
  paths.append(centers0);limbs.append((centers0[:,None,:]+rim*r[:,None,None]).reshape(-1,3))
 def stations(group):return np.array([paths[i][j] for i,j,*_ in group])
 return np.vstack(limbs),stations(leaves),stations(buds)
# Contiguous phase knots preserve closed rims on each axis. Additional dormant cuts sampled every frame.
frames=sorted(set(range(1,304,2))|set(range(70,97))|set(range(172,205))|set(range(273,305))|{49,94,114,135,149,199,207,214,221,228,239,249,257})
def animated(name,poses,triangles=()):
 m=D.meshes.new(name);m.from_pydata(poses[0].tolist(),[],triangles);m.update();ob=D.objects.new(name,m);nursery.objects.link(ob)
 if triangles:
  for p in m.polygons:p.use_smooth=True
  m.materials.append(mat)
 for f,pose0 in zip(frames,poses):
  k=ob.shape_key_add(name='Nursery %03d'%f,from_mix=False);k.interpolation='KEY_LINEAR';write(k,pose0)
 ks=m.shape_keys;ks.use_relative=False
 ks.keyframe_insert('eval_time',frame=1);linear(curve(ks)[0],frames,[k.frame for k in ks.key_blocks])
 mod=ob.modifiers.new('Crown field | rooted breeze','LATTICE');mod.object=wind
 return ob
def carrier(title,poses,sites,src,scaffold=False):
 ob=animated(title,poses);m=ob.data
 for i,n in enumerate(['first_frame','last_frame','size_m','microclimate','salt','organ_index'],3):
  a=m.attributes.new(n,'INT' if i==8 else 'FLOAT','POINT');put(a,[row[i] for row in sites])
 for n,c in [('parent_index',[row[0] for row in sites] if scaffold else [0]*len(sites)),('axis_id' if scaffold else 'nurse_axis',[row[0] for row in sites]),('internode',[row[1] for row in sites])]:
  put(m.attributes.new(n,'INT','POINT'),c)
 a=m.attributes.new('natural_roll','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.array([row[2] for row in sites],'f').ravel())
 mod=ob.modifiers.new('Inherited seasonal organs','NODES');mod.node_group=src.modifiers[-1].node_group
 return ob
poses=list(zip(*(pose(f) for f in frames)))
shoot=animated('Nurse wood | annual extension and release',poses[0],edges)
shoot['site_table']=json.dumps([[x['offset'],x['n'],x['par'],x['slot'],x['z'],x['retire'],x['birth'],x['phase']]for x in axes],separators=(',',':'))
leaf=carrier('Nurse wood | alternating serrate blades',poses[1],leaves,flush)
for prefix,title in [('02','first buds'),('03','first axillary flowers'),('05','first drifting petals')]:
 orig=next(o for o in D.objects if o.name.startswith(prefix+' •'))
 carrier('Nurse wood | '+title,poses[2],buds,orig)
# Alternate leaves on leader extensions and short-shoot clusters. Track the MOVING arc of
# each of the eight inherited scaffolds and trunk rather than revealing final-world positions.
extensions=[]; coords=[]
for tag in ['TRUNK']+['B%02d'%i for i in range(1,9)]:
 ob=W[tag];e=ob.data.shape_keys;fc=curve(e)[0]
 if tag=='TRUNK':guides=[soft_axis(section(f))for f in frames]
 else:
  support=[xyz(k)[:48].reshape(8,6,3).mean(1)for k in e.key_blocks]
  guides=[]
  for f in frames:
   key=np.clip(fc.evaluate(f)/10,0,len(support)-1);a=int(key);b=min(a+1,len(support)-1)
   guides.append(soft_axis(support[a]*(1-key+a)+support[b]*(key-a)))
 dists=np.asarray([np.cumsum(np.r_[0.,np.linalg.norm(np.diff(v,axis=0),axis=1)])for v in guides])
 radii=dists[:,-1];mx=radii[-1]
 # Each center remains on actual wood. No station is copied to the final crown ahead of extension.
 points=np.arange(.229 if tag=='TRUNK' else .064,mx,.046 if tag=='TRUNK' else .047)
 stations=np.asarray([np.column_stack([np.interp(points,d,k) for k in g.T])for d,g in zip(dists,guides)])
 for j,L in enumerate(points):
  born=float(np.interp(L,radii,frames))
  if L<radii[0]:born=-12+L*18
  if tag=='TRUNK':
   stop=78 if L<1.25 else 186 if L<3.0 else 284
   amount=1 if L<1.45 else (2 if j%3 else 3)
  else:
   stop=284;amount=int(R.integers(2,5))
  for l in range(amount):
   angle=j*2.4+2*pi*l/amount+R.uniform(-.28,.28);elevation=R.uniform(-.56,.77)
   angle0=euler(forward(angle,elevation),R.uniform(-1.08,1.08))
   extensions.append([ids.index(tag),j,angle0,born-3.2+R.uniform(-.85,.72),stop+R.uniform(-3,3),R.uniform(.84,1.27),R.uniform(-.038,.032),R.random(),int(R.integers(22))])
   coords.append(stations[:,j])
carrier('Spring extensions | leader and eight scaffolds',np.stack(coords,axis=1),extensions,flush,True)
S['extension_blade_sites']=len(extensions)
# Ease the tracking lens down toward the whip for separation from the distant studio sward.
# The fixed whole-tree framing and all three portrait cameras stay as authored.
cam=D.objects['Yoshino | growing leader']
base=cam.rotation_euler.x;dof=cam.data.dof;dof.focus_distance=18.
for f,deg,stop in [(1,3.95,2.6),(49,3.2,2.8),(94,3.2,2.8),(149,1.6,3.3),(199,1.6,3.3),(226,.29,7.),(245,0.,14.),(257,0.,128.)]:
 shift=math.radians(deg)
 cam.rotation_euler.x=base+shift;cam.delta_location.z=18*(1/math.tan(base+shift)-1/math.tan(base))
 cam.keyframe_insert('rotation_euler',index=0,frame=f);cam.keyframe_insert('delta_location',index=2,frame=f)
 dof.aperture_fstop=stop;dof.keyframe_insert('aperture_fstop',frame=f)
for f,active in [(1,True),(257,False)]:
 dof.use_dof=active;dof.keyframe_insert('use_dof',frame=f)
S['nursery_input_scene_sha256']=sha
S['field_members']=len([ob for ob in S.objects if any(m.type=='LATTICE' and m.object==wind for m in ob.modifiers)])
S['nurse_axes']=len(axes);S['nurse_blade_sites']=len(leaves);S['nurse_bloom_sites']=len(buds)
S['source_clock']=json.dumps([now.tolist(),ref.tolist()])
S['previous_hash']=sha;S['main_base']='3fa80e41baf05438e63d9dae99458c1aba51af5e'
S['revision']='First Branches | cambium and the nursery years'
S['source_growth_samples']=S['growth_samples'];S['growth_samples']=json.dumps({str(int(round(float(at(int(k)))))):v for k,v in json.loads(S['growth_samples']).items()})
guide='''FIRST BRANCHES / Yoshino. Native Blender 4.3.2. Saved from Wind in the Branches.
Follow “Yoshino | growing leader” for detail, or the unchanged wide/profile cameras to compare scale.
This accelerated age study separates annual cycles from growth: a grafted whip with its first laterals,
two juvenile extensions, vegetative rest, low-branch release, early bloom, and the ancestral crown.
Original keys and fan axis tables still use the source age clock. Scene[source_clock] is [display,source].
In 10 | Transient nurse branches, site_table rows are [ring offset,count,parent,slot,height,release,birth,flushes].
The older adult poses and flower graphs remain editable. Juvenile growth is authored, not a growth prediction.
The earlier reference notes follow; consult current timeline markers instead of previous juvenile frame numbers.

'''
text=D.texts['READ ME • Yoshino'];before=text.as_string();text.clear();text.write(guide+before)
for marker in list(S.timeline_markers):
 if marker.frame<385:S.timeline_markers.remove(marker)
for f,n in [(1,'Whip • first laterals'),(32,'First summer'),(55,'First autumn'),(76,'Nursery rest'),(109,'Second extension'),(134,'Young forks'),(158,'Autumn • second flush'),(182,'Dormant low cuts'),(195,'First light bloom'),(228,'Primary framework'),(259,'Gold'),(280,'Dormant crown lift'),(300,'Returning flower'),(335,'Expanding canopy'),(376,'Full stature')]:S.timeline_markers.new(n,frame=f)
if not S.camera.name.startswith('Profile'):
 S.camera=cam
 S.frame_set(18)
else:S.frame_set(440)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
print('SAVED',dest.name,flush=True)
