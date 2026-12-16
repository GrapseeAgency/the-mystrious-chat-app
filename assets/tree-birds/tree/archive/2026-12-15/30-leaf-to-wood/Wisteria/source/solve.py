"""Fit short local elastic escapes from the current native leaf/wood contact.
The deterministic search uses the evaluated Blender wood of this exact vine.
No changes to the input scene are saved. Source geometry and clocks are kept.
"""
import json,hashlib,bpy,numpy as np,math,os
from pathlib import Path
from collections import defaultdict,Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=bpy.data;s=bpy.context.scene;P=Path('.')
B='c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc'
survey=json.loads((P/'leaf-wood-survey.json').read_text());assert survey['master_sha256']==B
with Path(D.filepath).open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==B
hits=defaultdict(dict);hosts=defaultdict(set)
early=os.environ.get('EARLY_NATIVE')=='1'
for f,rows in survey['poses'].items():
 if early and int(f)>270:continue
 for q in rows:
  key=(q['leaf'],int(q['blade']));hit=hits[key]
  hit[int(f)]=hit.get(int(f),0)+q['pairs'];hosts[key].add(q['wood'])
assert hits
# Prioritise repeated/strong touches, not individual barely visible triangles.
rank=sorted(hits,key=lambda k:(-len(hits[k]),-sum(hits[k].values()),k))
main=('Mature twin','A · stem','New leader','Leader','Raised seam','Shoulder','Cambium')
focus=[k for k in rank if any(n.startswith(main) for n in hosts[k])]
spaces=Counter();chosen=[]
groups=((sorted(rank,key=lambda k:(min(hits[k]),-sum(hits[k].values()))),22),) if early else ((focus,27),(rank,40),(sorted(focus,key=lambda k:(min(hits[k]),-sum(hits[k].values()))),46))
for group,limit in groups:
 for k in group:
  if spaces[k[0]]==2 or k in chosen or sum(hits[k].values())<5:continue
  chosen.append(k);spaces[k[0]]+=1
  if len(chosen)>=limit:break
months=((1,399),(400,595),(596,969),(970,1092))
task=defaultdict(list);band={}
for k in chosen:
 span=[]
 bounds=((1,110),(111,211),(212,270)) if early else months
 first_hit=min(hits[k])
 for a,b in bounds:
  if early and not a<=first_hit<=b:continue
  times=sorted(f for f in hits[k] if a<=f<=b)
  if len(times)>2:
   # The same foliage can hug its older wood for an entire tendency, not
   # only one display date. Follow those repeated contacts across their span.
   span.append([max(a,times[0]-13),min(b,times[-1]+13)])
   continue
  for f in times:
   x=max(a,f-13);y=min(b,f+13)
   if span and x<=span[-1][1]+2:span[-1][1]=max(span[-1][1],y)
   else:span.append([x,y])
 for a,b in span:
  for f in sorted(set(range(a,b+1,8))|{a,b}|{t for t in hits[k] if a<=t<=b}):
   task[f].append(k)
 band[k]=span
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
wood=[o for k in plant.children if k.name[:2] in ('01','02','09','10','13','18') for o in k.objects if o.type=='MESH']
hold=set(wood)|{D.objects[k[0]]for k in chosen}
for obj in list(hold):
 p=obj.parent
 while p:hold.add(p);p=p.parent
 for c in obj.constraints:
  v=getattr(c,'target',None)
  if v:hold.add(v)
D.batch_remove(ids=[o for o in D.objects if o not in hold]);D.orphans_purge(do_recursive=True)
def get(o,dep,local=False):
 e=o.evaluated_get(dep);m=e.data;T=np.asarray(e.matrix_world,dtype=float)
 a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a)
 u=a.reshape(-1,3).astype('d')
 m.calc_loop_triangles()
 ct=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',ct)
 return (u if local else u@T[:3,:3].T+T[:3,3]),ct.reshape(-1,3),T
def bvh(x,t):return BVHTree.FromPolygons(x.tolist(),t.tolist(),all_triangles=True)
def unit(a):return a/max(np.linalg.norm(a),1e-16)
def axes(b):
 pivot=b[40:43].mean(0);z=unit(b[37]-pivot);x=b[19]-b[15];x=unit(x-(x@z)*z);y=unit(np.cross(z,x))
 return [unit(np.cos(th)*x+np.sin(th)*y)for th in np.linspace(0,math.tau,(16 if early else 8),endpoint=False)]
def bend(v,axis,ang):
 o=v[40:43].mean(0);d=v-o
 p=o+d*math.cos(ang)+np.cross(axis,d)*math.sin(ang)+(d@axis)[:,None]*axis[None,:]*(1.-math.cos(ang))
 p[40:43]=v[40:43]
 return p
def get_sign(v,uu):
 out=[]
 for p in v:
  q,normal,*_=uu.find_nearest(Vector(p))
  if q is not None:out.append((Vector(p)-q).dot(normal))
 return float(np.median(out)) if out else 0.0
def allowed(v0,t,T,w0,axis):
 v=v0@T[:3,:3].T+T[:3,3];now=bvh(v,t)
 cross=[(w,pairs) for w in w0 if (pairs:=now.overlap(w))]
 nc=sum(len(x)for _,x in cross)
 if not nc:return [0.]*len(axis),0
 witnesses=[]
 for w,i in cross:
  ix=np.unique(t[sorted({k for k,_ in i})].ravel())
  witnesses.append((w,ix,get_sign(v[ix],w)))
 allow=[]
 for a in axis:
  assigned=None
  for d in (3,6,9,12,16,20,25,30,36):
   q=bend(v0,a,math.radians(d));p=q@T[:3,:3].T+T[:3,3]
   if np.linalg.norm(p-v,axis=1).max()>.023:break
   tree=bvh(p,t)
   if any(tree.overlap(w) for w in w0):continue
   # A leaf entirely buried in wood is not a repair, even if its
   # triangles no longer cross the surface. Keep a witness at the old
   # intersection, and require the new patch to lie outward.
   if any(get_sign(p[ix],w)<max(-.0006,prior+.00035) for w,ix,prior in witnesses):continue
   assigned=float(d);break
  allow.append(assigned)
 return allow,nc
# Axis basis is held for the object; its matrix and actual leaf surfaces
# are re-read at each original date.
turns={};rest={};qstats=defaultdict(dict)
for k in chosen:
 o=D.objects[k[0]];blade=k[1];B0=o.data.shape_keys.reference_key.data
 first=len(B0)-61*o['Leaflets']+61*blade
 assert first>0
 coords=np.array([B0[j].co[:]for j in range(first,first+61)])
 turns[k]=axes(coords);rest[k]=first
for idx,(f,ks) in enumerate(sorted(task.items())):
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 active=[o for o in wood if not o.hide_render]
 body=[get(o,dep)[:2] for o in active];mn=np.array([q.min(0)for q,_ in body]);mx=np.array([q.max(0)for q,_ in body]);w_cache={}
 leaf_cache={}
 for k in ks:
  ob=D.objects[k[0]]
  if ob.hide_render:continue
  if ob not in leaf_cache:leaf_cache[ob]=get(ob,dep,True)
  v,t,T=leaf_cache[ob];start=rest[k]
  if len(v)!=len(ob.data.vertices):continue
  t=t[(t>=start).all(1)&(t<start+40).all(1)]-start
  v=v[start:start+61]
  z=v@T[:3,:3].T+T[:3,3]
  left=z.min(0)-.024;right=z.max(0)+.024
  mask=np.where(((right>=mn)&(left<=mx)).all(1))[0]
  for i in mask:
   if i not in w_cache:w_cache[i]=bvh(*body[i])
  choices,n=allowed(v,t,T,[w_cache[i] for i in mask],turns[k])
  qstats[k][f]={'original_pairs':n,'candidate_degrees':choices}
 if idx%5==0:print('FITTING',f,len(ks),sum(x[f]['original_pairs']for x in qstats.values()if f in x),flush=True)
plans=[];rejected=[]
for k in chosen:
 a=qstats[k];active=[d for d in a.values() if d['original_pairs']]
 axes_=[]
 for i in range(len(turns[k])):
  deg=[r['candidate_degrees'][i]for r in active]
  fits=sum(d is not None for d in deg);sumdeg=sum(d for d in deg if d is not None)
  axes_.append((fits,-sumdeg,-max((q for q in deg if q is not None),default=0),i))
 score=max(axes_);j=score[-1]
 if score[0]<max(1,len(active)*.8):
  rejected.append({'leaf':k[0],'blade':k[1],'contact_dates':len(active),'correctable_with_one_direction':score[0]});continue
 # Protect around the peak instead of hunting tiny noisy support samples.
 # The final independent re-open checks native interpolation and may
 # reject individual overshoots. No blanket clear-all-movement promise.
 keys={1:0.,1092:0.}
 for a0,b0 in band[k]:
  date=sorted(f for f in a if a0<=f<=b0)
  if not date:continue
  raw={f:a[f]['candidate_degrees'][j]or 0. for f in date}
  keys[a0]=0.;keys[b0]=0.
  for f in date:
   peak=max((v*max(0.,1.-abs(f-t)/13.) for t,v in raw.items()),default=0.)
   if raw[f] or peak>.25:keys[f]=max(raw[f],peak)
   elif f not in (1,1092):keys[f]=0.
 if max(keys.values())<.1:continue
 plans.append({'leaf':k[0],'blade':k[1],'first_index':rest[k],'axis':turns[k][j].tolist(),
  'keys':sorted(keys.items()),'fit_dates':a,'original_hosts':sorted(hosts[k]),'correctable_contact_dates':score[0]})
assert plans
P.joinpath(os.environ.get('OUTPUT','contacts-plan.json')).write_text(json.dumps(dict(parent_sha256=B,edited=plans,left_alone=rejected,
  scope='Short compass-directed local leaf flexion chosen from exact native wood. Explicit offsets near sampled contact windows; original attachment forever pinned.'),ensure_ascii=False,indent=2)+'\n')
print('COMPLETED PLANS',len(plans),'rejected',len(rejected),'fit dated points',sum(len(x['fit_dates'])for x in plans),flush=True)
