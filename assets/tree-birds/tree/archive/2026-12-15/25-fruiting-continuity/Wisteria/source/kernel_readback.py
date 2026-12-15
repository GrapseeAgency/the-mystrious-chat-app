"""Geometry readback of the two sides of the native constraint switch.
The prior study's retained seat remains closed till the actual valve moves."""
import bpy,numpy as np,hashlib,json,math
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene
src=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
is_base=s.name.startswith('Hibiki •')
assert is_base or s.name.startswith('Nodo •')
if is_base:assert src=='73b523db7446843929f5d027df9a4362681004899a0131e3ae9dfff839672c1b'
seeds=sorted([o for o in s.objects if 'Grain · mother' in o],key=lambda o:o.name)
pods={o.name:o for o in s.objects if 'Grain · floral axis' in o}
assert len(seeds)==204 and len(pods)==68
holds=set(pods.values())|set(seeds)|{o for o in s.objects if 'Grain · variation'in o}
scenes=defaultdict(list)
for o in list(holds):
 p=o.parent
 while p:
    holds.add(p);p=p.parent
for seed in seeds:
 p=pods[seed['Grain · mother']]
 t=seed['Grain · cast'];start=seed['Clasp · touch phase'];prev=seed['Clasp · last local frame']
 assert p['Grain · open']<start<prev<t<p['Grain · transfer']
 for f,kind in [(886,'closed'),(math.floor(start)-1,'unchanged'),(t-.5,'last_contact'),(t-.125,'before_switch'),(prev,'held'),(t,'cast'),(t+1,'first_step'),(seed['Grain · impact'],'land'),(seed['Grain · rest'],'rest')]:
    scenes[f].append((seed,p,kind))
 for i,f in enumerate(seed.get('Nodo · fill frames',[])):scenes[f].append((seed,p,'fill'+str(i)))
D.batch_remove(ids=[o for o in D.objects if o not in holds]);D.orphans_purge(do_recursive=True)
def geom(q):
 a=np.empty(len(q.data.vertices)*3,'f');q.data.vertices.foreach_get('co',a)
 T=np.array(q.matrix_world);return a.reshape(-1,3)@T[:3,:3].T+T[:3,3]
def stats(v):
 a=np.asarray(v);return {'n':len(a),'low':float(a.min()),'median':float(np.median(a)),'high':float(a.max())}
def shell(x):
 q=x.evaluated_get(dep)
 a=geom(q)
 out={i for i,m in enumerate(q.data.materials)if m and m.name=='Grain · Outer velvet'}
 inside={i for i,m in enumerate(q.data.materials)if m and m.name=='Grain · Papery lining'}
 allm=[[list(p.vertices)for p in q.data.polygons if p.material_index in idx]for idx in (out,inside)]
 assert all(len(f)>600 for f in allm)
 return [BVHTree.FromPolygons(a.tolist(),p)for p in allm]
measure=defaultdict(list);poses={o.name:{}for o in seeds}
overlap=defaultdict(list)
for f,items in sorted(scenes.items()):
 frame=math.floor(f);s.frame_set(frame,subframe=f-frame)
 dep=bpy.context.evaluated_depsgraph_get()
 cache={}
 for o,p,kind in items:
  a=o.evaluated_get(dep);b=p.evaluated_get(dep);xyz=V(a.matrix_world.translation)
  L=V(o['Grain · centre'])+V(o.get('Nodo · closed offset',(0,0,0)));C=b.matrix_world@L
  if kind.startswith('fill'):
   assert not o.hide_render and 'Nodo · seat aspect' in o
   q=np.array(a.matrix_world);local=np.linalg.inv(np.array(b.matrix_world))@q
   E=np.linalg.norm(local[:3,:3],axis=0)
   expected=np.asarray(o['Grain · radii'])*np.asarray(o['Nodo · seat aspect'])
   measure['maturation_'+kind].append(float(np.mean(E/expected)))
  if kind in ('held','cast','first_step'):poses[o.name][kind]=xyz
  if kind in ('closed','unchanged','last_contact','before_switch','held','cast','first_step'):
    assert not p.hide_viewport and not o.hide_viewport
    measure['pose_shift_'+kind].append((xyz-C).length*1e3)
    if kind!='unchanged':
      if p not in cache:cache[p]=shell(p)
      outer,inner=cache[p]
      mesh=geom(a);wire=BVHTree.FromPolygons(mesh.tolist(),[list(p.vertices)for p in a.data.polygons])
      # Section paths from the seed shell to the closest lining.
      min_dist=min(inner.find_nearest(V(pt))[3]for pt in mesh[::7])*1000
      measure['lining_clearance_'+kind].append(min_dist)
      for tag,e in [('outer',outer),('inner',inner)]:
       hits=e.overlap(wire)
       if hits:overlap[kind+'_'+tag].append((o.name,len(hits)))
  if kind in ('cast','held'):
    pos=b.matrix_world@V(o.get('Nodo · fitted cast seat',o['Clasp · seat']))
    slide=(pos-C).length*1000
    measure['swing_'+kind].append(slide)
    measure['seat_error_'+kind].append((xyz-pos).length*1000)
    c=a.constraints[0];target=c.target
    assert target in (p,b) or target.original==p,(o.name,f,target,p)
    assert c.influence==float(kind=='held'),(o.name,f,kind,c.influence)
  if kind in ('land','rest'):
    height=geom(a)[:,2].min();measure['sweep_'+kind].append((height-.018)*1000)
for name,p in poses.items():
 u=p['held'];w=p['cast'];v=p['first_step']
 measure['largest_step_at_constraint_change_mm'].append((w-u).length*1000.)
 measure['first_free_frame_step_mm'].append((v-w).length*1000.)
result={'master_sha256':src,'seeds':len(seeds),'fruits':len(pods),'whole_and_subframes':len(scenes),'measurements':{k:stats(v)for k,v in measure.items()},'overlaps':dict(overlap),
 'scope':'Checks exact inherited pod shell against actual native seed geometry. Measures selected dates and broad surface triangles; excludes fibres, ties, other objects, and unsampled frames. Not a general physics or clearance proof.'}
Path('hibiki-kernel-control.json' if is_base else 'kernel-readback.json').write_text(json.dumps(result,indent=2))
print('INTERSECTIONS',sorted((k,len(n))for k,n in overlap.items()),flush=True)
if is_base:
 print('CONTROL KERNEL CHECK',len(seeds),len(scenes),flush=True)
 raise SystemExit(0)
for q in ('closed','last_contact','before_switch','held','cast'):
 assert not overlap[q+'_outer'],(q,overlap[q+'_outer'][:8],len(overlap[q+'_outer']))
assert max(measure['pose_shift_closed'])<.01 and max(measure['seat_error_cast'])<.01
assert max(measure['largest_step_at_constraint_change_mm'])<1.7
assert max(abs(x)for k in ('sweep_land','sweep_rest')for x in measure[k])<.035

for j,w in enumerate((.40,.68,1.)):
 assert max(abs(k-w)for k in measure['maturation_fill'+str(j)])<.0006
inner={kind:len(overlap[kind+'_inner'])for kind in ('closed','last_contact','before_switch','held','cast')}
assert max(inner.values())<=5,inner
print("KERNEL CHECK PASS",len(seeds),len(scenes),inner,flush=True)
