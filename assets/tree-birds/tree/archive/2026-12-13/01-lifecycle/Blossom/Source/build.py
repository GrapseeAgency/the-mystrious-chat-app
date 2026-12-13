"""Yoshino, one life | Blender 4.3.2. Run from restored tree with prepare.py."""
import bpy,numpy as np,math,sys,json,random,os,hashlib,time
from mathutils import Vector as V,Quaternion as Q, Matrix
from pathlib import Path
from math import sin, cos, pi, tau
from collections import defaultdict,Counter
T=time.time()
def log(*a):print('BLOSSOM',round(time.time()-T,2),*a,flush=True)
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'cache'; OUT=ROOT/'deliver'; OUT.mkdir(exist_ok=True)
SRC=ROOT/'baseline/mature/study-broad-boughs-62p6-final-editable.blend'
bpy.ops.wm.open_mainfile(filepath=str(SRC),load_ui=False,use_scripts=False)
S=bpy.context.scene;S.name='Yoshino | One life'
W=bpy.data.collections['01 Woody organs']
wood={o.name:o for o in W.objects}
rng=random.Random(981327);u=rng.uniform
Z=V((0,0,1));Y=V((0,1,0));X=V((1,0,0));O=V((0,0,0))
def col(name,link=True):
 c=bpy.data.collections.new(name)
 if link:S.collection.children.link(c)
 return c
def make(name,v,f,mats,c,tags=None,smooth=True):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
 for ma in mats:me.materials.append(ma)
 if tags is not None:me.polygons.foreach_set('material_index',np.asarray(tags,dtype='i'))
 if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype='?'))
 o=bpy.data.objects.new(name,me);c.objects.link(o)
 return o
def linear(obj):
 obj=obj.id_data
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for key in fc.keyframe_points:key.interpolation='LINEAR'
def animate(obj,key,samples):
 for f,v in samples:
  setattr(obj,key,v);obj.keyframe_insert(key,frame=f)
 linear(obj)
def animated_shape(o,poses):
 # Unchanged intervals can be discarded only between two identical neighbours.
 ind=[i for i,(f,v) in enumerate(poses) if i==0 or i==len(poses)-1 or not(np.array_equal(v,poses[i-1][1]) and np.array_equal(v,poses[i+1][1]))]
 while len(ind)>1 and np.array_equal(poses[ind[-1]][1],poses[ind[-2]][1]): ind.pop()
 if len(ind)<=1:return
 keys=[]; times=[]
 for j,i in enumerate(ind):
  f,v=poses[i]; sk=o.shape_key_add(name=('Graft' if i==0 else f'Station {f:03d}'),from_mix=False)
  if j==0:o.data.shape_keys.use_relative=False
  sk.interpolation='KEY_LINEAR'
  sk.data.foreach_set('co',np.ascontiguousarray(v,dtype='f').reshape(-1))
  times.append((f,sk.frame))
 kb=o.data.shape_keys;kb.name=o.name+' | tissue growth'
 animate(kb,'eval_time',times)
def shade(n,colour,rough=.67,trans=0.):
 m=bpy.data.materials.new(n);m.diffuse_color=(*colour,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*colour,1);b.inputs['Roughness'].default_value=rough
 b.inputs['Specular IOR Level'].default_value=.26
 if trans:
  ns=m.node_tree.nodes;L=m.node_tree.links;t=ns.new('ShaderNodeBsdfTranslucent');t.location=(0,-490);t.inputs[0].default_value=(*colour,1)
  mix=ns.new('ShaderNodeMixShader');mix.location=(445,130);mix.inputs[0].default_value=trans;L.new(b.outputs[0],mix.inputs[1]);L.new(t.outputs[0],mix.inputs[2]);dest=ns.get('Material Output');dest.location=(666,145);L.new(mix.outputs[0],dest.inputs[0])
 return m
def seasonal_keys(entries):
 # Art time is compressed in young growth; last 240 frames give a complete seasonal pass.
 return [(start+span*t,val)for start,span in [(-38,104),(67,104),(172,104),(277,107),(385,240)] for t,val in entries]
def color_cycle(mat,palette):
 for node in mat.node_tree.nodes:
  if node.type not in ['BSDF_PRINCIPLED','BSDF_TRANSLUCENT']:continue
  sock=node.inputs[0]
  animate(sock,'default_value',seasonal_keys([(t,(*c,1)) for t,c in palette]))
def pair(frac,n):
 x=max(0,min(n-1.0000001,frac*(n-1)));i=int(x)
 return i,x-i
def between(path,q):
 j,t=pair(q,len(path));return path[j]*(1-t)+path[j+1]*t
def tube(path,r1,r2,n=5):
 vs=[];fs=[];a=0
 for i,c in enumerate(path):
  z=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
  if not i:x=z.orthogonal().normalized()
  else:x=(x-z*z.dot(x)).normalized()
  y=z.cross(x);r=r1+(r2-r1)*i/(len(path)-1)
  vs.extend(c+r*(x*cos(tau*j/n)+y*sin(tau*j/n))for j in range(n))
  if i:
   a=i*n;fs.extend((a+j-n,a+(j+1)%n-n,a+(j+1)%n,a+j)for j in range(n))
 fs.extend([tuple(reversed(range(n))),tuple(range(a,a+n))]);return vs,fs
def axis_frame(ray,sky=Z):
 z=V(ray).normalized()
 if abs(z.dot(sky))>.995:sky=X
 x=z.cross(sky).normalized();y=z.cross(x).normalized()
 return Matrix((x,y,z)).transposed().to_quaternion()
def source_cache():
 ages=sorted(float(x.stem.split('-')[1])for x in CACHE.glob('pose-*.npz'))
 assert len(ages)==32 and ages[0]==.5 and ages[-1]==62.6
 poses=[]
 for age in ages:
  with np.load(CACHE/('pose-'+str(age)+'.npz')) as z:poses.append(dict(z))
 return ages,poses
ages,poses=source_cache();frames=[1+12*i for i in range(len(ages))]
F=poses[-1];P=poses[-2]
assert len(F)==len(wood)==1503
log('Geometry loaded',len(F),len(poses))
# Sub-graft buttress rings are inherited from the actual mature phase.
# Project the juvenile cambium through its first 85 mm and enlarge the lobes gradually.
def trunk(age,raw):
 if len(raw)==374:return raw
 final=F['TRUNK']; rings=raw.reshape(-1,11,3)
 shaft=np.concatenate([rings[1:],np.repeat(rings[-1:],11-len(rings),axis=0)],axis=0).reshape(-1,3)
 basal=final[110:].reshape(6,44,3).copy()
 fscale=np.mean(np.linalg.norm(rings[1]-rings[1].mean(0),axis=1))/np.mean(np.linalg.norm(final[:11]-final[:11].mean(0),axis=1))
 # Fade the additional lower root flare as the nursery stock ages; keep actual ring spacing.
 idx=np.arange(44)/4; idx0=np.floor(idx).astype(int); tt=(idx-idx0)[:,None]
 base60=P['TRUNK'].reshape(-1,11,3)[:2]
 def row(b):return b[idx0]*(1.-tt)+b[(idx0+1)%11]*tt
 a,b=row(rings[0]),row(rings[1]); A,B=row(base60[0]),row(base60[1])
 gain=min(1,max(0,(age-1.)/45.))**.74*fscale
 for j,s in enumerate((0.,.128,.278,.462,.676,.837)):
  basal[j,:,:2]=(a*(1-s)+b*s)[:,:2]+gain*(basal[j]-(A*(1-s)+B*s))[:,:2]
 return np.concatenate((shaft,basal.reshape(-1,3)))
def adapted(n,v):
 t=F[n]
 if len(v)==len(t):return v
 if n in {'B01','B01.3','B01.A2'}:
  # The welded shoulder changes topology in juvenile meshes. Pull its vertices back
  # along the same arm, using the 6-sided material stations of the native branch.
  if len(v)>48 or len(v)%6:
   if n=='B01':return np.vstack((v[:48],v[48:][((t[48:,None]-v[None,48:])**2).sum(-1).argmin(1)]))
   return v[((t[:,None]-v[None])**2).sum(-1).argmin(1)]
  raw=v.reshape(-1,6,3);d=raw.mean(1)
  if n=='B01':
   ext=np.concatenate((raw,np.repeat(raw[-1:],8-len(raw),axis=0))).reshape(-1,3)
   near=((t[48:,None]-t[None,:48])**2).sum(-1).argmin(1)
   return np.vstack((ext,ext[near]))
  # At the joint, scale the attached patch outward with its own cambium.
  orig=t[:42].reshape(-1,6,3);cent=orig.mean(1)
  if len(raw)<7:
   target=np.concatenate((raw,np.repeat(raw[-1:],7-len(raw),axis=0)))
  else:target=raw[:7]
  jj=((t[:,None]-cent[None])**2).sum(-1).argmin(1)
  radii=lambda q:np.mean(np.linalg.norm(q-q.mean(1)[:,None,:],axis=-1),axis=1)
  return target.mean(1)[jj]+(t-cent[jj])*(radii(target)/np.maximum(.0001,radii(orig)))[jj,None]
 nf=wood[n].get('facets_authored',6)
 assert len(v)%nf==0 and len(t)%nf==0,(n,len(v),len(t))
 r=v.reshape(-1,nf,3);return np.vstack((r,np.repeat(r[-1:],len(t)//nf-len(r),axis=0))).reshape(-1,3)
def rings(n,arr):
 if n=='TRUNK':return arr[:110].reshape(-1,11,3).mean(1)
 if n=='B01':arr=arr[:48]
 elif n in ['B01.3','B01.A2']:arr=arr[:42]
 return arr.reshape(-1,wood[n].get('facets_authored',6),3).mean(1)
def birth_pith(n):
 if n=='TRUNK':return np.zeros(3)
 return rings(n,F[n])[0]
# Collapse a new shoot into the actual parent station at the preceding sample.
# A fixed final-world origin would float when the parent itself is still elongating.
from functools import lru_cache
@lru_cache(None)
def rest_station(n):
 if n=='TRUNK':return np.zeros(3,dtype='f')
 k=next(i for i,p in enumerate(poses)if n in p)
 parent=wood[n]['parent_id']
 if parent not in poses[k-1]:return rest_station(parent)
 def ref(i):
  v=poses[i][parent]
  return rings(parent,trunk(ages[i],v)if parent=='TRUNK'else adapted(parent,v))
 start=ref(k-1);finish=ref(k)
 basal=rings(n,adapted(n,poses[k][n]))[0]
 delta=finish[1:]-finish[:-1]
 beta=np.clip(((basal-finish[:-1])*delta).sum(1)/np.maximum(1e-14,(delta*delta).sum(1)),0.,1.)
 hit=finish[:-1]+delta*beta[:,None]
 i=int(np.argmin(np.linalg.norm(hit-basal,axis=1)))
 return start[i]+beta[i]*(start[i+1]-start[i])

lines={}; stable={}; all_times={}; stem_pos={}
for n,o in wood.items():
 assert o.matrix_world==Matrix.Identity(4)
 old=rest_station(n); series=[];good=[]
 last=rings(n,F[n])
 for j,(a,f,pose) in enumerate(zip(ages,frames,poses)):
  if n in pose:
   v=trunk(a,pose[n]) if n=='TRUNK' else adapted(n,pose[n]);cent=rings(n,v)
   good.append(np.linalg.norm(cent-last,axis=-1).max()<.00020)
  else:
   v=np.tile(old,(len(F[n]),1));good.append(False)
  series.append((f,v))
 first=1+max((i for i,val in enumerate(good)if not val),default=-1)
 stable[n]=frames[first];lines[n]=[V(v) for v in last]
 all_times[n]=next(f for f,p in zip(frames,poses)if n in p)
 animated_shape(o,series)
 if n=='TRUNK':stem_pos={f:[V(x)for x in rings('TRUNK',v)] for f,v in series}
log('Native members keyed',len(wood),'stationary from',Counter(stable.values()))
# Selectable source components remain independently accessible; seasonal ornaments use lightweight instances.
early=col('02 | Nursery leaves');shoots=col('03 | Last-order spurs');can=col('04 | Flowers and leaves');fall=col('05 | Windfall')
protos=col('90 | Editable organ library • unhide to edit')
protos.hide_render=True;protos.hide_viewport=True
def prototype(name):
 p=col(name,False);protos.children.link(p);return p
stems=prototype('A | Flexing spur templates');buds=prototype('B | Rosy bud templates');flowers=prototype('C | Pedicel and flower templates')
blades=prototype('D | Serrate blades with petiole');petals=prototype('E | Petal fall')
# Palette in scene-linear light.
shootmat=shade('One-year wood | cinnamon',(.152,.069,.044))
filament=shade('Cherry | pale filaments',(.75,.48,.285))
pollen=shade('Cherry | golden anthers',(.96,.49,.048))
sepals=shade('Cherry | calyx',(.28,.043,.055))
petioles=shade('Cherry | leaf stalk',(.112,.145,.027))
stalk=shade('Cherry | pedicel',(.257,.08,.075))
budscale=shade('Cherry | folded blush',(.74,.184,.245),.52,.12)
pink=shade('Cherry | petal throat',(.87,.342,.425),.54,.24)
whites=[shade('Five petals | ivory %d'%i,c,.51,.28)for i,c in enumerate([(.948,.767,.76),(.91,.62,.679),(.968,.838,.813),(.89,.65,.708)])]
# A single broad sound canopy, with distinctly timed autumn cohorts.
leafcols=[]
for i in range(10):
 s=.70+u(0,.7);warm=u(0,1);t=u(-.035,.037)
 summer=(s*(.038+warm*.028),s*(.144+warm*.052),s*(.017+warm*.008))
 fallcolor=rng.choice([(.695,.245,.019),(.716,.36,.012),(.826,.55,.037),(.90,.482,.029),(.547,.155,.012)])
 mat=shade('Yoshino | leaf flush %02d'%i,summer,.51,.19)
 color_cycle(mat,[(0,(.292,.204,.074)),(.29,(.28,.138,.056)),(.38,(.205,.319,.038)),(.49,summer),(.62+t,summer),(.73+t,(.283,.287,.024)),(.795+t,fallcolor),(.965,(.304,.108,.025)),(1,(.201,.097,.032))])
 leafcols.append(mat)
vein=shade('Yoshino | raised midrib',(.208,.25,.052),.64)
# Source-extracted geometry normalized around the real basal ring. No proxy cards.
leaves=json.loads((CACHE/'leaves.json').read_text());flor=json.loads((CACHE/'blooms.json').read_text())
assert len(leaves['sites'])==3664 and len(flor['sites'])==1258
def addto(vv,ff,mm,v,f,material):
 b=len(vv);vv.extend(v);ff.extend(tuple(k+b for k in face)for face in f);mm.extend([material]*len(f) if isinstance(material,int)else material)
def relkey(o,alternate,label,curve):
 o.shape_key_add(name='Basis',from_mix=False);k=o.shape_key_add(name=label,from_mix=False)
 k.data.foreach_set('co',np.asarray(alternate,'f').reshape(-1))
 animate(k,'value',seasonal_keys(curve));linear(o.data.shape_keys)
for i,(b,p) in enumerate(leaves['variants']):
 root=V(np.mean(p['v'][:5],axis=0));z=V(b['v'][56])-root
 R=axis_frame(z).inverted()
 vv=[];ff=[];mm=[]
 transform=lambda x:R@(V(x)-root)
 pv=[transform(x)for x in p['v']];bv=[transform(x) for x in b['v']]
 # Sharpen irregular source teeth. Preserve the existing centre fold, original petiole and surface.
 for j in range(0,55,5):
  for side in (0,4):
   if (j//5)%2: bv[j+side]+=(bv[j+side]-bv[j+2])*.056+Z*.0006
 addto(vv,ff,mm,bv,b['f'],0);addto(vv,ff,mm,pv,p['f'],1)
 nerv=[bv[55]]+[bv[j+2]for j in range(0,55,10)]+[bv[56]]
 v,f=tube(nerv,.00043,.00009,3);addto(vv,ff,mm,v,f,2)
 ob=make('Blade %02d | source leaf'%i,vv,ff,[leafcols[i%len(leafcols)],petioles,vein],blades,mm)
 fold=[V((q.x*.19,q.y+.76*abs(q.x),q.z*.95))for q in vv];d=u(-.018,.018)
 relkey(ob,fold,'Unfurl at petiole',[(0,1.),(.30+d,1.),(.437+d,0.),(.812,.0),(.98,.25),(1,.25)])
for i,(p,heads) in enumerate(flor['variants']):
 root=V(np.mean(p['v'][:5],axis=0));z=V(np.mean(p['v'][-5:],axis=0))-root; R=axis_frame(z).inverted()
 tf=lambda x:R@(V(x)-root)
 vv=[];ff=[];mm=[];fold=[]
 p0=[tf(x)for x in p['v']];addto(vv,ff,mm,p0,p['f'],0);fold.extend(p0)
 for petals0,pedi,stam,calyx in heads:
  st=[tf(x)for x in pedi['v']];addto(vv,ff,mm,st,pedi['f'],0);fold.extend(st)
  cp=[tf(x)for x in calyx['v']];addto(vv,ff,mm,cp,calyx['f'],1);fold.extend(cp)
  h=sum(cp[1:],O.copy())/(len(cp)-1);ax=(h-cp[0]).normalized()
  pc=[tf(x)for x in petals0['v']];addto(vv,ff,mm,pc,petals0['f'],[2+j for j in petals0['mat']])
  for x in pc:
   dx=x-h;up=dx.dot(ax);rad=dx-ax*up
   fold.append(h+ax*(rad.length*.83+up*.57)+rad*.32)
  stamv=[tf(x)for x in stam['v']];addto(vv,ff,mm,stamv,stam['f'],[4+(j%3==1) for j in range(len(stam['f']))]);fold.extend(h+(x-h)*.46 for x in stamv)
  if len(petals.objects)<6:
   pet=[x-pc[2] for x in pc[:25]]
   make('Loose petal %02d'%len(petals.objects),pet,petals0['f'][:16],[whites[i%4]],petals)
 o=make('Cluster %02d | %d flowers'%(i,len(heads)),vv,ff,[stalk,sepals,whites[i%4],pink,filament,pollen],flowers,mm)
 d=u(-.024,.024)
 relkey(o,fold,'Basal opening • folded to cupped',[(0.,1.),(.121+d,1.),(.215+d,0.),(.40,0.),(.96,.0),(1.,1.)])
# Rosy bud scales made from the project's own ivory flower tips.
for i in range(4):
 vv=[];ff=[];mm=[]
 for j in range(3):
  d=V((.61*cos(j*tau/3),.61*sin(j*tau/3),1)).normalized()
  stem=[O.copy(),d*.003,d*.006];vs,fs=tube(stem,.00073,.00067);addto(vv,ff,mm,vs,fs,0)
  f=axis_frame(d);b=len(vv)
  for rr,h in ((.001,.004),(.003,.007),(.00335,.01),(.0015,.014),(.00012,.015)):
   vv.extend([f@V((rr*cos(k*tau/6),rr*sin(k*tau/6),h)) for k in range(6)])
  for s0 in range(4):
   a=b+6*s0
   for k in range(6):
    ff.append((a+k,a+(k+1)%6,a+(k+1)%6+6,a+k+6));mm.append(int(s0>0))
 make('Closed bud %d'%i,vv,ff,[sepals,budscale],buds,mm)
log('Mature source organ forms prepared',len(flowers.objects),len(blades.objects))
# Each new twig is a low-curvature, tapering extension with its own terminal rest angle.
# Its attachment point and every leaf and flower station are derived from the same sampled arc.
paths=[]
for i in range(28):
 flex=u(-.27,.27);side=u(-.14,.14);twist=u(-.38,.38)
 path=[V((flex*t*t+.027*sin(pi*2*t),side*t*t+.017*sin(3*pi*t),t+.023*sin(pi*t))) for t in np.linspace(0,1,9)]
 paths.append(path);v,f=tube(path,.0098,.0022,5);make('Spur %02d'%i,v,f,[shootmat],stems)
def row(p,axis,born,scale,nvariants,site,phase=0,roll=None,expiry=2000,idx=None):
 orient=axis_frame(axis)@Q(Z,u(-pi,pi) if roll==None else roll)
 return (V(p),tuple(orient.to_euler()),float(born),scale,rng.randrange(nvariants)if idx is None else idx,u(-.028,.028)+phase,u(0.,1.),site,expiry)
# All mature source-bearing sites, not an envelope distribution.
L=[];B=[];TIPS=[];nurs=[];U=[];lineage=[]
Bvariants=defaultdict(list)
for i,(st,g)in enumerate(flor['variants']):Bvariants[len(g)].append(i)
for nm,n,base,end in leaves['sites']:
 p=V(base);d=V(end)-p
 L.append(row(p,d,stable[n],u(.93,1.12),len(blades.objects),n,roll=u(-.5,.5)))
for nm,n,base,end,nf in flor['sites']:
 p=V(base);d=V(end)-p
 idx=rng.choice(Bvariants[nf]or Bvariants[4])
 B.append(row(p,d,stable[n]+2,u(.92,1.08),len(flowers.objects),n,idx=idx))
# Early leaf sites follow the advancing whip. Lower temporary foliage ages out as the crown opens.
for i in range(42):
 station=(i+.43)/42;index=1.56+station*7.44;birth=max(-14,station*61-12)
 phi=i*2.399963;d=V((cos(phi),sin(phi),u(-.08,.68)))
 p=between(lines['TRUNK'],index/9)
 nurs.append(row(p,d,birth,u(.79,1.14),len(blades.objects),'TRUNK',expiry=82+u(0,10),roll=u(-.44,.44)))
for n,tr in lines.items():
 if n=='TRUNK':continue
 depth=n.count('.');length=sum((a-b).length for a,b in zip(tr,tr[1:]));r=tr[-1].xy.length
 if length<.052:continue
 if depth<=2 and all_times[n]<118:
  for j in range(15 if depth==0 else 12):
   q=(j+.63)/(15 if depth==0 else 12)
   span=max(12,stable[n]-all_times[n]+12)
   born=all_times[n]-6+q*(min(span,34.))
   pt=between(tr,q);a=j*2.4+u(-.3,.3);axis=V((cos(a),sin(a),u(-.3,.63)))
   U.append((n,q,row(pt,axis,born,u(.86,1.15),len(blades.objects),n,roll=u(-.52,.52),expiry=150+u(-10,10))))
 if depth==0:continue
 count=1 if length<.14 else (2 if length<.33 else 3)
 if length>.63:count=4
 if depth==1 and length>.48:count+=2
 if rng.random()<.22:count=max(1,count-1)
 # More than one renewal axis on exposed tips; short and sparse toward the interior.
 for j in range(count):
  t=.17+.82*((j+.56+u(-.27,.27))/count)
  if j==count-1 and rng.random()<.48:t=u(.93,.999)
  p=between(tr,t)
  outward=V((p.x,p.y,0.0)).normalized()
  tangent=(between(tr,min(1,t+.02))-between(tr,t-.02)).normalized()
  radius=p.xy.length
  a=math.atan2(p.y,p.x)+(1 if j%2 else -1)*u(.42,1.69)
  low=max(0,1-(p.z-1.95)/1.34)
  elevation=u(-.48,.82)-.32*low
  if p.z>3.8:elevation=u(-.62,.33)
  d=(V((cos(a),sin(a),elevation))+tangent*u(.19,.75)+outward*u(.1,.84)).normalized()
  l=u(.135,.38) if length>=.17 else u(.075,.185)
  if depth<=2:l*=u(1.,1.37)
  if radius<.66:l*=.79
  if p.z>4.05:l*=.84
  birth=stable[n]+u(.1,4.9)
  ti=row(p,d,birth,l,len(paths),n);TIPS.append(ti)
  qrot=__import__('mathutils').Euler(ti[1]).to_quaternion();arc=[p+qrot@(q*l) for q in paths[ti[4]]]
  leaves_n=max(3,int(23*l+u(1.4,3.2)));clusters_n=max(2,int(15*l+u(.25,1.7)))
  delay=u(-.012,.012)+.008*low
  for k in range(leaves_n):
   z=(k+u(.28,.76))/leaves_n
   q=.105+.89*z;point=between(arc,q);phi=2.399963*k+u(-.42,.42)
   ray=(qrot@V((cos(phi),sin(phi),u(.34,1.23)))+Z*u(-.54,.16)).normalized()
   L.append(row(point,ray,birth+7.05,u(.84,1.27),len(blades.objects),n,delay,roll=u(-.57,.57)))
  for k in range(clusters_n):
   z=(k+u(.27,.77))/clusters_n
   q=.115+.87*z;point=between(arc,q);phi=2.399963*k+u(-.71,.71)
   ray=(qrot@V((cos(phi),sin(phi),u(.14,.95)))-Z*u(.07,.59)).normalized()
   B.append(row(point,ray,birth+8.15,u(.94,1.25),len(flowers.objects),n,delay))
# Staggered renewal wood in the upper tier. Each daughter is independently tangent to
# the parent extension; its own leaf and pedicel sites are measured along that daughter.
# A few low, angled sprays alter the silhouette without changing the inherited trunk.
def spur(p,d,l,n,birth):
 ti=row(p,d,birth,l,len(paths),n);TIPS.append(ti)
 rot=__import__('mathutils').Euler(ti[1]).to_quaternion();return [p+rot@(q*l)for q in paths[ti[4]]],rot
def adorn(path,rot,n,birth):
 for i in range(8):
  q=(i+u(.25,.7))/8;phi=2.399963*i+u(-.36,.36)
  ray=(rot@V((cos(phi),sin(phi),u(.17,.76)))+Z*u(-.46,.18)).normalized()
  L.append(row(between(path,q),ray,birth+7.1,u(.82,1.28),len(blades.objects),n,roll=u(-.6,.6)))
  if i>0 and i%3!=2:
   ray=(rot@V((cos(phi),sin(phi),u(.12,.91)))-Z*u(.21,.6)).normalized()
   B.append(row(between(path,q+.028),ray,birth+8.5,u(.9,1.24),len(flowers.objects),n))
for n,tr in lines.items():
 if n=='TRUNK' or n.count('.')>2:continue
 pl=sum((q-p).length for p,q in zip(tr,tr[1:]))
 if pl<.20:continue
 if tr[-1].z<3.40 and (n.count('.')>1 or rng.random()>.33):continue
 for i in range(2 if tr[-1].z>3.40 else 1):
  t=u(.37,.93);p=between(tr,t);a=math.atan2(p.y,p.x)+(-1 if i else 1)*u(.75,2.12)
  if p.z>4.00:z=u(-.47,.21)
  elif p.z>3.23:z=u(-.37,.9)
  else:z=u(-.75,.53)
  d=V((cos(a),sin(a),z)).normalized()
  length=u(.29,.61) if p.xy.length<1.8 else u(.18,.32)
  birth=max(u(188.,302.),stable[n]+u(8.,15.))
  arc,rot=spur(p,d,length,n,birth)
  for j in range(6):
   tt=(j+u(.2,.9))/6;phi=2.399963*j+u(-.37,.31)
   qq=between(arc,tt)
   v=(rot@V((cos(phi),sin(phi),u(.18,1.31)))+Z*u(-.46,.14)).normalized()
   born=birth+u(7.5,18.2)
   daughter,rt=spur(qq,v,u(.17,.35),n,born)
   adorn(daughter,rt,n,born)

log('Count: spur, leaf, umbel',len(TIPS),len(L),len(B))
# Native Geometry Nodes fields. Attribute data records known wood owners and node birth.
# No Python script needs to execute when users open or scrub the file.
names=list(wood);owner={n:j for j,n in enumerate(names)}
def carrier(name,data,prt):
 assert data
 ob=make(name,[tuple(d[0])for d in data],[],[],prt,[],False); me=ob.data
 for label,typ,values in [('natural_roll','FLOAT_VECTOR',[d[1]for d in data]),('first_frame','FLOAT',[d[2]for d in data]),('size_m','FLOAT',[d[3]for d in data]),('organ_index','INT',[d[4]for d in data]),('microclimate','FLOAT',[d[5]for d in data]),('salt','FLOAT',[d[6]for d in data]),('parent_index','INT',[owner[d[7]] for d in data]),('last_frame','FLOAT',[d[8]for d in data])]:
  att=me.attributes.new(label,typ,'POINT');arr=np.asarray(values,dtype='i'if typ=='INT'else'f')
  att.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value',arr.reshape(-1))
 ob['point_count']=len(data);ob['source']='Editable mature Yoshino • measured rings and source organs'
 return ob
def scatter(ob,kind,variants):
 ng=bpy.data.node_groups.new('Yoshino • '+ob.name,'GeometryNodeTree')
 ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 N=ng.nodes;E=ng.links
 def node(typ,label=''):
  k=N.new(typ);k.label=label;return k
 def wire(src,dst):
  if isinstance(src,bpy.types.NodeSocket):E.new(src,dst)
  else:dst.default_value=src
 def attr(key,t='FLOAT'):
  q=node('GeometryNodeInputNamedAttribute',key);q.data_type=t;q.inputs['Name'].default_value=key
  return q.outputs['Attribute']
 def op(op,a,b=None):
  k=node('ShaderNodeMath');k.operation=op;wire(a,k.inputs[0])
  if b!=None:wire(b,k.inputs[1])
  return k.outputs[0]
 def xyz(x,y,z):
  k=node('ShaderNodeCombineXYZ')
  for j,v in enumerate([x,y,z]):wire(v,k.inputs[j])
  return k.outputs[0]
 def mapr(x,a,b,t=0.,s=1.):
  k=node('ShaderNodeMapRange');k.clamp=True;k.interpolation_type='SMOOTHSTEP'
  for j,v in enumerate([x,a,b,t,s]):wire(v,k.inputs[j])
  return k.outputs[0]
 add=lambda a,b:op('ADD',a,b);mul=lambda a,b:op('MULTIPLY',a,b);sub=lambda a,b:op('SUBTRACT',a,b)
 def prod(*aa):
  r=aa[0]
  for x in aa[1:]:r=mul(r,x)
  return r
 geom=node('NodeGroupInput').outputs['Geometry']
 time=node('GeometryNodeInputSceneTime','Scene clock').outputs['Frame']
 alive=mapr(sub(time,attr('first_frame')),0,7)
 gain=attr('size_m')
 roll=attr('natural_roll','FLOAT_VECTOR')
 phase=node('ShaderNodeValue','Spring • summer • autumn • dormancy').outputs[0]
 animate(phase,'default_value',seasonal_keys([(0,0.),(1,1.)]))
 salt=attr('salt');s=add(phase,attr('microclimate'))
 if kind=='spur':scale=mul(alive,gain)
 if kind=='leaf':
  scale=prod(alive,gain,mapr(s,.291,.409),mapr(s,.875,.886,1.,0.),mapr(sub(attr('last_frame'),time),0,14))
 if kind=='blossom':
  scale=prod(alive,gain,mapr(s,.077,.171),mapr(s,.266,.327,1.,0.))
 if kind=='bud':
  scale=prod(alive,gain,add(.36,mul(1.1,mapr(s,.004,.089))),add(mapr(s,.075,.147,1.,0.),mul(.246,mapr(s,.91,.998))))
 if kind in ['leaf','blossom','petal']:
  speed=add(mul(time,.157),mul(salt,11.));wave=op('SINE',speed)
  vv=node('ShaderNodeVectorMath','Lagged blade flutter');vv.operation='ADD';wire(roll,vv.inputs[0]);wire(xyz(mul(wave,.048 if kind=='leaf' else .019),mul(wave,.019),0.),vv.inputs[1]);roll=vv.outputs[0]
 if kind in ['leaf','petal']:
  isp=kind=='petal';release=.275 if isp else .865
  # Delayed petal and leaf trajectories depart from actual authored sites.
  travel=s if isp else add(s,mul(sub(salt,.5),.116))
  flight=mapr(travel,release,release+(.072 if isp else .044))
  if isp:scale=prod(alive,gain,mapr(s,release-.003,release+.003),mapr(s,.433,.515,1.,0.))
  else:
   expiry=add(.926,mul(salt,.059))
   scale=prod(alive,gain,mapr(s,.291,.409),mapr(travel,expiry,add(expiry,.023),1.,0.),mapr(phase,.963,.999,1.,0.),mapr(sub(attr('last_frame'),time),0,14))
  axis=node('ShaderNodeSeparateXYZ');wire(node('GeometryNodeInputPosition').outputs[0],axis.inputs[0]);height=axis.outputs['Z']
  lean=add(mul(salt,11.25),mul(flight,21.23));swirl=prod(op('SINE',lean),op('SINE',mul(flight,pi)))
  ground=add(.009 if isp else .026,mul(salt,.011))
  offset=xyz(add(mul(swirl,.113),mul(flight,sub(mul(salt,.81),.16))),add(mul(swirl,.073),prod(flight,op('COSINE',mul(salt,32.)),.48)),mul(sub(ground,height),flight))
  move=node('GeometryNodeSetPosition','Abscission • wind drift to ground');wire(geom,move.inputs['Geometry']);wire(offset,move.inputs['Offset']);geom=move.outputs[0]
  vr=node('ShaderNodeVectorMath','Tumble');vr.operation='ADD';wire(roll,vr.inputs[0]);wire(xyz(mul(flight,6.53),mul(swirl,.84),mul(flight,8.3)),vr.inputs[1]);roll=vr.outputs[0]
  if not isp:
   # Flatten the resting blade, holding the spine near soil.
   settle=node('ShaderNodeMix','Settle lamina');settle.data_type='VECTOR'
   wire(mapr(flight,.89,1.),settle.inputs[0]);wire(roll,settle.inputs[4]);wire(xyz(0.,pi/2,mul(salt,14.7)),settle.inputs[5]);roll=settle.outputs[1]
 ci=node('GeometryNodeCollectionInfo','Native editable geometry');ci.inputs['Collection'].default_value=variants
 ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
 ins=node('GeometryNodeInstanceOnPoints','On branch stations');wire(geom,ins.inputs['Points'])
 wire(op('GREATER_THAN',scale,.00005),ins.inputs['Selection']);wire(ci.outputs[0],ins.inputs['Instance'])
 ins.inputs['Pick Instance'].default_value=True;wire(attr('organ_index','INT'),ins.inputs['Instance Index']);wire(roll,ins.inputs['Rotation']);wire(scale,ins.inputs['Scale'])
 dest=node('NodeGroupOutput');wire(ins.outputs['Instances'],dest.inputs['Geometry'])
 # Organize node graph by depth for subsequent editing.
 depth={}
 def place(n):
  if n in depth:return depth[n]
  depth[n]=max((place(link.from_node)+1 for x in n.inputs for link in x.links),default=0);return depth[n]
 for q in N:place(q)
 colnum=defaultdict(int)
 for k,h in depth.items():
  k.location=((h-max(depth.values()))*255+540,510-colnum[h]*365);colnum[h]+=1
 mod=ob.modifiers.new(kind+' • chronological growth','NODES');mod.node_group=ng
 return ob
def layer(name,rows,parent,kind,prototypes):return scatter(carrier(name,rows,parent),kind,prototypes)
main_shoots=layer('01 • Flowering spurs',TIPS,shoots,'spur',stems)
main_bud=layer('02 • Imbricate buds',B,can,'bud',buds)
main_flow=layer('03 • Axillary clusters',B,can,'blossom',flowers)
main_leaf=layer('04 • Leaf fans',L,can,'leaf',blades)
main_petal=layer('05 • Scattered petals',B,fall,'petal',petals)
whip=layer('06 • Whip and scaffold foliage',nurs+[r for n,q,r in U],early,'leaf',blades)
whipkeys=[]
for f,pose in zip(frames[:16],poses[:16]):
 pts=[tuple(between(stem_pos[f],(1.56+(i+.43)/42*7.44)/9))for i in range(42)]
 for n,q,rr in U:
  if n not in pose:pts.append(tuple(rest_station(n)));continue
  r=rings(n,adapted(n,pose[n]));pts.append(tuple(between(r,q)))
 whipkeys.append((f,np.asarray(pts,'f')))
animated_shape(whip,whipkeys)
# A growing leader over the graft's flat nursery cut. Leaf bases share the same
# animated path as the tapered leader cap. Both recede in the early scaffold years.
def epic_path(f):
 h=stem_pos[f][-1];tip=max(0.,min(1.,(85-f)/24.))
 return [h+V((.008*q+.029*q*q+.004*sin(q*tau),-.016*q*q+.006*sin(pi*q),.102*q))*tip for q in (0.,.17,.41,.63,.83,1.)],tip
def epic_mesh(f):
 path,t=epic_path(f)
 if not t:return [path[0]]*66,[]
 # Use the existing end ring itself, preserving all eleven radial offsets at the join.
 raw=poses[frames.index(f)]['TRUNK'][-11:]
 rad=[V(x)-path[0]for x in raw];vs=[];fs=[]
 for i,p0 in enumerate(path):
  size=(1.,.88,.57,.34,.195,.117)[i]
  vs.extend([p0+x*t*size for x in rad])
  if i:
   a=i*11;fs.extend((a+j-11,a+(j+1)%11-11,a+(j+1)%11,a+j)for j in range(11))
 fs.append(tuple(range(55,66)))
 return vs,fs
ev,ef=epic_mesh(1)
leader=make('Scion | extending apical tip',ev,ef,[wood['TRUNK'].active_material],early)
animated_shape(leader,[(f,np.array(epic_mesh(f)[0]))for f in frames[:8]])
epi=[]
for j in range(5):
 a=2.4*j+.24
 epi.append(row(epic_path(1)[0][j+1],V((cos(a),sin(a),.19+.22*j)),-17,.94-.1*j,len(blades.objects),'TRUNK',roll=.08,expiry=68))
top=layer('07 • Copper terminal flush',epi,early,'leaf',blades)
animated_shape(top,[(f,np.array(epic_path(f)[0][1:])) for f in frames[:8]])

log('Native instance graphs built')
# Neutral, independent floor. Delete this collection to use transparent tree only.
floor=col('80 | Removable ground and forest litter')
stage=col('81 | Studio daylight and cameras')
def rehome(o,c):
 for old in tuple(o.users_collection):old.objects.unlink(o)
 c.objects.link(o)
soil=bpy.data.objects['Neutral matte ground'];rehome(soil,floor)
soil.location.z=0.
fm=soil.data.materials[0];fm.name='Earth • camera sweep';fns=fm.node_tree.nodes;fl=fm.node_tree.links
bs=fns.get('Principled BSDF');bs.inputs['Roughness'].default_value=.89
point=fns.new('ShaderNodeNewGeometry');point.location=(-1330,380)
dist=fns.new('ShaderNodeVectorMath');dist.operation='LENGTH';dist.location=(-1100,330);fl.new(point.outputs[0],dist.inputs[0])
ramp=fns.new('ShaderNodeMapRange');ramp.location=(-875,350);fl.new(dist.outputs['Value'],ramp.inputs[0]);ramp.inputs['From Min'].default_value=.28;ramp.inputs['From Max'].default_value=1.77;ramp.interpolation_type='SMOOTHSTEP'
noise=fns.new('ShaderNodeTexNoise');noise.location=(-1100,-115);noise.inputs['Scale'].default_value=18;noise.inputs['Detail'].default_value=4.8;fl.new(point.outputs[0],noise.inputs[0])
cl=fns.new('ShaderNodeValToRGB');cl.location=(-835,-144);fl.new(noise.outputs[0],cl.inputs[0])
cl.color_ramp.elements[0].color=(.012,.006,.003,1.);cl.color_ramp.elements[1].color=(.158,.084,.03,1.)
mix=fns.new('ShaderNodeMixRGB');mix.location=(-379,255);mix.inputs[2].default_value=(.152,.156,.149,1.)
fl.new(ramp.outputs[0],mix.inputs[0]);fl.new(cl.outputs[0],mix.inputs[1]);fl.new(mix.outputs[0],bs.inputs[0])
bump=fns.new('ShaderNodeBump');bump.location=(-375,-174);bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.012;fl.new(noise.outputs[0],bump.inputs['Height']);fl.new(bump.outputs[0],bs.inputs['Normal'])
# Sky-toned sweep recedes behind the crown.
far=fns.new('ShaderNodeMapRange');far.inputs[1].default_value=2.1;far.inputs[2].default_value=21.;far.interpolation_type='SMOOTHSTEP';far.location=(-805,750)
fl.new(dist.outputs['Value'],far.inputs[0]);fl.new(far.outputs[0],bs.inputs['Emission Strength']);bs.inputs['Emission Color'].default_value=(.03,.071,.11,1.)
# Low meadow plants sit separately to keep the trunk line legible and the model reusable.
grass=[shade('Moss | '+str(i),c,.84,.04) for i,c in enumerate([(.127,.153,.029),(.19,.197,.055),(.253,.238,.084),(.068,.096,.018),(.107,.128,.041),(.22,.134,.043)])]
vv=[];ff=[];mm=[]
for j in range(4400):
 a=u(0,tau);r=.15+1.31*math.sqrt(rng.random())*(.87+.14*sin(a*6)+.08*cos(a*3))
 if r<.20 or u(0,1)<.25*r**3:continue
 if r<.4 and rng.random()<.81:continue
 root=V((cos(a)*r,sin(a)*r,-.002));f=rng.randrange(len(grass))
 for k in range(rng.randrange(2,6)):
  yaw=u(0,tau);d=V((cos(yaw),sin(yaw),0));side=Z.cross(d)
  h=u(.017,.082)*(1-r*.27);w=u(.0016,.0041)
  foot=root+d*u(.0002,.0096);mid=foot+Z*h*.72+d*h*.26;tip=foot+d*h*u(.41,1.34)+Z*h
  ix=len(vv);vv.extend([foot+side*w,foot-side*w,mid-side*w*.74,mid+side*w*.74,tip])
  ff.extend([(ix,ix+1,ix+2,ix+3),(ix+3,ix+2,ix+4)]);mm.extend([f,f])
make('Short grasses at the drip line',vv,ff,grass,floor,mm)
# The input camera and rig are preserved with a widened crown-safe framing.
cam=S.camera;rehome(cam,stage);cam.name='Yoshino | tracking camera'
cam.location=(6.8,-12.2,4.64);cam.rotation_euler=(V((.0,.0,2.14))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.84
for name,energy in [('Blue sky fill',105),('Broad side daylight',310),('Fine translucent rim',450)]:
 o=bpy.data.objects[name];rehome(o,stage);o.data.energy=energy
sun=bpy.data.lights.new('West sun','SUN');sun.energy=3.76;sun.angle=.065;sun.color=(1.,.872,.747)
key=bpy.data.objects.new('West sun',sun);stage.objects.link(key);key.location=(-5.5,-2.65,6.9);key.rotation_euler=(V((0,0,1.64))-key.location).to_track_quat('-Z','Y').to_euler()
S.world.color=(.475,.54,.65)
# Extra dimension in full view and in close crops. Existing bark nodes and collar
# coordinates remain; another nondestructive stratum supplies warm flecks and fissures.
for ma in set(o.active_material for o in wood.values()):
 if not ma or not ma.use_nodes:continue
 ns=ma.node_tree.nodes;li=ma.node_tree.links;b=next((x for x in ns if x.type=='BSDF_PRINCIPLED'),None)
 if b==None:continue
 large=ma==wood['TRUNK'].active_material
 def nd(kind,x,y):
  q=ns.new(kind);q.location=(x,y);return q
 pos=nd('ShaderNodeNewGeometry',-1460,-725)
 def grain(scales,y):
  mul=nd('ShaderNodeVectorMath',-1210,y);mul.operation='MULTIPLY';mul.inputs[1].default_value=scales;li.new(pos.outputs[0],mul.inputs[0])
  n=nd('ShaderNodeTexNoise',-990,y);n.inputs['Detail'].default_value=4.7;n.inputs['Scale'].default_value=1.;n.inputs['Roughness'].default_value=.61
  li.new(mul.outputs[0],n.inputs[0]);return n.outputs[0]
 corr=grain((37,41,6) if large else (63,65,14),-760);cleft=grain((21,23,169),-1220)
 cc=nd('ShaderNodeValToRGB',-716,-775);cc.color_ramp.elements[0].position=.31;cc.color_ramp.elements[0].color=(.018,.009,.006,1.)
 cc.color_ramp.elements[1].position=.72;cc.color_ramp.elements[1].color=(.236,.145,.088,1.)
 e=cc.color_ramp.elements.new(.46);e.color=(.057,.031,.018,1.)
 e=cc.color_ramp.elements.new(.50);e.color=(.147,.091,.063,1.)
 li.new(corr,cc.inputs[0]);mx=nd('ShaderNodeMixRGB',-426,-764);mx.inputs[0].default_value=.64 if large else .48
 if b.inputs[0].is_linked:li.new(b.inputs[0].links[0].from_socket,mx.inputs[1])
 else:mx.inputs[1].default_value=b.inputs[0].default_value
 li.new(cc.outputs[0],mx.inputs[2]);th=nd('ShaderNodeMapRange',-673,-1170);th.clamp=True;th.interpolation_type='SMOOTHSTEP';th.inputs[1].default_value=.655;th.inputs[2].default_value=.746
 li.new(cleft,th.inputs[0]);mix=nd('ShaderNodeMixRGB',-181,-750);li.new(th.outputs[0],mix.inputs[0]);li.new(mx.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.304,.199,.144,1.)
 li.new(mix.outputs[0],b.inputs[0])
 bump0=nd('ShaderNodeBump',-87,-1180);bump0.inputs['Strength'].default_value=.52;bump0.inputs['Distance'].default_value=.0029 if large else .00081
 if b.inputs['Normal'].is_linked:li.new(b.inputs['Normal'].links[0].from_socket,bump0.inputs['Normal'])
 li.new(cc.outputs[0],bump0.inputs['Height']);li.new(bump0.outputs[0],b.inputs['Normal'])
# Two camera choices: the exact original measured view, and one gentle track on the young subject.
fixed=cam.copy();fixed.data=cam.data.copy();fixed.name='Source view | 5.55 m';stage.objects.link(fixed)
fixed.location=(6.8,-12.2,5.0);fixed.rotation_euler=(V((0,0,1.82))-fixed.location).to_track_quat('-Z','Y').to_euler();fixed.data.ortho_scale=5.55
yaw=math.radians(53.);co=V((14*sin(yaw),-14*cos(yaw),2.40))
cam.rotation_euler=(-co).to_track_quat('-Z','Y').to_euler()
for f,h,z in [(1,.20,.75),(13,.435,1.23),(25,.685,1.88),(37,1.03,2.67),(49,1.36,3.42),(61,1.67,4.10),(73,1.85,4.73),(97,2.09,5.47),(120,2.15,5.83),(169,2.16,5.91),(282,2.17,5.97)]:
 cam.location=co+V((0,0,h));cam.data.ortho_scale=z;cam.keyframe_insert('location',frame=f);cam.data.keyframe_insert('ortho_scale',frame=f)
linear(cam);linear(cam.data)

S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=40;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1;S.cycles.sample_clamp_indirect=1.2
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.18
S.render.resolution_x=1440;S.render.resolution_y=1440;S.render.resolution_percentage=100;S.render.fps=24;S.render.filepath='//render/Yoshino-'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.film_transparent=False
S.frame_start=1;S.frame_end=625
S.timeline_markers.clear()
for f,title in [(1,'Grafted whip'),(37,'First forks'),(85,'Scaffold'),(111,'Young leaf'),(157,'Young fall'),(195,'First heavy bloom'),(222,'Open crown'),(298,'Spreading canopy'),(331,'Summer renewal'),(373,'Full stature'),(385,'Rest'),(403,'Buds'),(421,'Unfold'),(440,'Peak blossom'),(461,'Petal rain'),(481,'Leaf out'),(514,'Summer'),(557,'Gold begins'),(580,'Amber'),(598,'Abscission'),(625,'Winter')]:
 S.timeline_markers.new(title,frame=f)
# Metadata and edit notes stay with the native scene.
S['source_commit']='cf183ac9dfa7dafa67983e1ce06a2c3799b121d6'
S['source_folder']='assets/tree-birds/tree/sakura/lifecycle'
S['growth_samples']=json.dumps(dict(zip(frames,ages)))
S['source_wood_count']=len(wood);S['original_leaf_sites']=3664;S['original_bloom_sites']=1258
S['supplemental_spurs']=len(TIPS);S['leaf_sites']=len(L);S['cluster_sites']=len(B)
S['source_wood_ids']=json.dumps(names)
S['story']='Sustained single lineage. 1–373 chronological growth; 385–625 one mature seasonal cycle. The synthetic years are art time, not calendar dates.'
txt=bpy.data.texts.new('READ ME • Yoshino')
txt.write("""YOSHINO   /   ONE LIFE
Blender 4.3.2 • native shape keys and Geometry Nodes. No script autorun or downloads.

1   Grafted whip      37   First forks     111   Open young canopy
195 Young bloom      222   Leafing          331   Mature spread
385 Dormant           403   Buds             440   Full bloom
461 Petal rain       481   Leaf out         514   Summer
580 Autumn            598   Release          625   Winter

The 1,503 named wood objects retain the original mature topology. Use Object Data >
Shape Keys to edit their time stations. Dates refer to synthetic growth, not measured years.
Each point on a carrier is a real shoot, leaf or flower site. See the Spreadsheet for
parent_index, first_frame, microclimate, size_m and natural_roll. parent_index resolves
through the ordered source_wood_ids property on this scene. The linked variants are kept
in collection 90 (enable in viewport only for editing). Collection 80 removes the floor.
For a transparent cutout disable 80 in renders, then Film > Transparent.
The compressed young cycles and final spring-to-winter pass use the same attached tree. The active camera tracks young growth; a separate source camera keeps its original fixed scale.
Body samples come from exact source stations; early topology differences and intermediate
ages are retargeted art interpolation. New terminal spurs, air currents and release are
visual models, not exhaustive tissue, climate, contact or collision simulation.
""")
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10.5;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_cavity=True
for o in bpy.context.selected_objects:o.select_set(False)
bpy.context.view_layer.objects.active=wood['TRUNK'];S.frame_set(440);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Yoshino-One-Life.blend'),compress=True)
log('File saved')
