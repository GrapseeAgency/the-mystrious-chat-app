"""Readonly anatomy and attachment deduction from the exact published Utsuroi scene."""
import bpy,numpy as np,math,hashlib,json,re
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data;S=bpy.context.scene
SHA='58b615e05782fac2f8d203bd7f8de9fd8afab84ee19897d564a2bdd4f4988566'
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
C=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
trunk=D.objects['A · Wisteria | Root collar'];old=D.objects['A · stem'];assert trunk.type=='MESH'and old.type=='MESH'
cx=trunk.data
phy=[]
for a in cx.attributes:
 if not a.name.startswith('.'):
  d={'FLOAT_VECTOR':('vector',3,'f'),'FLOAT_COLOR':('color',4,'f'),'FLOAT':('value',1,'f'),'INT':('value',1,'i'),'BOOLEAN':('value',1,'?')}
  if a.data_type not in d:continue
  k,n,p=d[a.data_type];v=np.empty(len(a.data)*n,p);a.data.foreach_get(k,v)
  phy.append(dict(name=a.name,domain=a.domain,dtype=a.data_type,span=[v.min().item(),v.max().item()],integer_counts={int(x):int((v==x).sum())for x in np.unique(v)}if a.data_type=='INT'else None))
print('PUBLISHED COLLAR FIELDS',phy,'track',trunk.parent.name if trunk.parent else None,flush=True)
def xyz(o):
 g=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(g);m=e.data
 raw=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',raw)
 M=np.asarray(e.matrix_world,dtype='d')
 return raw.reshape(-1,3)@M[:3,:3].T+M[:3,3],M,[tuple(p.vertices)for p in m.polygons],bool(e.hide_render)
def at(x):
 i=math.floor(x);S.frame_set(i,subframe=x-i)
def axes(o):
 m=o.data;n=len(m.vertices)
 for stride in range(7,30):
  if n%stride or n//stride<8:continue
  seen=np.zeros(n//stride-1,dtype='i');ok=True
  for p in m.polygons:
   r=sorted([v//stride for v in p.vertices])
   if r[0]==r[-1]and r[0]in (0,n//stride-1):continue
   if len(r)!=4 or r[0]!=r[1]or r[2]!=r[3]or r[0]+1!=r[-1]:ok=False;break
   seen[r[0]]+=1
  if ok and np.all((seen==stride)|(seen==stride-1)):return stride
 return None
def candidates():
 keep_collections=[]
 qualifiers=('01  /  Leader','02  /  Spurs','07  /  Growing tips','09  /  Extension','10  /  Braided','12  /  Rain shoots','13  /  Raised cuts',
  '14  /  Young laterals','15  /  Returning whip','16  /  Ibuki','17  /  Mizue','18  /  Kioku','19  /  Nebari','20  /  Hikari')
 for c in C.children:
  if c.name.startswith(qualifiers):keep_collections.append(c)
 return {o for c in keep_collections for o in c.objects if o.type in ('MESH','CURVE')}
def deps(g,seen):
 if not g or g.name in seen:return set()
 seen.add(g.name);r=set()
 for n in g.nodes:
  if hasattr(n,'node_tree'):r|=deps(n.node_tree,seen)
  for a in n.inputs:
   x=getattr(a,'default_value',None)
   if isinstance(x,bpy.types.Object):r.add(x)
   elif isinstance(x,bpy.types.Collection):r.update(x.all_objects)
 return r
sample=candidates()
riders={o for o in sample if o.type=='MESH'and re.fullmatch(r'(Cambium · 0[0-7]|Mature twin · [0-3]|Twining stem · 0[01]|Raised seam · [0-3]|Crevice · [0-3]|Branch mark • 0[0-3]|Callused spur • 0[0-3])',o.name)}
assert len(riders)>=16,len(riders)
target=sample|{trunk,old};camera=next(o for o in S.objects if o.type=='CAMERA' and o.name.startswith('21 ·'));target.add(camera)
for _ in range(10):
 was=len(target);seen=set();more=set()
 for o in target:
  if o.parent:more.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):more.add(c.target)
  for mods in o.modifiers:
   if mods.type=='NODES':
    more|=deps(mods.node_group,seen);more.update(v for _,v in mods.items()if isinstance(v,bpy.types.Object))
  for a in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
   if a:
    for f in a.drivers:
     for v in f.driver.variables:
      more.update(s.id for s in v.targets if isinstance(s.id,bpy.types.Object))
 target|=more
 if len(target)==was:break
D.batch_remove(ids=[o for o in D.objects if o not in target])
at(526.97)
axis_stride=axes(old)
X,_,_,_=xyz(old)
if axis_stride:
 center=X.reshape(len(X)//axis_stride,axis_stride,3).mean(1)
else:
 center=None
at(527.01);base,base_m,basefaces,_=xyz(trunk)
stationary={};excluded={}
at(676.)
for rod in sorted(riders,key=lambda o:o.name):
 pos,mo,fo,hh=xyz(rod)
 stationary[rod.name]=dict(basis=pos.tolist(),matrix=mo.tolist(),vertex_count=len(pos),poly_count=len(fo),
  old_mesh=rod.data.name,native_scale=list(rod.scale),max_original_adult_variation_mm=0.,
  shape_names=[k.name for k in rod.data.shape_keys.key_blocks]if rod.data.shape_keys else [],
  bases_f676_hidden=hh,
  old_mods=[(m.name,m.type)for m in rod.modifiers])
for f in (695.,726.,762.,810.,860.,910.,956.,978.,1016.,1063.,1084.,1091.875):
 at(f)
 for rod in sorted(riders,key=lambda o:o.name):
  a=stationary[rod.name];x,M,faces,h=xyz(rod);Base=np.asarray(a['basis'])
  drift=1000.*float(np.linalg.norm(x-Base,axis=1).max())if len(x)==len(Base)else float('inf')
  a['max_original_adult_variation_mm']=max(a['max_original_adult_variation_mm'],drift)
  if len(x)!=len(rod.data.vertices)or drift>0.005 or not np.array_equal(M,a['matrix']) or a['old_mods']:
   excluded[rod.name]=max(excluded.get(rod.name,0.),drift)
riders={D.objects[n]for n in stationary if n not in excluded};assert len(riders)>=14,(len(riders),excluded)
stationary={n:o for n,o in stationary.items()if n not in excluded}
print('TRULY STABLE ADULT COUPLED MEMBERS',sorted(stationary),'INDEPENDENT HELD MEMBERS',excluded,flush=True)
face_owners=np.empty(len(cx.polygons),'i');cx.attributes['wisteria_source_owner'].data.foreach_get('value',face_owners)
point_owners=[set()for _ in cx.vertices]
for f,k in zip(cx.polygons,face_owners):
 for i in f.vertices:point_owners[i].add(int(k))
band=(base[:,2]>.105)&(base[:,2]<2.34)
scenario={};r_meta={}
eligible=np.flatnonzero(band)
mindist=np.full(len(base),99.,'d');closest=['']*len(base)
for s in [527.01,581,620,656,695,726,762,810,860,910,956,978,1016,1063,1084,1091.875]:
 at(s)
 P,M,F,H=xyz(trunk);assert not H
 obs=[];P0=[];F0=[];which=[];n0=0
 for o in sorted(sample-{old,trunk}-riders,key=lambda k:k.name):
  if o.type!='MESH':continue
  if o.hide_render:continue
  bb=o.bound_box
  if np.min([float((o.matrix_world@Vector(x)).z)for x in bb])>2.20:continue
  v,T,f,h=xyz(o)
  if h or not f or len(v)==0 or np.min(v[:,2])>2.2 or np.max(v[:,2])<.06:continue
  ls=[]
  for poly in f:
   if np.max(v[list(poly),2])>.06 and np.min(v[list(poly),2])<2.22:
    ls.append(tuple(a+n0 for a in poly))
  if not ls:continue
  P0.extend(v);F0.extend(ls);which.extend([o.name]*len(ls));n0+=len(v)
  obs.append([o.name,len(v),len(ls),round(float(v.min(0)[2]),5),round(float(v.max(0)[2]),5)])
 nm=[]
 for k in eligible:
  nm.append(100.)
 if F0:
  b=BVHTree.FromPolygons(P0,F0)
  for j,k in enumerate(eligible):
   q=b.find_nearest(P[k])
   if q[2]is None:continue
   d=float(q[3]);nm[j]=d
   if d<mindist[k]:mindist[k]=d;closest[k]=which[q[2]]
 scenario[s]=dict(moving_collared_vertices=len(P),vis_neighbors=obs,target_face_count=len(F0),collar_to_old_drift_mm=float(np.linalg.norm(P-base,axis=1).max()*1000), 
   min_distance_mm=round(min(nm)*1000,6),within_8mm_count=sum(d<.008 for d in nm),within_25mm_count=sum(d<.025 for d in nm))
 print('COLLAR THROUGH OLD DATES',s,'neighbors',len(obs),'min and hold count',round(min(nm)*1000.,4),sum(d<.025 for d in nm),flush=True)
out=dict(parent_sha=SHA,object=trunk.name,attributes=phy,real_old_axis=old.name,old_axis_stride=axis_stride,old_axis_center=center.tolist()if center is not None else None,
 collar_matrix=base_m.tolist(),collar_world_xyz=base.tolist(),collar_point_owners=[sorted(a)for a in point_owners],collar_dihedral_edges=[list(x.vertices)for x in cx.edges],
 source_bounds_mm=(np.round(np.array([base.min(0),base.max(0)])*1000,3)).tolist(),
 coupled_bark=stationary,held_independent_wood=excluded,sampled_attachment_mindist_m=mindist.tolist(),sampled_attachment_closest_actor=closest,samples=scenario,
 scope='Actual current geometry and other visible old lower-wood cages at selected seasons, before any new layer. Static survey and sampled conservative contacts; not an exhaustive collision proof.')
Path('tmp/braided-bole-survey.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
