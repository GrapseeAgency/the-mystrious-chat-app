"""Surface aging on the unchanged A Bud Becomes a Branch. Run separately for each master.
blender -b BASE.blend --disable-autoexec -t 3 --python-exit-code 7 -P cork.py -- NEW.blend SourceLedger.json
"""
import bpy,sys,json,hashlib,numpy as np,re,math
from pathlib import Path
D=bpy.data;S=bpy.context.scene
old=Path(D.filepath).resolve();out,receipt=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
base_hash=hashlib.sha256(old.read_bytes()).hexdigest()
is_phone='-Profile' in old.stem
assert base_hash==('575d32140035439dc560ed9cae8810f6f611b1ab10c1aadebe3768583fc42b25'if is_phone else '0c28777b77ce7cc123edaa40ef6eb5c75c00479914f81e9699af3e9b482097c4')
assert out!=old and out.suffix=='.blend' and not out.exists() and not out.is_relative_to(old.parent)
assert S['revision']=='A Bud Becomes a Branch'
wood=D.collections['01 Woody organs']; roots=D.collections['08 | Root collar']
assert len(wood.objects)==1503 and len(roots.objects)==6
tag='Yoshino | cork lines';A='yd_cork_chart';B='yd_cork_tissue'
def read(vs):
 a=np.empty(len(vs)*3,dtype=np.float32);vs.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def store(m,k,arr):
 assert len(m.vertices)==len(arr) and np.isfinite(arr).all() and k not in m.attributes
 m.attributes.new(k,'FLOAT_VECTOR','POINT').data.foreach_set('vector',arr.ravel().astype('f'))
def valid_tube(m):
 # The first stitched quad goes one vertex around and one complete ring up.
 # A welded collar may rotate the first quad, remove it entirely, or
 # append its own patch. Find the strongest ring stride in the real edges.
 quads=[tuple(f.vertices)for f in m.polygons if f.loop_total==4]
 tips=[0]*25
 for ring in quads:
  for i,v in enumerate(ring):
   d=abs(v-ring[(i+1)%4])
   if 4<=d<=24:tips[d]+=1
 k=max(range(4,25),key=lambda i:tips[i])
 good=set(tuple(sorted(w))for w in quads)
 n0=len(m.vertices)//k
 assert n0>=2 and tips[k]>=5,(m.name,k,n0,tips)
 nr=1
 for j in range(n0-1):
  st=j*k
  hits=sum(tuple(sorted((st+t,st+(t+1)%k,st+k+(t+1)%k,st+k+t)))in good for t in range(k))
  if hits<k*.59:break
  nr+=1
 assert nr>=2,(m.name,k,nr,tips)
 return k,nr

def pause_calendar():
 a=json.loads(S['annual_windows']);q=float(S.frame_start)
 xx=[q];yy=[max(0.,(q-a[0][0])/a[0][1])]
 for i,(start,length)in enumerate(a):
  if q<start<=S.frame_end:xx.append(float(start));yy.append(float(i))
  end=start+length
  if q<end<=S.frame_end:xx.append(float(end));yy.append(float(i+1))
 if xx[-1]<S.frame_end:
  start,length=a[-1];xx.append(float(S.frame_end));yy.append(len(a)-1+(S.frame_end-start)/length)
 assert len(xx)==len(yy) and sorted(xx)==xx
 return np.asarray(xx),np.asarray(yy)
clock_x,clock_y=pause_calendar()
def birth_time(o,keys,active):
 anim=keys.animation_data
 if not keys.use_relative and anim and anim.action:
  fs=[f for f in anim.action.fcurves if f.data_path=='eval_time']
  if fs:
   p=[list(x.co)for x in fs[0].keyframe_points]
   lookup={}
   for t,val in p: lookup.setdefault(round(val,3),t)
   # Use native animation-clock minutes, not the shape's old station label.
   xs,ys=np.array(sorted(lookup.items())).T
   assert len(xs)>1,(o.name,p[:8])
   ys=np.maximum.accumulate(ys)
   when=np.interp(active,[k.frame for k in keys.key_blocks],np.interp([k.frame for k in keys.key_blocks],xs,ys))
   return np.maximum(1,np.minimum(when,S.frame_end))
 # Some monolithic covers have only a relative growth slider, so their
 # attributes use the established graft date instead of pretending to
 # have independent ring times.
 return np.full(len(active), max(1.,float(S.frame_start)))
def fallback(o,root=False):
 # Welded trims can have no exact ring topology after shoulder cleanup.
 # Keep a separate record and use the rest-position main axis, with a
 # small median cross-section rather than the full crown bounding box.
 m=o.data;bank=m.shape_keys
 p=read(bank.key_blocks[-1].data if bank else m.vertices)
 c=p.mean(0);r=p-c;uu,ss,vv=np.linalg.svd(r,full_matrices=False)
 basis=vv.T
 if np.linalg.det(basis)<0:basis[:,1]*=-1.
 d=r@basis;q=d[:,[1,2,0]]
 arc=np.ptp(q[:,2]);rad=float(np.median(np.linalg.norm(q[:,:2],axis=1)))
 q[:,:2]*=.66
 seed=hashlib.sha256(o.name.encode()).digest();salt=np.array([int.from_bytes(seed[x:x+2],'little')/65535*6 for x in (0,2,4)])
 q=q+salt
 t=1.
 if bank and not bank.use_relative:
  ks=bank.key_blocks;valid=[x.frame for x in ks if np.linalg.norm(np.ptp(read(x.data),axis=0)) >= max(.00008,arc*.055)]
  if valid:t=birth_time(o,bank,np.array([min(valid)]))[0]
 b=np.interp(t,clock_x,clock_y)
 arr=np.stack((np.full(len(p),b),np.full(len(p),max(.00005,rad)),np.exp(-np.maximum(0.,p[:,2])/.2)),axis=1)
 store(m,A,q);store(m,B,arr)
 return dict(id=o.name,rings=0,sides=0,verts=len(p),appended=0,ring_formations=[round(t,6)],ring_arc_m=[round(arc,6)],radius_mm=[round(rad*1000,6)],
  chart='Welded or untracked original surface; local principal axis',chart_sha=hashlib.sha256(q.astype('f').tobytes()+arr.astype('f').tobytes()).hexdigest())

def surface(o,root=False):
 m=o.data;bank=m.shape_keys
 if not bank:return fallback(o,root)
 ks=bank.key_blocks
 try:k,n=(11,10)if o.name=='TRUNK' and len(m.vertices)==374 else valid_tube(m)
 except (AssertionError,IndexError,ValueError):return fallback(o,root)
 ln=n*k
 base=read(ks[-1].data)
 p=base[:ln].reshape(n,k,3)
 c=p.mean(1); arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
 radius=np.linalg.norm(p-c[:,None,:],axis=2).mean(1)
 if arc[-1]<.001 or np.max(radius)<.000035:return fallback(o,root)
 if root:
  formed=np.ones(n)
 else:
  shape=np.stack([read(q.data)[:ln].reshape(n,k,3) for q in ks])
  cent=shape.mean(2);r=np.linalg.norm(shape-cent[:,:,None,:],axis=-1).mean(-1)
  along=np.linalg.norm(np.diff(cent,axis=1),axis=-1)
  connection=np.maximum(np.c_[along[:,0],along],np.c_[along,along[:,-1]])
  formed_in=((r>=np.maximum(.000045,np.minimum(.00025,radius*.025))[None,:]) & (connection>=.00019))
  live=formed_in.any(0);index=formed_in.argmax(0)
  if o.name=='TRUNK':
   print('TRUNK rings',len(live),int(np.count_nonzero(live)),round(float(arc[-1]),3),flush=True)
   assert np.count_nonzero(live)==10
   if np.any(~live):
    for j in np.flatnonzero(~live):
     i=np.flatnonzero(live)[np.argmin(np.abs(np.flatnonzero(live)-j))]
     index[j]=index[i]
  elif not np.all(live):return fallback(o,root)
  formed=birth_time(o,bank,np.asarray([a.frame for a in ks])[index])
 # The raw angular chart wraps without a UV seam. Stable meter distances
 # follow a rest surface instead of sampling a moving world-space pattern.
 p0=np.tile(np.arange(k)*2*np.pi/k,n)
 h=hashlib.sha256(o.name.encode()).digest()
 salt=np.array([float(int.from_bytes(h[x:x+2],'little'))/65535. for x in range(0,6,2)])
 phase=2*np.pi*salt[2]
 cr=np.repeat(np.maximum(.0008,radius*.66),k)
 t=np.repeat(arc,k)
 chart=np.stack((np.cos(p0+phase)*cr+salt[0]*6,
                 np.sin(p0+phase)*cr+salt[1]*6,t+salt[2]*9),axis=1)
 # Set each ring's age at its expansion, not at the beginning of the file.
 b=np.interp(formed,clock_x,clock_y)
 shelter=np.repeat(np.exp(-np.maximum(0.,c[:,2])/(.35 if root else .2)),k)
 tissue=np.stack((np.repeat(b,k),np.repeat(radius,k),shelter),axis=1)
 collar=None
 if o.name=='TRUNK':
  assert (ln,k,len(base))==(110,11,374)
  # Lock the integrated collar charts into the first bole ring's chart.
  # Do not march over the four stripes as if those indices ran up the
  # main stem. They are six layers of 44, four root shoulders per layer.
  xy=p[0,:,:2]-c[0,:2]
  master,_alpha,_rank,_sv=np.linalg.lstsq(xy,chart[:k,:2]-salt[:2]*6.,rcond=None)
  rest=base[ln:]
  x2=(rest[:,:2]-c[0,:2])@master+salt[:2]*6.
  z2=rest[:,2]-c[0,2]+salt[2]*9.
  rt=np.concatenate([np.concatenate([np.full(11,j) for j in range(4)])for i in range(6)])
  assert len(set(rt))==4
  rk=rest.reshape(6,4,11,3);rr=np.linalg.norm(rk-rk.mean(2)[:,:,None,:],axis=-1).mean(2)
  thickness=np.repeat(rr.reshape(-1),11)
  shelter=np.exp(-np.maximum(0.,rest[:,2])/.2)
  chart=np.vstack((chart,np.c_[x2,z2]))
  tissue=np.vstack((tissue,np.c_[np.full(len(rest),b[0]),thickness,shelter]))
  collar=dict(stride=44,components=4,rings_per_component=6,vertices=264,rest_radius_range_mm=[round(float(rr.min()*1000),4),round(float(rr.max()*1000),4)])
 elif ln<len(base):
  extra=base[ln:]
  nd=((extra[:,None,:]-base[None,:ln,:])**2).sum(-1).argmin(-1)
  chart=np.vstack((chart,chart[nd]));tissue=np.vstack((tissue,tissue[nd]))
 store(m,A,chart);store(m,B,tissue)
 return dict(id=o.name,chart='Seamless cage rings',integrated_collar=collar,rings=n,sides=k,verts=len(base),appended=len(base)-ln,ring_formations=[round(f,5)for f in formed],
    ring_arc_m=arc.round(6).tolist(),radius_mm=(radius*1000).round(5).tolist(),
    chart_sha=hashlib.sha256(chart.astype('f').tobytes()+tissue.astype('f').tobytes()).hexdigest())
rows=[]
for i,o in enumerate([*wood.objects,*roots.objects]):
 assert o.type=='MESH' and o.data.users==1
 try:rows.append(surface(o,o.name.startswith('Collar tongue')))
 except Exception as x:raise RuntimeError(o.name)from x
 if i%150==0:print('CORK chart',i,rows[-1]['id'],flush=True)
assert len(rows)==1509
G=D.node_groups.new(tag,'ShaderNodeTree');n=G.nodes;L=G.links
def socket(name,kind,inout='INPUT'):G.interface.new_socket(name=name,in_out=inout,socket_type='NodeSocket'+kind)
for k,t in [('Earlier colour','Color'),('Earlier normal','Vector'),('Earlier roughness','Float'),('Strength','Float')]:socket(k,t)
for k,t in [('Colour','Color'),('Normal','Vector'),('Roughness','Float'),('Dry bark','Float'),('Furrow','Float')]:socket(k,t,'OUTPUT')
counter=0
def node(t,label):
 global counter
 q=n.new(t);q.label=label;q.width=190;q.location=(220*(counter//11),-175*(counter%11));counter+=1;return q
def put(i,x):
 if isinstance(x,bpy.types.NodeSocket):L.new(x,i)
 else:i.default_value=x
def op(s,a,b,label=''):
 p=node('ShaderNodeMath',label or s);p.operation=s;put(p.inputs[0],a);put(p.inputs[1],b);return p.outputs[0]
def f(a,b):return op('MULTIPLY',a,b)
def a(a,b):return op('ADD',a,b)
def s(a,b):return op('SUBTRACT',a,b)
def smooth(x,lo,hi,label):
 p=node('ShaderNodeMapRange',label);p.interpolation_type='SMOOTHERSTEP';p.clamp=True
 put(p.inputs['Value'],x);put(p.inputs['From Min'],lo);put(p.inputs['From Max'],hi)
 return p.outputs[0]
def vec(t,p,q):
 n1=node('ShaderNodeVectorMath','Stem-bound coordinates');n1.operation=t;put(n1.inputs[0],p);put(n1.inputs[1],q);return n1.outputs[0]
def field(name):
 p=node('ShaderNodeAttribute',name);p.attribute_name=name;return p.outputs['Vector']
def noise(rc,scale,label,d=2.):
 p=node('ShaderNodeTexNoise',label);p.inputs['Scale'].default_value=1.;p.inputs['Detail'].default_value=d
 put(p.inputs['Vector'],vec('MULTIPLY',rc,scale));return p.outputs['Fac']
def mix(x,c,d,label):
 p=node('ShaderNodeMixRGB',label);put(p.inputs[0],x);put(p.inputs[1],c);put(p.inputs[2],d);return p.outputs[0]
def bump(height,normal,amount,distance,label):
 p=node('ShaderNodeBump',label);put(p.inputs['Strength'],amount);put(p.inputs['Distance'],distance);put(p.inputs['Height'],height);put(p.inputs['Normal'],normal);return p.outputs[0]
c=node('NodeGroupInput','Surface underneath').outputs;o=node('NodeGroupOutput','Surface for Cycles').inputs
v=field(A);u=node('ShaderNodeSeparateXYZ','Tissue date, radius and shelter')
put(u.inputs[0],field(B))
born,rad,sh=u.outputs
tm=node('ShaderNodeValue','The tree\'s existing succession of seasons');tmo=tm.outputs[0]
for x,y in zip(clock_x,clock_y):tmo.default_value=y;tmo.keyframe_insert('default_value',frame=x)
for fc in G.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
age=s(tmo,born)
# In first-year wood pigments are still warm and the rough cork is sparse.
ready=smooth(age,.06,.78,'First outer cork')
oldish=smooth(age,2.35,10.6,'Gradual dulling on old wood')
thick=smooth(rad,.008,.058,'Only on thicker wood')
scar=f(ready,smooth(rad,.00002,.00044,'Only bark assets with a chart'))
t=f(c['Strength'],scar)
cork=f(oldish,thick)
under=noise(v,(36.,36.,3.95),'Soft grey and olive mottle',4.)
mask=noise(v,(95.,95.,19.),'Cork varies along the same stem',3.)
grain=noise(v,(2000.,2000.,489.),'Fine horizontal cork fibres',2.)
stretch=noise(v,(53.,53.,6.8),'Sparse stretches of young skin',3.)
# Sharp furrow width is softened and irregular along its own length.
dist=node('ShaderNodeTexVoronoi','Old cork pulls apart along the grain');dist.feature='DISTANCE_TO_EDGE';dist.inputs['Scale'].default_value=1.
put(dist.inputs['Vector'],vec('MULTIPLY',v,(77.,77.,14.)))
edge=s(1.,smooth(dist.outputs['Distance'],.019,.081,'Fine broken edges'))
furrow=f(f(edge,cork),smooth(mask,.45,.68,'Fragments, not full-length striping'))
# Flattened lenticels run across the branch rather than pointing downhill.
let=node('ShaderNodeTexVoronoi','Uneven lenticels in the existing skin');let.inputs['Scale'].default_value=1.
put(let.inputs['Vector'],vec('MULTIPLY',v,(101.,101.,590.)))
diam=a(.081,f(.094,mask))
lip=f(smooth(let.outputs['Distance'],.01,.055,'Fold of cork'),s(1.,smooth(let.outputs['Distance'],diam,a(diam,.061),'Irregular tapered lip')))
incise=f(f(ready,s(1.,smooth(let.outputs['Distance'],.021,.062,'Fine core'))),smooth(mask,.13,.58,'Lenticel contrast'))
lip=f(f(lip,smooth(stretch,.23,.70,'Break the lenticel belt')),s(1.,f(.58,cork)))
cool=mix(under,(.098,.052,.032,1),(.187,.141,.108,1),'Warm copper with varied undertones')
weather=mix(under,(.060,.044,.029,1),(.207,.168,.131,1),'Faint grey-brown mottling')
weather=mix(f(sh,.33),weather,(.072,.076,.049,1),'Cooler close to ground')
skin=mix(cork,cool,weather,'Copper shoots against older grey bark')
skin=mix(f(f(ready,lip),.48),skin,(.275,.203,.145,1),'Muted open lenticels')
skin=mix(f(incise,.24),skin,(.072,.042,.018,1),'Dark pore at centre')
skin=mix(f(furrow,.54),skin,(.064,.045,.030,1),'Only shallow weather splits')
col=mix(f(t,a(.40,f(.19,cork))),c['Earlier colour'],skin,'Preserve inherited bark scars, adjust cork and grain')
h=a(f(.42,grain),s(f(.51,lip),a(f(.14,incise),f(.66,furrow))))
normal=bump(h,c['Earlier normal'],f(t,a(.44,f(.52,cork))),a(.000055,f(.00115,thick)),'Add shallow relief; preserve inherited normals')
rough=a(f(c['Earlier roughness'],s(1.,t)),f(t,a(.44,a(f(.14,smooth(mask,.1,.7,'Roughness in patches')),f(.21,cork)))))
for k,x in [('Colour',col),('Normal',normal),('Roughness',rough),('Dry bark',cork),('Furrow',furrow)]:put(o[k],x)
mats={'Stem | scars of the first shoots':.61,'Cherry warm gray bark':.73,'Fine reddish cherry branchlet':.64,'Yoshino established gray-brown bark and restrained horizontal l':.65}
for name,k in mats.items():
 mat=D.materials[name];N=mat.node_tree.nodes;J=mat.node_tree.links
 for p in [q for q in N if q.type=='BSDF_PRINCIPLED']:
  group=N.new('ShaderNodeGroup');group.node_tree=G;group.label='Compass of the same growing bark';group.width=255;group.location=(p.location.x-300.,p.location.y-930.)
  group.inputs['Strength'].default_value=k
  for output,dst,src in [('Colour','Base Color','Earlier colour'),('Normal','Normal','Earlier normal'),('Roughness','Roughness','Earlier roughness')]:
   inp=p.inputs[dst]
   if inp.is_linked:J.new(inp.links[0].from_socket,group.inputs[src])
   elif dst=='Normal':J.new(N.new('ShaderNodeNewGeometry').outputs['Normal'],group.inputs[src])
   else:group.inputs[src].default_value=inp.default_value
   J.new(group.outputs[output],inp)
S['cork_parent']='2d0cbd197951336533741adda5da3aac40e7c339'
S['cork_sections']=len(rows)
S['revision']='Cork Lines'
S['cork_guide']='The parent cages and calendars are unaltered. Stable cork charts ride the same permanent growth rings and root collars. Minor weathering is shaded relief, not geometry.'
D.texts.new('Cork Lines | read the living bark').write(S['cork_guide'])
print('CORK all surfaces',len(rows),sum(x['verts']for x in rows),'group nodes',len(n),flush=True)
assert hashlib.sha256(old.read_bytes()).hexdigest()==base_hash
report=dict(source=old.name,source_sha256=base_hash,output=out.name,anchor_commit=S['cork_parent'],node_group=G.name,materials=mats,attr=[A,B],
    seasonal_clock=np.c_[clock_x,clock_y].tolist(),surfaces=rows,scope='Point attributes on current rest cages, by native evaluation time when a ring first exceeds the smaller of 2.5% of its mature radius and 0.25 mm, with a 0.045 mm floor and a longitudinal connection gate.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
receipt.write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('CORK wrote',out.name,flush=True)
