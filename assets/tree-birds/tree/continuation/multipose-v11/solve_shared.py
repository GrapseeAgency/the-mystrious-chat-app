"""Joint bounded sampled-pose policy. Requires evaluated state.npz and contacts per date.
Recovered implementation; MUST rerun and independently check before acceptance."""
import json,sys,math,itertools,time,os
from pathlib import Path
from collections import OrderedDict,Counter
import numpy as np
from mathutils import Quaternion,Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(sys.argv[sys.argv.index("--")+1]);times=json.loads((P/"SAMPLES.json").read_text())
old=json.loads((P/"baseline-v10-policy.json").read_text())["corrections"]
initial={k:tuple(c["rotationDegrees"])+(c["midribWeight"],c["edgeWeight"]) for k,c in old.items()}
zero=(0,0,0,0.,0.);policy=dict(initial);states={};edges=set();adj={};neighbors={}
def rotation(p):return Euler(tuple(math.radians(x) for x in p[:3]),"XYZ").to_quaternion()
for t in times:
 with np.load(P/f"day-{t}/state.npz") as z:a={k:z[k] for k in z.files}
 rows={};tri=a["tri"].tolist()
 for i,key in enumerate(a["ids"].tolist()):
  p=initial.get(key,zero);q=Quaternion(a["quats"][i])@rotation(p).inverted()
  rows[key]=dict(xyz=a["xyz"][i]-p[3]*a["mid"][i]-p[4]*a["edge"][i],mid=a["mid"][i],edge=a["edge"][i],root=a["roots"][i],q=q,values=a["values"][i]-p[3:])
 states[t]=rows
 for x,y,_ in json.loads((P/f"day-{t}/contact-baseline.json").read_text())["detected_lamina_crossings"]:
  edges.add(tuple(sorted((x,y))));adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
 ids=list(rows);radii={k:sum(float(np.linalg.norm(r[v],axis=1).max()) for v in ("xyz","mid","edge")) for k,r in rows.items()};kd=KDTree(len(ids))
 for i,k in enumerate(ids):kd.insert(rows[k]["root"],i)
 kd.balance();mx=max(radii.values())
 neighbors[t]={k:[ids[i] for _,i,d in kd.find_range(r["root"],radii[k]+mx) if ids[i]!=k and d<=radii[k]+radii[ids[i]]] for k,r in rows.items()}
GEOMS=OrderedDict();BVHS=OrderedDict()
def geom(t,k,p):
 key=(t,k,p)
 if key in GEOMS:v=GEOMS.pop(key);GEOMS[key]=v;return v
 r=states[t][k];xyz=((r["xyz"]+p[3]*r["mid"]+p[4]*r["edge"])@np.array((r["q"]@rotation(p)).to_matrix()).T+r["root"]).astype(np.float32)
 v=(xyz,xyz.min(0),xyz.max(0));GEOMS[key]=v
 while len(GEOMS)>512:GEOMS.popitem(last=False)
 return v
def bvh(g):
 key=id(g[0])
 if key in BVHS:v=BVHS.pop(key);BVHS[key]=v;return v[1]
 v=BVHTree.FromPolygons(g[0].tolist(),tri,all_triangles=True,epsilon=0);BVHS[key]=(g[0],v)
 while len(BVHS)>96:BVHS.popitem(last=False)
 return v
def hit(a,b):return not(np.any(a[1]>b[2]) or np.any(b[1]>a[2])) and bool(bvh(a).overlap(bvh(b)))
def pair(x,px,y,py):return any(hit(geom(t,x,px),geom(t,y,py)) for t in times if x in states[t] and y in states[t])
def external(k,p,component,counts=None):
 for t,rows in states.items():
  if k not in rows:continue
  if np.any(np.abs(rows[k]["values"]+p[3:])>1.000001):return False
  a=geom(t,k,p)
  for j in neighbors[t][k]:
   if j in component:continue
   if hit(a,geom(t,j,policy.get(j,zero))):
    if counts is None:return False
    counts[j]+=1
 return True
unseen=set(adj);components=[]
while unseen:
 todo=[min(unseen)];c=set()
 while todo:
  k=todo.pop()
  if k in c:continue
  c.add(k);todo.extend(adj[k]-c)
 unseen-=c;components.append(c)
components.sort(key=lambda c:(-len(c),sorted(c)));reports=[]
resume=P/"shared-policy.json"
def save(text):
 temp=resume.with_suffix('.tmp')
 with temp.open('w') as f:f.write(text);f.flush();os.fsync(f.fileno())
 assert temp.read_text()==text
 temp.replace(resume)

if resume.exists():
 prior=json.loads(resume.read_text())
 if prior.get("times")==times:
  policy.update({k:tuple(v) for k,v in prior["policy"].items()});reports=prior.get("reports",[])
for number,seeds in enumerate(components):
 if not any(pair(x,policy.get(x,zero),y,policy.get(y,zero)) for x,y in edges if x in seeds and y in seeds):continue
 blockers=Counter()
 for k in seeds:
  for a in itertools.product((-12,0,12),repeat=3):external(k,(*a,0.,0.),seeds,blockers)
 def distance(k):return min(float(np.linalg.norm(r[k]["root"]-r[s]["root"])) for r in states.values() for s in seeds if k in r and s in r)
 ranked=sorted(blockers,key=lambda k:(distance(k),-blockers[k],k));attempts=[]
 for budget,extra in [(6,2),(6,4),(24,4),(24,6)]:
  component=set(seeds)|set(ranked[:extra])
  if len(component)>12:continue
  angles=(-6,0,6) if budget==6 else (-24,-12,0,12,24);shapes=(-.5,0.,.5) if budget==6 else (-1.,0.,1.)
  options=[(*a,*b) for a in itertools.product(angles,repeat=3) for b in itertools.product(shapes,repeat=2)];domains={}
  for k in sorted(component):
   ref=policy.get(k,zero);candidates=set(options+[ref]);candidates=sorted(candidates,key=lambda p:(sum((p[j]-ref[j])**2 for j in range(3))+90*sum((p[j]-ref[j])**2 for j in [3,4]),p))
   domains[k]=[p for p in candidates if external(k,p,component)]
  cache={};calls=0;deadline=time.monotonic()+180
  def compatible(x,a,y,b):
   key=(x,a,y,b) if x<y else (y,b,x,a)
   if key not in cache:cache[key]=not pair(x,domains[x][a],y,domains[y][b])
   return cache[key]
  def search(rem,chosen):
   global calls
   calls+=1
   if calls>20000 or time.monotonic()>deadline:return None
   if not rem:return chosen
   x=min(rem,key=lambda k:(len(rem[k]),k not in seeds,k))
   for a in rem[x]:
    new={};okay=True
    for y,vs in rem.items():
     if y==x:continue
     keep=[b for b in vs if compatible(x,a,y,b)]
     if not keep:okay=False;break
     new[y]=keep
    if okay:
     result=search(new,{**chosen,x:a})
     if result is not None:return result
   return None
  solution=search({k:list(range(len(v))) for k,v in domains.items()}, {}) if all(domains.values()) else None
  attempts.append(dict(component=sorted(component),budget=budget,domainSizes={k:len(v) for k,v in domains.items()},searchStates=calls,solved=solution is not None))
  if solution is not None:
   for k,i in solution.items():policy[k]=domains[k][i]
   break
 reports.append(dict(seeds=sorted(seeds),attempts=attempts));print(number,attempts[-1]["solved"] if attempts else False,flush=True)
 save(json.dumps(dict(times=times,policy={k:list(v) for k,v in policy.items()},reports=reports,status="in progress; independent validation required"),indent=2))
remaining=[(x,y) for x,y in edges if pair(x,policy.get(x,zero),y,policy.get(y,zero))]
save(json.dumps(dict(times=times,policy={k:list(v) for k,v in policy.items()},reports=reports,remainingInputPairs=remaining,status="sample solver complete; independent evaluated validation required",continuousGuarantee=False),indent=2))
